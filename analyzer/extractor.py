"""Extract structured fields from raw HTML."""

from __future__ import annotations

import re
from typing import Optional

import trafilatura
from bs4 import BeautifulSoup


def extract_page(html: str, url: str) -> dict:
    """
    Return a structured dict from raw HTML:
      url, title, description, headings, body_text, contact_hints
    """
    soup = BeautifulSoup(html, "lxml")

    title = _extract_title(soup)
    description = _extract_description(soup)
    headings = _extract_headings(soup)
    contact_hints = _extract_contacts(soup)
    body_text = _extract_body(html, url)

    return {
        "url": url,
        "title": title,
        "description": description,
        "headings": headings,
        "body_text": body_text,
        "contact_hints": contact_hints,
    }


def _extract_title(soup: BeautifulSoup) -> str:
    tag = soup.find("title")
    if tag and tag.get_text(strip=True):
        return tag.get_text(strip=True)
    h1 = soup.find("h1")
    return h1.get_text(strip=True) if h1 else ""


def _extract_description(soup: BeautifulSoup) -> str:
    for attrs in [
        {"name": "description"},
        {"property": "og:description"},
        {"name": "twitter:description"},
    ]:
        meta = soup.find("meta", attrs=attrs)
        if meta and meta.get("content"):
            return meta["content"].strip()
    return ""


def _extract_headings(soup: BeautifulSoup) -> list[str]:
    headings = []
    for tag in soup.find_all(["h1", "h2", "h3"]):
        text = tag.get_text(strip=True)
        if text and len(text) > 3:
            headings.append(text)
    return headings[:20]  # cap to avoid noise


def _extract_contacts(soup: BeautifulSoup) -> list[str]:
    contacts = []
    seen = set()

    # mailto links
    for a in soup.find_all("a", href=re.compile(r"^mailto:", re.I)):
        email = a["href"].replace("mailto:", "").strip().lower()
        if email and email not in seen:
            seen.add(email)
            contacts.append(f"mailto:{email}")

    # contact/advertise/media-kit page links
    for a in soup.find_all("a", href=True):
        href = a["href"].lower()
        text = a.get_text(strip=True).lower()
        if any(k in href or k in text for k in ["contact", "advertise", "media kit", "mediakit", "partner"]):
            full = a["href"].strip()
            if full not in seen and not full.startswith("mailto:"):
                seen.add(full)
                contacts.append(full)

    return contacts[:10]


def _extract_body(html: str, url: str) -> str:
    """Use trafilatura for clean body text extraction."""
    text = trafilatura.extract(
        html,
        url=url,
        include_comments=False,
        include_tables=False,
        no_fallback=False,
        favor_recall=True,
    )
    return text or ""
