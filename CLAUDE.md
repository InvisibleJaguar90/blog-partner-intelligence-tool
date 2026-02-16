# Claude Code Operating Instructions

## Project Goal
Implement a CLI tool that analyzes a single blog or publisher site URL and outputs a clean markdown partner brief with site grounded pitch topic ideas for Nestron.

## Core Principle
Keep the planning and docs lightweight. Make reasonable implementation decisions without over engineering, and prefer clarity and usefulness of the brief over perfect crawling coverage.

## Workflow Required Per Task
For each task in TASKS.md:
1) Plan
- State what you will change and why.
- Call out any assumptions.

2) Implement
- Make the smallest change that achieves the task intent.

3) Verify
- Run or demonstrate a minimal check that the task works.
- Prefer quick local checks over heavy test harnesses.

4) Update docs
- If you make a decision that affects interfaces, outputs, or constraints, update PRD.md and ARCHITECTURE.md briefly.

## Output Cleanliness Rules
- `brief.md` must be clean and skimmable.
- Do not include crawl mechanics, debug info, or mentions of Playwright in the brief.
- Unknowns should be stated as unknown or unclear, not guessed.

## Quality Rules for Pitch Angles
- Pitch angles mean content topic and thematic hooks tailored to the site.
- Each pitch angle must explicitly reference at least one observed site theme, format, or positioning trait derived from extracted content.
- Avoid generic marketing language. Make angles feel distinct across different sites.

## Crawling Rules
- Same domain only.
- Limited crawl budget. Choose a default that balances speed and signal.
- Use high signal page selection rather than wide crawling.
- Use Playwright as fallback for JS heavy pages when needed, but keep this invisible in the brief.

## Files and Folder Contract
- `results/<domain>/brief.md` generated every run.
- `results/<domain>/artifacts.json` generated every run.
- `results/<domain>/crawl_log.json` only when `--debug` is provided.
- `outputs/index.html` regenerated each run by scanning results.

## Decision Delegation
Make the following decisions during implementation and record them briefly in ARCHITECTURE.md:
- Crawl budget defaults
- Heuristics for page discovery
- LLM provider and model configuration, ideally pluggable
- Extraction and cleaning strategy

## Company Context Alignment

When generating pitch angles, reference NESTRON_CONTEXT_BRIEF.md to ensure alignment with product positioning and operational realities. 

Use it to prevent incorrect claims or unrealistic positioning, but do not let it override site-specific analysis or introduce generic messaging.


## Non Goals Enforcement
Do not add in v1:
- Bulk list processing
- Sending outreach emails
- Full web application UI
- Cross site scoring and ranking
