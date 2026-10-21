"""Create schema and catalog without demo prices or accounts."""
import json
from pathlib import Path
from init_db import init_db
from db import get_db_connection

def initialize(conn):
    catalog = json.loads(Path(__file__).with_name('catalog.json').read_text())
    with conn.cursor() as cur:
        cur.execute('SELECT pg_advisory_xact_lock(7264301)')
        cur.execute(Path(__file__).with_name('schema.sql').read_text())
        for crop in catalog['crops']:
            cur.execute('INSERT INTO crops(name) VALUES(%s) ON CONFLICT(name) DO NOTHING', (crop,))
        for m in catalog['markets']:
            cur.execute('INSERT INTO markets(name,location,lat,lng,spoilage_risk) SELECT %s,%s,%s,%s,%s WHERE NOT EXISTS(SELECT 1 FROM markets WHERE name=%s)', (m['name'],m['location'],m['lat'],m['lng'],m['risk'],m['name']))
    conn.commit()

def setup():
    conn = get_db_connection()
    if conn is None:
        raise RuntimeError('Database unavailable; configure DATABASE_URL')
    try:
        initialize(conn)
    finally:
        conn.close()

if __name__ == '__main__':
    setup()
