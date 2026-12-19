import io, os, sys, tempfile, unittest
from unittest.mock import patch, Mock
from pathlib import Path
from datetime import date
import pandas as pd
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app as m
import services
from seedselect_runtime import preprocess_soil

class AppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.oldstore=m.store;cls.oldstorage=services.STORAGE
        m.store=services.Store(Path(cls.tmp.name)/'test.sqlite3')
        services.STORAGE=Path(cls.tmp.name)
        cls.client=m.app.test_client()
        cls.h={'X-SeedSelect-Token':m.TOKEN}
    @classmethod
    def tearDownClass(cls):
        m.store=cls.oldstore;services.STORAGE=cls.oldstorage;cls.tmp.cleanup()
    def post(self,path,data):
        return self.client.post(path,json=data,headers=self.h)
    def test_01_home_and_status(self):
        self.assertEqual(self.client.get('/').status_code,200)
        self.assertIn(b'SeedSelect',self.client.get('/').data)
        self.assertEqual(self.client.get('/api/status').status_code,200)
    def test_02_real_crop_and_varieties(self):
        x={'N':90,'P':42,'K':43,'temperature':20.87,'humidity':82,'ph':6.5,'rainfall':202}
        r=self.post('/api/recommend',{'state':'Andhra Pradesh','season':'Kharif','soil':'Red soil','features':x})
        self.assertEqual(r.status_code,200,r.get_json())
        d=r.get_json();self.assertEqual(d['numeric_predictions'][0]['crop'],'rice')
        self.assertTrue(d['varieties'])
        self.assertTrue(all(v['data_status'] in ('curated_reference','source_backed_region_soil_inferred') for v in d['varieties']))
        self.assertGreaterEqual(m.predictor.training_metrics['test_accuracy'],.95)
    def test_03_validation(self):
        self.assertEqual(self.post('/api/recommend',{'state':'Andhra Pradesh','soil':'Red soil','season':'Kharif','features':{'N':0}}).status_code,400)
        self.assertEqual(self.client.post('/api/recommend',json={}).status_code,403)
    def test_04_preprocess_missing_model(self):
        stream=io.BytesIO();Image.new('RGB',(32,32),(160,80,40)).save(stream,'PNG');image=stream.getvalue()
        self.assertEqual(preprocess_soil(io.BytesIO(image)).shape,(224,224,3))
        if not (m.MODELS/'model_metadata.json').exists():
            r=self.client.post('/api/soil',data={'image':(io.BytesIO(image),'soil.png')},headers=self.h)
            self.assertEqual(r.status_code,503)
    def test_05_feedback_and_experience(self):
        hist={'farmer_id':'TEST-FARM','state':'Andhra Pradesh','year':date.today().year-1,'season':'Kharif','soil_type':'Red soil','crop':'rice','area_ha':1,'harvest_kg':3000,'outcome':'successful','consent':True}
        self.assertEqual(self.post('/api/history',{**hist,'consent':False}).status_code,400)
        for _ in range(2):self.assertEqual(self.post('/api/history',hist).status_code,201)
        fb={'farmer_id':'TEST-FARM','state':'Andhra Pradesh','soil_type':'Red soil','season':'Kharif','recommended_crop':'rice','adopted':'yes','rating_1_to_5':5,'observed_outcome':'successful','consent':True}
        for _ in range(2):self.assertEqual(self.post('/api/feedback',fb).status_code,201)
        resp=self.post('/api/recommend',{'farmer_id':'TEST-FARM','state':'Andhra Pradesh','season':'Kharif','soil':'Red soil','use_experience':True})
        self.assertEqual(resp.status_code,200)
        self.assertEqual(resp.get_json()['experience'][0]['number_of_seasons'],2)
        self.assertEqual(resp.get_json()['feedback_summary'][0]['feedback_count'],2)
        self.assertGreaterEqual(max([v['experience_preference'] for v in resp.get_json()['varieties']]),1)
        self.assertEqual(len(self.client.get('/api/records?farmer_id=TEST-FARM').get_json()['history']),2)
        self.assertIn(b'TEST-FARM',self.client.get('/api/export/feedback?farmer_id=TEST-FARM').data)
    def test_06_market_import_and_demo(self):
        r=self.post('/api/analytics',{'kind':'market','state':'Andhra Pradesh','crop':'rice','demo':True})
        self.assertEqual(r.status_code,200);self.assertEqual(r.get_json()['status'],'demo');self.assertTrue(r.get_json()['series'])
        r=self.post('/api/analytics',{'kind':'demand','state':'Andhra Pradesh','crop':'rice','demo':False})
        self.assertEqual(r.get_json()['status'],'not_available')
        csv=b'state,district,market,crop,date,modal_price_inr_per_quintal,source\nAndhra Pradesh,Guntur,Test,rice,2026-01-01,2300,test fixture\n'
        r=self.client.post('/api/import',data={'kind':'market','confirm':'yes','file':(io.BytesIO(csv),'price.csv')},headers=self.h)
        self.assertEqual(r.status_code,200,r.get_json())
        r=self.post('/api/analytics',{'kind':'market','state':'Andhra Pradesh','crop':'rice','demo':False})
        self.assertEqual(r.get_json()['status'],'user_imported')
        self.assertEqual(r.get_json()['series'][0]['value'],2300)
        sample=(m.DATA/'Market Price REAL TEMPLATE.csv').read_bytes()
        r=self.client.post('/api/import',data={'kind':'market','confirm':'yes','file':(io.BytesIO(sample),'synthetic.csv')},headers=self.h)
        self.assertEqual(r.status_code,400)
        for k in ['demand','production']:
            r=self.post('/api/analytics',{'kind':k,'state':'Andhra Pradesh','crop':'rice','demo':True})
            self.assertEqual(r.status_code,200);self.assertTrue(r.get_json()['series'])
    def test_07_weather_mock(self):
        history=pd.DataFrame({'date':pd.date_range('2023-01-01','2025-12-31').strftime('%Y-%m-%d')})
        forecast=pd.DataFrame({'date':['2026-01-01','2026-01-02']})
        for d,vs,status in [(history,20,'weather_reanalysis'),(forecast,30,'weather_forecast')]:
            for col in ['temperature_mean_c','temperature_max_c','temperature_min_c','humidity_mean_pct','rainfall_mm']:d[col]=vs
            d['data_status']=status
        with patch('services.get_weather',side_effect=lambda lat,lon,historical=False,**kw:history.copy() if historical else forecast.copy()):
            r=self.post('/api/weather',{'latitude':16.3,'longitude':80.4})
            self.assertEqual(r.status_code,200,r.get_json());self.assertEqual(r.get_json()['status'],'live');self.assertEqual(len(r.get_json()['history_summary']),12)
        with patch('services.get_weather',side_effect=RuntimeError):
            r=self.post('/api/weather',{'latitude':16.4,'longitude':80.5})
            self.assertEqual(r.get_json()['status'],'unavailable')
    def test_08_mandi_mock(self):
        with patch.dict(os.environ,{'DATA_GOV_IN_API_KEY':''}):
            self.assertEqual(self.post('/api/market',{'state':'Andhra Pradesh','crop':'rice'}).get_json()['status'],'not_configured')
        response=Mock();response.json.return_value={'records':[{'state':'Andhra Pradesh','commodity':'Rice','market':'Test','modal_price':'2500'}]};response.raise_for_status.return_value=None
        with patch.dict(os.environ,{'DATA_GOV_IN_API_KEY':'TEST-NOT-REAL'}),patch('services.requests.get',return_value=response):
            r=self.post('/api/market',{'state':'Andhra Pradesh','crop':'rice'});self.assertEqual(r.get_json()['status'],'live')
            self.assertEqual(r.get_json()['rows'][0]['modal_price_inr_per_quintal'],'2500')
    def test_09_required_schema(self):
        self.assertEqual(self.client.get('/api/template/demand').status_code,200)
        self.assertEqual(self.client.get('/api/template/bad').status_code,400)
if __name__=='__main__':unittest.main(verbosity=2)
