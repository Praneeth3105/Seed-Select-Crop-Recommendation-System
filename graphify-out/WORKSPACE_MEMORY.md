# Workspace Memory
This file is maintained automatically by Code Janitor so Claude, Codex, Bob, and any other AI agent can reuse repo context without rescanning everything from scratch.
Generated: 2026-12-22T15:13:27.681Z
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
- Last activity: 2026-12-22T15:13:23.034Z
## Workspace Focus
- Active file in focus: README.md
- Hottest files right now: .env (10), .env.example (6), app.py (6), static/app.js (6)
- Suggested starting points: README.md, .env, .env.example, app.py, static/app.js, services.py
## Current Workspace
- Active file: README.md
- Tracked files in snapshot: 15601
- Top-level areas: .venv (8242), .venv_colab (7279), [root] (24), data (18), models (15), .seedselect-backup-20261221-215050-049320 (6), cloud_server_template (6), storage (6)
- Primary file types: .py (9648), [no extension] (2139), .pyi (650), .pyd (517), .lib (268), .a (224), .mat (220), .gz (194)
- Key files: .gitignore, .seedselect-backup-20261221-215050-049320/.gitignore, .venv/Lib/site-packages/flask/sansio/README.md, .venv/Lib/site-packages/sklearn/externals/array_api_compat/README.md, .venv/Lib/site-packages/sklearn/externals/array_api_extra/README.md, README.md, cloud_server_template/.gitignore, cloud_server_template/README.md
## Package Snapshot
- Package metadata unavailable: package.json was not found.
## Current Stack
- Logged change events: 40
- Change mix: save (35), create (3), delete (1), rename (1)
- Remembered file snapshots: 12
- Working tree summary: 4 modifieds
## Tracked Snapshots
- README.md | 852 lines | 48360 chars | hash 620acec827b8
  Last snapshot: 2026-12-22T15:13:23.034Z
  Preview: "# 🌱 SeedSelect — Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support system that combines soil-image classification, machine-learning crop prediction, region-..."
- .env | 12 lines | 734 chars | hash 5aa4dabf9935
  Last snapshot: 2026-12-21T16:44:06.234Z
  Preview: "MONGODB_URI=mongodb://muvvalapraneeth_db_user:JTUdt2qn2LCscnNw@ac-5xekd7o-shard-00-00.8owv3sk.mongodb.net:27017,ac-5xekd7o-shard-00-01.8owv3sk.mongodb.net:27017,ac-5xekd7o-shard-00-02.8owv3sk.mongodb.net:27017/?ssl=tr..."
- apply_mongodb_update.py | 2429 lines | 150029 chars | hash 2366400a700b
  Last snapshot: 2026-12-21T16:20:25.032Z
  Preview: """"SeedSelect cloud update: complete replacement source files, no project ZIP. / Place this script next to the existing app.py and run it once. / It does NOT upload your files or contain your credentials. / """ / from..."
- fix_market_csv.py | 85 lines | 4109 chars | hash 3053df80db61
  Last snapshot: 2026-12-21T12:55:59.955Z
  Preview: "from pathlib import Path / import ast / import shutil / root = Path.cwd() / services_path = root / "services.py" / live_path = root / "agri_live.py" / js_path = root / "static" / "app.js" / for path in (services_path,..."
- services.py | 279 lines | 17584 chars | hash 60adebf7014a
  Last snapshot: 2026-12-21T12:26:42.790Z
  Preview: """"Data source handling. Generated data is never represented as field evidence.""" / import csv, io, os, sqlite3, threading, time, uuid / from datetime import datetime, date, timezone / from pathlib import Path / impo..."
- data/SeedSelect_Market_Prices_2026-12-21.csv | 0 lines | 0 chars | hash unknown
  Last snapshot: 2026-12-21T12:20:42.303Z
  Preview: "Binary or large file; content preview omitted."
- agri_live.py | 380 lines | 16087 chars | hash d645c7b76d71
  Last snapshot: 2026-12-21T12:15:31.613Z
  Preview: """"SeedSelect: real mandi prices, cached observations, and experimental trends.""" / import os / import re / import threading / import time / from datetime import date, datetime, timedelta / import numpy as np / impor..."
- static/app.js | 858 lines | 27571 chars | hash 3a820f2d10ab
  Last snapshot: 2026-12-21T12:13:05.970Z
  Preview: ""use strict"; / const $ = (id) => document.getElementById(id), / token = document.querySelector("meta[name=seedselect-token]").content; / const titles = { / recommend: "Crop recommendation", / weather: "Weather & risk..."

## Recent Changes
### 2026-12-22T15:13:23.034Z | saved | README.md
- Summary: Line 1: replaced 333 lines with 850 lines.
- Before: 335 lines | 14,812 chars | hash 0b6710a7ace1 | preview: "# SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning f..."
- After: 852 lines | 48,360 chars | hash 620acec827b8 | preview: "# 🌱 SeedSelect — Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support system that combines soil-image classification, machine-learning crop prediction, region-..."
- Previous fragment: "SeedSelect / ## Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil im..."
- Current fragment: "🌱 SeedSelect — Crop Variety Recommendation for Region and Season / SeedSelect is a Flask-based agricultural decision-support system that combines soil-image classification, mac..."

### 2026-12-21T16:44:06.234Z | saved | .env
- Summary: Line 1: replaced 1 line with 1 line.
- Before: 12 lines | 544 chars | hash a21ddd9a235f | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."
- After: 12 lines | 734 chars | hash 5aa4dabf9935 | preview: "MONGODB_URI=mongodb://muvvalapraneeth_db_user:JTUdt2qn2LCscnNw@ac-5xekd7o-shard-00-00.8owv3sk.mongodb.net:27017,ac-5xekd7o-shard-00-01.8owv3sk.mongodb.net:27017,ac-5xekd7o-shard-00-02.8owv3sk.mongodb.net:27017/?ssl=tr..."
- Previous fragment: "+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net"
- Current fragment: "://muvvalapraneeth_db_user:JTUdt2qn2LCscnNw@ac-5xekd7o-shard-00-00.8owv3sk.mongodb.net:27017,ac-5xekd7o-shard-00-01.8owv3sk.mongodb.net:27017,ac-5xekd7o-shard-00-02.8owv3sk.mong..."

### 2026-12-21T16:36:33.597Z | saved | .env
- Summary: Line 10: replaced 2 lines with 2 lines.
- Before: 12 lines | 540 chars | hash a2262263250a | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."
- After: 12 lines | 544 chars | hash a21ddd9a235f | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."
- Previous fragment: "MODEL_ARCHIVE_URL="
- Current fragment: "# MODEL_ARCHIVE_URL= / #"

### 2026-12-21T16:36:25.716Z | saved | .env
- Summary: Line 5: replaced 1 line with 1 line.
- Before: 12 lines | 525 chars | hash 5772fd1b9ccd | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."
- After: 12 lines | 540 chars | hash a2262263250a | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."
- Previous fragment: "AKTM@2231"
- Current fragment: "bzRBlnENH-CRIl7kzJRQrhod"

### 2026-12-21T16:35:28.629Z | saved | .env
- Summary: Saved without a textual diff.
- Before: 12 lines | 525 chars | hash 5772fd1b9ccd | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."
- After: 12 lines | 525 chars | hash 5772fd1b9ccd | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=se..."

### 2026-12-21T16:35:20.606Z | saved | .env
- Summary: Line 1: replaced 1 line with 1 line.
- Before: 12 lines | 577 chars | hash 65c0a507cd37 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be5661..."
- After: 12 lines | 522 chars | hash 1e0d559efcc0 | preview: "MONGODB_URI=mongodb+srv://muvvalapraneeth_db_user:<db_password>@cluster0.halywci.mongodb.net / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9 / ADMIN_USERNAME=seeda..."
- Previous fragment: "ongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/"
- Current fragment: "uvvalapraneeth_db_user:<db_password>@cluster0.halywci.mongodb.net"

### 2026-12-21T16:32:54.809Z | renamed | .env.example -> .env
- Summary: Renamed file.
- Before: 12 lines | 577 chars | hash 65c0a507cd37 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be5661..."
- After: 12 lines | 577 chars | hash 65c0a507cd37 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be5661..."

### 2026-12-21T16:30:56.650Z | saved | .env.example
- Summary: Line 3: replaced 1 line with 1 line.
- Before: 12 lines | 577 chars | hash 8ddc805ea57b | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=15b60e2372812e0126073197dbf63a99..."
- After: 12 lines | 577 chars | hash 65c0a507cd37 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=0047cb1b0dab383452d20c2420be5661..."
- Previous fragment: "15b60e2372812e0126073197dbf63a99244bd798666b84b6a2c3fb591633a448"
- Current fragment: "0047cb1b0dab383452d20c2420be56616ad72798a8f7efa8ac6e5f1d6c9770a9"

### 2026-12-21T16:30:37.833Z | saved | .env.example
- Summary: Line 5: replaced 1 line with 1 line.
- Before: 12 lines | 607 chars | hash dd9316870a67 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=15b60e2372812e0126073197dbf63a99..."
- After: 12 lines | 577 chars | hash 8ddc805ea57b | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=15b60e2372812e0126073197dbf63a99..."
- Previous fragment: "REPLACE_WITH_YOUR_STRONG_ADMIN_PASSWORD"
- Current fragment: "AKTM@2231"

### 2026-12-21T16:30:21.784Z | saved | .env.example
- Summary: Line 3: replaced 1 line with 1 line.
- Before: 12 lines | 588 chars | hash 546df18855a0 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACT..."
- After: 12 lines | 607 chars | hash dd9316870a67 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=15b60e2372812e0126073197dbf63a99..."
- Previous fragment: "REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING"
- Current fragment: "15b60e2372812e0126073197dbf63a99244bd798666b84b6a2c3fb591633a448"

### 2026-12-21T16:29:14.427Z | saved | .env.example
- Summary: Line 1: replaced 1 line with 1 line.
- Before: 12 lines | 558 chars | hash b685d4aff152 | preview: "MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING / ADMIN_USERNAME..."
- After: 12 lines | 588 chars | hash 546df18855a0 | preview: "MONGODB_URI=mongodb+srv://mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/ / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACT..."
- Previous fragment: "YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority"
- Current fragment: "mongodb+srv://<db_username>:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/:rC7K6pWmg1gdqlNc@cluster0.halywci.mongodb.net/"

### 2026-12-21T16:24:48.184Z | deleted | .env
- Summary: Deleted file.
- Before: 6 lines | 253 chars | hash 82b6cabcaa47 | preview: "# Optional. Do not commit .env. / DATA_GOV_IN_API_KEY=579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b / # Mandi resource may not be available; official CSV import remains supported. / MARKET_RESOURCE_ID=9ef84..."

### 2026-12-21T16:24:28.514Z | saved | .env.example
- Summary: Line 8: removed 2 lines.
- Before: 13 lines | 580 chars | hash e3058261b6a1 | preview: "MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING / ADMIN_USERNAME..."
- After: 12 lines | 558 chars | hash b685d4aff152 | preview: "MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING / ADMIN_USERNAME..."
- Previous fragment: "DATA_GOV_IN_API_KEY="

### 2026-12-21T16:24:25.547Z | saved | .env.example
- Summary: Line 7: inserted 2 lines.
- Before: 12 lines | 502 chars | hash 0f29e9dbc94a | preview: "MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING / ADMIN_USERNAME..."
- After: 13 lines | 580 chars | hash e3058261b6a1 | preview: "MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority / MONGODB_DB=seedselect / SECRET_KEY=REPLACE_WITH_A_RANDOM_64_CHARACTER_HEX_STRING / ADMIN_USERNAME..."
- Current fragment: "579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b / DATA_GOV_IN_API_KEY="

### 2026-12-21T16:20:36.457Z | created | apply_mongodb_update.py
- Summary: Created file.
- After: 2429 lines | 150,029 chars | hash 2366400a700b | preview: """"SeedSelect cloud update: complete replacement source files, no project ZIP. / Place this script next to the existing app.py and run it once. / It does NOT upload your files or contain your credentials. / """ / from..."


## Hot Files
- .env (10 tracked changes)
- .env.example (6 tracked changes)
- app.py (6 tracked changes)
- static/app.js (6 tracked changes)
- services.py (5 tracked changes)
- agri_live.py (2 tracked changes)
- fix_market_csv.py (2 tracked changes)
- apply_mongodb_update.py (1 tracked changes)

## Git Snapshot
- Branch: main
- HEAD: 2026-12-21 d15543d Trained and Inmproived Data
- Working tree summary: 4 modifieds
- M README.md
- M graphify-out/WORKSPACE_MEMORY.md
- M workspace.json
- M workspacememory.md

## GitHub Snapshot
GitHub Repository: Praneeth3105/Seed-Select-Crop-Recommendation-System
Visibility: public | Default branch: main
Stars: 0 | Forks: 0 | Open issues: 0

Latest commit on main:
- d15543d by Praneeth3105 on 2026-12-21
  Trained and Inmproived Data

URL: https://github.com/Praneeth3105/Seed-Select-Crop-Recommendation-System

## Graphify Snapshot
Graphify report not found. Generate Graphify output if you want architecture-aware memory excerpts here.

## Project Planner
- Project planner is not configured yet. Enable it in the chat panel to generate a time-based todo list and progress rescue briefs.

## Agent Notes
- If a future task asks what changed recently, start with `Recent Changes`, `Tracked Snapshots`, `Hot Files`, and `Git Snapshot`.
- If a future task asks how the project is organized, combine this file with `graphify-out/GRAPH_REPORT.md`.
- If a future task needs repository-level context, use `Package Snapshot`, the GitHub snapshot, and the Graphify snapshot before rescanning broad parts of the repo.
