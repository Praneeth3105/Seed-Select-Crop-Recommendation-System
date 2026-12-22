# 🌱 SeedSelect — Crop Variety Recommendation for Region and Season

SeedSelect is a Flask-based agricultural decision-support system that combines soil-image classification, machine-learning crop prediction, region- and season-specific seed variety references, weather information, mandi prices, and account-based farmer history.

The current version supports **MongoDB-backed farmer accounts and records**, local or remote soil inference, and optional deployment of the dashboard and a separate Linux soil-inference service.

**Repository:** [Praneeth3105/Seed-Select-Crop-Recommendation-System](https://github.com/Praneeth3105/Seed-Select-Crop-Recommendation-System)  
**Maintainer:** [Praneeth3105](https://github.com/Praneeth3105)

> Documentation for the `main` branch, reviewed 22 December 2026 (commit `d15543d`). This is an academic decision-support prototype, not a replacement for field measurements, local extension guidance or independent agronomic validation.

## Table of contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Install on Windows](#install-on-windows)
- [MongoDB setup](#mongodb-setup)
- [Environment file setup](#environment-file-setup)
- [Install trained models](#install-trained-models)
- [Choose a soil inference mode](#choose-a-soil-inference-mode)
- [Run the application](#run-the-application)
- [Deploy the soil API on Linux/Render](#deploy-the-soil-api-on-linuxrender)
- [Deploy the dashboard on Render](#deploy-the-dashboard-on-render)
- [Run locally on Linux or macOS](#run-locally-on-linux-or-macos)
- [How to use SeedSelect](#how-to-use-seedselect)
- [Model performance](#model-performance)
- [API endpoints](#api-endpoints)
- [Data sources and database](#data-sources-and-database)
- [Verification and testing](#verification-and-testing)
- [Troubleshooting](#troubleshooting)
- [GitHub updates and security](#github-updates-and-security)
- [Limitations](#limitations)

## Features

- Classify soil photographs into seven classes: **Alluvial soil, Arid soil, Black soil, Laterite soil, Mountain soil, Red soil and Yellow soil**.
- Optional binary classification of Black soil versus other soil types; flag low confidence or inconsistent model results.
- Generate ranked crop predictions using nitrogen, phosphorus, potassium, temperature, humidity, pH and rainfall.
- Match seed varieties to the selected Indian state, soil class and growing season (Kharif, Rabi or Zaid).
- Choose a known soil type manually when image inference is unavailable.
- Compare a seven-day weather forecast with a historical weather baseline through Open-Meteo.
- Retrieve available government mandi observations and analyse imported market, demand and production records.
- Farmer sign-up, login, logout, experience profiles, harvest records, feedback and CSV export.
- Save farmer records in MongoDB with account-scoped access; use consented historical outcomes and feedback to rank candidates.
- View model readiness, installed artifacts and reported evaluation metrics.
- Run the dashboard on Windows without executing LiteRT locally by sending image tensors to a separate HTTPS cloud soil service.

## Architecture

```mermaid
flowchart TD
    A[Farmer browser] --> B[Flask dashboard]
    B --> C[MongoDB: accounts, records and shared imports]
    B --> D[Crop model: scikit-learn]
    B --> E[Soil preprocessing: Pillow and OpenCV]
    E --> F[Local LiteRT interpreter]
    E --> G[HTTPS Linux soil inference service]
    G --> H[Matching soil TFLite models]
    F --> H2[Matching local soil TFLite models]
    B --> I[Reference CSVs and seed variety matching]
    B --> J[Open-Meteo weather]
    B --> K[Data.gov.in mandi API]
```

The dashboard and soil inference service are **different applications**. The dashboard reads measurements, references and farmer data; the optional soil service receives preprocessed RGB pixels, checks an authentication token and model hash, and returns model probabilities. Crop recommendation runs in the dashboard, not the separate soil service.

## Technology stack

| Component | Technology |
| --- | --- |
| Frontend | HTML5, CSS3, JavaScript, Jinja templates |
| Backend | Python 3.11, Flask |
| Crop ML | scikit-learn (ExtraTrees / Random Forest fallback training), joblib |
| Soil DL | Trained CNN exports, TensorFlow Lite / LiteRT |
| Image processing | Pillow, OpenCV, NumPy |
| Data processing | pandas, NumPy |
| Accounts, farmer records and shared imports | MongoDB, PyMongo, dnspython |
| Legacy records | SQLite (migration only for current dashboard) |
| Weather | Open-Meteo |
| Market information | Data.gov.in |
| Deployment | Gunicorn, Docker, HTTPS hosting (e.g. Render) |

## Project structure

```text
Seed-Select-Crop-Recommendation-System/
├── app.py                         # Flask dashboard, authentication, API routes
├── predictors.py                  # Soil + crop inference and model health
├── seedselect_runtime.py           # Preprocessing and recommendation helpers
├── services.py                    # Validation, weather, imports, analytics, legacy Store
├── agri_live.py                    # Mandi requests, observed price history and trends
├── mongo_store.py                 # MongoDB accounts and persistent records
├── install_models.py              # Trusted model archive installation
├── prepare_cloud.py               # Generates a separate soil-server repository
├── prepare_host.py                # Optional hosted model-archive downloader
├── migrate_farmer_records.py      # Consent-based legacy SQLite migration
├── apply_mongodb_update.py         # Earlier update utility; not needed for fresh clone
├── fix_market_csv.py               # Market CSV maintenance utility
├── requirements.txt               # Core dashboard packages
├── requirements-soil.txt          # Core packages + local LiteRT
├── .python-version                # 3.11
├── .gitignore
├── .env                           # CREATE locally; never publish
├── setup.bat                      # Legacy Windows setup shortcut
├── start.bat                      # Windows startup shortcut
├── cloud_server_template/
│   ├── api.py                     # Authenticated soil-only API
│   ├── Dockerfile
│   ├── requirements.txt
│   └── README.md
├── templates/
│   ├── auth.html
│   └── index.html
├── static/
│   ├── app.js
│   └── styles.css
├── data/
│   ├── Crop Recommendation.csv
│   ├── Variety Reference Extended.csv
│   ├── Location Reference.csv
│   ├── Notebook Reported Metrics.csv
│   ├── Data Source Registry.csv
│   └── Additional reference, schema and market CSVs
├── models/                        # Only README.txt is tracked; install your models
├── storage/                       # Runtime caches, optional legacy DB, .gitkeep
├── tests/
│   └── test_app.py                 # Legacy test suite; see testing note
├── PATCH_README.txt                # Previous soil-cloud patch notes
└── README.md
```

The repository also contains generated tooling/development directories (such as `.venv_colab/` and `graphify-out/`). Do not reuse a committed Python environment. Create your own `.venv` on each machine.

## Prerequisites

| Requirement | Notes |
| --- | --- |
| Python 3.11 (64-bit) | Recommended; matches `.python-version` and the cloud Docker image |
| Git | For cloning and committing changes |
| MongoDB | **Required** for the current dashboard; Atlas is suitable, or an authorized local MongoDB instance for development |
| Internet connection | Installation, Atlas, live weather, live mandi and remote soil inference |
| Trained model ZIP | Required for image classification; obtain the trusted V3 artifact ZIP separately |
| Data.gov.in API key | Optional; required only for live mandi requests |
| Cloud soil server | Required only for remote inference; useful when Windows blocks local LiteRT |

Downloads: [Python](https://www.python.org/downloads/) · [Git](https://git-scm.com/downloads) · [VS Code](https://code.visualstudio.com/download) · [MongoDB Atlas](https://www.mongodb.com/atlas/database).

## Install on Windows

Open PowerShell in the folder where you want to keep the project. Install Python 3.11 and Git first.

### 1. Clone the repository

```powershell
git clone https://github.com/Praneeth3105/Seed-Select-Crop-Recommendation-System.git
cd Seed-Select-Crop-Recommendation-System
Get-ChildItem
```

Alternatively, on GitHub select **Code → Download ZIP**, extract it and open the extracted directory that directly contains `app.py`. Run every dashboard command from this directory.

### 2. Create a fresh virtual environment

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Activation is optional because the commands explicitly use the project's Python. If you prefer activating:

```powershell
.\.venv\Scripts\Activate.ps1
```

If activation is restricted, use the direct Python commands above; do not weaken organizational security controls. If Python 3.11 is missing, install the supported version rather than copying another computer's virtual environment.

**For the Windows Application Control / LiteRT DLL issue:** install only `requirements.txt` and configure remote soil inference below. Do not install TensorFlow or `requirements-soil.txt` merely to run the dashboard in cloud mode.

The supplied `setup.bat` is a legacy shortcut: it attempts the local LiteRT installation, tries to copy an example environment file, and expects the older default ZIP name. The manual setup above is recommended for the current code.

## MongoDB setup

Unlike earlier SQLite-only releases, `app.py` constructs `MongoStore` at startup, checks the database connection and creates indexes. **The application cannot start without a working MongoDB URI**, even when using manual soil selection.

### Option A — MongoDB Atlas (recommended for multiple laptops or cloud deployment)

1. Go to [MongoDB Atlas](https://www.mongodb.com/atlas/database) and sign in or create an account.
2. Create a project and a MongoDB deployment (select a plan appropriate for your needs; check current prices and limits).
3. In database access/security settings, create a **database user** for this application. Grant read/write access to the application database, for example `seedselect`, including the ability to create application indexes. A database user is distinct from the Atlas website login.
4. Under network access, allow the public outbound IP address of your laptop. For a deployed dashboard, allow the hosting service's outbound IP ranges or use its supported private connectivity. Do not broadly open the database to the entire internet.
5. Open the deployment's **Connect → Drivers** setup and select Python. Copy the connection string.
6. Substitute the database username and URL-encoded database password. Keep the actual URI private; do not put it in source code, screenshots or the public README.

A typical URI format (replace placeholders):

```dotenv
MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority
MONGODB_DB=seedselect
```

If the password contains reserved URI characters (such as @, : or /), percent-encode the password component. Do not encode the complete connection string. For more information: [Atlas connection setup](https://www.mongodb.com/docs/atlas/connect-to-database-deployment/), [driver connection strings](https://www.mongodb.com/docs/atlas/driver-connection/), [network access](https://www.mongodb.com/docs/atlas/security/ip-access-list/).

### Option B — Local MongoDB (development only)

Install and run a trusted MongoDB Community Server instance locally, secured according to its configuration, and use your own authenticated connection URI. A basic localhost-only development instance with no configured authentication would use:

```dotenv
MONGODB_URI=mongodb://127.0.0.1:27017/
MONGODB_DB=seedselect
```

Keep such a development database bound to localhost; do not expose an unauthenticated server. Use authenticated Atlas/production MongoDB for shared hosting.

## Environment file setup

### 1. Generate private secrets

In the project PowerShell window, generate a Flask session secret:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated 64-character value privately into the `SECRET_KEY` line below. Keep it stable between restarts; changing it invalidates existing sessions.

Only if using a remote soil server, generate a **separate** key:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

Use this exact value as `SOIL_CLOUD_API_KEY` in both the Flask dashboard and soil service. Never use your Flask session key or MongoDB password as the soil API key.

### 2. Create the actual .env file

The current repository does not include a root `.env.example` file. Do not assume the old batch script will create the required configuration.

```powershell
notepad .env
```

Save the file as **.env**, not `.env.txt`, next to `app.py`. Copy this template and fill in your actual values:

```dotenv
# REQUIRED: MongoDB connection
MONGODB_URI=mongodb+srv://YOUR_DATABASE_USER:YOUR_URL_ENCODED_PASSWORD@YOUR_CLUSTER_HOST/?retryWrites=true&w=majority
MONGODB_DB=seedselect

# REQUIRED: replace with the private output of secrets.token_hex(32)
SECRET_KEY=REPLACE_WITH_YOUR_OWN_RANDOM_SECRET

# OPTIONAL: bootstrap admin account (set both or leave both blank)
ADMIN_USERNAME=
ADMIN_PASSWORD=

# Allow farmers to register for local testing
ALLOW_REGISTRATION=1

# OPTIONAL: government mandi API
DATA_GOV_IN_API_KEY=
MARKET_RESOURCE_ID=9ef84268-d588-465a-a308-a864a43d0070
MARKET_PAGE_SIZE=10

# OPTIONAL: remote Linux soil inference
# Leave BOTH blank if using manual or local inference.
SOIL_CLOUD_URL=
SOIL_CLOUD_API_KEY=

# Local HTTP development
PORT=5000
HTTPS_ONLY=0

# OPTIONAL: Render build-time trusted archive download.
# Set these in the hosting service environment when using prepare_host.py.
MODEL_ARCHIVE_URL=
MODEL_ARCHIVE_SHA256=
```

For cloud inference, set the two soil variables to your actual HTTPS service root and generated token, for example:

```dotenv
SOIL_CLOUD_URL=https://YOUR-SOIL-SERVICE.onrender.com
SOIL_CLOUD_API_KEY=YOUR_GENERATED_PRIVATE_SOIL_TOKEN
```

The URL must be a bare **HTTPS origin**, without a path (such as `/predict` or `/health`), query string, fragment, embedded credentials or HTTP scheme. The app appends the prediction path itself.

### Configuration reference

| Variable | Required? | Description |
| --- | --- | --- |
| `MONGODB_URI` | Yes | Valid MongoDB connection string |
| `MONGODB_DB` | Optional | Database name, default `seedselect`; 1–63 letters, digits, hyphens or underscores |
| `SECRET_KEY` | Yes | Private random string, at least 32 characters; placeholder values starting with `REPLACE_WITH_` are rejected |
| `ADMIN_USERNAME` + `ADMIN_PASSWORD` | Optional pair | Bootstrap an admin account; provide both or neither. Username 3–30 permitted characters, password 10–128 characters. Redeploying does not reset an existing administrator password. |
| `ALLOW_REGISTRATION` | Optional | `1` allows registration (default); `0` closes registration |
| `DATA_GOV_IN_API_KEY` | Optional | Your own Data.gov.in key |
| `MARKET_RESOURCE_ID` | Optional | Mandi prices resource ID, default shown above |
| `MARKET_PAGE_SIZE` | Optional | Mandi request page size (default 10, clamped to 1–100) |
| `SOIL_CLOUD_URL` + `SOIL_CLOUD_API_KEY` | For remote inference | HTTPS service origin and matching private API token (at least 32 characters) |
| `PORT` | Optional | Local port 5000; hosting platform may supply its own |
| `HTTPS_ONLY` | Optional | `1` enables secure session cookies; leave off for local HTTP |
| `RENDER` | Managed by hosting | Render supplies its own marker; code uses it for proxy handling and server configuration. Do not set it on a local HTTP laptop. |
| `MODEL_ARCHIVE_URL` + `MODEL_ARCHIVE_SHA256` | Optional hosted build | HTTPS model ZIP URL and matching 64-digit SHA-256 checksum, used by `prepare_host.py` |

Shell/platform environment variables can take precedence over `.env` values. Restart the application after editing settings. Store MongoDB credentials, tokens and session secrets only in the private local environment file or hosting secrets configuration.

### Configure Mandi API (optional)

1. Sign in to [Data.gov.in](https://data.gov.in/) and follow its API access instructions to obtain your key.
2. Set `DATA_GOV_IN_API_KEY` in the dashboard environment.
3. Retain the project's resource ID unless your data provider gives a different compatible resource.
4. Restart Flask and use the **Market & yield** page.

Live retrieval depends on provider data, key validity, query coverage, freshness, and limits. Crop recommendations, manual soil selection and the weather API do not require this key.

## Install trained models

The repository does not provide the trained model binaries or V3 ZIP as GitHub downloads. Obtain the project's **own trusted** `SeedSelect_Trained_Artifacts_V3.zip` from the maintainer (for example through an authorized Drive share). You do not need the original training images to execute inference.

1. Copy the actual ZIP beside `app.py`.
2. Back up any existing `models/` files if replacing previous exports.
3. Install using the precise V3 filename:

```powershell
.\.venv\Scripts\python.exe install_models.py SeedSelect_Trained_Artifacts_V3.zip
Get-ChildItem .\models
```

If your archive has another name, pass its actual name/path to the installer. For example, use quotes around a full path containing spaces. The application currently auto-installs only the exact default archive `SeedSelect_Trained_Artifacts.zip` when started directly and metadata is missing; it does not auto-detect a differently named V3 ZIP. **Explicit installation is recommended.**

Expected files:

| Filename | Purpose |
| --- | --- |
| `soil_multiclass.tflite` | Required seven-class inference model |
| `soil_binary.tflite` | Black soil versus other model; required by archive installer and cloud setup |
| `model_metadata.json` | Required label order, input shape, binary label and crop feature contract |
| `model_metrics.csv` | Imported evaluation metrics where supplied |
| `crop_recommender.joblib` | Optional trusted trained crop model |
| `crop_training_feature_ranges.csv` | Optional crop-feature ranges |
| `tflite_checks.csv` | Optional exported checks |
| `soil_*.h5`, `soil_*.keras`, `crop_neural.*` | Optional training/export artifacts; not required by the dashboard for soil inference |

The metadata must correspond to the actual model weights, use the seven soil labels in this README's listed order, image dimensions `[224,224,3]`, binary positive label `Black soil` and the expected seven crop features. Do not rename unrelated models or fabricate metadata to satisfy these checks.

**Cloud mode still needs the same TFLite files and metadata on the dashboard machine.** The client hashes the local weights and verifies that the remote server uses the matching model. The Windows laptop does not execute the local model interpreter in this mode.

If the exported crop model is absent or incompatible, the app can load/recreate a scikit-learn crop model from `data/Crop Recommendation.csv` on the first numeric prediction and cache it in `storage/`. Use only trusted joblib files; serialized models are not safe to load from unknown sources.

## Choose a soil inference mode

| Mode | Dependencies on dashboard | Model ZIP | Configuration |
| --- | --- | --- | --- |
| **Manual soil selection** | `requirements.txt` | Not required | Leave both soil-cloud variables blank |
| **Local image inference** | `requirements-soil.txt` | Required | Leave both soil-cloud variables blank |
| **Remote image inference (recommended for blocked LiteRT)** | `requirements.txt` | Required, matching server weights | Set both soil-cloud variables; deploy or obtain a compatible cloud service |

### Local image mode (only on a compatible, authorized machine)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-soil.txt
.\.venv\Scripts\python.exe -c "from ai_edge_litert.interpreter import Interpreter; print('LiteRT import successful')"
```

If Windows Application Control rejects a DLL, ask the device administrator to approve legitimate dependencies or use the remote mode. Do not disable Windows security controls.

## Run the application

Test MongoDB connectivity without displaying the secret URI:

```powershell
.\.venv\Scripts\python.exe -c "import os; from dotenv import load_dotenv; from pymongo import MongoClient; load_dotenv('.env'); c=MongoClient(os.environ['MONGODB_URI'], serverSelectionTimeoutMS=10000); print(c.admin.command('ping'))"
```

A healthy connection returns a successful ping. If it fails, fix the URI, credentials, database service and network permissions first.

Start the main Flask dashboard:

```powershell
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

The latest app redirects unauthenticated visitors to the login page. Select **Create an account**, choose a username, a password of at least 10 characters and an experience level, then consent to storing your account and farm records. Sign in to access the dashboard. Alternatively, sign in with the administrator account you configured.

Keep the terminal running; press Ctrl+C to stop Flask. `start.bat` can also launch the configured environment. For another port, change `PORT` in `.env`, restart and open the matching URL.

The local Flask development server is not a production server. The dashboard listens on localhost for this workflow. Another laptop should run its own cloned/configured instance or use your explicitly deployed HTTPS dashboard.

## Deploy the soil API on Linux/Render

Follow this section if you want Windows to use the Linux cloud soil service, especially when local LiteRT imports fail. If a compatible soil service is already deployed, skip the preparation/deployment steps and use its authorized URL, matching API token and matching artifacts.

### 1. Prepare the standalone service

From the **original dashboard project folder**, after installing the V3 models:

```powershell
.\.venv\Scripts\python.exe prepare_cloud.py
```

This generates a folder next to the dashboard directory, named `SeedSelect_Cloud_Server_Repo`. It uses the checked-in `cloud_server_template/` and copies these three installed files:

```text
SeedSelect_Cloud_Server_Repo/
├── api.py
├── Dockerfile
├── requirements.txt
├── README.md
├── .gitignore
├── .dockerignore
└── models/
    ├── soil_multiclass.tflite
    ├── soil_binary.tflite
    └── model_metadata.json
```

The generator refuses to overwrite an existing output folder; back it up or rename it before generating a fresh copy. It also refuses model files at or above 100 MiB. No farmer records, original image dataset, dashboard CSVs, API keys or local `.env` are copied.

### 2. Create a separate private GitHub repository

Create a **private** repository named, for example, `seedselect-cloud-soil`. Only upload your model files if you have permission to distribute them to your hosting provider and collaborators. Do not add an API key to GitHub.

In PowerShell, go to the generated service folder (not the original Flask folder):

```powershell
cd ..\SeedSelect_Cloud_Server_Repo
Get-ChildItem
git init
git add .
git status --short
git commit -m "Add authenticated SeedSelect soil inference service"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/seedselect-cloud-soil.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your own GitHub username. Review the staged files before committing. The generated service intentionally includes the two model binaries; the main dashboard repository does not.

### 3. Deploy the separate soil service

1. Open the [Render dashboard](https://dashboard.render.com/) and connect your GitHub account.
2. Create a **Web Service** from the private soil-service repository.
3. Select the **Docker** runtime; leave the root directory empty if the generated files are at the repository root.
4. Choose a CPU instance with adequate memory. A free plan, if offered and suitable, may be used for testing; check its current limits and pricing.
5. Under the service's environment variables, configure:

   ```dotenv
   SOIL_CLOUD_API_KEY=YOUR_GENERATED_PRIVATE_SOIL_TOKEN
   ```

   Use the same private token (at least 32 characters) you will configure on the dashboard.
6. Set the health check path to `/health`.
7. Deploy. Wait for a successful build and a running service.

The supplied Dockerfile builds a Python 3.11 Linux image and starts Gunicorn with one worker, two threads, and a 180-second timeout. No separate dashboard account credentials, Mandi API key or MongoDB URI belong in the soil service.

### 4. Verify the soil service

Open the deployed service health URL (replace the placeholder):

```text
https://YOUR-SOIL-SERVICE.onrender.com/health
```

Expected response:

```json
{"status":"ready_for_inference_test"}
```

This confirms startup checks, not actual classification or model accuracy. Copy the service origin, without `/health`, into your **dashboard** `.env`:

```dotenv
SOIL_CLOUD_URL=https://YOUR-SOIL-SERVICE.onrender.com
SOIL_CLOUD_API_KEY=YOUR_GENERATED_PRIVATE_SOIL_TOKEN
```

Return to the original dashboard directory and start/restart `app.py`:

```powershell
cd ..\Seed-Select-Crop-Recommendation-System
.\.venv\Scripts\python.exe app.py
```

Use the actual directory name if you extracted the project under a different name. Sign in to SeedSelect, upload a non-sensitive soil photo, click **Classify soil image** and verify that a class and scores are returned. A sleeping service may take time to start.

### Soil service API contract

| Method and route | Purpose |
| --- | --- |
| GET `/health` | Startup readiness response |
| POST `/predict/soil_multiclass` | Seven class probabilities |
| POST `/predict/soil_binary` | One Black-soil probability |

Prediction requests require the matching bearer token, a model SHA-256 header and the locally preprocessed image data as exactly `224 × 224 × 3 = 150,528` RGB bytes with content type `application/octet-stream`. The response contains `probabilities` and `model_sha256`. The dashboard handles this protocol automatically; do not send a JPEG directly to these binary endpoints.

The service does not intentionally persist uploaded image bytes. The provider can still process request data/metadata. Use non-identifiable soil images you are authorized to share. The cloud service performs inference only; it does not retrain models.

## Deploy the dashboard on Render

This is **optional**. Local Windows execution with the separate cloud-soil API already works without hosting the full Flask dashboard.

The current app includes Gunicorn, MongoDB, session authentication and Render proxy handling. For a hosted dashboard:

1. Ensure your database can be reached from the hosting service and use a restricted application database account. See [Render outbound IPs](https://render.com/docs/outbound-ip-addresses) and [Atlas network access](https://www.mongodb.com/docs/atlas/security/ip-access-list/).
2. Create a new Web Service from the main SeedSelect repository in Render, using the Python runtime.
3. Leave the root directory empty (the repository root contains `app.py`). The repository's `.python-version` requests Python 3.11.
4. Choose an instance sized for your workload.
5. Set the build and start commands according to the intended inference mode.

| Deployment mode | Build command |
| --- | --- |
| Manual soil selection | `pip install -r requirements.txt` |
| Remote soil inference | `pip install -r requirements.txt && python prepare_host.py` |
| Local inference on the Linux dashboard host | `pip install -r requirements-soil.txt && python prepare_host.py` |

Use this Linux Gunicorn start command (one worker to limit duplicate model memory and cache contention):

```bash
gunicorn --workers 1 --threads 2 --timeout 180 --bind 0.0.0.0:$PORT app:app
```

Health check: **`/healthz`** (not `/health`, which belongs to the separate soil service).

### Environment settings for the hosted dashboard

Set the same keys from [Environment file setup](#environment-file-setup) in the hosting dashboard, without uploading the local environment file.

- Required: `MONGODB_URI`, `SECRET_KEY`; optionally `MONGODB_DB`.
- Optional: `ADMIN_USERNAME` and `ADMIN_PASSWORD` together; `ALLOW_REGISTRATION`; market settings.
- For remote image inference: `SOIL_CLOUD_URL`, `SOIL_CLOUD_API_KEY`.
- For image mode with model download: `MODEL_ARCHIVE_URL`, `MODEL_ARCHIVE_SHA256` (see below).
- Use the host's configured `PORT` and managed Render variables. Use HTTPS. Consider closing self-registration when the deployment is not intended for general public access.

**Providing model files during the build:** because the main repository excludes model binaries, both dashboard image modes need authorized matching artifacts on the deployed dashboard. `prepare_host.py` can download the trusted ZIP from a direct HTTPS URL and verify its SHA-256 checksum before installation. Provide a URL accessible to the Render build itself (not a Drive sign-in or preview page).

Compute the original archive's checksum on Windows:

```powershell
(Get-FileHash .\SeedSelect_Trained_Artifacts_V3.zip -Algorithm SHA256).Hash.ToLower()
```

Set the checksum and authorized direct download link as private hosting environment values:

```dotenv
MODEL_ARCHIVE_URL=https://YOUR_AUTHORIZED_ARTIFACT_LOCATION/model.zip
MODEL_ARCHIVE_SHA256=YOUR_REAL_64_CHARACTER_SHA256
```

The build script enforces HTTPS, a matching checksum and a 500 MB archive transfer limit. Use the exact trusted archive deployed to the soil API. Do not publish private models or use an untrusted archive to make deployment succeed.

If no archive is supplied, the deployment can offer manual soil selection, but image inference requires matching model files in `models/`. Merely setting the soil-service URL is insufficient.

6. Deploy and visit `https://YOUR-DASHBOARD.onrender.com/healthz`. Expected JSON: `{"status":"ok"}`.
7. Open the hosted dashboard URL, create/sign into a test account, run a numeric recommendation and, if configured, test an authorized soil image.
8. Verify account isolation and record persistence before real users are onboarded.

MongoDB persists account records and shared imported datasets across app restarts; generated files in `storage/` (such as local crop model and live market caches) may be ephemeral on some hosts. Preserve any required persistent data appropriately. The model cache can be rebuilt from the included CSV on subsequent numeric requests.

## Run locally on Linux or macOS

With Python 3.11, Git and a supported MongoDB configuration:

```bash
git clone https://github.com/Praneeth3105/Seed-Select-Crop-Recommendation-System.git
cd Seed-Select-Crop-Recommendation-System
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

Create a private `.env` with the same values described above, using your preferred text editor. Generate secrets using:

```bash
.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))'
```

If image classification is required, install your trusted models:

```bash
.venv/bin/python install_models.py SeedSelect_Trained_Artifacts_V3.zip
```

For local inference on a compatible machine (not necessary for remote inference):

```bash
.venv/bin/python -m pip install -r requirements-soil.txt
.venv/bin/python -c 'from ai_edge_litert.interpreter import Interpreter; print("LiteRT import successful")'
```

LiteRT wheel availability depends on OS/architecture; choose manual or remote inference if the package is unavailable. Run the dashboard:

```bash
.venv/bin/python app.py
```

Open http://127.0.0.1:5000 and sign in. All model, database and environment requirements still apply.

## How to use SeedSelect

### 1. Sign in and create a farmer profile

- If registration is enabled, select **Create an account** on the login page.
- Choose a username of 3–30 characters (letters, digits, dots, underscores, hyphens; start with a letter/digit).
- Enter a private password of 10–128 characters, confirm it, select farming experience and provide consent.
- Sign in. The dashboard associates records and recommendations with the active account.
- You can change your experience in Farmer records. It is profile information, not a replacement for measured field data.

### 2. Crop and seed recommendation

1. Select an Indian state and growing season.
2. Upload a suitable soil photo (JPEG, PNG, WebP; backend also accepts BMP and TIFF), then choose **Classify soil image**, or select the known soil category manually. The image size limit is 6 MB and 25 megapixels.
3. Enter measured values for all seven features if numeric prediction is enabled.
4. Click **Generate recommendations**.
5. Review ranked crop estimates and separate region/season/soil-matched varieties. Review past outcomes and feedback where available.

The following values are illustrative software-test inputs, not field recommendations:

| Input | Example |
| --- | --- |
| State | Andhra Pradesh |
| Season | Kharif |
| Soil type | Alluvial soil |
| Nitrogen (N) | 90 |
| Phosphorus (P) | 42 |
| Potassium (K) | 43 |
| Temperature | 25 °C |
| Humidity | 80% |
| pH | 6.5 |
| Rainfall | 200 mm (match the training data period) |

Use comparable units from the source dataset and actual soil/climate measurements. Do not infer NPK, pH or rainfall from a soil photo. If measurements are missing, deselect numeric crop prediction and use reference-based matching without claiming an ML probability.

### 3. Weather information

Choose a location or enter latitude and longitude. Request the seven-day forecast and compare it with the three-year historical baseline. The weather-risk indicators are contextual warnings, not calibrated crop-failure probabilities.

### 4. Market, demand and production

Select a state, crop and optional district. Request live mandi observations or import observed data using the provided templates. The dashboard can show observed price series and experimental trends if sufficient records are present. Demand and production depend on suitable data availability.

Actual import templates include:

- `data/Market Price REAL TEMPLATE.csv`
- `data/Historical Demand REAL TEMPLATE.csv`
- `data/District Production REAL TEMPLATE.csv`

Use approved imports and verify the source/date/units. Imported datasets are shared in the current MongoDB design, not private per-account records. Do not upload private farmer details into shared data or represent demo CSVs as real observations.

### 5. Farmer records

Save consented actual harvests and feedback in your signed-in account. Account-scoped records can be exported as CSV. Prior outcomes and feedback can affect preference ordering; neither automatically retrains the model. Duplicate identical observations can be rejected to prevent unintended repeat submissions.

### 6. Model health

After signing in, click **Refresh model status** or open http://127.0.0.1:5000/api/status in the same signed-in browser.

Check:

- `soil_files_present`: installed multiclass TFLite and metadata detected.
- `binary_file_present`: binary TFLite detected.
- `soil_runtime_present`: a local inference package detected.
- `soil_cloud_configured`: both remote configuration values are present.
- `soil_ready_for_attempt`: files plus local-runtime or cloud configuration are present.
- `crop_loaded`: may initially be false; submit valid numeric values and refresh.
- `crop_origin`: trained Colab export or locally trained dataset model.
- `imported_metrics`: archive metrics, if supplied.

In cloud mode `soil_runtime_present=false` is acceptable when the matching artifacts and cloud config are present. Configuration/readiness flags are not proof of successful inference: always test a real photo. Low-confidence or conflicting soil scores require review.

## Model performance

The earlier README reports the following V3 held-out evaluation results. They are documentation of the supplied model training/export evaluation, not newly measured results on a deployment.

| Model | Test accuracy | Balanced accuracy | Macro F1 | Test samples |
| --- | ---: | ---: | ---: | ---: |
| Soil multiclass CNN | 96.09% | 91.90% | 92.81% | 793 |
| Soil binary CNN | 99.37% | 99.42% | 99.20% | 793 |
| ExtraTrees crop classifier | 99.39% | 99.39% | 99.39% | 330 |
| Neural crop classifier | 98.48% | 98.48% | 98.48% | 330 |
| Soil multiclass TFLite | 96.09% | 91.90% | 92.81% | 793 |

The original soil augmentation families were not known; approximate group separation used perceptual hashing. Soil metrics should therefore be treated as provisional. Crop metrics come from a held-out dataset split, not independent field validation. The runtime may retrain a different crop model when a compatible export is unavailable. Check the model origin and current reported evaluation rather than assuming that every installation reproduces these numbers.

## API endpoints

The main Flask dashboard has authentication and CSRF protection. Only the health and authentication routes (and static assets) are designed for access without a signed-in session. Signed-in API POST requests require the session cookie and `X-SeedSelect-Token` generated by the app; the frontend supplies these automatically.

| Method | Route | Function |
| --- | --- | --- |
| GET | `/` | Dashboard (redirects to login if unauthenticated) |
| GET | `/healthz` | Public application health |
| GET, POST | `/login` | Farmer sign-in |
| GET, POST | `/register` | Account registration, if enabled |
| POST | `/logout` | End current session |
| POST | `/api/profile` | Update experience |
| GET | `/api/status` | Model and account record status |
| POST | `/api/soil` | Soil image classification (multipart field: `image`) |
| POST | `/api/recommend` | Crop and variety recommendation |
| POST | `/api/weather` | Weather for coordinates |
| POST | `/api/market` | Mandi market observations |
| POST | `/api/analytics` | Market/demand/production analysis |
| POST | `/api/import` | Import approved observed CSV |
| POST | `/api/history` | Save harvest history |
| POST | `/api/feedback` | Save farmer feedback |
| GET | `/api/records` | Current account records |
| GET | `/api/export/<kind>` | Export history or feedback CSV |
| GET | `/api/template/<kind>` | Download import template |

## Data sources and database

Core reference inputs include `Crop Recommendation.csv`, `Variety Reference Extended.csv`, `Location Reference.csv` and `Notebook Reported Metrics.csv`, plus the other reference and schema files in `data/`. Keep them in their original directory and preserve filenames, columns, source attributions and licensing.

External sources and documentation:

- [Open-Meteo forecast API](https://open-meteo.com/en/docs)
- [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api)
- [Government of India Open Data platform](https://data.gov.in/)
- [Google LiteRT](https://developers.google.com/edge/litert)
- [MongoDB Atlas docs](https://www.mongodb.com/docs/atlas/)
- [Render deployment docs](https://render.com/docs/web-services)

MongoDB collections are created by the application when the corresponding records are first stored or indexes are built:

| Collection | Purpose |
| --- | --- |
| `farmer_profiles` | Usernames, password hashes, experience and account roles |
| `harvest_history` | Account-scoped harvest records |
| `farmer_feedback` | Account-scoped feedback |
| `login_limits` | Time-limited authentication/rate-limit counters |
| `shared_datasets` | Imported observed datasets (shared; not private per user) |

Atlas retains central records across laptops using the same authorized database. The local `storage/` directory is still used for caches and may contain legacy SQLite records.

### Optional legacy database migration

If upgrading a previous SQLite-based version rather than cloning for the first time, back up the old SQLite file before migrating. Register the verified destination farmer account and obtain consent before transferring their records. Run from the dashboard folder:

```powershell
.\.venv\Scripts\python.exe migrate_farmer_records.py --sqlite "storage/seedselect.sqlite3" --old-id "OLD_FARMER_ID" --username "REGISTERED_USERNAME" --consent
```

Use the actual verified old ID, database path and destination username. The script transfers qualifying consented observations of that farmer only, skips rejected/duplicate records, and does not delete the original database. Do not use it for records you lack permission to move.

## Verification and testing

### Smoke tests

1. Verify dependency consistency:

   ```powershell
   .\.venv\Scripts\python.exe -m pip check
   ```

2. With required settings and MongoDB configured, list application routes:

   ```powershell
   .\.venv\Scripts\python.exe -m flask --app app routes
   ```

3. Start the application; from a second terminal use:

   ```powershell
   Invoke-RestMethod http://127.0.0.1:5000/healthz
   ```

4. Sign in using a test account; inspect `/api/status` in the signed-in browser.
5. Generate a numeric crop recommendation and confirm both prediction and variety outputs.
6. If using image mode, test good-quality authorized images and check each mode's actual output.
7. Check farmer record saving/export and that separate test accounts cannot access one another's records.
8. Test forecast and mandi separately; external service availability can change.

**Legacy automated tests:** current `tests/test_app.py` references the previous SQLite store and global `m.TOKEN`, which do not match the updated MongoDB session-authenticated application; it also assumes older demo analytics and duplicate-record behavior. It must be updated before treating the suite as a valid automated regression test. Configure an isolated test database, register/login test accounts and obtain their session/CSRF tokens before testing protected APIs. Do not run legacy tests against real farmer data.

## Troubleshooting

| Problem | Resolution |
| --- | --- |
| `python` or `py` not recognized | Install Python 3.11 and open a fresh terminal. |
| `.venv\Scripts\python.exe` not found | Confirm you are beside `app.py`; create a fresh `.venv`. |
| `ModuleNotFoundError` (e.g. pandas or pymongo) | Install `requirements.txt` using the same virtual environment interpreter. |
| `Set SECRET_KEY...` | Generate and save a private random value at least 32 characters; do not leave a placeholder. |
| `Set MONGODB_URI...` | Create `.env` beside `app.py`; fill in the authorized database URI. |
| MongoDB server selection timeout, DNS or authentication error | Verify deployment is running, URI/password encoding, database user access, DNS and network allowlist. |
| Login redirect or HTTP 401 from protected APIs | Sign in and call the endpoint in the authenticated browser session. |
| HTTP 403 session verification failed | Refresh the page, sign in again if necessary, and let dashboard JavaScript supply the current CSRF token. |
| Login loops on local HTTP | Do not set `HTTPS_ONLY=1` or `RENDER=true` on local HTTP; use HTTPS in production. Clear stale session cookies if necessary. |
| Admin bootstrap error | Set both admin variables or neither; use a valid username/password. Choose a different username if it conflicts with a farmer. |
| `crop_loaded=false` | Normal before the first numeric recommendation. Submit all seven measurements and check status again. |
| `Missing soil_multiclass.tflite` or metadata | Install the trusted model ZIP. This applies even in remote inference mode. |
| LiteRT DLL import / Application Control blocked | Run dashboard with only core requirements and use the authenticated cloud service; consult authorized IT staff for approved local runtimes. |
| Soil service returns 401/403 | Ensure the exact same soil API token is configured in both services. |
| Soil API returns 409 | Local and remote model hashes differ. Reinstall matching trusted files and redeploy the correct soil service. |
| Soil inference returns 503 or times out | Check the service health URL, model metadata/files, memory, provider status and logs. A sleeping test instance may need startup time. |
| Soil health ready but upload fails | A health response is not an inference check. Test a real image, correct token, HTTPS origin and matching model bytes. |
| Image rejected / HTTP 413 | Use a supported readable image under the indicated upload and pixel limits. |
| Mandi data unavailable | Verify the API key, resource, crop alias, district filters, network and provider response; import actual observations where appropriate. |
| Empty weather information | Confirm coordinates and live API connectivity; provider responses may be unavailable. |
| Missing CSV or column error | Restore the original compatible files under `data/`; preserve headers and names. |
| Port 5000 already occupied | Set `PORT=5001` locally and open http://127.0.0.1:5001 after restarting. |
| Deployment Gunicorn import fails | Check startup logs, required MongoDB/SECRET_KEY settings, build packages, and original app directory. |

## GitHub updates and security

For this existing repository, place the updated README in the root beside `app.py`. From the local repository:

```powershell
git status --short
git add README.md
git diff --cached -- README.md
git commit -m "Update installation, environment and deployment documentation"
git push origin main
```

If pushing code changes later, review the staged list before every commit rather than blindly uploading everything.

The root `.gitignore` already excludes `.env`, `.env.*` (except `.env.example`), `.venv/`, `venv/`, `.venv_colab/`, runtime storage except its placeholder, generated models except their README, trained ZIPs and local database files. However, **ignore rules do not remove files that were committed earlier**. The current GitHub tree still includes `.venv_colab/`; on a maintained branch, consider reviewing and removing that tracked generated environment from the index, keeping a local copy if needed:

```powershell
git ls-files .venv_colab
# Run only after confirming these are generated, unnecessary tracked files:
git rm -r --cached .venv_colab
git status --short
# Commit and push deliberately after reviewing the staged changes.
```

Do not publish any of the following:

- Private `.env` or production secrets, database connection string, session secret or soil API key.
- Private farmer data, database backups or local runtime storage.
- Virtual environments or Python package binaries.
- Model binaries or datasets unless distribution is authorized.
- Private or signed model archive URLs.

If a sensitive value was already committed, remove it from tracking, assess repository history/exposure and rotate the secret; deleting the working file alone is not sufficient. Keep HTTPS enabled on hosted services, restrict MongoDB network/database permissions, use strong unique credentials, and review consent, privacy, backups and service costs before public deployment.

## Limitations

SeedSelect is intended for academic demonstrations and decision support. Reported dataset metrics do not establish generalizable accuracy on unseen farms. Soil appearance does not measure chemistry or moisture reliably; use soil tests and local expertise. Crop/variety scores and experimental market/weather trends must not be interpreted as guaranteed yields, market prices or crop-failure probabilities. Availability and costs of external services may change.

The system's code currently includes account authentication, CSRF checks and account-scoped records, but any real public deployment requires a suitable security and privacy review, ongoing maintenance and recovery arrangements. Confirm dataset and trained model licensing before distribution.

