import io
import os
import unittest
import uuid
from unittest.mock import patch
from datetime import date, timedelta
from price_imports import parse_file,ImportInvalid
from server import app,connect
from setup_production import initialize

class ParserTests(unittest.TestCase):
    def test_csv_units_dates_and_aliases(self):
        rows=parse_file('report.csv',b'commodity,market,arrival_date,modal_price,variety\nWheat,Azadpur,01/01/2025,2500,Other\n','quintal')
        self.assertEqual(rows[0]['price'],25)
        self.assertEqual(rows[0]['date'],'2025-01-01')

    def test_invalid_and_duplicate_rows_rejected(self):
        header='crop,market,date,price\n'
        for row in ['Wheat,Azadpur,2025-01-01,NaN','Wheat,Azadpur,2025-01-01,-1','Unknown,Azadpur,2025-01-01,25',f'Wheat,Azadpur,{date.today()+timedelta(days=1)},25','Wheat,Azadpur,2025-02-30,25']:
            with self.subTest(row=row),self.assertRaises(ImportInvalid):parse_file('r.csv',(header+row).encode(),'kg')
        with self.assertRaises(ImportInvalid):parse_file('r.csv',(header+'Wheat,Azadpur,2025-01-01,25\n'*2).encode(),'kg')
        with self.assertRaises(ImportInvalid):parse_file('r.csv',b'crop,market,date,price_per_kg\nWheat,A,2025-01-01,25','quintal')

    def test_xlsx_dates_and_formulas(self):
        from openpyxl import Workbook
        from datetime import datetime
        book=Workbook();sheet=book.active
        sheet.append(['crop','market','date','price']);sheet.append(['Wheat','Azadpur',datetime(2025,1,1),25])
        buffer=io.BytesIO();book.save(buffer)
        self.assertEqual(parse_file('r.xlsx',buffer.getvalue(),'kg')[0]['price'],25)
        sheet['D2']='=10+15';buffer=io.BytesIO();book.save(buffer)
        with self.assertRaises(ImportInvalid):parse_file('r.xlsx',buffer.getvalue(),'kg')
        with self.assertRaises(ImportInvalid):parse_file('r.xlsx',b'not a workbook','kg')

class ImportEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn=connect();initialize(conn);conn.close()
    def setUp(self):
        self.mode=patch.dict(os.environ,{'PRICE_MODE':'uploaded'});self.mode.start()
        self.client=app.test_client();self.email='upload-'+uuid.uuid4().hex+'@example.invalid'
        result=self.client.post('/signup',json={'name':'Import verification','email':self.email,'password':'test-password123'})
        self.user_id=result.json['user_id']
        self.client.post('/login',json={'email':self.email,'password':'test-password123'})
    def tearDown(self):
        conn=connect()
        with conn.cursor() as cur:
            cur.execute('DELETE FROM user_state WHERE user_id=%s',(self.user_id,))
            cur.execute('DELETE FROM users WHERE id=%s AND email=%s',(self.user_id,self.email))
        conn.commit();conn.close();self.mode.stop()
    def upload(self,content):
        return self.client.post('/price-imports',data={'unit':'quintal','file':(io.BytesIO(content),'verification.csv')},content_type='multipart/form-data')
    def test_upload_persistence_units_private_access_and_upsert(self):
        content=b'crop,market,date,price\nWheat,Azadpur,2025-01-01,2500\nWheat,Azadpur,2025-01-02,2600\n'
        for _ in range(2):self.assertEqual(self.upload(content).status_code,201)
        records=self.client.get('/price-imports?crop=Wheat').json['records']
        self.assertEqual(len(records),2);self.assertEqual(records[-1]['price'],26)
        known=self.client.get('/prices?crop=Wheat').json
        self.assertEqual(known[-1]['market'],'Azadpur Mandi')
        anonymous=app.test_client()
        self.assertEqual(anonymous.get('/price-imports').status_code,401)
        self.assertEqual(anonymous.post('/price-imports').status_code,401)
        with anonymous.session_transaction() as session:session['user']={'id':-999}
        self.assertEqual(anonymous.get('/price-imports').json['records'],[])
        self.client.post('/logout');self.client.post('/login',json={'email':self.email,'password':'test-password123'})
        self.assertEqual(len(self.client.get('/price-imports').json['records']),2)
    def test_invalid_file_is_atomic(self):
        self.assertEqual(self.upload(b'crop,market,date,price\nWheat,Azadpur,2025-01-01,2500\nWheat,Azadpur,2025-01-02,NaN').status_code,400)
        self.assertEqual(self.client.get('/price-imports').json['records'],[])

if __name__=='__main__':unittest.main()
