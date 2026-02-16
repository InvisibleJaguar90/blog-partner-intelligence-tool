# Blog Partner Intelligence Tool (Single URL)

## Purpose
Build a lightweight tool that takes a single blog or publisher website URL from a prospect list, crawls a limited set of high signal pages on the same domain, and produces a clean, consistent partner brief that helps reduce manual site review time and improves pitch relevance.

## Primary User
- Internal user (you and teammates) doing partner research and outreach planning for Nestron (manufactured tiny homes, ADUs, modular housing topics).

## Problem
Manual review of each site is time consuming and often leads to generic pitches. You want a fast, repeatable way to understand a site’s audience, themes, formats, and positioning, and to generate tailored content topic starting points for outreach.

## Core User Flow
1. User provides a single URL (usually the homepage).
2. Tool identifies and crawls a small set of high signal pages on the same domain:
   - About
   - Contact
   - Advertise, Media Kit, Partnerships, Sponsor pages (if present)
   - Category or topic hub pages (if present)
   - A sample of posts to capture editorial patterns and themes
3. Tool extracts structured content from fetched pages.
4. Tool uses an LLM to synthesize a medium length markdown brief using a consistent template.
5. Tool writes outputs into `results/<domain>/...`.
6. Tool updates `outputs/index.html` so the repo contains a simple browsable entry point.

## Outputs

### Primary output
- `results/<domain>/brief.md`
  - Clean, skimmable, consistent headings
  - Focused on usefulness, not crawl mechanics

### Supporting outputs
- `results/<domain>/artifacts.json`
  - Structured extraction used to generate the brief
  - Intended for debugging and future enhancements
- `results/<domain>/crawl_log.json` only when `--debug` is enabled
  - Diagnostics for failures and troubleshooting
- `outputs/index.html`
  - A simple index listing analyzed domains and links to their briefs

## Brief Content Requirements (brief.md)
The markdown brief must include:

1) Audience and intent hypothesis  
- A concise hypothesis of who the site is for and what the site helps them do.

2) Content themes, categories, and typical formats  
- Topics and recurring themes
- Publishing formats (examples: long form guides, news style posts, listicles, interviews, case studies)

3) Tailored pitch angles (1 to 3)  
- These are content topic and theme ideas for Nestron to pitch.
- Each pitch angle must explicitly tie back to at least one observed site theme, format, or positioning trait, so outputs do not become generic.

4) Contact paths and outreach recommendations  
- Any retrievable contact paths (email, contact form, media kit page, partnerships page, relevant author or editor pages if clearly official)
- If unclear or not found, say unclear rather than guessing.
- Practical outreach recommendations that reflect the site’s style and audience.

## Scope Boundaries
### In scope (v1)
- Single URL analysis per run
- Same domain crawl only
- Limited crawl budget (exact page limits are a decision to be finalized during implementation)
- Playwright fallback is allowed for JS heavy sites, but the brief should stay clean and not mention tooling details
- Outputs stored in repo friendly structure

### Out of scope (v1)
- Bulk processing an entire list
- Outreach sending, CRM sync, or automated emailing
- A full web app UI (the index page is enough for v1)
- Lead scoring or ranking across many sites

## Success Criteria
- Produces tailored pitch angles that feel specific to the site when you manually check the site.
- Avoids repeating the same generic pitch ideas across many sites.
- Saves meaningful time versus manual review while improving starting point quality.
- Produces useful output even when some pages fail to load by generating a partial brief that clearly indicates unknowns.

## Acceptance Criteria
- Running the tool with a URL produces `results/<domain>/brief.md` using a consistent template.
- The brief includes 1 to 3 pitch angles that reference site specific themes or formats.
- Contact paths are extracted when present, and are marked unclear when not.
- `outputs/index.html` is updated to include the new domain and link to its brief.
- Failures do not crash the tool without producing any output. Partial results are acceptable.

## Open Decisions to Defer to Claude Code
- Exact crawl budget defaults (page cap, post sample size)
- URL discovery heuristics for selecting high signal pages
- Implementation language and internal module structure
- Exact LLM provider and model choice, ideally pluggable to allow later switching
- Exact approach to content extraction and cleaning
