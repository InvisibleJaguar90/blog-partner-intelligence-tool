"""Blog Partner Intelligence Tool — main entrypoint."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

from analyzer.cli import parse_args
from analyzer.crawler import (
    CONTENT_BUDGET,
    canonical_domain,
    discover_pages,
    get_html,
    normalize_url,
    sample_posts_from_hub,
)
from analyzer.extractor import extract_page
from analyzer.indexer import regenerate_index
from analyzer.synthesizer import synthesize

load_dotenv()

ROOT = Path(__file__).parent
RESULTS_DIR = ROOT / "results"
OUTPUTS_DIR = ROOT / "outputs"


def run(raw_url: str, debug: bool) -> None:
    url = normalize_url(raw_url)
    domain = canonical_domain(url)
    out_dir = RESULTS_DIR / domain
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Analyzing: {url}")

    debug_log: list = []
    pages_to_fetch: list[str] = [url]

    with httpx.Client(headers={
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }) as client:
        # --- Fetch homepage ---
        print("  Fetching homepage...")
        homepage_html = get_html(url, client, debug_log if debug else None)
        if not homepage_html:
            print("ERROR: Could not fetch homepage. Check the URL and try again.", file=sys.stderr)
            sys.exit(1)

        # --- Discover pages ---
        print("  Discovering high-signal pages...")
        discovered = discover_pages(homepage_html, url, domain)
        structural_urls = discovered["structural"]
        hub_urls = discovered["content_hubs"]

        if debug:
            debug_log.append({
                "event": "page_discovery",
                "structural": structural_urls,
                "content_hubs": hub_urls,
            })

        pages_to_fetch.extend(structural_urls)

        # Sample posts from the first content hub
        content_urls: list[str] = []
        for hub_url in hub_urls[:1]:
            print(f"  Sampling posts from: {hub_url}")
            hub_html = get_html(hub_url, client, debug_log if debug else None)
            if hub_html:
                posts = sample_posts_from_hub(hub_html, hub_url, domain, limit=CONTENT_BUDGET)
                content_urls.extend(posts)
                if debug:
                    debug_log.append({"event": "hub_sampled", "hub": hub_url, "posts_found": posts})
            if len(content_urls) >= CONTENT_BUDGET:
                break

        pages_to_fetch.extend(content_urls[:CONTENT_BUDGET])

        # Enforce total budget
        pages_to_fetch = list(dict.fromkeys(pages_to_fetch))[:12]
        print(f"  Pages selected: {len(pages_to_fetch)}")

        # --- Fetch and extract all pages ---
        extracted_pages: list[dict] = []

        # Homepage already fetched
        print(f"  Extracting: {url}")
        extracted_pages.append(extract_page(homepage_html, url))

        for page_url in pages_to_fetch[1:]:
            print(f"  Extracting: {page_url}")
            html = get_html(page_url, client, debug_log if debug else None)
            if html:
                extracted_pages.append(extract_page(html, page_url))

    # --- Task 5: Write artifacts ---
    artifacts = {
        "domain": domain,
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "pages": extracted_pages,
    }
    artifacts_path = out_dir / "artifacts.json"
    artifacts_path.write_text(json.dumps(artifacts, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  Artifacts saved: {artifacts_path}")

    if debug:
        log_path = out_dir / "crawl_log.json"
        log_path.write_text(json.dumps(debug_log, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"  Crawl log saved: {log_path}")

    # --- Task 6: LLM synthesis ---
    print("  Synthesizing brief via LLM...")
    brief_text = synthesize(domain, extracted_pages)
    brief_path = out_dir / "brief.md"
    brief_path.write_text(brief_text, encoding="utf-8")
    print(f"  Brief saved: {brief_path}")

    # --- Task 7: Regenerate index ---
    regenerate_index(RESULTS_DIR, OUTPUTS_DIR)

    print(f"\nDone. Open {brief_path} to review the partner brief.")


def main() -> None:
    args = parse_args()
    run(args.url, args.debug)


if __name__ == "__main__":
    main()
