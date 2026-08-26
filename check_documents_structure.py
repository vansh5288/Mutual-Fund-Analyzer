import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[0]
DB_PATH = ROOT / "bluestock_mf.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=== DOCUMENTS TABLE STRUCTURE ===")
cursor.execute('PRAGMA table_info(documents)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

print('\n=== MARKET_CAP TABLE STRUCTURE ===')
cursor.execute('PRAGMA table_info(market_cap)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

conn.close()
