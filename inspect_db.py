import sqlite3
conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

# List tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("=== TABLES ===")
for t in tables:
    print(f"\n--- {t[0]} ---")
    cursor.execute(f"PRAGMA table_info({t[0]})")
    cols = cursor.fetchall()
    print("Columns:", [c[1] for c in cols])
    cursor.execute(f"SELECT COUNT(*) FROM {t[0]}")
    print("Rows:", cursor.fetchone()[0])
    cursor.execute(f"SELECT * FROM {t[0]} LIMIT 2")
    rows = cursor.fetchall()
    for r in rows:
        print("  Sample:", r)

conn.close()
