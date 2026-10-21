"""Dated official reports bundled for credential-free public browsing."""
import json
from pathlib import Path

DATA=json.loads(Path(__file__).with_name('published_reports.json').read_text(encoding='utf-8'))

def reports(crop=None):
    from price_imports import india_today
    from datetime import date
    return [{**r,'stale':(india_today()-date.fromisoformat(r['date'])).days>7} for r in DATA['records'] if not crop or r['crop']==crop]

def markets():
    return DATA['markets']

def combined_reports(connect,crop=None):
    from price_imports import read_imports
    merged={tuple(r.get(k,'') for k in ('crop','market','state','district','variety','date')):r for r in reports(crop)}
    for r in read_imports(connect,crop):
        merged[tuple(r.get(k,'') for k in ('crop','market','state','district','variety','date'))]=r
    return sorted(merged.values(),key=lambda r:(r['date'],r['market'],r['variety']))

def prices(connect,crop=None,market=None):
    # A representative variety is kept explicit, without averaging unlike varieties.
    rows=combined_reports(connect,crop)
    selected={}
    for r in rows:
        from live_prices import MARKETS
        canonical=next((n for n,a in MARKETS.items() if r['market'].casefold()==n.casefold() or r['market'].casefold() in a),r['market'])
        r={**r,'market':canonical}
        if not market or r['market']==market:
            selected.setdefault((r['crop'],r['market'],r['date']),r)
    return list(selected.values())
