import os
import secrets
from datetime import date

import pandas as pd
from flask import Flask, render_template, request, jsonify, Response
from dotenv import load_dotenv
from werkzeug.exceptions import HTTPException

from predictors import Predictor, ModelUnavailable, SOILS, FEATURES, BASE, DATA, MODELS
from services import (
    Store, SourceService, records, text, literal_season, literal_soil,
    import_records, analytics, IMPORTS,
)
from seedselect_runtime import variety_candidates, normalise_crop
from install_models import install

load_dotenv(BASE / '.env')
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 9 * 1024 * 1024
app.json.sort_keys = False

predictor = Predictor()
store = Store()
sources = SourceService()
reference = pd.read_csv(DATA / 'Variety Reference Extended.csv').fillna('')
locations = pd.read_csv(DATA / 'Location Reference.csv')
states = sorted(set(reference.state) - {'Not assigned', ''})
states = sorted(set(states) | set(locations.state) | {
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar',
    'Chhattisgarh', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh',
    'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh',
    'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland',
    'Odisha', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu',
    'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand',
    'West Bengal', 'Jammu and Kashmir', 'Ladakh',
})
crops = sorted(set(pd.read_csv(DATA / 'Crop Recommendation.csv').label) | {
    normalise_crop(x) for x in reference.crop if x and x != 'No recommendation'
})
TOKEN = secrets.token_urlsafe(24)


def payload():
    data = request.get_json(silent=True)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError('Invalid request data.')
    return data


def state_value(v):
    if v not in states:
        raise ValueError('Choose a supported Indian state.')
    return v


@app.before_request
def protect():
    if request.path.startswith('/api/') and request.method == 'POST':
        if request.headers.get('X-SeedSelect-Token') != TOKEN:
            return jsonify(error='Open the app dashboard and retry.'), 403


@app.after_request
def security_headers(resp):
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['Referrer-Policy'] = 'no-referrer'
    resp.headers['X-Frame-Options'] = 'DENY'
    return resp


@app.errorhandler(ValueError)
def invalid(e):
    return jsonify(error=str(e)), 400


@app.errorhandler(ModelUnavailable)
def model_missing(e):
    return jsonify(error=str(e)), 503


@app.errorhandler(413)
def too_big(e):
    return jsonify(error='Upload exceeds 9 MB.'), 413


@app.errorhandler(HTTPException)
def handle_http_error(e):
    return e  # Preserve HTTP status, headers and normal 404/405 responses.


@app.errorhandler(Exception)
def handle_error(e):
    app.logger.exception('SeedSelect request failed')
    return jsonify(error='Request failed. Check the application terminal.'), 500


@app.get('/favicon.ico')
def favicon():
    return '', 204


@app.get('/')
def home():
    return render_template(
        'index.html', states=states, soils=SOILS, crops=crops,
        locations=records(locations), token=TOKEN, year=date.today().year,
    )


@app.get('/api/status')
def status():
    result = predictor.status()
    result['market_key_configured'] = bool(os.getenv('DATA_GOV_IN_API_KEY', '').strip())
    m = MODELS / 'model_metrics.csv'
    result['imported_metrics'] = records(pd.read_csv(m)) if m.exists() else []
    result['prior_notebook_metrics'] = records(pd.read_csv(DATA / 'Notebook Reported Metrics.csv'))
    result['real_history_records'] = len(store.frame('history'))
    result['real_feedback_records'] = len(store.frame('feedback'))
    return jsonify(result)


@app.post('/api/soil')
def classify():
    f = request.files.get('image')
    if not f or not f.filename:
        raise ValueError('Choose an image.')
    data = f.read(6_000_001)
    if len(data) > 6_000_000:
        raise ValueError('Image must be under 6 MB.')
    return jsonify(predictor.soil(data))


@app.post('/api/recommend')
def recommend():
    d = payload()
    state = state_value(d.get('state'))
    soil = literal_soil(d.get('soil'))
    season = literal_season(d.get('season'))
    farmer = text(d.get('farmer_id'), 'farmer ID', 60, False)
    soil_source = d.get('soil_source', 'manual')
    if soil_source not in ['manual', 'image_model']:
        raise ValueError('Invalid soil source.')

    values = d.get('features') or {}
    probs, warnings = {}, []
    if values:
        if not isinstance(values, dict) or not all(
            f in values and str(values[f]).strip() != '' for f in FEATURES
        ):
            raise ValueError('Enter all seven numeric features or deselect numeric prediction.')
        probs, warnings = predictor.crop(values)

    candidates = variety_candidates(reference, soil, state, season, probs, limit=30)
    exp = store.experience(farmer, state, soil, season, date.today().year)
    experience_map = {normalise_crop(x['crop']): x for x in exp}
    feedback = store.feedback_summary(farmer, state, soil, season)
    fb_map = {(x['crop_key'], x['variety_key']): x for x in feedback}
    use_experience = d.get('use_experience', True) is True
    rows = records(candidates)

    for item in rows:
        e = experience_map.get(normalise_crop(item['crop']))
        item['past_experience'] = e if e else None
        f = fb_map.get((normalise_crop(item['crop']), str(item['crop_variety']).strip().casefold()))
        if not f:
            f = fb_map.get((normalise_crop(item['crop']), ''))
        item['prior_feedback'] = f
        item['experience_preference'] = 0
        if e and e['number_of_seasons'] >= 2:
            fraction = e['past_failure_fraction']
            item['experience_preference'] += 1 if fraction <= .25 else -1 if fraction >= .5 else 0
        if f and f['feedback_count'] >= 2:
            item['experience_preference'] += 1 if f['mean_rating'] >= 4 else -1 if f['mean_rating'] <= 2 else 0

    if use_experience:
        rows.sort(key=lambda r: (
            r['data_status'] == 'source_backed_region_soil_inferred',
            r['experience_preference'],
            r['crop_model_score'] if r['crop_model_score'] is not None else -1,
        ), reverse=True)

    return jsonify({
        'soil': soil, 'soil_source': soil_source, 'state': state, 'season': season,
        'numeric_predictions': [{'crop': k, 'score': v} for k, v in list(probs.items())[:5]],
        'numeric_model': predictor.crop_origin if probs else None,
        'warnings': warnings, 'varieties': rows, 'experience': exp,
        'feedback_summary': feedback, 'experience_ranking': use_experience,
        'note': 'Verify recommended varieties with local soil tests and agricultural extension.',
        'coverage_note': ('Reference matches require local validation.' if rows
                          else 'No matching variety reference found for these selections.'),
    })


@app.post('/api/weather')
def weather():
    d = payload()
    return jsonify(sources.weather(d.get('latitude'), d.get('longitude')))


@app.post('/api/market')
def market():
    d = payload()
    return jsonify(sources.mandi(
        state_value(d.get('state')), text(d.get('crop'), 'crop', 60, False),
        text(d.get('district'), 'district', 100, False),
    ))


@app.post('/api/analytics')
def trend():
    d = payload()
    return jsonify(analytics(
        d.get('kind'), state_value(d.get('state')),
        text(d.get('crop'), 'crop', 60), demo=False,
        district=text(d.get('district'), 'district', 100, False),
    ))


@app.post('/api/import')
def imported():
    f = request.files.get('file')
    kind = request.form.get('kind')
    if not f or not f.filename:
        raise ValueError('Choose a CSV.')
    if request.form.get('confirm') != 'yes':
        raise ValueError('Confirm this file contains actual observations.')
    return jsonify(rows=import_records(kind, f.read()), status='user_imported')


@app.post('/api/history')
def add_history():
    d = payload()
    state_value(d.get('state'))
    return jsonify(store.history(d)), 201


@app.post('/api/feedback')
def add_feedback():
    d = payload()
    state_value(d.get('state'))
    return jsonify(store.feedback(d)), 201


@app.get('/api/records')
def saved():
    farmer = text(request.args.get('farmer_id'), 'farmer ID', 60, False)
    if not farmer:
        raise ValueError('Enter a pseudonymous farmer ID to view records.')
    return jsonify(
        history=records(store.frame('history', farmer)),
        feedback=records(store.frame('feedback', farmer)),
    )


@app.get('/api/export/<kind>')
def exports(kind):
    if kind not in ['history', 'feedback']:
        raise ValueError('Unknown export category.')
    farmer = text(request.args.get('farmer_id'), 'farmer ID', 60, False)
    if not farmer:
        raise ValueError('Enter your pseudonymous farmer ID.')
    frame = store.frame(kind, farmer)
    for col in frame.select_dtypes(include=['object']).columns:
        frame[col] = frame[col].apply(
            lambda x: "'" + x if isinstance(x, str) and x.lstrip().startswith(('=', '+', '-', '@')) else x
        )
    return Response(
        frame.to_csv(index=False), mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename="seedselect_{kind}.csv"'},
    )


@app.get('/api/template/<kind>')
def template(kind):
    if kind not in IMPORTS:
        raise ValueError('Unknown template.')
    header = pd.read_csv(DATA / IMPORTS[kind][0], nrows=0).to_csv(index=False)
    return Response(
        header, mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename="{kind}_observed_schema.csv"'},
    )


if __name__ == '__main__':
    # Prefer V3 when no model metadata has been installed. Never overwrite
    # an existing installation automatically.
    if not (MODELS / 'model_metadata.json').exists():
        for name in ('SeedSelect_Trained_Artifacts_V3.zip', 'SeedSelect_Trained_Artifacts.zip'):
            archive = BASE / name
            if archive.exists():
                try:
                    install(archive)
                except Exception:
                    app.logger.exception('Model import failed')
                break
    port = int(os.getenv('PORT', '5000'))
    print(f'SeedSelect local dashboard: http://127.0.0.1:{port}')
    app.run(host='127.0.0.1', port=port, debug=False, threaded=True)
