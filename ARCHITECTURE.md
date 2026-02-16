# Architecture Framing: Blog Partner Intelligence Tool (Single URL)

## Goal
Provide a simple, reliable pipeline that takes one URL, collects enough representative site content, and produces a consistent markdown partner brief with site grounded pitch topic ideas.

This document frames the system and decision boundaries. It does not lock implementation details.

## Runtime and Packaging
- V1 is CLI focused.
- Repository friendly outputs so the tool can be run locally and committed to GitHub for sharing.
- No required web UI in v1. A generated `outputs/index.html` provides browsing convenience.

## High Level Data Flow
1) Input
- User provides a URL.

2) Crawl planning
- Normalize URL and determine canonical domain.
- Discover high signal pages (About, Contact, Advertise, Media Kit, category hubs, posts).
- Select a limited set of pages to fetch within a crawl budget.

3) Fetch and extract
- Fetch HTML for selected pages.
- Use Playwright as fallback when needed for JS heavy sites, without surfacing this in the brief.
- Extract:
  - Main text content
  - Page title
  - Basic metadata if present (dates, author names, headings)
  - Outbound contact links and mailto addresses

4) Structured artifacts
- Store extracted pages and key fields in `artifacts.json`.
- Optionally store diagnostics in `crawl_log.json` when debug is enabled.

5) LLM synthesis
- Provide the LLM with:
  - A structured digest of extracted content
  - Clear instructions for a consistent markdown template
  - Rules that enforce specificity, especially for pitch angles
- Generate `brief.md`.

6) Index update
- Regenerate `outputs/index.html` by scanning `results/` so it stays consistent and avoids brittle incremental updates.

## Key Architectural Decisions Already Made
- Outputs per domain: `results/<domain>/...`
- Markdown brief stays clean and does not include crawl mechanics.
- Pitch angles are content topic ideas tied to observed site traits.
- Supporting JSON artifacts are allowed but optional for the user to read.
- `outputs/index.html` exists and updates after each run.

## Implementation Decisions (Finalized)

| Decision | Choice |
|---|---|
| Runtime | Python 3.11+ |
| HTTP fetch | `httpx` (sync client, 12s timeout, desktop User-Agent) |
| JS fallback | `playwright` (Chromium, headless, invoked only when httpx returns < 300 chars) |
| Content extraction | `trafilatura` for body text; `beautifulsoup4` + `lxml` for structure (title, headings, contacts) |
| LLM provider | Anthropic Claude (`claude-haiku-4-5-20251001` default, overridable via `CLAUDE_MODEL` env var) |
| Crawl budget | 12 pages max: 1 homepage + up to 4 structural + up to 7 content posts |
| Nestron context | Loaded dynamically from `NESTRON_CONTEXT_BRIEF.md` at runtime (not hardcoded) |
| Brief section naming | `## Content Topic Pitch Ideas for Nestron` (topic ideas, not channel mechanics) |
| Crawl trap avoidance | Deny-list regex for `/wp-json/`, `/feed/`, media files, login paths; block URLs with 3+ query params |

## Prompting and Quality Guardrails
The synthesis prompt should enforce:
- Consistent headings and medium length output.
- No generic filler.
- Pitch angles must reference at least one observed theme, format, or positioning trait.
- When contact details are not confidently retrievable, mark as unclear.

## Error Handling Philosophy
- Prefer partial outputs over failure.
- If a key page cannot be fetched, proceed using what is available.
- Place unknowns in the brief as unknown rather than guessing.

## File and Folder Contract
- `results/<domain>/brief.md`
- `results/<domain>/artifacts.json`
- `results/<domain>/crawl_log.json` only in debug mode
- `outputs/index.html`
