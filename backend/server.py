"""Local application server with authenticated, persistent dashboard features."""
import json
import os
import re
import secrets
from pathlib import Path
from functools import wraps
from datetime import date, datetime, timezone
import requests
from flask import Flask, jsonify, request, session, Response
from werkzeug.security import generate_password_hash, check_password_hash
from psycopg2.extras import Json
from dotenv import load_dotenv
from db import get_db_connection

load_dotenv(Path(__file__).with_name('.env'))
app = Flask(__name__)
production = os.getenv('VERCEL') == '1' or os.getenv('APP_ENV') == 'production'
app.secret_key = os.getenv('SESSION_SECRET')
if not app.secret_key:
    if production:
        raise RuntimeError('Configure SESSION_SECRET before deployment')
    secret_file = Path(__file__).with_name('.session-secret')
    if not secret_file.exists():
        secret_file.write_text(secrets.token_hex(32))
    app.secret_key = secret_file.read_text().strip()
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=production, MAX_CONTENT_LENGTH=1024*1024)
from live_prices import live_mode, reported_prices, national_prices, PriceFeedError

@app.errorhandler(PriceFeedError)
def price_feed_failed(error):
    return jsonify(error=str(error)), 503

class DatabaseUnavailable(Exception):
    pass

@app.errorhandler(DatabaseUnavailable)
def database_unavailable(error):
    return jsonify(error="The account database is unavailable. Please try again later.", errorCode="databaseUnavailable"), 503

_schema_ready = False

def connect():
    global _schema_ready
    conn = get_db_connection()
    if conn is None:
        raise DatabaseUnavailable('Database unavailable')
    if production and not _schema_ready:
        from setup_production import initialize
        try:
            initialize(conn)
            _schema_ready = True
        except Exception:
            conn.close()
            raise
    return conn

@app.errorhandler(Exception)
def failed(error):
    from werkzeug.exceptions import HTTPException
    if isinstance(error, HTTPException):
        return jsonify(error=error.description), error.code
    app.logger.exception('Request failed')
    return jsonify(error='The request could not be completed. Please try again.'), 500

def authenticated(func):
    @wraps(func)
    def wrapped(*args, **kwargs):
        if not session.get('user'):
            return jsonify(error='Please log in.'), 401
        return func(*args, **kwargs)
    return wrapped

def empty_state():
    return dict(farmData=None, confirmedMarkets=[], notifications=[], dismissedNotifications=[], preferences={'price':True,'weather':True,'profit':True,'demand':True}, satelliteEnabled=False)

def read_state(user_id):
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT data FROM user_state WHERE user_id=%s', (user_id,))
            row = cur.fetchone()
        return {**empty_state(), **(row[0] if row else {})}
    finally:
        conn.close()

def write_state(user_id, state):
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute('INSERT INTO user_state(user_id,data) VALUES(%s,%s) ON CONFLICT(user_id) DO UPDATE SET data=EXCLUDED.data', (user_id,Json(state)))
        conn.commit()
    finally:
        conn.close()

@app.get('/')
def health():
    conn = connect()
    conn.close()
    return jsonify(message='Backend and PostgreSQL are running',priceSource='Dated official reports and private uploads' if os.getenv('PRICE_MODE')=='uploaded' else 'data.gov.in' if live_mode() else 'Sample seeded market data')

@app.post('/signup')
def signup():
    data = request.get_json(silent=True) or {}
    name,email,password = (str(data.get(k,'')).strip() for k in ('name','email','password'))
    if not name or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(password)<8:
        return jsonify(error='Enter a name, valid email and password of at least 8 characters.'),400
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT id FROM users WHERE email=%s',(email.lower(),))
            if cur.fetchone():
                return jsonify(error='Email already registered'),409
            cur.execute('INSERT INTO users(name,email,phone,password_hash) VALUES(%s,%s,%s,%s) RETURNING id',(name,email.lower(),str(data.get('phone','')),generate_password_hash(password)))
            user_id = cur.fetchone()[0]
        conn.commit()
        return jsonify(message='Account created',user_id=user_id),201
    finally:
        conn.close()

@app.post('/login')
def login():
    data = request.get_json(silent=True) or {}
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT id,name,email,password_hash FROM users WHERE email=%s',(str(data.get('email','')).strip().lower(),))
            user = cur.fetchone()
        if not user or not check_password_hash(user[3],str(data.get('password',''))):
            return jsonify(error='Invalid email or password'),401
        session.clear()
        session['user'] = dict(id=user[0],name=user[1],email=user[2])
        return jsonify(message='Login successful',user=session['user'])
    finally:
        conn.close()

@app.get('/session')
def current_session():
    return jsonify(user=session.get('user'))

@app.post('/logout')
def logout():
    session.clear()
    return jsonify(message='Logged out')

@app.route('/state',methods=['GET','PUT'])
@authenticated
def user_state():
    user_id = session['user']['id']
    state = read_state(user_id)
    if request.method=='GET':
        return jsonify(state)
    data = request.get_json(silent=True) or {}
    if 'farmData' in data:
        farm = data['farmData']
        if farm is not None:
            try:
                qty = float(farm['quantity'])
                date.fromisoformat(farm['harvestDate'])
                assert 0<qty<1e9 and farm['crop'] and str(farm['location']).strip()
                assert 0 <= float(farm.get('productionCost',0)) < 1e9
                farm['quantity'] = qty
                farm['productionCost'] = float(farm.get('productionCost',0))
                coords = farm.get('coordinates')
                if coords:
                    assert -90<=float(coords['lat'])<=90 and -180<=float(coords['lng'])<=180
            except (KeyError,ValueError,TypeError,AssertionError):
                return jsonify(error='Enter a crop, positive quantity, harvest date and valid location.'),400
        state['farmData'] = farm
    for key in ('notifications','dismissedNotifications','preferences','satelliteEnabled'):
        if key in data:
            if key in ('notifications','dismissedNotifications') and (not isinstance(data[key],list) or len(data[key])>500):
                return jsonify(error='Invalid notifications'),400
            if key=='preferences' and (not isinstance(data[key],dict) or any(not isinstance(v,bool) for v in data[key].values())):
                return jsonify(error='Invalid preferences'),400
            if key=='satelliteEnabled' and not isinstance(data[key],bool):
                return jsonify(error='Invalid setting'),400
            state[key] = data[key]
    write_state(user_id,state)
    return jsonify(state)

@app.get('/crops')
def crops():
    conn=connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT id,name FROM crops ORDER BY name')
            return jsonify([dict(id=r[0],name=r[1]) for r in cur.fetchall()])
    finally:
        conn.close()

@app.get('/markets')
def markets():
    conn=connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT id,name,location,lat,lng,spoilage_risk FROM markets ORDER BY id')
            result=[dict(id=r[0],name=r[1],location=r[2],coordinates=dict(lat=r[3],lng=r[4]),spoilageRisk=r[5]) for r in cur.fetchall()]
            if os.getenv('PRICE_MODE')=='uploaded':
                from published_prices import markets as published_markets
                result+=published_markets()
            return jsonify(result)
    finally:
        conn.close()

def price_rows(crop=None,market=None):
    if os.getenv('PRICE_MODE')=='uploaded':
        from published_prices import prices as published_prices
        return published_prices(connect,crop,market)
    if live_mode():
        return reported_prices(crop, market)
    conn=connect()
    try:
        with conn.cursor() as cur:
            query='SELECT mp.date,mp.price_per_kg,mp.is_predicted,c.name,m.name FROM market_prices mp JOIN crops c ON c.id=mp.crop_id JOIN markets m ON m.id=mp.market_id WHERE TRUE'
            args=[]
            for value,column in ((crop,'c.name'),(market,'m.name')):
                if value:
                    query+=f' AND {column} ILIKE %s'
                    args.append(value)
            cur.execute(query+' ORDER BY mp.date,m.name',args)
            return [dict(date=r[0].isoformat(),price=float(r[1]),is_predicted=r[2],crop=r[3],market=r[4]) for r in cur.fetchall()]
    finally:
        conn.close()

@app.get('/live-prices')
def live_price_reports():
    return jsonify(national_prices(request.args.get('crop')))

@app.get('/prices')
def prices():
    return jsonify(price_rows(request.args.get('crop'),request.args.get('market')))

@app.get('/price-reports')
def price_reports():
    from published_prices import combined_reports, DATA
    return jsonify(records=combined_reports(connect,request.args.get('crop')),source=DATA['source'],sourceUrl=DATA['sourceUrl'],retrievedDate=DATA['retrievedDate'])

def csv_response(filename, rows):
    import csv
    import io
    output=io.StringIO()
    writer=csv.writer(output)
    for row in rows:
        writer.writerow(["'"+value if isinstance(value,str) and value.startswith(('=','+','-','@')) else value for value in row])
    return Response('\ufeff'+output.getvalue(),content_type='text/csv; charset=utf-8',headers={'Content-Disposition':f'attachment; filename="{filename}"'})

@app.get('/export/prices')
def export_prices():
    rows=price_rows(request.args.get('crop'),request.args.get('market'))
    return csv_response('market-prices.csv', [['Crop','Market','Date','Price (INR/kg)','Simulated forecast']]+[[p['crop'],p['market'],p['date'],p['price'],p['is_predicted']] for p in rows])

@app.get('/export/plans')
@authenticated
def export_plans():
    plans=read_state(session['user']['id'])['confirmedMarkets']
    return csv_response('market-plans.csv', [['Market','Crop','Quantity (kg)','Estimated revenue','Recorded costs','Estimated net']]+[[p['name'],p['crop'],p['quantity'],p['estimatedProfit'],p['transportCost']+p.get('productionCost',0),p['finalProfit']] for p in plans])

@app.post('/sales')
@authenticated
def sale():
    data=request.get_json(silent=True) or {}
    state=read_state(session['user']['id'])
    farm=state['farmData']
    if not farm:
        return jsonify(error='Save your farm profile first.'),400
    version=json.dumps(farm,sort_keys=True)
    if any(s.get('farmVersion')==version for s in state['confirmedMarkets']):
        return jsonify(error='This harvest is already recorded. Update your farm profile for a new harvest.'),409
    conn=connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT name,location FROM markets WHERE id=%s',(data.get('marketId'),))
            market=cur.fetchone()
        if not market and os.getenv('PRICE_MODE')=='uploaded':
            from published_prices import markets as published_markets
            found=next((m for m in published_markets() if m['id']==data.get('marketId')),None)
            if found:market=(found['name'],found['location'])
        if not market:
            return jsonify(error='Select a valid market'),400
        rows=[r for r in price_rows(farm['crop'],market[0]) if not r['is_predicted']]
        if not rows:
            return jsonify(error='No price available for this crop'),400
        try:
            cost=float(data.get('transportCost',0)) if data.get('withTransport') else 0
            assert 0<=cost<1e8 and (not data.get('withTransport') or str(data.get('transportStart','')).strip())
        except (ValueError,TypeError,AssertionError):
            return jsonify(error='Enter a pickup location and valid transport estimate.'),400
        record=dict(id=secrets.token_hex(8),name=market[0],location=market[1],crop=farm['crop'],quantity=farm['quantity'],currentPrice=rows[-1]['price'],estimatedProfit=rows[-1]['price']*farm['quantity'],transportCost=cost,withTransport=bool(data.get('withTransport')),transportStart=data.get('transportStart'),confirmedDate=datetime.now(timezone.utc).isoformat(),farmVersion=version)
        record['productionCost'] = farm.get('productionCost',0)
        record['finalProfit']=record['estimatedProfit']-cost-record['productionCost']
        state['confirmedMarkets'].append(record)
        if state['preferences'].get('profit',True):
            state['notifications'].append(dict(id=secrets.token_hex(8),type='profit',title='Market plan saved',message=f"{farm['crop']} · {market[0]} · ₹{record['finalProfit']:,.2f}",timestamp=record['confirmedDate'],priority='low'))
        write_state(session['user']['id'],state)
        return jsonify(state),201
    finally:
        conn.close()

@app.get('/geocode')
def geocode():
    query=request.args.get('q','').strip()
    if len(query)<2:
        return jsonify(error='Enter a city or village'),400
    try:
        response=requests.get('https://geocoding-api.open-meteo.com/v1/search',params=dict(name=query,count=6,language='en',format='json'),timeout=12)
        response.raise_for_status()
        return jsonify(response.json().get('results',[]))
    except requests.RequestException:
        return jsonify(error='Location search unavailable. Use GPS or coordinates.'),502

@app.get('/weather')
def weather():
    try:
        lat,lng=float(request.args['lat']),float(request.args['lng'])
        assert -90<=lat<=90 and -180<=lng<=180
    except (KeyError,ValueError,AssertionError):
        return jsonify(error='Valid latitude and longitude required'),400
    try:
        response=requests.get('https://api.open-meteo.com/v1/forecast',params=dict(latitude=lat,longitude=lng,current='temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m',daily='temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,weather_code,wind_speed_10m_max',timezone='auto',forecast_days=6),timeout=15)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException:
        return jsonify(error='Weather service unavailable. Try again.'),502

@app.get('/capabilities')
def capabilities():
    return jsonify(ai=bool(os.getenv('AZURE_OPENAI_API_KEY') and os.getenv('AZURE_OPENAI_ENDPOINT') and os.getenv('AZURE_OPENAI_DEPLOYMENT')),speech=bool(os.getenv('AZURE_SPEECH_KEY') and os.getenv('AZURE_SPEECH_REGION')),priceSource='uploaded' if os.getenv('PRICE_MODE')=='uploaded' else 'live' if live_mode() else 'sample', pricesConfigured=bool(os.getenv('DATA_GOV_API_KEY')))

@app.get('/api/ai/speech-token')
@authenticated
def speech_token():
    key,region=os.getenv('AZURE_SPEECH_KEY'),os.getenv('AZURE_SPEECH_REGION')
    if not key or not region:
        return jsonify(error='Azure speech is not configured. Use browser voice input in a supported browser.'),503
    response=requests.post(f'https://{region}.api.cognitive.microsoft.com/sts/v1.0/issueToken',headers={'Ocp-Apim-Subscription-Key':key},timeout=12)
    if not response.ok:
        return jsonify(error='Speech authorization failed'),502
    return jsonify(token=response.text,region=region)

@app.post('/api/ai/chat')
@authenticated
def assistant():
    data=request.get_json(silent=True) or {}
    message=str(data.get('message','')).strip()
    if not message or len(message)>4000:
        return jsonify(error='Enter a message of up to 4000 characters'),400
    state=read_state(session['user']['id'])
    farm=state['farmData']
    requested_crop=(farm or {}).get('crop','Wheat')
    lower=message.lower()
    conn=connect()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT name FROM crops ORDER BY length(name) DESC')
            names=[r[0] for r in cur.fetchall()]
            requested_crop=next((name for name in names if name.lower() in lower),requested_crop)
            if re.search(r'\brice\b',lower) and not any(name.lower() in lower for name in names if name.startswith('Rice')):
                requested_crop='Rice (Common)'
            cur.execute('SELECT name,location FROM markets ORDER BY id')
            selected_markets=[r[0] for r in cur.fetchall() if r[0].lower() in lower or r[1].lower() in lower]
    finally:
        conn.close()
    wants_prices=any(k in lower for k in ('price','market','sell','कीमत','बाजार','விலை','சந்தை','ధర','మార్కెట్','ಬೆಲೆ','വില'))
    cloud_ready=bool(os.getenv('AZURE_OPENAI_API_KEY') and os.getenv('AZURE_OPENAI_ENDPOINT') and os.getenv('AZURE_OPENAI_DEPLOYMENT'))
    rows=price_rows(requested_crop) if wants_prices or cloud_ready else []
    if selected_markets:
        rows=[r for r in rows if r['market'] in selected_markets]
    history=[r for r in rows if not r['is_predicted']]
    latest_date=max((r['date'] for r in history),default='')
    latest=sorted([r for r in history if r['date']==latest_date],key=lambda r:r['price'],reverse=True)
    if os.getenv('AZURE_OPENAI_API_KEY') and os.getenv('AZURE_OPENAI_ENDPOINT') and os.getenv('AZURE_OPENAI_DEPLOYMENT'):
        try:
            from openai import AzureOpenAI
            client=AzureOpenAI(api_key=os.environ['AZURE_OPENAI_API_KEY'],azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],api_version=os.getenv('AZURE_OPENAI_API_VERSION','2024-10-21'),timeout=25,max_retries=0)
            result=client.chat.completions.create(model=os.environ['AZURE_OPENAI_DEPLOYMENT'],messages=[dict(role='system',content=f"Agricultural assistant. Reply in {data.get('language','en')}. Market source: {'Private user-uploaded reports; check dates; no forecasts' if os.getenv('PRICE_MODE')=='uploaded' else 'data.gov.in daily reports; check arrival dates; no forecasts' if live_mode() else 'SAMPLE simulated data'}. Do not claim to book transport or update records. Farm: {json.dumps(farm)}. Latest prices: {json.dumps(latest)}. Direct updates to Farm Data."),dict(role='user',content=message)])
            return jsonify(response=result.choices[0].message.content,mode='azure')
        except Exception:
            return jsonify(error='Azure AI could not respond. Check credentials and deployment.'),502
    if any(k in lower for k in ('price','market','sell','कीमत','बाजार','விலை','சந்தை','ధర','మార్కెట్','ಬೆಲೆ','വില')):
        return jsonify(mode='local',kind='prices',prices=latest[:3],crop=requested_crop,source='uploaded' if os.getenv('PRICE_MODE')=='uploaded' else 'live' if live_mode() else 'sample')
    if any(k in lower for k in ('weather','rain','मौसम','வானிலை','వాతావరణ','ಹವಾಮಾನ','കാലാവസ്ഥ')):
        return jsonify(mode='local',kind='weather')
    if any(k in lower for k in ('farm','harvest','location','update','खेत','பண்ணை','వ్యవసాయ','ಕೃಷಿ','ഫാം')):
        return jsonify(mode='local',kind='farm',farm=farm)
    return jsonify(mode='local',kind='help')

from price_imports import register_imports
register_imports(app,connect,authenticated)

if __name__=='__main__':
    app.run(host='127.0.0.1',port=int(os.getenv('PORT','5001')))
