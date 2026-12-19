"""Shared preprocessing and inference helpers. Images are not soil chemistry tests."""
import numpy as np
import pandas as pd
from pathlib import Path
from PIL import Image, ImageOps
import cv2
import requests

IMAGE_SIZE=224
FEATURES=['N','P','K','temperature','humidity','ph','rainfall']

def normalise_soil(value):
    return ' '.join(str(value).replace('_',' ').strip().lower().split())
def normalise_crop(value):
    aliases={'basmatirice':'rice','greengram':'mungbean','redgram':'pigeonpeas','pigeonpea':'pigeonpeas',
             'mothbean':'mothbeans','blackgram':'blackgram','moongbean':'mungbean'}
    x=''.join(c for c in str(value).casefold() if c.isalnum())
    return aliases.get(x,x)

def preprocess_soil(path_or_file, size=IMAGE_SIZE, return_raw=False):
    """Fixed preprocessing: EXIF orientation, RGB, center-preserving resize, mild LAB CLAHE."""
    with Image.open(path_or_file) as img:
        rgb=ImageOps.exif_transpose(img).convert('RGB')
        rgb=ImageOps.fit(rgb,(size,size),method=Image.Resampling.LANCZOS)
        raw=np.asarray(rgb,dtype=np.uint8)
    lab=cv2.cvtColor(raw,cv2.COLOR_RGB2LAB)
    l,a,b=cv2.split(lab)
    l=cv2.createCLAHE(clipLimit=1.5,tileGridSize=(8,8)).apply(l)
    final=cv2.cvtColor(cv2.merge((l,a,b)),cv2.COLOR_LAB2RGB)
    # Mild noise suppression; no strong colour transformations.
    final=cv2.GaussianBlur(final,(3,3),0.5)
    return (raw,final) if return_raw else final

def variety_candidates(reference, soil, state, season, probabilities=None, limit=20):
    """Never auto-recommend synthetic/unverified records. Return candidates for local review."""
    r=reference.copy()
    r=r[r['soil_type'].map(normalise_soil).eq(normalise_soil(soil)) &
        r['state'].str.strip().str.casefold().eq(str(state).strip().casefold()) &
        r['season'].str.strip().str.casefold().eq(str(season).strip().casefold()) &
        r['crop_variety'].fillna('').astype(str).str.strip().ne('')].copy()
    r=r[r.data_status.isin(['source_backed_region_soil_inferred','curated_reference'])]
    r['reference_priority']=r.data_status.eq('source_backed_region_soil_inferred').astype(int)
    probs={normalise_crop(k):v for k,v in (probabilities or {}).items()}
    r['crop_model_score']=r.crop.map(lambda x: probs.get(normalise_crop(x),np.nan))
    r['validation_note']=np.where(r.reference_priority.eq(1),
        'Public regional reference; verify soil, water, district, season and latest advice',
        'Inherited reference, not independently verified; manual review before use')
    return r.sort_values(['reference_priority','crop_model_score'],ascending=False,na_position='last').drop_duplicates(['crop','crop_variety']).head(limit)

def get_weather(lat, lon, historical=False, start=None, end=None):
    params={'latitude':float(lat),'longitude':float(lon),'timezone':'Asia/Kolkata',
            'daily':'temperature_2m_mean,temperature_2m_max,temperature_2m_min,relative_humidity_2m_mean,precipitation_sum'}
    if historical:
        if not start or not end: raise ValueError('Provide start and end dates')
        url='https://archive-api.open-meteo.com/v1/archive'
        params.update(start_date=start,end_date=end)
    else:
        url='https://api.open-meteo.com/v1/forecast'
        params['forecast_days']=7
    result=requests.get(url,params=params,timeout=30)
    result.raise_for_status()
    day=pd.DataFrame(result.json()['daily']).rename(columns={
        'time':'date','temperature_2m_mean':'temperature_mean_c','temperature_2m_max':'temperature_max_c',
        'temperature_2m_min':'temperature_min_c','relative_humidity_2m_mean':'humidity_mean_pct','precipitation_sum':'rainfall_mm'})
    day['latitude']=float(lat);day['longitude']=float(lon)
    day['source']='Open-Meteo (CC BY 4.0), model estimates'
    day['data_status']='weather_reanalysis' if historical else 'weather_forecast'
    return day

def weather_alerts(historical, forecast):
    """Weather anomaly indicators, NOT crop failure probabilities or planting thresholds."""
    if historical is None or forecast is None or historical.empty or forecast.empty:
        return ['Weather information unavailable; crop failure risk cannot be estimated.']
    if not historical.data_status.eq('weather_reanalysis').all() or not forecast.data_status.eq('weather_forecast').all():
        return ['Demo or unverified weather cannot support real risk assessment.']
    hist=historical.copy();hist['month']=pd.to_datetime(hist.date).dt.month
    alerts=[]; comparisons=0
    for _,f in forecast.iterrows():
        h=hist[hist.month==pd.Timestamp(f.date).month]
        if len(h)<30: continue
        for field,name,quantile,op in [('temperature_max_c','unusually hot day',.95,'high'),
                                       ('temperature_min_c','unusually cold day',.05,'low'),
                                       ('rainfall_mm','unusually wet day',.95,'high')]:
            ref=h[field].dropna()
            if len(ref)<30 or pd.isna(f[field]): continue
            threshold=ref.quantile(quantile); comparisons+=1
            if (op=='high' and f[field]>threshold) or (op=='low' and f[field]<threshold):
                alerts.append(f"{f.date}: {name} relative to local historical estimates")
    if not comparisons:return ['Insufficient same-month historical observations to calculate anomalies.']
    return alerts or ['No percentile anomaly detected; this does not establish low crop failure risk.']

def predict_soil(model, image, labels, minimum_score=.70):
    x=preprocess_soil(image)[None].astype(np.float32)
    prob=np.asarray(model.predict(x,verbose=0))[0]
    idx=int(prob.argmax())
    return {'soil':labels[idx],'score':float(prob[idx]),
            'needs_review':bool(prob[idx]<minimum_score),'probabilities':dict(zip(labels,map(float,prob)))}

def predict_crop_sklearn(model, row):
    missing=[key for key in FEATURES if key not in row]
    if missing: raise ValueError('Missing measured inputs: '+', '.join(missing))
    x=pd.DataFrame([{k:float(row[k]) for k in FEATURES}])
    if not np.isfinite(x.to_numpy()).all(): raise ValueError('Inputs must be finite')
    prob=model.predict_proba(x)[0]
    return dict(sorted(zip(model.classes_,map(float,prob)),key=lambda t:t[1],reverse=True))

def farmer_experience(history, farmer_id, before_year, soil=None, season=None):
    """Summarise real, prior consenting observations only; no synthetic or post-harvest leakage."""
    needed={'farmer_id','year','crop','outcome','harvest_kg','area_ha','data_status','consent'}
    if history is None or not needed.issubset(history.columns):
        return pd.DataFrame()
    h=history[(history.data_status=='observed_farmer_record') &
              (history.consent.astype(str).str.lower().isin(['yes','true','1'])) &
              (history.farmer_id.astype(str)==str(farmer_id)) &
              (pd.to_numeric(history.year,errors='coerce')<int(before_year))].copy()
    if soil and 'soil_type' in h:h=h[h.soil_type.map(normalise_soil)==normalise_soil(soil)]
    if season and 'season' in h:h=h[h.season.str.casefold()==str(season).casefold()]
    h['harvest_kg']=pd.to_numeric(h.harvest_kg,errors='coerce')
    h['area_ha']=pd.to_numeric(h.area_ha,errors='coerce')
    h=h[h.area_ha.gt(0)&h.harvest_kg.ge(0)&h.outcome.isin(['successful','partial_loss','failure'])]
    if h.empty:return pd.DataFrame()
    h['yield_kg_ha']=h.harvest_kg/h.area_ha
    h['observed_failure']=(h.outcome=='failure').astype(int)
    result=h.groupby('crop',as_index=False).agg(number_of_seasons=('outcome','size'),median_yield_kg_ha=('yield_kg_ha','median'),past_failures=('observed_failure','sum'))
    result['past_failure_fraction']=result.past_failures/result.number_of_seasons
    result['note']='Historical sample fraction, not forecast probability'
    return result

def append_real_feedback(path, row):
    """Append consented, pseudonymous real feedback. Keep it outside the training split."""
    p=Path(path)
    if not p.exists():raise FileNotFoundError('Create the feedback file from the REAL TEMPLATE CSV')
    columns=list(pd.read_csv(p,nrows=0).columns)
    if str(row.get('consent','')).strip().lower() not in ['yes','true','1']:
        raise ValueError('Consent is required to collect feedback')
    if not row.get('feedback_id') or not row.get('farmer_id'):raise ValueError('Pseudonymous IDs are required')
    if 'data_status' not in columns:raise ValueError('Use the provided real feedback schema')
    record=dict(row);record['data_status']='observed_farmer_feedback'
    pd.DataFrame([{k:record.get(k,'') for k in columns}]).to_csv(p,mode='a',header=False,index=False)
