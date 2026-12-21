import io, os, json, csv, secrets, hmac
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from flask import Flask, render_template, request, jsonify, Response, session, g, redirect, url_for
from dotenv import load_dotenv
from predictors import Predictor, ModelUnavailable, SOILS, FEATURES, BASE, DATA, MODELS, STORAGE
from services import Store, SourceService, records, number, text, literal_season, literal_soil, import_records, analytics, IMPORTS
from seedselect_runtime import variety_candidates, normalise_crop
from install_models import install
from agri_live import live_market, forecast, real_analytics
import services
from mongo_store import MongoStore, EXPERIENCE_LEVELS, validate_experience

load_dotenv(BASE/'.env')
app=Flask(__name__)
if os.getenv("RENDER","").lower()=="true":
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app=ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
app.config['MAX_CONTENT_LENGTH']=9*1024*1024
app.config['JSON_SORT_KEYS']=False
secret = os.getenv("SECRET_KEY", "").strip()
if len(secret) < 32 or secret.startswith("REPLACE_WITH_"):
    raise RuntimeError("Set SECRET_KEY to a private random string of at least 32 characters.")
app.config.update(SECRET_KEY=secret, SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("RENDER","").lower()=="true" or os.getenv("HTTPS_ONLY","")=="1",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7))
predictor=Predictor()
store=MongoStore()
services.DATASET_BACKEND=store
store.bootstrap_admin(os.getenv("ADMIN_USERNAME","").strip(), os.getenv("ADMIN_PASSWORD",""))
sources=SourceService()
reference=pd.read_csv(DATA/'Variety Reference Extended.csv').fillna('')
locations=pd.read_csv(DATA/'Location Reference.csv')
states=sorted(set(reference.state)-{'Not assigned',''})
states=sorted(set(states)|set(locations.state)|{'Andhra Pradesh','Arunachal Pradesh','Assam','Bihar','Chhattisgarh','Goa','Gujarat','Haryana','Himachal Pradesh','Jharkhand','Karnataka','Kerala','Madhya Pradesh','Maharashtra','Manipur','Meghalaya','Mizoram','Nagaland','Odisha','Punjab','Rajasthan','Sikkim','Tamil Nadu','Telangana','Tripura','Uttar Pradesh','Uttarakhand','West Bengal','Jammu and Kashmir','Ladakh'})
crops=sorted(set(pd.read_csv(DATA/'Crop Recommendation.csv').label)|{normalise_crop(x) for x in reference.crop if x and x!='No recommendation'})
def csrf_token():
    if "csrf" not in session:
        session["csrf"]=secrets.token_urlsafe(32)
    return session["csrf"]
def csrf_valid(candidate):
    return isinstance(candidate,str) and hmac.compare_digest(candidate,csrf_token())
def current_farmer():
    return g.account["_id"]
def start_session(account):
    session.clear()
    session["farmer_id"]=account["_id"]
    session.permanent=True
    csrf_token()
def auth_page(mode, error="", status=200):
    return render_template("auth.html", mode=mode, error=error, token=csrf_token(),
                           experiences=EXPERIENCE_LEVELS,
                           register_enabled=os.getenv("ALLOW_REGISTRATION","1")=="1"),status
def payload():
    data=request.get_json(silent=True)
    if not isinstance(data,dict):
        raise ValueError("Expected a JSON object.")
    return data
def state_value(v):
    if v not in states:raise ValueError('Choose a supported Indian state.')
    return v
@app.before_request
def protect():
    if request.endpoint in ("static","login","register","healthz"):
        return
    g.account=store.account(session.get("farmer_id"))
    if not g.account:
        if request.path.startswith("/api/"):
            return jsonify(error="Please sign in again."),401
        return redirect(url_for("login"))
    if request.method=="POST":
        supplied=request.headers.get("X-SeedSelect-Token") if request.path.startswith("/api/") else request.form.get("csrf")
        if not csrf_valid(supplied):
            return jsonify(error="Session verification failed. Refresh the page and retry."),403

@app.get("/healthz")
def healthz():
    return jsonify(status="ok")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="GET":
        if store.account(session.get("farmer_id")):
            return redirect(url_for("home"))
        return auth_page("login")
    if not csrf_valid(request.form.get("csrf")):
        return auth_page("login","Refresh the page and try again.",403)
    username=request.form.get("username","")
    if (not store.allow_attempt("login_ip",request.remote_addr or "unknown",50)
        or not store.allow_attempt("login_user",username.strip().lower(),10)):
        return auth_page("login","Too many sign-in attempts. Try again in ten minutes.",429)
    account=store.authenticate(username,request.form.get("password",""))
    if not account:
        return auth_page("login","Invalid username or password.",401)
    start_session(account)
    return redirect(url_for("home"))

@app.route("/register",methods=["GET","POST"])
def register():
    if os.getenv("ALLOW_REGISTRATION","1")!="1":
        return auth_page("login","Registration is closed.",403)
    if request.method=="GET":
        if store.account(session.get("farmer_id")):
            return redirect(url_for("home"))
        return auth_page("register")
    if not csrf_valid(request.form.get("csrf")):
        return auth_page("register","Refresh the page and try again.",403)
    if not store.allow_attempt("register",request.remote_addr or "unknown",15):
        return auth_page("register","Too many registrations. Try again later.",429)
    if request.form.get("consent")!="yes":
        return auth_page("register","Consent is required to save your account.",400)
    try:
        password=request.form.get("password","")
        if password!=request.form.get("confirm_password",""):
            raise ValueError("Passwords do not match.")
        account=store.create_account(request.form.get("username"),password,request.form.get("experience"))
    except ValueError as err:
        return auth_page("register",str(err),400)
    start_session(account)
    return redirect(url_for("home"))

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.post("/api/profile")
def profile():
    experience=store.set_experience(current_farmer(),payload().get("experience"))
    return jsonify(experience=experience,experience_label=EXPERIENCE_LEVELS[experience])

@app.after_request
def security_headers(resp):
    resp.headers['X-Content-Type-Options']='nosniff'
    resp.headers['Referrer-Policy']='no-referrer'
    resp.headers['X-Frame-Options']='DENY'
    if request.endpoint!='static':resp.headers['Cache-Control']='no-store'
    return resp
@app.errorhandler(ValueError)
def invalid(e):return jsonify(error=str(e)),400
@app.errorhandler(ModelUnavailable)
def model_missing(e):return jsonify(error=str(e)),503
@app.errorhandler(413)
def too_big(e):return jsonify(error='Upload exceeds 9 MB.'),413
@app.errorhandler(Exception)
def unexpected(e):
    from werkzeug.exceptions import HTTPException
    if isinstance(e,HTTPException):return e
    app.logger.error('Request failed: %s',type(e).__name__)
    return jsonify(error='Operation failed. Check the terminal and verify the dataset/model installation.'),500
@app.get('/')
def home():
    return render_template('index.html',states=states,soils=SOILS,crops=crops,locations=records(locations),token=csrf_token(),year=date.today().year,account=g.account,experiences=EXPERIENCE_LEVELS)
@app.get('/api/status')
def status():
    result=predictor.status();result['market_key_configured']=bool(os.getenv('DATA_GOV_IN_API_KEY','').strip())
    m=MODELS/'model_metrics.csv';result['imported_metrics']=records(pd.read_csv(m)) if m.exists() else []
    result['prior_notebook_metrics']=records(pd.read_csv(DATA/'Notebook Reported Metrics.csv'));result['real_history_records']=store.count('history',current_farmer());result['real_feedback_records']=store.count('feedback',current_farmer())
    return jsonify(result)
@app.post('/api/soil')
def classify():
    f=request.files.get('image')
    if not f or not f.filename:raise ValueError('Choose an image.')
    data=f.read(6_000_001)
    if len(data)>6_000_000:raise ValueError('Image must be under 6 MB.')
    return jsonify(predictor.soil(data))
@app.post('/api/recommend')
def recommend():
    d=payload();state=state_value(d.get('state'));soil=literal_soil(d.get('soil'));season=literal_season(d.get('season'))
    farmer=current_farmer()
    soil_source=d.get('soil_source','manual')
    if soil_source not in ['manual','image_model']:raise ValueError('Invalid soil source.')
    # Numeric crop prediction optional: never silently guess missing NPK/pH or rainfall period.
    values=d.get('features') or {}
    probs={};warnings=[]
    if values:
        if not all(f in values and str(values[f]).strip()!='' for f in FEATURES):raise ValueError('Enter all seven numeric features or deselect numeric prediction.')
        probs,warnings=predictor.crop(values)
    candidates=variety_candidates(reference,soil,state,season,probs,limit=30)
    exp=store.experience(farmer,state,soil,season,date.today().year)
    experience_map={normalise_crop(x['crop']):x for x in exp}
    feedback=store.feedback_summary(farmer,state,soil,season)
    fb_map={(x['crop_key'],x['variety_key']):x for x in feedback}
    use_experience=d.get('use_experience',True) is True
    rows=records(candidates)
    for item in rows:
        e=experience_map.get(normalise_crop(item['crop']))
        item['past_experience']=e if e else None
        f=fb_map.get((normalise_crop(item['crop']),str(item['crop_variety']).strip().casefold()))
        if not f:f=fb_map.get((normalise_crop(item['crop']),''))
        item['prior_feedback']=f
        # Explicit ordinal preference, not a learned probability; never promote unverified synthetic rows.
        item['experience_preference']=0
        if e and e['number_of_seasons']>=2:
            fraction=e['past_failure_fraction']
            item['experience_preference']+=1 if fraction<=.25 else -1 if fraction>=.5 else 0
        if f and f['feedback_count']>=2:
            item['experience_preference']+=1 if f['mean_rating']>=4 else -1 if f['mean_rating']<=2 else 0
    if use_experience:
        rows.sort(key=lambda r:(r['data_status']=='source_backed_region_soil_inferred',
                   r['experience_preference'],r['crop_model_score'] if r['crop_model_score'] is not None else -1),reverse=True)
    return jsonify({'soil':soil,'soil_source':soil_source,'state':state,'season':season,
                    'numeric_predictions':[{'crop':k,'score':v} for k,v in list(probs.items())[:5]],
                    'numeric_model':predictor.crop_origin if probs else None, 'warnings':warnings,
                    'varieties':rows,'experience':exp,'feedback_summary':feedback,'experience_ranking':use_experience,
                    'experience_level':EXPERIENCE_LEVELS.get(g.account.get('experience'),'Not specified'),
                    'note':'Numeric crop score and source-backed variety candidates are distinct. Verify district, soil tests, water supply and cultivar locally. Image alone cannot measure NPK, pH or rainfall.',
                    'coverage_note':'No matching variety for this combination. Consult your local agricultural extension service.' if not rows else 'Matched to region, season and soil category. Confirm the selected variety against local field conditions.'})
@app.post('/api/weather')
def weather():
    d=payload();return jsonify(sources.weather(d.get('latitude'),d.get('longitude')))
@app.post("/api/market")
def market():
    d = payload()

    state = state_value(d.get("state"))
    crop = text(
        d.get("crop"), "crop", 60, False
    )
    district = text(
        d.get("district"), "district", 100, False
    )

    result=live_market(state,crop,district)
    if not result.get("rows"):
        imported=analytics("market",state,crop,demo=False,district=district)
        if imported.get("rows"):
            prediction,reason=forecast(imported["series"],"market")
            imported.update(prediction=prediction,prediction_note=reason,
                            note=result["note"]+" Showing the shared imported observations instead. "+imported["note"])
            result=imported
    return jsonify(result)


@app.post("/api/analytics")
def trend():
    d = payload()

    state = state_value(d.get("state"))
    crop = text(
        d.get("crop"), "crop", 60
    )
    district = text(
        d.get("district"), "district", 100, False
    )

    kind=d.get("kind")
    return jsonify(real_analytics(kind,state,crop,district=district,demo=False))

@app.post('/api/import')
def imported():
    if g.account.get('role')!='admin':return jsonify(error='Only the administrator can replace shared datasets.'),403
    f=request.files.get('file');kind=request.form.get('kind')
    if not f or not f.filename:raise ValueError('Choose a CSV.')
    if request.form.get('confirm')!='yes':raise ValueError('Confirm this file contains actual observations.')
    return jsonify(rows=import_records(kind,f.read()),status='user_imported')
@app.post('/api/history')
def add_history():
    d=payload();d['farmer_id']=current_farmer();state_value(d.get('state'));return jsonify(store.history(d)),201
@app.post('/api/feedback')
def add_feedback():
    d=payload();d['farmer_id']=current_farmer();state_value(d.get('state'));return jsonify(store.feedback(d)),201
@app.get('/api/records')
def saved():
    farmer=current_farmer()
    return jsonify(history=records(store.frame('history',farmer)),feedback=records(store.frame('feedback',farmer)))
@app.get('/api/export/<kind>')
def exports(kind):
    if kind not in ['history','feedback']:raise ValueError('Unknown export category.')
    farmer=current_farmer()
    frame=store.frame(kind,farmer)
    # Avoid spreadsheet formula injection on user-entered values.
    for col in frame.select_dtypes(include=['object']).columns:
        frame[col]=frame[col].apply(lambda x:"'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x)
    return Response(frame.to_csv(index=False),mimetype='text/csv',headers={'Content-Disposition':f'attachment; filename="seedselect_{kind}.csv"'})
@app.get('/api/template/<kind>')
def template(kind):
    if kind not in IMPORTS:raise ValueError('Unknown template.')
    header=pd.read_csv(DATA/IMPORTS[kind][0],nrows=0).to_csv(index=False)
    return Response(header,mimetype='text/csv',headers={'Content-Disposition':f'attachment; filename="{kind}_observed_schema.csv"'})
if __name__=='__main__':
    archive=BASE/'SeedSelect_Trained_Artifacts.zip'
    if archive.exists() and not (MODELS/'model_metadata.json').exists():
        try:install(archive)
        except Exception as e:print('Model import failed:',str(e))
    print('SeedSelect dashboard: http://127.0.0.1:'+os.getenv('PORT','5000'))
    print('Use your own model ZIP. Crop model is loaded/recreated on first numeric request.')
    app.run(host='0.0.0.0' if os.getenv('RENDER') else '127.0.0.1',port=int(os.getenv('PORT','5000')),debug=False,threaded=True)
