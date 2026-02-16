# Tasks: Blog Partner Intelligence Tool (Single URL)

## 1. Project skeleton and CLI entrypoint
- Create a minimal CLI that accepts a URL and an optional `--debug` flag.
- Define the output folder contract: `results/<domain>/...` and `outputs/index.html`.
Dependency: none

## 2. URL normalization and domain scoping
- Normalize input URL.
- Determine canonical domain and enforce same domain crawling.
- Define basic URL allow and deny rules to reduce traps.
Dependency: Task 1

## 3. High signal page discovery
- Implement heuristics to find:
  - About, Contact, Advertise, Media Kit, Partnerships
  - Category or topic hubs
  - Post pages or recent content listings
- Decide a crawl budget default and selection logic.
Dependency: Task 2

## 4. Fetch and extract pipeline
- Fetch selected pages with a lightweight approach.
- Add Playwright fallback for JS heavy pages when needed.
- Extract structured fields for each page (title, url, main text, headings, detected contacts).
Dependency: Task 3

## 5. Artifacts output
- Write `artifacts.json` for each domain.
- Implement `crawl_log.json` only when `--debug` is set.
Dependency: Task 4

## 6. LLM synthesis to markdown brief
- Define a consistent markdown template and required sections.
- Implement synthesis prompt with specificity guardrails:
  - Pitch angles must cite observed site traits from extracted content.
  - Mark unclear contact info as unclear.
- Generate medium length `brief.md`.
Dependency: Task 5

## 7. outputs/index.html generation
- Regenerate `outputs/index.html` by scanning `results/` folders.
- Include simple links to each domain brief.
Dependency: Task 6

## 8. Verification suite with sample URLs
- Create a small manual test checklist and a handful of sample sites.
- Verify:
  - Output structure
  - Template consistency
  - Pitch angle specificity
  - Partial output behavior on failures
Dependency: Task 7

## 9. Documentation and usage examples
- Add a short README style usage section describing:
  - How to run the tool
  - Output locations
  - Debug flag behavior
Dependency: Task 8
