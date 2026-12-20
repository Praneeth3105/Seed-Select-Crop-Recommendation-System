# Workspace Memory
This file is maintained automatically by Code Janitor so Claude, Codex, Bob, and any other AI agent can reuse repo context without rescanning everything from scratch.
Generated: 2026-12-20T15:57:35.401Z
Workspace: Seed Select Flask
Workspace root: d:\Engineering Projects\Seed Select Crop Recomendation System\Seed Select Flask\Seed Select Flask
Refresh reason: tracked-change
Output path: graphify-out/WORKSPACE_MEMORY.md
Shared mirror: workspacememory.md
Structured manifest: workspace.json
## Handoff Guidance
- Read `graphify-out/GRAPH_REPORT.md` first when the request is about architecture, dependencies, file ownership, or codebase navigation.
- Use this memory file and the workspace-root `workspacememory.md` mirror for recent activity, hot files, Git-aware status, and GitHub-enriched project context.
- Use the workspace-root `workspace.json` file when an AI agent wants machine-readable repo metadata, file inventory, package details, and Git/Graphify summaries without rescanning the repository.
- Refresh this file with the `Code Janitor: Refresh Workspace Memory` command after significant edits or branch changes.
## Repository Blueprint
- Audience: any AI agent working in this repository can treat this file as the current handoff ledger.
- Graphify report: not available yet
- Graphify graph: not available yet
- Last activity: 2026-12-20T15:57:32.880Z
## Workspace Focus
- Active file in focus: README.md
- Hottest files right now: templates/index.html (12), app.py (4), .env (3), README.md (2)
- Suggested starting points: README.md, templates/index.html, app.py, .env, .gitignore, .venv/Lib/site-packages/flask/sansio/README.md
## Current Workspace
- Active file: README.md
- Tracked files in snapshot: 7881
- Top-level areas: .venv (7825), data (17), [root] (15), models (15), storage (5), static (2), templates (1), tests (1)
- Primary file types: .py (5102), [no extension] (813), .pyi (357), .pyd (270), .lib (135), .mat (110), .a (109), .gz (97)
- Key files: .gitignore, .venv/Lib/site-packages/flask/sansio/README.md, .venv/Lib/site-packages/sklearn/externals/array_api_compat/README.md, .venv/Lib/site-packages/sklearn/externals/array_api_extra/README.md, README.md
## Package Snapshot
- Package metadata unavailable: package.json was not found.
## Current Stack
- Logged change events: 21
- Change mix: save (21)
- Remembered file snapshots: 4
- Working tree summary: 6 modifieds, 1 untracked
## Tracked Snapshots
- README.md | 335 lines | 14812 chars | hash 0b6710a7ace1
  Last snapshot: 2026-12-20T15:57:32.880Z
  Preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning f..."
- templates/index.html | 154 lines | 15441 chars | hash e4f880b0c6f5
  Last snapshot: 2026-12-20T15:53:25.287Z
  Preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- app.py | 302 lines | 10506 chars | hash bf106a52c3b7
  Last snapshot: 2026-12-20T15:53:14.691Z
  Preview: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / from werkzeug.exceptions import HT..."
- .env | 6 lines | 237 chars | hash cc743e7a9f10
  Last snapshot: 2026-12-19T17:36:51.563Z
  Preview: "# Optional. Do not commit .env. / DATA_GOV_IN_API_KEY=kbqQRTP6Hq9RTQqwNpjCjPwPm8KCW7f9pKThLpmd / # Mandi resource may not be available; official CSV import remains supported. / MARKET_RESOURCE_ID=9ef84268-d588-465a-a3..."

## Recent Changes
### 2026-12-20T15:57:32.880Z | saved | README.md
- Summary: Line 335: removed 6 lines.
- Before: 340 lines | 14,908 chars | hash 7619637b5d31 | preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning f..."
- After: 335 lines | 14,812 chars | hash 0b6710a7ace1 | preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning f..."
- Previous fragment: "## Author / **Addagarla Tanuja** / SeedSelect — Crop Variety Recommendation for Region and Season"

### 2026-12-20T15:57:12.844Z | saved | README.md
- Summary: Line 4: replaced 162 lines with 336 lines.
- Before: 166 lines | 11,516 chars | hash 3da59c0b438c | preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / A local, light-themed Flask prototype integrating soil image inference, crop classification, region/season seed references, live weather, historica..."
- After: 340 lines | 14,908 chars | hash 7619637b5d31 | preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning f..."
- Previous fragment: "A local, light-themed Flask prototype integrating soil image inference, crop classification, region/season seed references, live weather, historical trends, consented farmer rec..."
- Current fragment: "SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning for crop recommendation, and se..."

### 2026-12-20T15:53:25.287Z | saved | templates/index.html
- Summary: Line 1: inserted 154 lines.
- Before: 0 lines | 0 chars | hash empty
- After: 154 lines | 15,441 chars | hash e4f880b0c6f5 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- Current fragment: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content=..."

### 2026-12-20T15:53:14.691Z | saved | app.py
- Summary: Line 1: inserted 302 lines.
- Before: 0 lines | 0 chars | hash empty
- After: 302 lines | 10,506 chars | hash bf106a52c3b7 | preview: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / from werkzeug.exceptions import HT..."
- Current fragment: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dot..."

### 2026-12-20T15:53:08.590Z | saved | app.py
- Summary: Line 1: removed 302 lines.
- Before: 302 lines | 10,506 chars | hash bf106a52c3b7 | preview: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / from werkzeug.exceptions import HT..."
- After: 0 lines | 0 chars | hash empty
- Previous fragment: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dot..."

### 2026-12-20T15:53:00.473Z | saved | templates/index.html
- Summary: Line 1: removed 302 lines.
- Before: 302 lines | 10,506 chars | hash bf106a52c3b7 | preview: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / from werkzeug.exceptions import HT..."
- After: 0 lines | 0 chars | hash empty
- Previous fragment: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dot..."

### 2026-12-20T15:52:55.789Z | saved | app.py
- Summary: Line 1: replaced 158 lines with 301 lines.
- Before: 159 lines | 9,705 chars | hash adb9e93dc396 | preview: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv /..."
- After: 302 lines | 10,506 chars | hash bf106a52c3b7 | preview: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / from werkzeug.exceptions import HT..."
- Previous fragment: "io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response /..."
- Current fragment: "os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / f..."

### 2026-12-20T15:52:15.636Z | saved | templates/index.html
- Summary: Line 1: replaced 153 lines with 301 lines.
- Before: 154 lines | 15,441 chars | hash e4f880b0c6f5 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- After: 302 lines | 10,506 chars | hash bf106a52c3b7 | preview: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv / from werkzeug.exceptions import HT..."
- Previous fragment: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content=..."
- Current fragment: "import os / import secrets / from datetime import date / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dot..."

### 2026-12-20T15:52:08.478Z | saved | templates/index.html
- Summary: Line 25: replaced 124 lines with 124 lines.
- Before: 154 lines | 16,714 chars | hash b3e4b772a870 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- After: 154 lines | 15,441 chars | hash e4f880b0c6f5 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- Previous fragment: "Use a soil photograph and measured land conditions, then compare source-backed seed variety candidates for your region and season.</p></div> / <div class="columns"> / <div class..."
- Current fragment: "Classify your soil, enter field conditions and find suitable crop and seed varieties.</p></div> / <div class="columns"> / <div class="panel"> / <h3>Field details</h3> / <form id..."

### 2026-12-20T15:44:00.193Z | saved | templates/index.html
- Summary: Line 150: inserted 1 line.
- Before: 154 lines | 16,713 chars | hash 8b6fd2725c1c | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- After: 154 lines | 16,714 chars | hash b3e4b772a870 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."

### 2026-12-20T15:43:32.027Z | saved | templates/index.html
- Summary: Line 3: replaced 706 lines with 151 lines.
- Before: 709 lines | 26,397 chars | hash 9a64601ec2b6 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8" /> / <meta name="viewport" content="width=device-width, initial-scale=1" /> / <meta name="seedselect-token" content="{{ token }}" /> / <title>SeedSel..."
- After: 154 lines | 16,713 chars | hash 8b6fd2725c1c | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- Previous fragment: "<head> / <meta charset="utf-8" /> / <meta name="viewport" content="width=device-width, initial-scale=1" /> / <meta name="seedselect-token" content="{{ token }}" /> / <title>Seed..."
- Current fragment: "<head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect ·..."

### 2026-12-20T15:43:08.807Z | saved | templates/index.html

### 2026-12-20T15:41:51.315Z | saved | app.py
- Summary: Line 44: replaced 5 lines with 9 lines.
- Before: 155 lines | 9,779 chars | hash 1ac25c6ddb80 | preview: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv /..."
- After: 159 lines | 9,705 chars | hash adb9e93dc396 | preview: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv /..."
- Previous fragment: "unexpected(e): / from werkzeug.exceptions import HTTPException / if isinstance(e,HTTPException):return e / app.logger.error('Request failed: %s',type(e).__name__) / return jsoni..."
- Current fragment: "handle_error(e): / import traceback / traceback.print_exc() / return jsonify({ / "error": str(e), / "error_type": type(e).__name__, / "traceback": traceback.format_exc() / }),"

### 2026-12-20T15:39:38.515Z | saved | templates/index.html
- Summary: Line 434: inserted 6 lines.
- Before: 703 lines | 26,014 chars | hash 08a75e409e88 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8" /> / <meta name="viewport" content="width=device-width, initial-scale=1" /> / <meta name="seedselect-token" content="{{ token }}" /> / <title>SeedSel..."
- After: 708 lines | 26,287 chars | hash c204898dabac | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8" /> / <meta name="viewport" content="width=device-width, initial-scale=1" /> / <meta name="seedselect-token" content="{{ token }}" /> / <title>SeedSel..."
- Current fragment: "<p class="help"> / Import replaces the previous file of that category. Use the / downloadable schema. Standard AGMARKNET price headers are accepted; / actual data is still user-..."

### 2026-12-20T15:37:32.356Z | saved | templates/index.html
- Summary: Line 434: removed 6 lines.
- Before: 708 lines | 26,287 chars | hash c204898dabac | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8" /> / <meta name="viewport" content="width=device-width, initial-scale=1" /> / <meta name="seedselect-token" content="{{ token }}" /> / <title>SeedSel..."
- After: 703 lines | 26,014 chars | hash 08a75e409e88 | preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8" /> / <meta name="viewport" content="width=device-width, initial-scale=1" /> / <meta name="seedselect-token" content="{{ token }}" /> / <title>SeedSel..."
- Previous fragment: "<p class="help"> / Import replaces the previous file of that category. Use the / downloadable schema. Standard AGMARKNET price headers are accepted; / actual data is still user-..."


## Hot Files
- templates/index.html (12 tracked changes)
- app.py (4 tracked changes)
- .env (3 tracked changes)
- README.md (2 tracked changes)

## Git Snapshot
- Branch: main
- HEAD: 2026-12-19 9ccfbbd first commit
- Working tree summary: 6 modifieds, 1 untracked
- M README.md
- M app.py
- M graphify-out/WORKSPACE_MEMORY.md
- M templates/index.html
- M workspace.json
- M workspacememory.md
- ?? SeedSelect_Trained_Artifacts_V3.zip

## GitHub Snapshot
GitHub Repository: Praneeth3105/Seed-Select-Crop-Recommendation-System
Visibility: public | Default branch: main
Stars: 0 | Forks: 0 | Open issues: 0

Latest commit on main:
- 9ccfbbd by Praneeth3105 on 2026-12-19
  first commit

URL: https://github.com/Praneeth3105/Seed-Select-Crop-Recommendation-System

## Graphify Snapshot
Graphify report not found. Generate Graphify output if you want architecture-aware memory excerpts here.

## Project Planner
- Project planner is not configured yet. Enable it in the chat panel to generate a time-based todo list and progress rescue briefs.

## Agent Notes
- If a future task asks what changed recently, start with `Recent Changes`, `Tracked Snapshots`, `Hot Files`, and `Git Snapshot`.
- If a future task asks how the project is organized, combine this file with `graphify-out/GRAPH_REPORT.md`.
- If a future task needs repository-level context, use `Package Snapshot`, the GitHub snapshot, and the Graphify snapshot before rescanning broad parts of the repo.
