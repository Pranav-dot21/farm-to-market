"""Private, validated farmer-uploaded price reports. No API key required."""
import csv
import io
import math
import re
import zipfile
from datetime import datetime, date, timezone, timedelta
from pathlib import Path
from flask import request, session, jsonify
from werkzeug.utils import secure_filename
from live_prices import ALIASES, MARKETS
import json

MAX_ROWS = 2000

def india_today():
    return datetime.now(timezone(timedelta(hours=5,minutes=30))).date()
SCHEMA = """CREATE TABLE IF NOT EXISTS imported_prices (
 user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
 crop TEXT NOT NULL, market TEXT NOT NULL, state TEXT NOT NULL, district TEXT NOT NULL,
 variety TEXT NOT NULL, report_date DATE NOT NULL, price DOUBLE PRECISION NOT NULL,
 source_file TEXT NOT NULL, uploaded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(user_id,crop,market,state,district,variety,report_date)
);"""

class ImportInvalid(ValueError):
    pass

def parse_file(filename, content, unit):
    if unit not in ('kg','quintal'):
        raise ImportInvalid('Choose INR/kg or INR/quintal.')
    if not content or len(content) > 900*1024:
        raise ImportInvalid('Choose a file smaller than 900 KB.')
    extension = Path(filename).suffix.lower()
    try:
        if extension in ('.csv','.tsv'):
            text = content.decode('utf-8-sig')
            try:
                dialect = csv.Sniffer().sniff(text[:4096],delimiters=',;\t')
            except csv.Error:
                dialect = csv.excel
            grid = list(csv.reader(io.StringIO(text),dialect))
        elif extension == '.xlsx':
            from openpyxl import load_workbook
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                if len(archive.infolist()) > 500 or sum(f.file_size for f in archive.infolist()) > 8*1024*1024:
                    raise ImportInvalid('Workbook is too large after decompression.')
            book = load_workbook(io.BytesIO(content),read_only=True,data_only=False,keep_links=False)
            try:
                grid=[]
                for row in book.worksheets[0].iter_rows(values_only=True):
                    grid.append(list(row))
                    if len(grid)>MAX_ROWS+1:
                        raise ImportInvalid('Maximum 2,000 rows per upload.')
            finally:
                book.close()
        else:
            raise ImportInvalid('Use CSV, TSV or XLSX. Save old XLS files as XLSX or CSV.')
    except ImportInvalid:
        raise
    except Exception as error:
        raise ImportInvalid('Cannot read this file. Use UTF-8 CSV or a valid XLSX workbook.') from error
    if len(grid)<2 or len(grid)>MAX_ROWS+1:
        raise ImportInvalid('Upload 1–2,000 data rows with a header row.')
    raw_headers=[re.sub(r'[^a-z]','',str(h).lower()) for h in grid[0]]
    if ('priceperkg' in raw_headers and unit!='kg') or ('priceperquintal' in raw_headers and unit!='quintal'):
        raise ImportInvalid('Selected price unit conflicts with the price column heading.')
    aliases={'commodity':'crop','arrivaldate':'date','reportdate':'date','modalprice':'price','priceperkg':'price','priceperquintal':'price'}
    headers=[aliases.get(re.sub(r'[^a-z]','',str(h).lower()),re.sub(r'[^a-z]','',str(h).lower())) for h in grid[0]]
    if len(set(headers))!=len(headers) or not {'crop','market','date','price'}<=set(headers):
        raise ImportInvalid('Required columns: crop (or commodity), market, date (or arrival_date), price (or modal_price).')
    names=json.loads(Path(__file__).with_name('catalog.json').read_text())['crops']
    canonical={name.casefold():name for name in names}
    for name, alias in ALIASES.items():
        if alias!='Rice':canonical[alias.casefold()]=name
    result={}
    for index, cells in enumerate(grid[1:],2):
        if not any(v is not None and str(v).strip() for v in cells):continue
        try:
            if len(cells)>len(headers):raise ValueError('Too many columns')
            row={key:cells[i] if i<len(cells) else '' for i,key in enumerate(headers)}
            raw=str(row['crop'] or '').strip()
            variety=str(row.get('variety') or '').strip()
            crop=canonical.get(raw.casefold())
            if raw.casefold()=='rice':crop='Rice (Basmati)' if 'basmati' in variety.casefold() else 'Rice (Common)'
            if not crop:raise ValueError('Unknown crop: '+raw)
            market=str(row['market'] or '').strip()
            state=str(row.get('state') or '').strip();district=str(row.get('district') or '').strip()
            if not market or any(len(v)>150 for v in (market,state,district,variety)):raise ValueError('Invalid market or text field')
            value=row['date']
            if isinstance(value,(datetime,date)):day=value.date() if isinstance(value,datetime) else value
            else:
                text=str(value).strip()
                day=next((datetime.strptime(text,fmt).date() for fmt in ('%Y-%m-%d','%d/%m/%Y','%d-%m-%Y') if _matches_date(text,fmt)),None)
                if day is None:raise ValueError('Use YYYY-MM-DD or DD/MM/YYYY dates')
            if day>india_today():raise ValueError('Future report dates are not allowed')
            price=float(str(row['price']).replace(',','').strip())/(100 if unit=='quintal' else 1)
            if not math.isfinite(price) or not 0<price<=1000000:raise ValueError('Price must be a positive finite number')
            key=(crop,market,state,district,variety,day)
            if key in result:raise ValueError('Duplicate crop/market/variety/date in file')
            result[key]=dict(crop=crop,market=market,state=state,district=district,variety=variety,date=day.isoformat(),price=price,is_predicted=False)
        except (ValueError,TypeError,KeyError) as error:
            raise ImportInvalid(f'Row {index}: {error}') from error
    if not result:raise ImportInvalid('No valid data rows found.')
    return list(result.values())

def _matches_date(text,fmt):
    try:datetime.strptime(text,fmt);return True
    except ValueError:return False

def read_imports(connect,crop=None,market=None,known_only=False):
    if not session.get('user'):return []
    conn=connect()
    try:
        with conn.cursor() as cur:
            query='SELECT crop,market,state,district,variety,report_date,price,source_file,uploaded_at FROM imported_prices WHERE user_id=%s'
            args=[session['user']['id']]
            if crop:query+=' AND crop=%s';args.append(crop)
            cur.execute(query+' ORDER BY report_date DESC,market,variety LIMIT 5000',args)
            rows=[dict(crop=r[0],market=r[1],state=r[2],district=r[3],variety=r[4],date=r[5].isoformat(),price=r[6],sourceFile=r[7],uploadedAt=r[8].isoformat(),is_predicted=False,stale=(india_today()-r[5]).days>7) for r in cur.fetchall()]
        rows.sort(key=lambda r:(r['date'],r['market'],r['variety']))
        if not known_only:return rows
        mapped={}
        for row in rows:
            name=next((n for n,a in MARKETS.items() if row['market'].casefold()==n.casefold() or row['market'].casefold() in a),None)
            if name and (not market or name.casefold()==market.casefold()):
                mapped.setdefault((name,row['date']),{**row,'market':name})
        return list(mapped.values())
    finally:conn.close()

def register_imports(app,connect,authenticated):
    @app.get('/price-imports')
    @authenticated
    def uploaded_reports():
        return jsonify(records=read_imports(connect,request.args.get('crop')),source='User-uploaded reports')

    @app.post('/price-imports')
    @authenticated
    def upload_report():
        file=request.files.get('file')
        try:
            if file is None:raise ImportInvalid('Choose a price file.')
            rows=parse_file(file.filename or '',file.read(900*1024+1),request.form.get('unit'))
        except ImportInvalid as error:
            return jsonify(error=str(error)),400
        filename=secure_filename(file.filename or '')[:150] or 'price-report'
        conn=connect()
        try:
            with conn.cursor() as cur:
                cur.execute('SELECT pg_advisory_xact_lock(7264302,%s)',(session['user']['id'],))
                cur.execute('SELECT crop,market,state,district,variety,report_date FROM imported_prices WHERE user_id=%s',(session['user']['id'],))
                existing=set(cur.fetchall())
                incoming={(r['crop'],r['market'],r['state'],r['district'],r['variety'],date.fromisoformat(r['date'])) for r in rows}
                if len(existing|incoming)>20000:
                    return jsonify(error='Maximum 20,000 saved rows per account.'),400
                for r in rows:
                    cur.execute('INSERT INTO imported_prices(user_id,crop,market,state,district,variety,report_date,price,source_file) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(user_id,crop,market,state,district,variety,report_date) DO UPDATE SET price=EXCLUDED.price,source_file=EXCLUDED.source_file,uploaded_at=now()', (session['user']['id'],r['crop'],r['market'],r['state'],r['district'],r['variety'],r['date'],r['price'],filename))
            conn.commit()
        finally:conn.close()
        return jsonify(imported=len(rows),crops=sorted({r['crop'] for r in rows})),201
