"""Data source handling. Generated data is never represented as field evidence."""
import csv, io, os, sqlite3, threading, time, uuid
from datetime import datetime, date, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from seedselect_runtime import get_weather,weather_alerts,variety_candidates,farmer_experience,normalise_crop
from predictors import DATA,STORAGE,SOILS

def records(frame):
    # pandas JSON encoding turns missing values into null, not invalid JSON NaN
    import json
    return json.loads(frame.to_json(orient='records',date_format='iso'))

def number(value, name, minimum=0, maximum=1e10):
    try:v=float(value)
    except (TypeError,ValueError):raise ValueError(f'Enter numeric {name}.')
    if not np.isfinite(v) or not minimum<=v<=maximum:raise ValueError(f'{name} must be between {minimum} and {maximum}.')
    return v

def text(value,name,max_len=150,required=True):
    v=str(value or '').strip()
    if required and not v:raise ValueError(f'Enter {name}.')
    if len(v)>max_len:raise ValueError(f'{name} is too long.')
    return v

def consent(value):
    return value in (True,'yes','true','1')

def literal_soil(soil):
    if soil not in SOILS:raise ValueError('Choose one of the seven soil classes.')
    return soil

def literal_season(season):
    if season not in ['Kharif','Rabi','Zaid']:raise ValueError('Select Kharif, Rabi or Zaid.')
    return season

class Store:
    def __init__(self,path=None):
        self.path=Path(path or STORAGE/'seedselect.sqlite3')
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS history(
              season_record_id TEXT PRIMARY KEY, farmer_id TEXT NOT NULL, state TEXT NOT NULL,
              city TEXT, year INTEGER NOT NULL, season TEXT NOT NULL, soil_type TEXT NOT NULL,
              crop TEXT NOT NULL, crop_variety TEXT, area_ha REAL NOT NULL,
              water_supply TEXT, harvest_kg REAL NOT NULL, outcome TEXT NOT NULL,
              consent TEXT NOT NULL, data_status TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS feedback(
              feedback_id TEXT PRIMARY KEY, farmer_id TEXT NOT NULL, state TEXT, soil_type TEXT,
              season TEXT, recommended_crop TEXT, recommended_variety TEXT, adopted TEXT,
              rating_1_to_5 INTEGER NOT NULL, observed_outcome TEXT, feedback_text TEXT,
              created_at TEXT NOT NULL, consent TEXT NOT NULL, data_status TEXT NOT NULL);
            """)
    def connect(self):
        db=sqlite3.connect(self.path,timeout=10);db.row_factory=sqlite3.Row;return db
    def history(self,row):
        if not consent(row.get('consent')):raise ValueError('Consent is required before saving farm records.')
        year=number(row.get('year'),'year',1900,date.today().year)
        if not year.is_integer():raise ValueError('Year must be an integer.')
        outcome=row.get('outcome')
        if outcome not in ['successful','partial_loss','failure']:raise ValueError('Choose an observed harvest outcome.')
        d={
          'season_record_id':uuid.uuid4().hex,'farmer_id':text(row.get('farmer_id'),'pseudonymous farmer ID',60),
          'state':text(row.get('state'),'state'),'city':text(row.get('city'),'district/city',100,False),
          'year':int(year),'season':literal_season(row.get('season')),'soil_type':literal_soil(row.get('soil_type')),
          'crop':text(row.get('crop'),'actual crop',60),'crop_variety':text(row.get('crop_variety'),'variety',100,False),
          'area_ha':number(row.get('area_ha'),'area in hectares',.001,100000),
          'water_supply':text(row.get('water_supply'),'water supply',40,False),
          'harvest_kg':number(row.get('harvest_kg'),'harvest kg'),
          'outcome':outcome,'consent':'yes','data_status':'observed_farmer_record',
          'created_at':datetime.now(timezone.utc).isoformat()}
        self._insert('history',d);return d
    def feedback(self,row):
        if not consent(row.get('consent')):raise ValueError('Consent is required before saving feedback.')
        rating=number(row.get('rating_1_to_5'),'rating',1,5)
        if not rating.is_integer():raise ValueError('Rating must be an integer.')
        adopted=row.get('adopted')
        if adopted not in ['yes','no','not_yet']:raise ValueError('Choose adoption status.')
        outcome=row.get('observed_outcome','not_observed')
        if outcome not in ['not_observed','successful','partial_loss','failure']:raise ValueError('Choose a valid outcome.')
        d={'feedback_id':uuid.uuid4().hex,'farmer_id':text(row.get('farmer_id'),'pseudonymous farmer ID',60),
           'state':text(row.get('state'),'state'),'soil_type':literal_soil(row.get('soil_type')),
           'season':literal_season(row.get('season')),'recommended_crop':text(row.get('recommended_crop'),'recommended crop',60),
           'recommended_variety':text(row.get('recommended_variety'),'variety',100,False),
           'adopted':adopted,'rating_1_to_5':int(rating),'observed_outcome':outcome,
           'feedback_text':text(row.get('feedback_text'),'feedback',1000,False),
           'created_at':datetime.now(timezone.utc).isoformat(),'consent':'yes','data_status':'observed_farmer_feedback'}
        self._insert('feedback',d);return d
    def _insert(self,table,d):
        assert table in ['history','feedback']
        with self.connect() as db:
            db.execute('INSERT INTO '+table+' ('+','.join(d)+') VALUES ('+','.join('?' for _ in d)+')',list(d.values()))
    def frame(self,table,farmer_id=None):
        assert table in ['history','feedback']
        sql='SELECT * FROM '+table;args=[]
        if farmer_id:sql+=' WHERE farmer_id = ?';args=[farmer_id]
        sql+=' ORDER BY created_at DESC'
        with self.connect() as db:return pd.read_sql_query(sql,db,params=args)
    def experience(self,farmer,state,soil,season,year):
        if not farmer:return []
        h=self.frame('history',farmer)
        h=h[h.state.str.casefold()==state.casefold()]
        return records(farmer_experience(h,farmer,year,soil,season))
    def feedback_summary(self,farmer,state,soil,season):
        if not farmer:return []
        f=self.frame('feedback',farmer)
        f=f[(f.data_status=='observed_farmer_feedback') & (f.consent=='yes') &
            f.state.str.casefold().eq(state.casefold()) & f.soil_type.eq(soil) & f.season.eq(season) &
            f.adopted.eq('yes')].copy()
        if f.empty:return []
        f['crop_key']=f.recommended_crop.map(normalise_crop)
        f['variety_key']=f.recommended_variety.fillna('').str.strip().str.casefold()
        return records(f.groupby(['crop_key','variety_key'],as_index=False).agg(
            feedback_count=('rating_1_to_5','size'),mean_rating=('rating_1_to_5','mean')))

class SourceService:
    def __init__(self):self.cache={};self.lock=threading.RLock()
    def cached(self,key,ttl,fn):
        with self.lock:
            hit=self.cache.get(key)
            if hit and time.monotonic()-hit[0]<ttl:return hit[1]
        value=fn()
        with self.lock:
            if len(self.cache)>100:self.cache.clear()
            self.cache[key]=(time.monotonic(),value)
        return value
    def weather(self,lat,lon):
        lat=number(lat,'latitude',-90,90);lon=number(lon,'longitude',-180,180)
        def fetch():
            forecast=history=None; notes=[]
            try:forecast=get_weather(lat,lon)
            except Exception as e:notes.append('Forecast unavailable ('+type(e).__name__+'). Check internet access.')
            yr=date.today().year
            try:history=self.cached(('history',round(lat,4),round(lon,4),yr),86400,
                      lambda:get_weather(lat,lon,historical=True,start=f'{yr-3}-01-01',end=f'{yr-1}-12-31'))
            except Exception as e:notes.append('Historical estimates unavailable ('+type(e).__name__+').')
            summary=[]
            if history is not None and not history.empty:
                h=history.copy();h['month']=pd.to_datetime(h.date).dt.month
                # Median monthly totals over individual years, not sum across all years.
                h['year']=pd.to_datetime(h.date).dt.year
                totals=h.groupby(['year','month']).rainfall_mm.sum(min_count=1).reset_index()
                monthly=totals.groupby('month').rainfall_mm.median()
                for m,amount in monthly.items():
                    summary.append({'month':int(m),'median_monthly_rainfall_mm':float(amount) if pd.notna(amount) else None,
                                    'mean_temperature_c':float(h[h.month==m].temperature_mean_c.mean()) if h[h.month==m].temperature_mean_c.notna().any() else None})
            anomaly=weather_alerts(history,forecast)
            return {'source':'Open-Meteo (CC BY 4.0); model estimates, not station measurements',
                    'status':'live' if forecast is not None and not forecast.empty else 'unavailable',
                    'forecast':records(forecast) if forecast is not None else [],
                    'history_summary':summary,'historical_years':f'{yr-3}–{yr-1}',
                    'alerts':anomaly,'notes':notes,'lat':lat,'lon':lon,
                    'risk_note':'Weather anomalies are warning indicators, not a trained crop-failure probability. No anomaly does not establish safety.'}
        return self.cached(('weather',round(lat,4),round(lon,4)),900,fetch)
    def mandi(self,state,crop,district=None):
        # Keep the existing service method compatible with the new real-data backend.
        from agri_live import live_market
        return live_market(state,crop,district or '')


IMPORTS={
    'market':('Market Price REAL TEMPLATE.csv','Market Price History DEMO.csv',['state','district','market','crop','date','modal_price_inr_per_quintal','source']),
    'demand':('Historical Demand REAL TEMPLATE.csv','Historical Demand DEMO.csv',['state','city','crop','month','buyer_requested_kg','market_arrivals_kg','quantity_sold_kg','source']),
    'production':('District Production REAL TEMPLATE.csv','District Production DEMO.csv',['state','district','year','season','crop','area_ha','production_tonnes','source'])
}
# Set by the hosted app to keep validated shared observations in MongoDB.
DATASET_BACKEND = None

def import_records(kind,content):
    if kind not in IMPORTS:raise ValueError('Unknown dataset category.')
    if not content:raise ValueError('Choose a CSV file.')
    if not len(content)<=8_000_000:raise ValueError('CSV must be less than 8 MB.')
    frame=pd.read_csv(io.BytesIO(content),encoding='utf-8-sig')
    frame.columns=[str(c).strip().lower().replace('_x0020_','_') for c in frame.columns]
    # Standard AGMARKNET column aliases.
    if kind=='market':
        aliases={'state':'state','district':'district','market':'market','commodity':'crop','variety':'variety',
          'arrival_date':'date','min_price':'min_price_inr_per_quintal','max_price':'max_price_inr_per_quintal','modal_price':'modal_price_inr_per_quintal'}
        frame=frame.rename(columns={c:aliases.get(c.lower(),c) for c in frame.columns})
        if 'source' not in frame:frame['source']='User-imported price CSV (source not independently verified)'
    needed=IMPORTS[kind][2]
    
    if kind == "production":
        aliases = {
            "state_name": "state",
            "district_name": "district",
            "crop_year": "year",
            "area": "area_ha",
            "production": "production_tonnes",
        }

        frame = frame.rename(
            columns={
                c: aliases.get(
                    c.strip().lower(),
                    c.strip().lower()
                )
                for c in frame.columns
            }
        )

        if "source" not in frame:
            frame["source"] = (
                "User-imported production CSV "
                "(origin not independently verified)"
            )

    if not set(needed)<=set(frame):raise ValueError('CSV missing columns: '+', '.join(sorted(set(needed)-set(frame))))
    if frame.empty or len(frame)>100000:raise ValueError('CSV must contain 1–100,000 records.')
    if 'data_status' in frame and frame.data_status.astype(str).str.contains('synthetic|demo|manual_review',case=False,regex=True).any():
        raise ValueError('Demo or unverified rows cannot be imported as observed records.')
    if frame.source.astype(str).str.contains('synthetic|simulation|generated schema|not real|demo',case=False,regex=True).any():raise ValueError('Demo records rejected.')
    if frame[needed].isna().any().any():raise ValueError('Required values must not be empty.')
    nums={'market':['modal_price_inr_per_quintal'],'demand':['buyer_requested_kg','market_arrivals_kg','quantity_sold_kg'],'production':['area_ha','production_tonnes','year']}[kind]
    for c in nums:
        frame[c]=pd.to_numeric(frame[c],errors='coerce')
        if not np.isfinite(frame[c]).all() or (frame[c]<0).any():raise ValueError('Invalid numeric column: '+c)
    if kind=='market':
        dates=pd.to_datetime(frame.date,errors='coerce',dayfirst=True,format='mixed')
        if dates.isna().any():raise ValueError('Invalid date column.')
        frame['date']=dates.dt.strftime('%Y-%m-%d')
    if kind=='demand':
        dates=pd.to_datetime(frame.month.astype(str),format='%Y-%m',errors='coerce')
        if dates.isna().any():raise ValueError('Month must use YYYY-MM format.')
        if (frame.quantity_sold_kg>frame.market_arrivals_kg).any():raise ValueError('Sold quantity cannot exceed market arrivals in this schema.')
    if kind=='production':
        if (frame.area_ha<=0).any() or (frame.year%1!=0).any():raise ValueError('Area must be positive and year must be an integer.')
        frame['yield_tonnes_per_ha']=frame.production_tonnes/frame.area_ha
    # Remove duplicate observations even if source labels differ.
    identity={
        'market':['state','district','market','crop','variety','grade','date','modal_price_inr_per_quintal','min_price_inr_per_quintal','max_price_inr_per_quintal'],
        'demand':['state','city','crop','month','buyer_requested_kg','market_arrivals_kg','quantity_sold_kg'],
        'production':['state','district','year','season','crop','area_ha','production_tonnes']
    }[kind]
    frame=frame.drop_duplicates(subset=[c for c in identity if c in frame.columns])
    if kind=='production':
        category=['state','district','year','season','crop']
        if frame.duplicated(subset=category).any():
            raise ValueError('Conflicting production totals for the same district, crop, season and year. Resolve the conflicting observations before import.')
    frame['data_status']='user_imported_observations_unverified'
    if DATASET_BACKEND is not None:
        DATASET_BACKEND.save_dataset(kind, frame.to_csv(index=False).encode('utf-8'), len(frame))
    else:
        STORAGE.mkdir(parents=True, exist_ok=True)
        p=STORAGE/(kind+'_import.csv');tmp=p.with_suffix('.tmp');frame.to_csv(tmp,index=False);tmp.replace(p)
    return len(frame)
def analytics(kind,state,crop,demo=False,district=None):
    if kind not in IMPORTS:raise ValueError('Unknown category.')
    if DATASET_BACKEND is not None and not demo:
        content=DATASET_BACKEND.load_dataset(kind)
        if content is None:return {'rows':[],'series':[],'status':'not_available','note':'No observed CSV imported. Ask the administrator to import actual records.'}
        frame=pd.read_csv(io.BytesIO(content)).drop_duplicates()
    else:
        filename=DATA/IMPORTS[kind][1] if demo else STORAGE/(kind+'_import.csv')
        if not filename.exists():return {'rows':[],'series':[],'status':'not_available','note':'No observed CSV imported. Import an actual dataset for this analysis.'}
        frame=pd.read_csv(filename).drop_duplicates()
    if state:frame=frame[frame.state.astype(str).str.strip().str.casefold()==state.strip().casefold()]
    if crop:frame=frame[frame.crop.map(normalise_crop)==normalise_crop(crop)]
    if district:
        col='district' if 'district' in frame else 'city'
        if col in frame:frame=frame[frame[col].astype(str).str.strip().str.casefold()==district.strip().casefold()]
    f=frame.copy()
    if 'district' not in f and 'city' in f:f['district']=f.city
    if f.empty:return {'rows':[],'series':[],'status':'demo' if demo else 'user_imported','note':'No records match this state/crop.'}
    if kind=='market':
        series=f.groupby('date').modal_price_inr_per_quintal.median().sort_index().tail(36).reset_index().rename(columns={'date':'period','modal_price_inr_per_quintal':'value'})
        note='Median listed modal price (INR/quintal), not demand or later sales.'
    elif kind=='demand':
        series=f.groupby('month')[['buyer_requested_kg','market_arrivals_kg','quantity_sold_kg']].sum().sort_index().tail(36).reset_index().rename(columns={'month':'period','buyer_requested_kg':'value'})
        note='Buyer requested quantity, supply and sold quantity are separate. Sum monthly records in kg.'
    else:
        # If a dataset includes a Whole Year total and seasonal entries for the same
        # district/crop/year, use the total once instead of adding it to its components.
        season=f.season.astype(str).str.strip().str.casefold()
        annual=season.isin(['whole year','annual','all seasons','total'])
        group=['state','district','crop','year']
        has_annual=annual.groupby([f[c] for c in group]).transform('any')
        f=f[annual | ~has_annual].copy()
        s=f.groupby('year')[['production_tonnes','area_ha']].sum().sort_index().tail(36)
        s['value']=s.production_tonnes/s.area_ha.replace(0,np.nan)
        series=s.reset_index().rename(columns={'year':'period'})
        note='Aggregate production divided by cultivated area (tonnes/ha); not field outcome or risk.'
    return {'rows':records(f.tail(100)), 'series':records(series),'status':'demo' if demo else 'user_imported','note':('Simulated demonstration data. ' if demo else 'User-imported observations (source verification remains with the user). ')+note}
