import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[0]
DB_PATH = ROOT / "bluestock_mf.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=== FINANCIAL RATIOS TABLE STRUCTURE ===")
cursor.execute('PRAGMA table_info(financial_ratios)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

conn.close()
