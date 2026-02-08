import psycopg2
from psycopg2.extras import RealDictCursor
import time

try:
    conn = psycopg2.connect(
        host='localhost',
        database='HospitalServers',
        user='postgres',
        password='Raghava@2004',
        cursor_factory=RealDictCursor
    )
    cursor = conn.cursor()
    print("✅ Successfully Connected")
except Exception as error:
    print("❌ Connection Error:", error)
    time.sleep(2)
