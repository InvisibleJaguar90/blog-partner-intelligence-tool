"""URL normalization, page discovery, and fetch pipeline."""

from __future__ import annotations

import re
import time
from typing import Optional
from urllib.parse import urljoin, urlparse, urlunparse

import httpx
import trafilatura
from bs4 import BeautifulSoup

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CRAWL_BUDGET = 12  # max pages including homepage
STRUCTURAL_BUDGET = 4
CONTENT_BUDGET = 7

STRUCTURAL_PATTERNS = [
    "about", "contact", "advertise", "media-kit", "mediakit",
    "partner", "partners", "work-with-us", "write-for-us",
    "collaborate", "sponsor", "sponsorship", "press",
]

CONTENT_HUB_PATTERNS = [
    "blog", "news", "articles", "topics", "category",
    "categories", "stories", "editorial",
]

DENY_PATH_PATTERNS = [
    r"/wp-json/", r"/wp-admin/", r"/feed/?$", r"/\.xml$",
    r"/tag/page/", r"/cdn-cgi/", r"/login", r"/signup",
    r"/register", r"/cart", r"/checkout", r"/account",
    r"\.(pdf|jpg|jpeg|png|gif|svg|webp|zip|tar|gz|mp4|mp3)$",
]
_DENY_RE = re.compile("|".join(DENY_PATH_PATTERNS), re.IGNORECASE)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

FETCH_TIMEOUT = 12  # seconds


# ---------------------------------------------------------------------------
# URL helpers
# ---------------------------------------------------------------------------

def normalize_url(raw: str) -> str:
    """Ensure url has a scheme and no trailing slash."""
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    parsed = urlparse(raw)
    # Rebuild without fragment; keep path as-is except strip trailing slash
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((parsed.scheme, parsed.netloc, path, parsed.params, parsed.query, ""))


def canonical_domain(url: str) -> str:
    return urlparse(url).netloc.lower()


def is_allowed_url(url: str, domain: str) -> bool:
    """Return True if url is in scope and not on the deny list."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    if parsed.netloc.lower() != domain:
        return False
    if parsed.fragment and not parsed.path:
        return False
    full_path = parsed.path + ("?" + parsed.query if parsed.query else "")
    if _DENY_RE.search(full_path):
        return False
    # Skip URLs with many query parameters (likely trap)
    if parsed.query and parsed.query.count("&") >= 3:
        return False
    return True


# ---------------------------------------------------------------------------
# Fetch
# ---------------------------------------------------------------------------

def fetch_html(url: str, client: httpx.Client) -> Optional[str]:
    """Fetch a URL. Returns HTML string or None on failure."""
    try:
        resp = client.get(url, timeout=FETCH_TIMEOUT, follow_redirects=True)
        if resp.status_code != 200:
            return None
        html = resp.text
        return html if len(html) > 300 else None
    except Exception:
        return None


def fetch_html_playwright(url: str) -> Optional[str]:
    """Playwright fallback for JS-heavy pages."""
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_extra_http_headers({"Accept-Language": "en-US,en;q=0.9"})
            page.goto(url, timeout=20000, wait_until="domcontentloaded")
            time.sleep(2)
            html = page.content()
            browser.close()
            return html if len(html) > 300 else None
    except Exception:
        return None


def get_html(url: str, client: httpx.Client, debug_log: Optional[list] = None) -> Optional[str]:
    """Try httpx, fall back to Playwright if body is too small."""
    html = fetch_html(url, client)
    used_playwright = False

    if html is None:
        html = fetch_html_playwright(url)
        used_playwright = True

    if debug_log is not None:
        debug_log.append({
            "url": url,
            "success": html is not None,
            "playwright_fallback": used_playwright,
        })

    return html


# ---------------------------------------------------------------------------
# Page discovery
# ---------------------------------------------------------------------------

def _is_structural(path: str) -> bool:
    path_lower = path.lower().strip("/")
    return any(p in path_lower for p in STRUCTURAL_PATTERNS)


def _is_content_hub(path: str) -> bool:
    path_lower = path.lower().strip("/")
    return any(p == path_lower or path_lower.startswith(p + "/") for p in CONTENT_HUB_PATTERNS)


def discover_pages(homepage_html: str, base_url: str, domain: str) -> dict:
    """
    Return a dict with keys 'structural' and 'content_hubs' — lists of URLs.
    Structural: about/contact/media-kit style pages.
    Content hubs: /blog, /topics etc. — to be expanded for post sampling.
    """
    soup = BeautifulSoup(homepage_html, "lxml")
    structural = []
    content_hubs = []
    seen = set()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.startswith("mailto:"):
            continue
        full = urljoin(base_url, href)
        # Normalise to drop fragment
        parsed = urlparse(full)
        full = urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", "", ""))
        if full in seen or not is_allowed_url(full, domain):
            continue
        seen.add(full)
        path = parsed.path
        if _is_structural(path) and len(structural) < STRUCTURAL_BUDGET:
            structural.append(full)
        elif _is_content_hub(path) and len(content_hubs) < 3:
            content_hubs.append(full)

    return {"structural": structural, "content_hubs": content_hubs}


def sample_posts_from_hub(hub_html: str, base_url: str, domain: str, limit: int = 5) -> list[str]:
    """Extract post-like URLs from a content hub listing page."""
    soup = BeautifulSoup(hub_html, "lxml")
    posts = []
    seen = set()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.startswith("mailto:"):
            continue
        full = urljoin(base_url, href)
        parsed = urlparse(full)
        full = urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", "", ""))
        if full in seen or not is_allowed_url(full, domain):
            continue
        # Post heuristic: path has 2+ segments and doesn't look like a hub
        path_parts = [p for p in parsed.path.split("/") if p]
        if len(path_parts) >= 2 and not _is_content_hub(parsed.path) and not _is_structural(parsed.path):
            seen.add(full)
            posts.append(full)
        if len(posts) >= limit:
            break

    return posts
