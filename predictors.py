import json, threading, warnings, io, os, hashlib
from urllib.parse import urlsplit
import requests
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
from sklearn.exceptions import InconsistentVersionWarning
from PIL import Image
from seedselect_runtime import FEATURES, preprocess_soil, predict_crop_sklearn

BASE=Path(__file__).resolve().parent
DATA=BASE/'data'; MODELS=BASE/'models'; STORAGE=BASE/'storage'
SOILS=['Alluvial soil','Arid soil','Black soil','Laterite soil','Mountain soil','Red soil','Yellow soil']
Image.MAX_IMAGE_PIXELS=25_000_000

class ModelUnavailable(RuntimeError):pass
class Predictor:
    def __init__(self):
        self.lock=threading.RLock()
        self.crop_model=None;self.crop_origin=None;self.crop_stamp=None
        self.runners={};self.training_metrics=None
        self.ranges=None
        self.cloud_hashes={}
    def metadata(self):
        p=MODELS/'model_metadata.json'
        if not p.exists():return {}
        try:
            m=json.loads(p.read_text(encoding='utf-8'))
            if m.get('soil_labels')!=SOILS:raise ValueError('Unexpected soil class order')
            if m.get('soil_input_shape')!=[224,224,3]:raise ValueError('Unexpected input shape')
            if m.get('crop_features')!=FEATURES:raise ValueError('Unexpected crop feature order')
            if m.get('binary_positive_class')!='Black soil':raise ValueError('Unexpected binary positive label')
            return m
        except Exception as e:raise ModelUnavailable('Invalid model_metadata.json: '+str(e)) from e
    def cloud_config(self):
        url=os.getenv('SOIL_CLOUD_URL','').strip().rstrip('/')
        key=os.getenv('SOIL_CLOUD_API_KEY','').strip()
        if not url:return None
        parts=urlsplit(url)
        if parts.scheme!='https' or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment or parts.path:
            raise ModelUnavailable('SOIL_CLOUD_URL must be an HTTPS service root (e.g. https://your-service.onrender.com).')
        if len(key)<32:raise ModelUnavailable('Set the same SOIL_CLOUD_API_KEY secret in local .env and your cloud service.')
        return url,key
    def _cloud_predict(self,name,arr,path,config):
        url,key=config
        if arr.shape!=(1,224,224,3) or not np.isfinite(arr).all() or np.any(arr<0) or np.any(arr>255) or np.any(arr!=np.floor(arr)):
            raise ModelUnavailable('Unexpected preprocessed RGB image format.')
        stamp=(path.stat().st_mtime_ns,path.stat().st_size)
        with self.lock:
            cached=self.cloud_hashes.get(name)
            if not cached or cached[0]!=stamp:
                with path.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
                self.cloud_hashes[name]=(stamp,digest)
            else:digest=cached[1]
        try:
            r=requests.post(url+'/predict/'+name,
                data=np.asarray(arr,dtype=np.uint8,order='C').tobytes(),
                headers={'Authorization':'Bearer '+key,'Content-Type':'application/octet-stream','X-SeedSelect-Model-SHA256':digest},
                timeout=(10,150),allow_redirects=False)
        except requests.RequestException as e:
            raise ModelUnavailable('Cloud soil service unavailable. Check your connection and deployment status; a sleeping service may need time to start.') from e
        if r.status_code==401 or r.status_code==403:raise ModelUnavailable('Cloud soil API key does not match. Check the local and cloud secrets.')
        if r.status_code==409:raise ModelUnavailable('Cloud and local soil model versions differ. Deploy the same V3 artifacts.')
        if r.status_code!=200:raise ModelUnavailable(f'Cloud soil service returned HTTP {r.status_code}. Check deployment logs and health.')
        try:
            data=r.json()
            if data.get('model_sha256')!=digest:raise ValueError('Model hash mismatch')
            values=np.asarray(data['probabilities'],dtype=float)
            expected=7 if name=='soil_multiclass' else 1
            if values.shape!=(expected,) or not np.isfinite(values).all() or np.any(values<0) or np.any(values>1.0001):
                raise ValueError('Invalid probabilities')
            return values
        except (ValueError,TypeError,KeyError,AttributeError) as e:
            raise ModelUnavailable('Cloud response failed model-version or probability validation.') from e

    def _tflite(self,name,arr):
        path=MODELS/(name+'.tflite')
        if not path.exists():raise ModelUnavailable('Missing '+path.name+'. Install your Colab artifact ZIP.')
        config=self.cloud_config()
        if config:return self._cloud_predict(name,arr,path,config)
        stamp=(path.stat().st_mtime_ns,path.stat().st_size)
        with self.lock:
            if name not in self.runners or self.runners[name][0]!=stamp:
                try:
                    from ai_edge_litert.interpreter import Interpreter
                except ImportError as lite_error:
                    if 'application control policy' in str(lite_error).lower():
                        raise ModelUnavailable('Windows Application Control blocked LiteRT. Use an authorized runtime or cloud host.') from lite_error
                    try:
                        import tensorflow as tf
                        Interpreter=tf.lite.Interpreter
                    except (ImportError,AttributeError,OSError) as tf_error:
                        if 'application control policy' in str(tf_error).lower():
                            raise ModelUnavailable('Windows Application Control blocked the ML runtime. Use an authorized runtime or cloud host.') from tf_error
                        raise ModelUnavailable('Soil runtime could not be imported. Test LiteRT in the project Python environment.') from lite_error
                try:
                    runner=Interpreter(model_path=str(path),num_threads=2)
                    runner.allocate_tensors()
                    self.runners[name]=(stamp,runner)
                except Exception as e:raise ModelUnavailable('Could not load '+path.name+': '+type(e).__name__) from e
            runner=self.runners[name][1]
            i=runner.get_input_details()[0]
            if i['dtype']!=np.float32:raise ModelUnavailable('Expected float32 TFLite file exported by your notebook.')
            if tuple(i['shape'])!=arr.shape:
                runner.resize_tensor_input(i['index'],arr.shape,strict=False);runner.allocate_tensors()
                i=runner.get_input_details()[0]
            o=runner.get_output_details()[0]
            runner.set_tensor(i['index'],arr.astype(np.float32));runner.invoke()
            result=np.asarray(runner.get_tensor(o['index']),dtype=float).ravel()
            if not np.isfinite(result).all() or np.any(result<0) or np.any(result>1.0001):
                raise ModelUnavailable('Model returned invalid probability scores.')
            return result
    def soil(self,content):
        if not content:raise ValueError('Upload a soil photograph.')
        if not self.metadata():raise ModelUnavailable('Install your Colab model ZIP and model_metadata.json first.')
        try:
            with Image.open(io.BytesIO(content)) as im:
                if im.width*im.height>25_000_000:raise ValueError('Image is too large; use under 25 megapixels.')
                if im.format not in ['JPEG','PNG','WEBP','BMP','TIFF']:raise ValueError('Unsupported image format.')
            x=preprocess_soil(io.BytesIO(content))[None].astype(np.float32)
        except (Image.DecompressionBombError, Image.DecompressionBombWarning):raise ValueError('Image is too large.')
        except ValueError:raise
        except Exception as e:raise ValueError('Not a readable image. Upload JPEG, PNG or WEBP.') from e
        probs=self._tflite('soil_multiclass',x)
        if len(probs)!=7 or not np.isclose(probs.sum(),1,atol=.02):raise ModelUnavailable('Expected 7-class softmax output.')
        k=int(probs.argmax())
        binary=None;binary_note=None
        if (MODELS/'soil_binary.tflite').exists():
            try:
                p=self._tflite('soil_binary',x)
                if len(p)==1:binary=float(p[0])
            except Exception:binary_note='Binary model unavailable; multiclass result retained.'
        disagreement=binary is not None and ((binary>=.5)!=(SOILS[k]=='Black soil'))
        return {'soil':SOILS[k],'score':float(probs[k]),'probabilities':dict(zip(SOILS,map(float,probs))),
                'black_score':binary,'binary_note':binary_note,'disagreement':disagreement,
                'needs_review':float(probs[k])<.7 or disagreement,
                'note':'Photo-based soil classification. Confirm field properties with soil testing; evaluation scope is shown under Model health.'}
    def _train(self):
        source=DATA/'Crop Recommendation.csv'
        d=pd.read_csv(source)[FEATURES+['label']].copy()
        for f in FEATURES:d[f]=pd.to_numeric(d[f],errors='coerce')
        d=d.dropna().drop_duplicates()
        d=d[~(d.groupby(FEATURES).label.transform('nunique')>1)].reset_index(drop=True)
        X=d[FEATURES];y=d.label
        xtr,xtmp,ytr,ytmp=train_test_split(X,y,test_size=.30,stratify=y,random_state=42)
        xv,xt,yv,yt=train_test_split(xtmp,ytmp,test_size=.50,stratify=ytmp,random_state=42)
        candidates={'RandomForest':RandomForestClassifier(n_estimators=300,class_weight='balanced',random_state=42,n_jobs=2),
                    'ExtraTrees':ExtraTreesClassifier(n_estimators=350,class_weight='balanced',random_state=42,n_jobs=2)}
        scores={}
        for name,model in candidates.items():
            model.fit(xtr,ytr);scores[name]=f1_score(yv,model.predict(xv),average='macro')
        selected=max(scores,key=scores.get);model=candidates[selected]
        self.training_metrics={'model':selected,'test_accuracy':accuracy_score(yt,model.predict(xt)),'test_rows':len(yt),'validation_macro_f1':scores[selected],
                               'scope':'Held-out crop dataset evaluation; field validation is separate'}
        self.ranges=xtr.agg(['min','max']).T
        STORAGE.mkdir(exist_ok=True)
        p=STORAGE/'crop_local.joblib'; tmp=p.with_suffix('.tmp');joblib.dump(model,tmp,compress=3);tmp.replace(p)
        (STORAGE/'crop_local_metrics.json').write_text(json.dumps(self.training_metrics),encoding='utf-8')
        self.ranges.to_csv(STORAGE/'crop_local_ranges.csv')
        return model
    def _load_model(self,path):
        with warnings.catch_warnings():
            warnings.simplefilter('error',InconsistentVersionWarning)
            model=joblib.load(path)
        if list(getattr(model,'feature_names_in_',[]))!=FEATURES or not hasattr(model,'predict_proba'):
            raise ValueError('Model feature contract mismatch')
        return model
    def ensure_crop(self):
        with self.lock:
            export=MODELS/'crop_recommender.joblib'
            stamp=export.stat().st_mtime_ns if export.exists() else None
            if self.crop_model is not None and stamp==self.crop_stamp:return self.crop_model
            self.crop_stamp=stamp;self.crop_model=None
            if export.exists():
                try:
                    meta=self.metadata()
                    if not meta:raise ValueError('Missing model metadata')
                    self.crop_model=self._load_model(export)
                    if list(self.crop_model.classes_)!=meta.get('crop_labels'):raise ValueError('Crop label mismatch')
                    self.crop_origin='Trained Colab crop model'
                    r=MODELS/'crop_training_feature_ranges.csv'
                    self.ranges=pd.read_csv(r,index_col=0) if r.exists() else None
                    return self.crop_model
                except Exception:
                    # A differently versioned sklearn pickle is not used for inference.
                    self.crop_model=None
            cached=STORAGE/'crop_local.joblib'
            try:
                self.crop_model=self._load_model(cached)
                self.training_metrics=json.loads((STORAGE/'crop_local_metrics.json').read_text())
                self.ranges=pd.read_csv(STORAGE/'crop_local_ranges.csv',index_col=0)
            except Exception:
                self.crop_model=self._train()
            self.crop_origin='Locally trained crop dataset model'
            return self.crop_model
    def crop(self,row):
        numbers={}
        for f in FEATURES:
            try:v=float(row[f])
            except (KeyError,ValueError,TypeError):raise ValueError('Provide measured numeric input: '+f)
            if not np.isfinite(v):raise ValueError('All inputs must be finite.')
            if f in ['N','P','K','rainfall'] and v<0:raise ValueError(f+' must not be negative.')
            if f=='humidity' and not 0<=v<=100:raise ValueError('Humidity must be 0–100%.')
            if f=='ph' and not 0<=v<=14:raise ValueError('pH must be 0–14.')
            numbers[f]=v
        model=self.ensure_crop()
        warnings_list=[]
        if self.ranges is not None:
            for f,v in numbers.items():
                if f in self.ranges.index and not self.ranges.loc[f,'min']<=v<=self.ranges.loc[f,'max']:
                    warnings_list.append(f'{f} is outside the training feature range; prediction needs review.')
        probs=predict_crop_sklearn(model,numbers)
        return probs,warnings_list
    def status(self):
        installed=(MODELS/'soil_multiclass.tflite').exists() and (MODELS/'model_metadata.json').exists()
        try:
            from importlib.util import find_spec
            lite=bool(find_spec('ai_edge_litert') or find_spec('tensorflow'))
        except Exception:lite=False
        cloud=bool(os.getenv('SOIL_CLOUD_URL','').strip() and os.getenv('SOIL_CLOUD_API_KEY','').strip())
        return {'soil_files_present':installed,'soil_runtime_present':lite,'soil_ready_for_attempt':installed and (lite or cloud), 'soil_cloud_configured':cloud,
                'binary_file_present':(MODELS/'soil_binary.tflite').exists(),
                'crop_loaded':self.crop_model is not None,'crop_origin':self.crop_origin or 'Loads on first recommendation',
                'crop_metrics':self.training_metrics}
