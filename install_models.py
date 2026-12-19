"""Install known files from your own Colab artifact ZIP; no arbitrary extraction."""
import json, sys, zipfile, shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent
MODELS=BASE/'models'
ALLOWED={f'{n}.{suffix}' for n in ('soil_multiclass','soil_binary','crop_neural') for suffix in ('keras','h5','tflite')} | {'crop_recommender.joblib','model_metadata.json','model_metrics.csv','tflite_checks.csv','crop_training_feature_ranges.csv'}
REQUIRED={'soil_multiclass.tflite','soil_binary.tflite','model_metadata.json'}
def install(path):
    path=Path(path)
    with zipfile.ZipFile(path) as z:
        items={}
        for f in z.infolist():
            name=Path(f.filename.replace(chr(92),'/')).name
            if not f.is_dir() and name in ALLOWED:
                if name in items:raise ValueError('Duplicate artifact in ZIP: '+name)
                if f.file_size>250_000_000:raise ValueError('Artifact exceeds 250 MB')
                items[name]=f
        if not REQUIRED<=items.keys():raise ValueError('Missing: '+', '.join(sorted(REQUIRED-items.keys())))
        if sum(f.file_size for f in items.values())>500_000_000:raise ValueError('ZIP exceeds 500 MB expanded')
        meta=json.loads(z.read(items['model_metadata.json']))
        if meta.get('soil_input_shape')!=[224,224,3] or len(meta.get('soil_labels',[]))!=7:
            raise ValueError('Wrong model metadata or image shape')
        MODELS.mkdir(exist_ok=True)
        for name,f in items.items():
            temp=MODELS/(name+'.tmp')
            with z.open(f) as src, temp.open('wb') as dst:shutil.copyfileobj(src,dst)
            temp.replace(MODELS/name)
        print('Installed',len(items),'model artifacts from your trusted ZIP.')
        return list(items)
if __name__=='__main__':
    source=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'SeedSelect_Trained_Artifacts.zip'
    if not source.exists():raise SystemExit('Copy SeedSelect_Trained_Artifacts.zip into this project folder first.')
    install(source)
