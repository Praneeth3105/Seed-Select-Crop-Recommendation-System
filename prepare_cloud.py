"""Make a standalone cloud Git repository folder from your locally installed models."""
from pathlib import Path
import json
import shutil
import sys

BASE=Path(__file__).resolve().parent
SOURCE=BASE/'models'
TARGET=BASE.parent/'SeedSelect_Cloud_Server_Repo'
REQUIRED=['soil_multiclass.tflite','soil_binary.tflite','model_metadata.json']
LABELS=['Alluvial soil','Arid soil','Black soil','Laterite soil','Mountain soil','Red soil','Yellow soil']

def main():
    if TARGET.exists():
        raise SystemExit(f'{TARGET} already exists. Rename/back it up before preparing a fresh copy.')
    for name in REQUIRED:
        path=SOURCE/name
        if not path.is_file():raise SystemExit(f'Missing {name}. Run install_models.py with your V3 artifact ZIP first.')
        if path.stat().st_size>=100*1024*1024:raise SystemExit(f'{name} is too large for normal GitHub Git uploads. Do not upload until suitable storage is configured.')
    meta=json.loads((SOURCE/'model_metadata.json').read_text(encoding='utf-8'))
    if meta.get('soil_labels')!=LABELS or meta.get('soil_input_shape')!=[224,224,3] or meta.get('binary_positive_class')!='Black soil':
        raise SystemExit('Unexpected model metadata. Install the matching SeedSelect artifacts.')
    shutil.copytree(BASE/'cloud_server_template',TARGET)
    (TARGET/'models').mkdir()
    for name in REQUIRED:shutil.copy2(SOURCE/name,TARGET/'models'/name)
    print('Prepared standalone cloud server:',TARGET)
    print('Only the model files and cloud server code were copied. No local .env, CSV data or farmer database.')
if __name__=='__main__':main()
