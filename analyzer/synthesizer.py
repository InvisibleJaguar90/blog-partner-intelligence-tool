"""LLM synthesis: turn extracted artifacts into a markdown partner brief."""

from __future__ import annotations

import os
from pathlib import Path

import anthropic


BRIEF_TEMPLATE_INSTRUCTIONS = """
Generate a partner brief in clean markdown using EXACTLY these section headings (in this order):

## Site Overview
One short paragraph. What is the site, who runs it, what is its primary focus.

## Audience & Intent Hypothesis
One short paragraph. Who visits this site, what are they looking for, what stage of the decision journey are they in.

## Content Themes & Formats
Bullet list. Name the main topics covered, any recurring formats (guides, listicles, reviews, interviews, roundups, etc.), and any notable editorial positioning.

## Content Topic Pitch Ideas for Nestron
List 2-3 content topic ideas. Each idea must:
- Have a specific, descriptive title
- Include one sentence explaining why it fits this particular site (cite the specific theme, format, or audience trait you observed — do not use generic reasoning)
- Be grounded in observed content, not assumed

## Contact & Outreach Paths
List any email addresses, contact form URLs, or relevant page links found. If none were found, write: "No direct contact paths found — outreach path unclear."

RULES:
- Do not use generic phrases like "this would resonate with readers" without citing what you actually observed
- Do not invent site traits. Only use what is in the provided content digest
- Keep the brief skimmable — short sentences, no padding
- Do not mention crawling, Playwright, scrapers, or any tool names
- Unknowns should be stated as unknown or unclear, not guessed
""".strip()


def _load_nestron_context() -> str:
    """Load NESTRON_CONTEXT_BRIEF.md from project root at runtime."""
    root = Path(__file__).parent.parent
    brief_path = root / "NESTRON_CONTEXT_BRIEF.md"
    if brief_path.exists():
        return brief_path.read_text(encoding="utf-8")
    return "(Nestron context file not found — proceed with general knowledge of the brand.)"


def _build_digest(pages: list[dict]) -> str:
    """Condense extracted page data into a prompt-sized digest."""
    lines = []
    for page in pages:
        lines.append(f"### Page: {page['url']}")
        if page.get("title"):
            lines.append(f"Title: {page['title']}")
        if page.get("description"):
            lines.append(f"Description: {page['description']}")
        if page.get("headings"):
            lines.append("Headings: " + " | ".join(page["headings"][:10]))
        body = (page.get("body_text") or "").strip()
        if body:
            lines.append("Content excerpt:\n" + body[:1500])
        if page.get("contact_hints"):
            lines.append("Contact hints: " + ", ".join(page["contact_hints"][:5]))
        lines.append("")
    return "\n".join(lines)


def synthesize(domain: str, pages: list[dict]) -> str:
    """Call Claude to generate the markdown brief. Returns the brief as a string."""
    nestron_context = _load_nestron_context()
    digest = _build_digest(pages)

    system_prompt = (
        "You are a partnership research analyst helping a company called Nestron identify "
        "content collaboration opportunities with blogs and publishers. "
        "Your job is to write clear, specific, skimmable partner briefs — no filler, no guessing."
    )

    user_prompt = f"""
## Nestron Company Context
{nestron_context}

---

## Site Content Digest for: {domain}
{digest}

---

## Your Task
{BRIEF_TEMPLATE_INSTRUCTIONS}
""".strip()

    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    model = os.environ.get("CLAUDE_MODEL", "claude-haiku-4-5-20251001")

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model=model,
        max_tokens=1500,
        messages=[{"role": "user", "content": user_prompt}],
        system=system_prompt,
    )

    return message.content[0].text.strip()
