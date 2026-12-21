# Workspace Memory
This file is maintained automatically by Code Janitor so Claude, Codex, Bob, and any other AI agent can reuse repo context without rescanning everything from scratch.
Generated: 2026-12-21T04:18:59.394Z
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
- Last activity: 2026-12-21T04:18:57.177Z
## Workspace Focus
- Active file in focus: app.py
- Hottest files right now: templates/index.html (12), app.py (8), requirements.txt (4), .env (3)
- Suggested starting points: app.py, templates/index.html, requirements.txt, .env, README.md, .gitignore
## Current Workspace
- Active file: app.py
- Tracked files in snapshot: 7889
- Top-level areas: .venv (7825), [root] (17), data (17), models (15), cloud_server_template (6), storage (5), static (2), templates (1)
- Primary file types: .py (5104), [no extension] (816), .pyi (357), .pyd (270), .lib (135), .mat (110), .a (109), .gz (97)
- Key files: .gitignore, .venv/Lib/site-packages/flask/sansio/README.md, .venv/Lib/site-packages/sklearn/externals/array_api_compat/README.md, .venv/Lib/site-packages/sklearn/externals/array_api_extra/README.md, README.md, cloud_server_template/.gitignore, cloud_server_template/README.md
## Package Snapshot
- Package metadata unavailable: package.json was not found.
## Current Stack
- Logged change events: 29
- Change mix: save (29)
- Remembered file snapshots: 5
- Working tree summary: 9 modifieds, 3 untrackeds
## Tracked Snapshots
- app.py | 155 lines | 9799 chars | hash 03c11ddc2162
  Last snapshot: 2026-12-21T04:18:57.177Z
  Preview: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv /..."
- requirements.txt | 10 lines | 169 chars | hash 79f30c01f863
  Last snapshot: 2026-12-21T04:16:39.344Z
  Preview: "Flask>=3.1,<4 / numpy>=1.26,<3 / pandas>=2.2,<4 / scikit-learn>=1.5,<2 / joblib>=1.4,<2 / Pillow>=10.4,<14 / opencv-python-headless>=4.10,<6 / requests>=2.32,<3 / python-dotenv>=1.0,<2"
- README.md | 335 lines | 14812 chars | hash 0b6710a7ace1
  Last snapshot: 2026-12-20T15:57:32.880Z
  Preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning f..."
- templates/index.html | 154 lines | 15441 chars | hash e4f880b0c6f5
  Last snapshot: 2026-12-20T15:53:25.287Z
  Preview: "<!doctype html> / <html lang="en"> / <head> / <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"> / <meta name="seedselect-token" content="{{ token }}"> / <title>SeedSelect · Cro..."
- .env | 6 lines | 237 chars | hash cc743e7a9f10
  Last snapshot: 2026-12-19T17:36:51.563Z
  Preview: "# Optional. Do not commit .env. / DATA_GOV_IN_API_KEY=kbqQRTP6Hq9RTQqwNpjCjPwPm8KCW7f9pKThLpmd / # Mandi resource may not be available; official CSV import remains supported. / MARKET_RESOURCE_ID=9ef84268-d588-465a-a3..."

## Recent Changes
### 2026-12-21T04:18:57.177Z | saved | app.py
- Summary: Line 1: replaced 1105 lines with 154 lines.
- Before: 1106 lines | 21,649 chars | hash f2dc0bc1e04a | preview: "import io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / from flask import ( / Flask, / render_tem..."
- After: 155 lines | 9,799 chars | hash 03c11ddc2162 | preview: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv /..."
- Previous fragment: "import io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / f..."
- Current fragment: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Resp..."

### 2026-12-21T04:18:48.083Z | saved | app.py
- Summary: Line 2: replaced 381 lines with 1102 lines.
- Before: 385 lines | 8,341 chars | hash 0a161b7364d2 | preview: "import os / import hmac / import json / import hashlib / import threading / import logging / from pathlib import Path / import numpy as np / from flask import Flask, request, jsonify / from ai_edge_litert.interpreter..."
- After: 1106 lines | 21,649 chars | hash f2dc0bc1e04a | preview: "import io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / from flask import ( / Flask, / render_tem..."
- Previous fragment: "os / import hmac / import json / import hashlib / import threading / import logging / from pathlib import Path / import numpy as np / from flask import Flask, request, jsonify /..."
- Current fragment: "io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / from fla..."

### 2026-12-21T04:16:39.344Z | saved | requirements.txt
- Summary: Line 1: replaced 4 lines with 10 lines.
- Before: 4 lines | 63 chars | hash 3996f8eda4a8 | preview: "Flask==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litert"
- After: 10 lines | 169 chars | hash 79f30c01f863 | preview: "Flask>=3.1,<4 / numpy>=1.26,<3 / pandas>=2.2,<4 / scikit-learn>=1.5,<2 / joblib>=1.4,<2 / Pillow>=10.4,<14 / opencv-python-headless>=4.10,<6 / requests>=2.32,<3 / python-dotenv>=1.0,<2"
- Previous fragment: "==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litert"
- Current fragment: ">=3.1,<4 / numpy>=1.26,<3 / pandas>=2.2,<4 / scikit-learn>=1.5,<2 / joblib>=1.4,<2 / Pillow>=10.4,<14 / opencv-python-headless>=4.10,<6 / requests>=2.32,<3 / python-dotenv>=1.0,<2"

### 2026-12-21T04:15:15.208Z | saved | requirements.txt
- Summary: Line 4: removed 1 line.
- Before: 4 lines | 123 chars | hash 891ad70197ec | preview: "Flask==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litertpython -c "import secrets; print(secrets.token_urlsafe(48))""
- After: 4 lines | 63 chars | hash 3996f8eda4a8 | preview: "Flask==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litert"
- Previous fragment: "python -c "import secrets; print(secrets.token_urlsafe(48))""

### 2026-12-21T04:15:13.239Z | saved | requirements.txt
- Summary: Line 4: inserted 1 line.
- Before: 4 lines | 63 chars | hash 3996f8eda4a8 | preview: "Flask==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litert"
- After: 4 lines | 123 chars | hash 891ad70197ec | preview: "Flask==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litertpython -c "import secrets; print(secrets.token_urlsafe(48))""
- Current fragment: "python -c "import secrets; print(secrets.token_urlsafe(48))""

### 2026-12-21T04:15:06.724Z | saved | requirements.txt
- Summary: Line 1: replaced 10 lines with 4 lines.
- Before: 10 lines | 169 chars | hash 79f30c01f863 | preview: "Flask>=3.1,<4 / numpy>=1.26,<3 / pandas>=2.2,<4 / scikit-learn>=1.5,<2 / joblib>=1.4,<2 / Pillow>=10.4,<14 / opencv-python-headless>=4.10,<6 / requests>=2.32,<3 / python-dotenv>=1.0,<2"
- After: 4 lines | 63 chars | hash 3996f8eda4a8 | preview: "Flask==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litert"
- Previous fragment: ">=3.1,<4 / numpy>=1.26,<3 / pandas>=2.2,<4 / scikit-learn>=1.5,<2 / joblib>=1.4,<2 / Pillow>=10.4,<14 / opencv-python-headless>=4.10,<6 / requests>=2.32,<3 / python-dotenv>=1.0,<2"
- Current fragment: "==3.1.0 / gunicorn==23.0.0 / numpy>=1.26.4,<2.3 / ai-edge-litert"

### 2026-12-21T04:14:50.394Z | saved | app.py
- Summary: Line 2: replaced 1102 lines with 381 lines.
- Before: 1106 lines | 21,649 chars | hash f2dc0bc1e04a | preview: "import io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / from flask import ( / Flask, / render_tem..."
- After: 385 lines | 8,341 chars | hash 0a161b7364d2 | preview: "import os / import hmac / import json / import hashlib / import threading / import logging / from pathlib import Path / import numpy as np / from flask import Flask, request, jsonify / from ai_edge_litert.interpreter..."
- Previous fragment: "io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / from fla..."
- Current fragment: "os / import hmac / import json / import hashlib / import threading / import logging / from pathlib import Path / import numpy as np / from flask import Flask, request, jsonify /..."

### 2026-12-21T04:09:37.874Z | saved | app.py
- Summary: Line 1: replaced 154 lines with 1105 lines.
- Before: 155 lines | 9,799 chars | hash 03c11ddc2162 | preview: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Response / from dotenv import load_dotenv /..."
- After: 1106 lines | 21,649 chars | hash f2dc0bc1e04a | preview: "import io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / from flask import ( / Flask, / render_tem..."
- Previous fragment: "import io, os, json, csv, secrets / from datetime import date / from pathlib import Path / import pandas as pd / from flask import Flask, render_template, request, jsonify, Resp..."
- Current fragment: "import io / import os / import json / import csv / import secrets / import hmac / import logging / from datetime import date / from pathlib import Path / import pandas as pd / f..."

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


## Hot Files
- templates/index.html (12 tracked changes)
- app.py (8 tracked changes)
- requirements.txt (4 tracked changes)
- .env (3 tracked changes)
- README.md (2 tracked changes)

## Git Snapshot
- Branch: main
- HEAD: 2026-12-21 2301fb4 Initial project commit
- Working tree summary: 9 modifieds, 3 untrackeds
- M app.py
- M graphify-out/WORKSPACE_MEMORY.md
- M predictors.py
- M services.py
- M static/app.js
- M static/styles.css
- M templates/index.html
- M workspace.json
- M workspacememory.md
- ?? PATCH_README.txt
- ?? cloud_server_template/
- ?? prepare_cloud.py

## GitHub Snapshot
GitHub Repository: Praneeth3105/Seed-Select-Crop-Recommendation-System
Visibility: public | Default branch: main
Stars: 0 | Forks: 0 | Open issues: 0

Latest commit on main:
- 2301fb4 by Praneeth3105 on 2026-12-20
  Initial project commit

URL: https://github.com/Praneeth3105/Seed-Select-Crop-Recommendation-System

## Graphify Snapshot
Graphify report not found. Generate Graphify output if you want architecture-aware memory excerpts here.

## Project Planner
- Project planner is not configured yet. Enable it in the chat panel to generate a time-based todo list and progress rescue briefs.

## Agent Notes
- If a future task asks what changed recently, start with `Recent Changes`, `Tracked Snapshots`, `Hot Files`, and `Git Snapshot`.
- If a future task asks how the project is organized, combine this file with `graphify-out/GRAPH_REPORT.md`.
- If a future task needs repository-level context, use `Package Snapshot`, the GitHub snapshot, and the Graphify snapshot before rescanning broad parts of the repo.
