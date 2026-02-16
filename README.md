# Blog Partner Intelligence Tool

Analyzes a single blog or publisher site URL and outputs a clean markdown partner brief with tailored content topic pitch ideas for Nestron.

## Setup

**Requirements:** Python 3.11+

```bash
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

```bash
python main.py <url>
```

**Example:**
```bash
python main.py https://www.treehugger.com
```

### Debug mode

Writes a `crawl_log.json` file with fetch diagnostics alongside normal outputs:

```bash
python main.py https://www.treehugger.com --debug
```

## Outputs

Each run writes to `results/<domain>/`:

| File | Always written | Description |
|---|---|---|
| `brief.md` | Yes | Clean markdown partner brief |
| `artifacts.json` | Yes | Structured extraction data for all crawled pages |
| `crawl_log.json` | Only with `--debug` | Fetch status codes, page selection decisions, fallback triggers |

`outputs/index.html` is regenerated after every run — open it in a browser to browse all analyzed domains.

## Configuration

| Env var | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | — | Required. Your Anthropic API key |
| `CLAUDE_MODEL` | `claude-haiku-4-5-20251001` | Model used for brief synthesis |

## Brief structure

Each `brief.md` contains:

- **Site Overview** — what the site is and who runs it
- **Audience & Intent Hypothesis** — who visits and what they're looking for
- **Content Themes & Formats** — topics, recurring formats, editorial positioning
- **Content Topic Pitch Ideas for Nestron** — 2–3 specific ideas, each citing an observed site trait
- **Contact & Outreach Paths** — emails, contact pages, or "unclear" if not found
