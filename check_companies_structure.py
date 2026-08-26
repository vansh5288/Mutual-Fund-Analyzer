import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('=== COMPANIES TABLE STRUCTURE ===')
cursor.execute('PRAGMA table_info(companies)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

print('\n=== COMPANIES SAMPLE DATA ===')
cursor.execute('SELECT * FROM companies LIMIT 3')
rows = cursor.fetchall()
for row in rows:
    print(f'  {row}')

print('\n=== FINANCIAL RATIOS TABLE STRUCTURE ===')
cursor.execute('PRAGMA table_info(financial_ratios)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

conn.close()
