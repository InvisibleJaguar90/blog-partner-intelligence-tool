"""Regenerate outputs/index.html by scanning results/ folders."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path


def regenerate_index(results_dir: Path, outputs_dir: Path) -> None:
    outputs_dir.mkdir(parents=True, exist_ok=True)

    entries = []
    for brief_path in sorted(results_dir.glob("*/brief.md")):
        domain = brief_path.parent.name
        mtime = datetime.fromtimestamp(brief_path.stat().st_mtime)
        analyzed_at = mtime.strftime("%Y-%m-%d %H:%M")
        # Brief path relative to outputs/
        rel_brief = os.path.relpath(brief_path, outputs_dir)
        entries.append((domain, analyzed_at, rel_brief))

    rows = ""
    for domain, analyzed_at, rel_brief in entries:
        rows += (
            f"    <tr>\n"
            f"      <td>{domain}</td>\n"
            f"      <td>{analyzed_at}</td>\n"
            f"      <td><a href=\"{rel_brief}\">brief.md</a></td>\n"
            f"    </tr>\n"
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Blog Partner Intelligence — Index</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 16px; }}
    h1 {{ font-size: 1.4rem; margin-bottom: 8px; }}
    p {{ color: #555; margin-bottom: 24px; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ text-align: left; padding: 8px 12px; border-bottom: 1px solid #e0e0e0; }}
    th {{ background: #f5f5f5; font-weight: 600; }}
    a {{ color: #0066cc; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>Blog Partner Intelligence</h1>
  <p>Analyzed sites — click a brief to view the partner report.</p>
  <table>
    <thead>
      <tr>
        <th>Domain</th>
        <th>Analyzed</th>
        <th>Brief</th>
      </tr>
    </thead>
    <tbody>
{rows}    </tbody>
  </table>
</body>
</html>
"""

    index_path = outputs_dir / "index.html"
    index_path.write_text(html, encoding="utf-8")
    print(f"Index updated: {index_path}")
