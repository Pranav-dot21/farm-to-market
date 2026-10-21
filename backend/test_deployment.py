import os
import unittest
from unittest.mock import patch, Mock
from live_prices import normalize, national_prices, PriceFeedError, _cache

class DeploymentTests(unittest.TestCase):
    def test_prices_convert_quintal_and_reject_invalid_values(self):
        row = dict(arrival_date='01/01/2025',modal_price='2500',min_price='2400',max_price='2600',market='Azadpur',state='Delhi',district='Delhi',variety='Other')
        self.assertEqual(normalize(row,'Wheat')['price'],25)
        self.assertTrue(normalize(row,'Wheat')['stale'])
        self.assertIsNone(normalize({**row,'modal_price':'NaN'},'Wheat'))
        self.assertIsNone(normalize({**row,'modal_price':'3000'},'Wheat'))
        self.assertIsNone(normalize(row,'Rice (Basmati)'))

    def test_missing_key_never_returns_demo_prices(self):
        with patch.dict(os.environ,{'DATA_GOV_API_KEY':''}):
            with self.assertRaises(PriceFeedError):
                national_prices('Wheat')

    def test_key_is_not_exposed_on_service_errors(self):
        import requests
        with patch.dict(os.environ,{'DATA_GOV_API_KEY':'private-test-key'}), patch('live_prices.requests.get',side_effect=requests.RequestException('private-test-key')):
            _cache.clear()
            with self.assertRaises(PriceFeedError) as error:
                national_prices('Wheat')
            self.assertNotIn('private-test-key',str(error.exception))

    def test_weather_chat_does_not_require_price_feed(self):
        from server import app
        client=app.test_client()
        with client.session_transaction() as session:
            session['user']={'id':1}
        cursor=Mock()
        cursor.__enter__=Mock(return_value=cursor)
        cursor.__exit__=Mock(return_value=False)
        cursor.fetchall.return_value=[]
        connection=Mock()
        connection.cursor.return_value=cursor
        with patch('server.read_state',return_value={'farmData':None}), patch('server.connect',return_value=connection), patch('server.price_rows',side_effect=AssertionError('Should not fetch prices')), patch.dict(os.environ,{'AZURE_OPENAI_API_KEY':''}):
            response=client.post('/api/ai/chat',json={'message':'weather','language':'en'})
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json['kind'],'weather')

    def test_login_explains_missing_database(self):
        from server import app
        with patch('server.get_db_connection',return_value=None):
            response=app.test_client().post('/login',json={'email':'test@example.com','password':'test-password'})
        self.assertEqual(response.status_code,503)
        self.assertEqual(response.json['errorCode'],'databaseUnavailable')

    def test_same_origin_api_routes(self):
        from api.index import app
        client=app.test_client()
        self.assertEqual(client.get('/api/capabilities').status_code,200)
        self.assertEqual(client.get('/api/weather?lat=NaN&lng=0').status_code,400)
        self.assertEqual(client.post('/api/ai/chat',json={'message':'hello'}).status_code,401)
        self.assertEqual(client.get('/api/not-a-route').status_code,404)

if __name__ == '__main__':
    unittest.main()
