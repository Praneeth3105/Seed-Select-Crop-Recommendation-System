# SeedSelect
## Crop Variety Recommendation for Region and Season

SeedSelect is a Flask-based agricultural decision-support application that combines deep learning for soil image classification, machine learning for crop recommendation, and seed variety references for Indian regions and growing seasons. It also provides weather insights, market and yield analytics, and farmer history and feedback management.

## Features

- Seven-class soil image classification: Alluvial, Arid, Black, Laterite, Mountain, Red and Yellow.
- Binary classification: Black soil versus other soil classes.
- Crop recommendation using measured NPK, temperature, humidity, pH and rainfall.
- Region-, season- and soil-specific seed variety recommendations.
- Seven-day weather forecast and historical rainfall comparisons.
- Government mandi prices and observed market, demand and yield data imports.
- Farmer harvest history, feedback, experience-based preference ranking and CSV exports.
- Model health and evaluation metrics dashboard.

## Model performance (V3)

| Model | Test accuracy | Balanced accuracy | Macro F1 | Test samples |
| --- | ---: | ---: | ---: | ---: |
| Soil multiclass CNN | 96.09% | 91.90% | 92.81% | 793 |
| Soil binary CNN | 99.37% | 99.42% | 99.20% | 793 |
| ExtraTrees crop classifier | 99.39% | 99.39% | 99.39% | 330 |
| Neural crop classifier | 98.48% | 98.48% | 98.48% | 330 |
| Soil multiclass TFLite | 96.09% | 91.90% | 92.81% | 793 |

These are the reported V3 held-out test metrics imported by the application. Soil evaluation is provisional because the original image augmentation families are unknown, and perceptual hashing was used to approximate groups. Crop results come from a stratified held-out CSV split; independent field validation has not been performed. These results are not a guarantee of crop yield or real-world suitability.

## Technology stack

- Frontend: HTML5, CSS3, JavaScript
- Backend: Python, Flask
- Machine learning: scikit-learn, ExtraTrees
- Deep learning: TensorFlow/Keras (training); LiteRT/TensorFlow Lite (local inference)
- Data processing: pandas and NumPy
- Local data storage: SQLite and CSV
- External data: Open-Meteo and Data.gov.in

## Project structure

```text
SeedSelect/
├── app.py
├── predictors.py
├── services.py
├── seedselect_runtime.py
├── install_models.py
├── requirements.txt
├── requirements-soil.txt
├── .env.example
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   ├── styles.css
│   └── app.js
├── data/
│   ├── Crop Recommendation.csv
│   ├── Variety Reference Extended.csv
│   ├── Location Reference.csv
│   ├── Notebook Reported Metrics.csv
│   └── Other required reference and schema CSV files
├── models/                              # Installed separately
├── storage/                             # Local runtime files and records
├── tests/                               # If included in your release
├── SeedSelect_Trained_Artifacts_V3.zip  # Download separately
└── README.md
```

Optional setup/start batch scripts can be retained if present. The original training image dataset is not needed to run inference with the exported soil models.

## 1. Clone or download the project on another laptop

Install Python (Windows, 64-bit; Python 3.11 or 3.12 recommended), Git and optionally Visual Studio Code.

- Python: https://www.python.org/downloads/
- Git: https://git-scm.com/downloads
- VS Code: https://code.visualstudio.com/download

During Python installation, enable the PATH option if offered.

Open PowerShell and run (replace YOUR_USERNAME with the repository owner's GitHub username):

```powershell
git clone https://github.com/YOUR_USERNAME/SeedSelect.git
cd SeedSelect
```

For a private repository, the other laptop must authenticate with a GitHub account that has access. Alternatively, download the repository ZIP from GitHub, extract it, and open the folder that directly contains app.py.

Verify the working directory:

```powershell
Get-ChildItem
python --version
```

## 2. Create a fresh Python environment

Do not copy the .venv folder from another computer. Create a new environment on each laptop.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-soil.txt
```

If the installed Python version is unsuitable, use `py -3.11 -m venv .venv` or `py -3.12 -m venv .venv` after installing that version. Activation is not necessary when invoking the virtual environment's Python directly.

The second requirements file installs the soil inference runtime. If it cannot be installed, the core app can still be used with manual soil selection, provided the core requirements install successfully.

## 3. Install the V3 trained model artifacts

Download your own trusted **SeedSelect_Trained_Artifacts_V3.zip** from Google Drive or another private file-sharing location. Copy it into the cloned project folder, next to app.py. The model ZIP is not the original training dataset ZIP.

The included updated app.py automatically checks the V3 archive first when no model metadata has been installed. Simply start the application as described below. If you have already installed a different version, do not overwrite it accidentally: back up the current models folder and use the model installer to install your intended archive.

For a manual installation using the same installer function as the updated app.py, run from the project root:

```powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; from install_models import install; install(Path('SeedSelect_Trained_Artifacts_V3.zip').resolve())"
```

Confirm that the installation produced the required model files:

```powershell
Get-ChildItem .\models
```

Expected artifacts include:

- soil_multiclass.tflite
- soil_binary.tflite
- model_metadata.json
- model_metrics.csv (for imported performance metrics)
- crop_recommender.joblib (where included; the app can recreate its crop model from the supplied CSV if needed)
- Other optional trained exports such as .keras and .h5 files

Only load your own trusted artifacts, especially serialized joblib models. The model archive and installed models are intentionally excluded from the recommended GitHub upload to keep the repository lightweight. Provide the same V3 archive to every laptop that needs image inference. You do not need to train the models again merely to transfer the project.

## 4. Configure the optional Mandi API key

If the project contains .env.example:

```powershell
Copy-Item .env.example .env
notepad .env
```

If not, run `notepad .env` and create the file. Set the values:

```dotenv
DATA_GOV_IN_API_KEY=YOUR_OWN_API_KEY
MARKET_RESOURCE_ID=9ef84268-d588-465a-a308-a864a43d0070
PORT=5000
```

Replace the placeholder with your own key. Keep .env private and never commit it to GitHub. The crop recommendation and soil inference functions do not require a Mandi API key. Internet access is required for live weather and market requests; availability also depends on the external providers.

If Mandi prices are unavailable, use the Market & yield page to import observed CSV data using the provided schema. The updated application does not offer synthetic market demo results.

## 5. Start the Flask application

Run:

```powershell
.\.venv\Scripts\python.exe app.py
```

Open in Chrome or Edge:

**http://127.0.0.1:5000/**

Keep the PowerShell window running. Press Ctrl+C to stop the application.

If port 5000 is in use, set `PORT=5001` in .env, restart, and open http://127.0.0.1:5001/.

The Flask development server warning is normal for local testing. This application listens on localhost by default; the other laptop runs its own instance rather than accessing your laptop's localhost address.

## 6. How to use SeedSelect

### Crop and seed recommendation

1. Select the state and season.
2. Upload a soil photograph and classify it, or manually select the known soil type.
3. Enter N, P, K, temperature, humidity, pH and rainfall using the training-data units and comparable rainfall period.
4. Click Generate recommendations.
5. Review predicted crops, candidate varieties, scores and previous farmer outcomes.

For a software demonstration only, you can enter the following sample input values:

| Input | Example |
| --- | --- |
| State | Andhra Pradesh |
| Season | Kharif |
| Soil | Alluvial |
| Nitrogen | 90 |
| Phosphorus | 42 |
| Potassium | 43 |
| Temperature | 25 |
| Humidity | 80 |
| pH | 6.5 |
| Rainfall | 200 |

Use measured local values for actual decisions. A soil photo does not measure NPK, pH or rainfall. The crop classifier scores and region-specific seed variety matches are separate outputs.

### Weather and risk

Select a location or enter farm coordinates, then request the seven-day forecast. Historical rainfall and weather risk indicators provide context, not a calibrated crop-failure probability.

### Market and yield

Select state, crop and optional district. Request government mandi prices or import observed CSV records. Use market history, demand and production analyses when corresponding data is available.

### Farmer records

Use a pseudonymous farmer ID, provide consent, save actual harvest records and feedback, and export records as CSV. Feedback affects preference ranking; it does not automatically retrain the model. Records are stored locally, not automatically shared between laptops.

### Model health

Click Refresh model status or open http://127.0.0.1:5000/api/status.

Check:
- soil_files_present = true
- soil_runtime_present = true
- soil_ready_for_attempt = true
- imported_metrics contains the V3 results

The initial crop_loaded = false is normal. Submit a numeric recommendation first; refresh model status to check whether the crop model loaded successfully. File detection alone does not prove live soil inference works: test with a soil image.

## 7. Upload the project to GitHub

### Prepare your repository

1. Create a new repository named **SeedSelect** on GitHub. Start with an empty repository (do not initialize it with another README if pushing this existing project).
2. Choose a private repository if the project data or models are not licensed for public redistribution. Check permissions before publishing datasets, trained weights or third-party assets.
3. Place this README.md and the recommended .gitignore at the same folder level as app.py.
4. Review the contents of the data folder. Keep the runtime CSV files needed by the project, but exclude any private farmer records or material you cannot redistribute. Supply restricted required data privately to authorized collaborators.

A recommended .gitignore is supplied alongside this README. If you already have one, merge its exclusions rather than deleting useful existing rules.

### Push from PowerShell

Open the project folder in VS Code and open a terminal. If this is a new local Git repository:

```powershell
git init
git add .
git status --short
```

Review the staged file list BEFORE committing. Make sure .env, .venv, private records, trained archive and generated model files are not staged. If a sensitive file was previously tracked, ignoring it is not enough: remove it from tracking, assess whether it was already exposed, and rotate any exposed secrets.

For a first commit, configure Git identity if prompted:

```powershell
git config user.name "YOUR_NAME"
git config user.email "YOUR_GITHUB_EMAIL"
```

Commit and push:

```powershell
git commit -m "Add SeedSelect crop recommendation project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/SeedSelect.git
git push -u origin main
```

Replace YOUR_USERNAME with your own GitHub username. Complete GitHub authentication if prompted.

If a repository already has a remote, use `git remote -v` to check it. Do not add a second origin or force-push. For later updates to the existing repository:

```powershell
git add .
git status --short
git commit -m "Update SeedSelect dashboard and model integration"
git push
```

Keep the V3 archive separately and share it with authorized users. The cloned project should recreate its model and storage folders when the application/installer initializes them. Do not upload the old virtual environment.

## 8. Troubleshooting

| Issue | Solution |
| --- | --- |
| ModuleNotFoundError | Run pip install using .venv's Python and the supplied requirements files. |
| Failed to fetch | Keep Flask running; open /api/status directly, then reload the dashboard. |
| TemplateSyntaxError | Use the updated templates/index.html and preserve Jinja expressions such as s == 'Andhra Pradesh'. |
| crop_loaded is false | Submit a numeric recommendation with all seven feature values. |
| Soil model unavailable | Copy and install the V3 trained archive and verify the LiteRT dependency. |
| LiteRT / DLL error | Check the Python version and installation. Ask your administrator to approve legitimate dependencies if Windows Application Control blocks them. |
| Mandi API unavailable | Check .env, the API key and provider availability; import an observed CSV if required. |
| Port already in use | Change PORT in .env, restart and open the corresponding localhost URL. |
| Missing required CSV | Restore the original licensed runtime/reference CSV in the data folder. |

Test the LiteRT import:

```powershell
.\.venv\Scripts\python.exe -c "from ai_edge_litert.interpreter import Interpreter; print('LiteRT import successful')"
```

List Flask routes:

```powershell
.\.venv\Scripts\python.exe -m flask --app app routes
```

Test the running status endpoint from a second terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/status | ConvertTo-Json -Depth 10
```

If the project contains tests/test_app.py, run it after backing up any local records and reviewing the test configuration:

```powershell
.\.venv\Scripts\python.exe tests/test_app.py
```

## 9. Data sources and references

- Open-Meteo: https://open-meteo.com/en/docs
- Historical weather: https://open-meteo.com/en/docs/historical-weather-api
- Government mandi prices: https://data.gov.in/
- LiteRT: https://developers.google.com/edge/litert
- Soil image, crop recommendation and regional variety datasets: retain original dataset attributions and applicable licenses in the repository.

## 10. Academic and deployment notes

SeedSelect is an academic decision-support prototype. The reported V3 accuracy values are test metrics, not independent real-world validation. Verify recommended cultivars with local agricultural experts. Imported farmer and market records are user-reported and should be checked.

The Flask application is designed for local execution. A public or multi-user deployment would require authentication, user isolation, appropriate privacy safeguards and a production server.

