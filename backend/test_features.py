"""Integration tests use disposable users, never change existing farm profiles."""
import os
import unittest
import uuid
from unittest.mock import patch, Mock
from server import app, connect

class Features(unittest.TestCase):
    def setUp(self):
        # Existing pricing fixtures deliberately exercise sample mode; uploads have their own suite.
        self.mode=patch.dict(os.environ,{'PRICE_MODE':'sample'});self.mode.start();self.addCleanup(self.mode.stop)
        self.client=app.test_client()
        self.email=f'qa-{uuid.uuid4().hex}@example.com'
        result=self.client.post('/signup',json=dict(name='Feature QA',email=self.email,password='TestPassword123',phone=''))
        self.assertEqual(result.status_code,201)
        self.user_id=result.json['user_id']
        self.assertEqual(self.client.post('/login',json=dict(email=self.email,password='TestPassword123')).status_code,200)
        self.farm=dict(crop='Wheat',quantity=125,harvestDate='2026-10-03',location='दिल्ली · தமிழ் · తెలుగు · ಕನ್ನಡ · മലയാളം',storage='Dry storage',productionCost=1500,coordinates=dict(lat=28.61,lng=77.20))

    def tearDown(self):
        conn=connect()
        try:
            with conn.cursor() as cur:
                cur.execute('DELETE FROM user_state WHERE user_id=%s',(self.user_id,))
                cur.execute('DELETE FROM users WHERE id=%s AND email=%s',(self.user_id,self.email))
            conn.commit()
        finally:
            conn.close()

    def test_authentication_and_user_isolation(self):
        self.client.put('/state',json={'farmData':self.farm})
        anonymous=app.test_client()
        self.assertEqual(anonymous.get('/state').status_code,401)
        self.assertEqual(anonymous.post('/api/ai/chat',json={'message':'prices'}).status_code,401)
        with anonymous.session_transaction() as s:
            s['user']={'id':-999,'name':'Other'}
        self.assertIsNone(anonymous.get('/state').json['farmData'])
        self.client.post('/logout')
        self.assertIsNone(self.client.get('/session').json['user'])
        self.assertEqual(self.client.post('/login',json={'email':self.email,'password':'wrong'}).status_code,401)

    def test_profile_validation_and_persistence(self):
        for invalid in ({**self.farm,'quantity':0},{**self.farm,'coordinates':{'lat':91,'lng':0}},{**self.farm,'harvestDate':'invalid'},{**self.farm,'productionCost':-1}):
            self.assertEqual(self.client.put('/state',json={'farmData':invalid}).status_code,400)
        self.assertEqual(self.client.put('/state',json={'farmData':self.farm}).status_code,200)
        self.client.post('/logout')
        self.client.post('/login',json={'email':self.email,'password':'TestPassword123'})
        self.assertEqual(self.client.get('/state').json['farmData'],self.farm)

    def test_market_plan_calculation_and_duplicate(self):
        self.client.put('/state',json={'farmData':self.farm})
        market=self.client.get('/markets').json[0]
        payload=dict(marketId=market['id'],withTransport=True,transportStart='Delhi QA',transportCost=300)
        result=self.client.post('/sales',json=payload)
        self.assertEqual(result.status_code,201)
        sale=result.json['confirmedMarkets'][0]
        self.assertAlmostEqual(sale['estimatedProfit'],sale['currentPrice']*125)
        self.assertAlmostEqual(sale['finalProfit'],sale['estimatedProfit']-300-1500)
        self.assertEqual(self.client.post('/sales',json=payload).status_code,409)
        # Client cannot manufacture sales through state updates.
        self.client.put('/state',json={'confirmedMarkets':[]})
        self.assertEqual(len(self.client.get('/state').json['confirmedMarkets']),1)
        export=self.client.get('/export/plans')
        self.assertEqual(export.status_code,200)
        self.assertIn('attachment',export.headers['Content-Disposition'])
        self.assertIn(market['name'],export.data.decode('utf-8-sig'))

    def test_notifications_preferences_and_dismissal_persist(self):
        notification=dict(id='qa-one',type='price',message='QA',timestamp='2026-10-03T00:00:00Z')
        self.client.put('/state',json={'notifications':[notification]})
        self.client.put('/state',json={'notifications':[],'dismissedNotifications':['qa-one'],'preferences':{'price':False}})
        saved=self.client.get('/state').json
        self.assertEqual(saved['dismissedNotifications'],['qa-one'])
        self.assertFalse(saved['preferences']['price'])
        self.assertEqual(saved['notifications'],[])

    def test_assistant_reads_saved_crop_and_does_not_change_profile(self):
        self.client.put('/state',json={'farmData':self.farm})
        with patch.dict('os.environ',{'AZURE_OPENAI_API_KEY':'','AZURE_OPENAI_ENDPOINT':''}):
            result=self.client.post('/api/ai/chat',json={'message':'Show prices','language':'hi','user_id':1})
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json['mode'],'local')
        self.assertEqual(result.json['crop'],'Wheat')
        self.assertTrue(result.json['prices'])
        self.assertEqual(self.client.get('/state').json['farmData'],self.farm)

    def test_weather_and_geocode_service_failures(self):
        self.assertEqual(self.client.get('/weather?lat=91&lng=0').status_code,400)
        response=Mock();response.json.return_value={'current':{'temperature_2m':28},'daily':{}};response.raise_for_status.return_value=None
        with patch('server.requests.get',return_value=response):
            result=self.client.get('/weather?lat=28.61&lng=77.2')
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json['current']['temperature_2m'],28)
        import requests
        with patch('server.requests.get',side_effect=requests.Timeout):
            self.assertEqual(self.client.get('/weather?lat=28&lng=77').status_code,502)
            self.assertEqual(self.client.get('/geocode?q=Delhi').status_code,502)

if __name__=='__main__':
    unittest.main()
