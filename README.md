# SeedSelect
## Crop Variety Recommendation for Region and Season

A local, light-themed Flask prototype integrating soil image inference, crop classification, region/season seed references, live weather, historical trends, consented farmer records and explainable preference ranking.

### Current evaluation (from your uploaded executed Colab notebook)

| Model | Test accuracy | Macro F1 | Test rows |
|---|---:|---:|---:|
| Seven-class soil CNN | 93.77% | 89.62% | 803 |
| Black-soil vs other binary CNN | 99.25% | 99.00% | 803 |
| Extra Trees crop classifier | 99.39% | 99.39% | 330 |
| Neural crop classifier | 97.88% | 97.88% | 330 |

These are acceptable academic prototype results, not a validation of the final combined agronomic recommendation. The soil dataset had unknown augmentation-parent IDs and no independent original-photo holdout. The 7-class balanced accuracy was 89.49%. Mountain, arid and laterite were weaker classes. Do not claim 95% soil accuracy or real-farm precision from these results.

**Your uploaded "Seed Select Complete.zip" was the old training package, not the trained artifact archive.** It did not contain trained soil model binaries. This release includes a genuinely recreated ExtraTrees crop model trained on the supplied 2,200-row CSV using the same stratified split and validation selection: held-out accuracy 99.39%. The model is stored as a local cache; if your installed scikit-learn version is incompatible, the app retrains locally from the supplied CSV. No fake soil predictions are generated.

## 1. Setup on Windows (Python 3.11 or 3.12 recommended)

1. Download and extract **SeedSelect_Flask_Complete.zip**.
2. Open the extracted `SeedSelect_Flask` folder in File Explorer. It must contain `app.py`.
3. Open PowerShell in that folder (click the Explorer address bar, type powershell, Enter).
4. Run these commands one by one:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-soil.txt
```

If your default Python is not 3.11 or 3.12, try `py -3.11 -m venv .venv` or `py -3.12 -m venv .venv` instead of the second command. You do not need PowerShell activation. The core app can run without LiteRT; only image classification requires it. LiteRT is much lighter than full TensorFlow and is the recommended runtime for your exported float32 .tflite models. If installation is blocked by Windows application control, ask the laptop administrator to permit the legitimate Python environment and dependencies; do not bypass security controls.

Optional convenience: double-click setup.bat instead.

## 2. Install the actual Colab models

Open Google Drive, go to My Drive / SeedSelect. Your last notebook cell printed:
```
Saved: /content/drive/MyDrive/SeedSelect/SeedSelect_Trained_Artifacts.zip
```
Download that exact ZIP, which is distinct from the original training ZIP. **Copy the ZIP next to app.py.** Do not copy the original dataset ZIP as a model archive.

Run:
```powershell
.\.venv\Scripts\python.exe install_models.py
```

Expected: "Installed ... model artifacts from your trusted ZIP."

Or copy your own files directly into models/:
- soil_multiclass.tflite
- soil_binary.tflite
- model_metadata.json
- crop_recommender.joblib (optional; fallback is supplied)
- model_metrics.csv (optional for displayed measured results)
- crop_training_feature_ranges.csv (optional)
- crop_neural.tflite / .keras / .h5 and other exports, if desired for preservation

The installer also preserves Keras/H5 files, but the local Flask image predictor uses TFLite to avoid TensorFlow DLL problems. Only install your own trusted archive; joblib and Keras files from unknown sources can be unsafe. The ZIP importer extracts only a known filename allowlist. If your existing artifact archive already has the required files, no retraining is needed.

If the model ZIP is missing, continue with manual soil selection; the app explicitly reports that image-classification is unavailable.

## 3. Configure optional market API key

```powershell
Copy-Item .env.example .env
notepad .env
```

Enter:
```dotenv
DATA_GOV_IN_API_KEY=YOUR_OWN_ACTUAL_KEY
MARKET_RESOURCE_ID=9ef84268-d588-465a-a308-a864a43d0070
PORT=5000
```

Replace only YOUR_OWN_ACTUAL_KEY. Do not use quotes unless necessary. No key is required to train the crop model or use Open-Meteo. The Data.gov.in resource has been reported as unavailable; even a valid key may not return data. In that case use the Market & yield tab to import observed government CSV records. The app does not substitute generated data silently. Keep .env private. Restart the app after changes.

Weather reference: https://open-meteo.com/en/docs
Historical weather reference: https://open-meteo.com/en/docs/historical-weather-api
Mandi dataset: https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi
Mandi API details: https://data.gov.in/apis/9ef84268-d588-465a-a308-a864a43d0070
Production statistics: https://data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0
LiteRT runtime: https://developers.google.com/edge/litert

## 4. Run the application

From the project folder:
```powershell
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000 in Chrome or Edge. If the port is occupied, change PORT=5001 in .env and restart. Or double-click start.bat. Keep the terminal running; Ctrl+C stops the server.

## 5. Complete functional workflow

### Recommend tab
1. Select the farm's state and actual growing season.
2. Optionally enter a pseudonymous farmer ID to link prior experience.
3. Upload a soil photo and click Classify soil image (actual TFLite model required).
4. Check the displayed predicted soil, 7-class scores and binary black-soil indicator. Low model score or conflicting binary prediction requires manual review. Choose confirmed actual soil if needed.
5. Enter measured N, P, K, pH, temperature, humidity and rainfall on the same basis as your crop CSV. The source CSV's precise NPK units and rainfall aggregation period are undocumented, so check these before field use. Do not guess values from image colour. Do not use forecast daily rainfall as seasonal rainfall.
6. Generate recommendations: ExtraTrees top five crop scores + separate public/inherited seed variety candidates filtered by soil, state and season.
7. Candidate sorting is transparent: public reference tier first; optional prior farmer history and adoptive feedback preference (at least 2 observations, ordinal +/- preference); numeric crop score next. There is no invented combined success probability.
8. If no regional cultivar match exists the app asks for local agricultural extension review; it does not invent a matching variety. The 770 unverified synthetic reference rows are excluded.

### Weather & risk tab
- Select an approximate city reference or enter actual farm coordinates; click Get live forecast.
- The app requests 7 days of forecast and 3 complete historical years from Open-Meteo. No key required for eligible noncommercial use; results depend on internet and provider availability.
- It shows monthly historical rainfall and alerts for forecast extreme temperatures/rainfall relative to same-month historical percentiles.
- These are climate anomaly indicators, not a validated crop-failure probability. Missing data is displayed as unavailable rather than "safe".

### Market & yield tab
- Filter state, crop and optional exact district/city.
- Click Fetch government mandi prices after configuring your own key.
- Download the blank normalized CSV schema and enter/import actual observations. Standard Government mandi price columns are accepted. Demand requires genuine buyer-requested, arrival, and sales amounts separately. Production requires crop/year/season/area/production.
- Import replaces the previous user-imported file for that category; the app treats the submitted data as user-provided, not independently verified.
- Choose historical price trend, demand trend, or production/yield trend. Toggle synthetic demonstration data only intentionally, for UI demonstrations. All demo data is labelled.
- A market price or arrivals alone do not measure actual demand. Genuine buyer requests and sales are necessary.

### Farmer records tab
- Record actual previous crop, year, soil, season, area, harvest and outcome with consent and a pseudonymous ID.
- Record feedback, adoption, rating and any actual observed harvest outcome. Data remains in local SQLite storage.
- Prior seasons for the same farmer/state/soil/season support an experience ranking. Adopted feedback on the same crop/variety adds a simple ordinal preference. It is not a retrained deep learning model.
- View saved records and export history/feedback CSV. Actual new harvest observations are required for future reviewed retraining; the provided synthetic datasets are not used for claims of accuracy.

### Model health tab
- Verify installed model files, LiteRT, market key configuration, farmer record counts and reported metrics.
- Prior notebook scores are clearly distinguished from locally recreated crop model metrics or actual imported artifacts.
- The supplied metrics CSV records the original completed notebook, but does not contain any trained image weights.

## 6. Folder layout
```
SeedSelect_Flask/
  app.py
  predictors.py
  services.py
  seedselect_runtime.py
  install_models.py
  requirements.txt
  requirements-soil.txt
  .env.example
  setup.bat
  start.bat
  templates/index.html
  static/styles.css
  static/app.js
  data/                 original and labelled demo CSVs, prior notebook metrics
  models/               actual trained Colab models go here
  storage/              crop fallback cache, user data, imported CSVs
  tests/test_app.py
  README.md
```

## 7. Testing / limitations

- Tested Flask routes for actual crop prediction, regional candidate matching, consent requirements, history/feedback re-ranking, CSV imports/exports, missing-model handling, and weather/mandi integrations with mocked responses.
- Recreated ExtraTrees selected on validation macro F1: 99.39% on 330 test rows. No true field-level evaluation was available.
- Verified the actual image preprocessing function. Actual TFLite model inference cannot be tested until you provide your trained artifact ZIP; the missing model is clearly flagged.
- Live Open-Meteo end-to-end check returned 7 forecast days and 12 historical monthly summaries for the Guntur reference location. Government mandi was tested with mocked responses only; a real key and available endpoint are necessary.
- Browser-rendered UI inspection could not be completed in this environment because Chromium was unavailable and its download was blocked. Flask route tests and JavaScript syntax checks passed. No private API key is included.
- The interface is local-only by default, not a deployed multi-user service. If you expose it on a network, first implement authentication, privacy, production HTTPS and appropriate database/user isolation. Do not store names, phone numbers, or other unnecessary personal information.
- Running tests: ` .\.venv\Scripts\python.exe tests\test_app.py ` from the project directory. Tests are intended for the package's default state and mock provider responses. The project does not include a venv.
- Any trained model score, crop recommendation or analysis is decision support. Seek current district-specific agricultural advice before planting.
