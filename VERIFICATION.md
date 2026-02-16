# Verification Checklist

Run this checklist after each new site analysis to confirm output quality and tool correctness.

## Output Structure

- [ ] `results/<domain>/brief.md` exists
- [ ] `results/<domain>/artifacts.json` exists
- [ ] `results/<domain>/crawl_log.json` is NOT present (on a normal run without `--debug`)
- [ ] `outputs/index.html` has been regenerated and lists the domain

## Brief Quality

- [ ] `## Content Topic Pitch Ideas for Nestron` section is present
- [ ] Each pitch idea cites a specific observed trait (theme, format, or audience signal) — not generic reasoning
- [ ] `## Contact & Outreach Paths` is populated or explicitly states paths are unclear
- [ ] No mention of crawling, Playwright, scrapers, or internal tool mechanics
- [ ] No invented site traits — all claims traceable to extracted content

## Debug Mode

Run with `--debug` and confirm:
- [ ] `results/<domain>/crawl_log.json` is created
- [ ] Log contains fetch events and page selection decisions

## Partial Output on Failure

Run with a non-existent URL and confirm:
- [ ] Tool exits with a clear error message
- [ ] No partial files written for a page that could not be fetched

---

## Sample Sites for Manual Testing

| Site | Category | Expected Nestron Angle |
|---|---|---|
| treehugger.com | Sustainability/home | Eco-design, ADU environmental case |
| thespruce.com | Lifestyle/home | Home improvement, backyard ADU guides |
| biggerpockets.com | Real estate/finance | ADU rental income, investment use case |

Run each with:
```bash
python main.py https://www.treehugger.com
python main.py https://www.thespruce.com
python main.py https://www.biggerpockets.com
```
