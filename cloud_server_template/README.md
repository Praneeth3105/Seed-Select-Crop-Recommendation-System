# SeedSelect Cloud Soil Inference

This small Docker service handles only the two trained TFLite soil models. The local Flask app performs exactly the same preprocessing and sends 224 x 224 RGB pixels over HTTPS. Prediction requires the matching API secret and model hash. No farmer records, CSVs, original photo files, or Mandi keys are needed. The service does not persist submitted image bytes. The hosting service can still process request data and metadata; upload only non-sensitive photos you are authorized to use.

Set SOIL_CLOUD_API_KEY to a strong random secret in Render's environment settings. Keep the GitHub repository private. Health check: /health. The endpoint is not a public unauthenticated inference API.

Use the free CPU web instance only for testing if available and adequate. It can sleep and restart. Actual memory usage and performance depend on the deployed model. No retraining is performed.
