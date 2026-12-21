"""Authenticated CPU inference service. Receives only preprocessed 224x224 RGB bytes."""
import gc
import hashlib
import hmac
import json
import os
import threading
from pathlib import Path
import numpy as np
from flask import Flask, jsonify, request
from ai_edge_litert.interpreter import Interpreter

BASE=Path(__file__).resolve().parent
MODELS=BASE/'models'
SHAPE=(1,224,224,3)
N_BYTES=224*224*3
LABELS=['Alluvial soil','Arid soil','Black soil','Laterite soil','Mountain soil','Red soil','Yellow soil']
OUTPUTS={'soil_multiclass':7,'soil_binary':1}
token=os.environ.get('SOIL_CLOUD_API_KEY','').strip()
if len(token)<32:
    raise RuntimeError('Set SOIL_CLOUD_API_KEY to a strong random secret of at least 32 characters.')
meta=json.loads((MODELS/'model_metadata.json').read_text(encoding='utf-8'))
if meta.get('soil_labels')!=LABELS or meta.get('soil_input_shape')!=[224,224,3] or meta.get('binary_positive_class')!='Black soil':
    raise RuntimeError('Model metadata mismatch')
paths={name:MODELS/(name+'.tflite') for name in OUTPUTS}
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
hashes={name:sha(path) for name,path in paths.items()}
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=N_BYTES
lock=threading.Lock()
current_name=None
runner=None

@app.get('/health')
def health():
    # Import and model file checks completed during startup; actual inference is tested on request.
    return jsonify(status='ready_for_inference_test')

@app.post('/predict/<name>')
def predict(name):
    global current_name,runner
    if not hmac.compare_digest(request.headers.get('Authorization','').encode('utf-8'),('Bearer '+token).encode('utf-8')):
        return jsonify(error='Unauthorized'),401
    if name not in OUTPUTS:return jsonify(error='Unknown model'),404
    if request.headers.get('X-SeedSelect-Model-SHA256','')!=hashes[name]:
        return jsonify(error='Model version mismatch'),409
    if request.mimetype!='application/octet-stream':
        return jsonify(error='Expected RGB pixel bytes'),415
    if request.content_length!=N_BYTES:
        return jsonify(error='Unexpected input byte count'),400
    raw=request.get_data(cache=False)
    if len(raw)!=N_BYTES:return jsonify(error='Unexpected input byte count'),400
    arr=np.frombuffer(raw,dtype=np.uint8).reshape(SHAPE).astype(np.float32)
    try:
        with lock:
            # Keep at most one interpreter in memory for small CPU hosting plans.
            if name!=current_name or runner is None:
                runner=None;current_name=None;gc.collect()
                candidate=Interpreter(model_path=str(paths[name]),num_threads=2)
                candidate.allocate_tensors()
                runner=candidate;current_name=name
            ins=runner.get_input_details()[0]
            out=runner.get_output_details()[0]
            if tuple(ins['shape'])!=SHAPE or ins['dtype']!=np.float32:
                raise RuntimeError('Unexpected model input')
            runner.set_tensor(ins['index'],arr);runner.invoke()
            values=np.asarray(runner.get_tensor(out['index']),dtype=float).ravel()
            if values.shape!=(OUTPUTS[name],) or not np.isfinite(values).all() or np.any(values<0) or np.any(values>1.0001):
                raise RuntimeError('Unexpected probabilities')
            if name=='soil_multiclass' and not np.isclose(values.sum(),1,atol=.02):
                raise RuntimeError('Unexpected probability total')
            # Copy values before releasing lock; do not retain arrays or uploaded pixels.
            return jsonify(probabilities=values.tolist(),model_sha256=hashes[name])
    except Exception:
        app.logger.exception('Inference failed for model %s',name)
        return jsonify(error='Cloud inference failed; check service logs.'),503

@app.errorhandler(413)
def too_large(_):
    return jsonify(error='Unexpected input byte count'),413

@app.after_request
def no_store(response):
    response.headers['Cache-Control']='no-store'
    return response
