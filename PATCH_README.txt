SeedSelect — Cloud Soil Inference setup (V3)
===========================================

Use this as a patch to your existing SeedSelect_Flask_Complete project.
It contains the V3 wording updates plus remote soil inference support.
It does not contain model weights. It reuses your already installed models.
It does not change Windows security settings or require local LiteRT.

PART A — Prepare files on your laptop

1. Stop Flask (Ctrl+C) and back up your existing project.
2. Extract this ZIP DIRECTLY into the folder containing app.py. Replace
   the included files. Do not overwrite .env, .venv, models, data or storage.
3. If not already installed, put your trained V3 ZIP beside app.py and run:
      .\.venv\Scripts\python.exe install_models.py SeedSelect_Trained_Artifacts_V3.zip
4. Prepare a separate cloud server folder:
      .\.venv\Scripts\python.exe prepare_cloud.py
   This creates SeedSelect_Cloud_Server_Repo next to your Flask project.
   Only cloud service code, the two soil TFLite files and model metadata
   are copied; no farmer database, original images, CSVs or local secrets.

PART B — Create a PRIVATE GitHub repo

5. Sign in to GitHub and create a new private repository, e.g.
   seedselect-cloud-soil. Do not initialize with a README or .gitignore.
6. In PowerShell, go to the separate generated folder (not the Flask folder):
      cd ..\SeedSelect_Cloud_Server_Repo
   Confirm with 'dir': api.py, Dockerfile, requirements.txt and models/.
7. Git commands (Git must be installed and your account authenticated):
      git init
      git add .
      git commit -m "Cloud soil inference service"
      git branch -M main
      git remote add origin https://github.com/YOUR_USERNAME/seedselect-cloud-soil.git
      git push -u origin main
   Replace YOUR_USERNAME with your GitHub username. Do not commit an API key.
   GitHub web upload has a smaller per-file limit; use Git for these models.
   If Git or GitHub access is blocked by your organization, use an authorized machine.

PART C — Deploy (Render)

8. Visit https://dashboard.render.com/ and sign in. Connect your GitHub account.
   New > Web Service > select your private seedselect-cloud-soil repository.
   Choose Docker runtime. Root directory: leave empty. Choose Free instance if
   offered and appropriate; do not select a paid plan unless you agree to charges.
9. In a new PowerShell terminal, generate a private random API key:
      python -c "import secrets; print(secrets.token_urlsafe(32))"
   Keep the printed value PRIVATE. In Render environment settings add:
      SOIL_CLOUD_API_KEY=<your generated secret>
   In Advanced, set Health Check Path to /health.
10. Create/deploy service. Wait for a successful build and Live status.
    Copy the HTTPS service URL (e.g. https://your-service.onrender.com).
    Open its /health URL in your browser. Expected:
      {"status":"ready_for_inference_test"}
    This is a readiness check, not a full model-inference test.
    Free services may sleep (cold starts), have resource limits, or be unavailable.
    Actual model performance and memory fit must be tested on your deployment.

PART D — Connect your existing Flask application

11. Open .env in the ORIGINAL local Flask folder. Keep existing variables.
    Add (replace placeholders with actual values):
      SOIL_CLOUD_URL=https://your-service.onrender.com
      SOIL_CLOUD_API_KEY=your_generated_secret
    Use the exact same secret as in Render. Do not share or commit .env.
12. Go back to the original Flask project folder and run:
      .\.venv\Scripts\python.exe app.py
    Open http://127.0.0.1:5000 and press Ctrl+F5.
13. In the banner, look for Cloud soil inference configured. Upload a soil
    photograph and classify. The local Flask program does not import LiteRT
    for cloud predictions. Its existing preprocessing is unchanged.
    Binary and multiclass probabilities come from your matching TFLite models.
14. If a service is asleep, wait for it to start and retry one request.
    HTTP 401/403: check that both API secrets match.
    HTTP 409: cloud and local model weights are different; deploy matching files.
    HTTP 503 or timeout: check Render logs, build health, model size and memory.
    Never claim success from the health endpoint alone: classify a photo.
15. To return to local inference later, remove the two SOIL_CLOUD_* variables
    from .env, restart Flask, and use an approved local runtime.

Privacy: Photos are converted to 224x224 RGB pixels locally and transmitted
via HTTPS to your service. The service does not store submitted images.
The provider can still process data and metadata. Do not upload sensitive
or identifiable photos without appropriate permission. All farm history,
crop recommendations and market data continue to run in the existing local app.

The reported 96.09% V3 result is the notebook's provisional held-out accuracy.
This patch does not train any models or change any predicted probabilities on
its own. Mandi provider availability remains a separate issue.
