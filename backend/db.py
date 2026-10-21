import os
import psycopg2
from dotenv import load_dotenv
load_dotenv()

def get_db_connection():
    try:
        url = os.getenv('DATABASE_URL')
        if url:
            return psycopg2.connect(url, connect_timeout=8, sslmode=os.getenv('DB_SSLMODE', 'require'))
        return psycopg2.connect(host=os.environ['DB_HOST'], database=os.environ['DB_NAME'], user=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'], port=os.environ['DB_PORT'], connect_timeout=8)
    except (psycopg2.Error, KeyError):
        return None
