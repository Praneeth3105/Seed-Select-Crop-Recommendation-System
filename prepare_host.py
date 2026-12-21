"""Optional Render build step: install YOUR existing trusted Colab V3 artifacts."""
import hashlib
import os
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from install_models import install, MODELS, REQUIRED

url = os.getenv("MODEL_ARCHIVE_URL", "").strip()
sha = os.getenv("MODEL_ARCHIVE_SHA256", "").strip().lower()
if not url:
    if all((MODELS / f).exists() for f in REQUIRED):
        print("Soil model artifacts already installed.")
    else:
        print("No model archive configured. Manual soil selection remains available; image classification needs the V3 artifacts or an existing soil service.")
else:
    if urlsplit(url).scheme != "https" or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        raise SystemExit("Set an HTTPS model archive URL and its SHA-256 checksum.")
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "trusted_models.zip"
        digest = hashlib.sha256()
        size = 0
        try:
            with urlopen(url, timeout=90) as response, target.open("wb") as output:
                if urlsplit(response.geturl()).scheme != "https":
                    raise ValueError("Model download must use HTTPS.")
                while block := response.read(1024 * 1024):
                    size += len(block)
                    if size > 500_000_000:
                        raise ValueError("Model archive exceeds 500 MB.")
                    digest.update(block)
                    output.write(block)
        except Exception as exc:
            raise SystemExit("Model download failed: " + type(exc).__name__)
        if digest.hexdigest() != sha:
            raise SystemExit("Model archive checksum mismatch; installation refused.")
        install(target)
