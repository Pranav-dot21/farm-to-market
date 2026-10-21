"""Latest OGD mandi reports. No synthetic fallback or forecasts."""
import math
import os
import time
from datetime import datetime, date
import requests

class PriceFeedError(Exception):
    pass

def live_mode():
    return os.getenv('PRICE_MODE', 'live' if os.getenv('VERCEL') == '1' else 'sample') == 'live'

ALIASES = {'Rice (Basmati)': 'Rice', 'Rice (Common)': 'Rice', 'Bengal Gram (Chana)': 'Bengal Gram(Gram)(Whole)', 'Red Gram (Tur)': 'Arhar (Tur/Red Gram)(Whole)', 'Green Gram (Moong)': 'Green Gram (Moong)(Whole)', 'Black Gram (Urad)': 'Black Gram (Urd Beans)(Whole)', 'Lentil (Masur)': 'Lentil (Masur)(Whole)', 'Okra': 'Bhindi(Ladies Finger)', 'Sesame': 'Sesamum(Sesame,Gingelly,Til)', 'Black Pepper': 'Black pepper'}
# Match only named markets, never a nearby city's price.
MARKETS = {'Azadpur Mandi': {'azadpur'}, 'Vashi Market': {'vashi'}, 'Koyambedu Market': {'koyambedu'}, 'Yeshwanthpur': {'yeshwanthpur'}, 'Bowenpally': {'bowenpally'}, 'Ghazipur': {'ghazipur'}, 'Gultekdi': {'gultekdi'}, 'Keshopur': {'keshopur'}, 'Manikpool': {'manikpool'}}
_cache = {}

def normalize(record, crop):
    try:
        day = datetime.strptime(record['arrival_date'], '%d/%m/%Y').date()
        modal = float(record['modal_price'])
        minimum, maximum = float(record['min_price']), float(record['max_price'])
        if day > date.today() or not all(math.isfinite(v) and v > 0 for v in (modal, minimum, maximum)) or not minimum <= modal <= maximum:
            return None
        variety = str(record.get('variety', ''))
        if crop == 'Rice (Basmati)' and 'basmati' not in variety.lower():
            return None
        if crop == 'Rice (Common)' and 'basmati' in variety.lower():
            return None
        return dict(date=day.isoformat(),price=modal / 100,minPrice=minimum / 100,maxPrice=maximum / 100,is_predicted=False,crop=crop,market=str(record['market']),state=str(record['state']),district=str(record['district']),variety=variety,source='data.gov.in',stale=(date.today()-day).days > 7)
    except (KeyError, ValueError, TypeError):
        return None

def national_prices(crop):
    key = os.getenv('DATA_GOV_API_KEY')
    if not key:
        raise PriceFeedError('Live mandi prices need DATA_GOV_API_KEY in the server configuration.')
    if not crop or len(crop) > 80:
        raise PriceFeedError('Select a crop to load reported prices.')
    if crop in _cache and time.monotonic() - _cache[crop][0] < 600:
        return _cache[crop][1]
    try:
        response = requests.get('https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070',params={'api-key':key,'format':'json','limit':1000,'offset':0,'filters[commodity]':ALIASES.get(crop,crop),'sort[arrival_date]':'desc'},timeout=15)
        response.raise_for_status()
        payload = response.json()
        records = payload.get('records')
        if not isinstance(records, list):
            raise PriceFeedError('The official price feed did not return valid records. Check the API key.')
        rows = [row for record in records if (row := normalize(record, crop)) is not None]
        result = dict(records=sorted(rows,key=lambda r:(r['date'],r['state'],r['market']),reverse=True),source='data.gov.in / AGMARKNET',unit='INR/kg (reported INR/quintal divided by 100)',total=int(payload.get('total',len(records))),limit=1000,fetchedAt=datetime.now().isoformat(),latestDate=max((r['date'] for r in rows),default=None))
        _cache[crop] = (time.monotonic(), result)
        return result
    except (requests.RequestException, ValueError, TypeError):
        # Never expose the upstream URL: it contains the API key.
        raise PriceFeedError('The official mandi-price service is unavailable. Please retry.') from None

def reported_prices(crop, market=None):
    rows = national_prices(crop)['records']
    result = {}
    for row in rows:
        match = next((name for name,aliases in MARKETS.items() if row['market'].strip().lower() in aliases), None)
        if not match or (market and match.lower() != market.lower()):
            continue
        # Multiple varieties have distinct prices; choose the first reported variety explicitly.
        identity = (match, row['date'])
        if identity not in result:
            result[identity] = {**row, 'market':match}
    return sorted(result.values(),key=lambda r:(r['date'],r['market']))
