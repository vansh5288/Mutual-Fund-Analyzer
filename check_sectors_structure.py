import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('=== SECTORS TABLE STRUCTURE ===')
cursor.execute('PRAGMA table_info(sectors)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

print('\n=== SECTORS SAMPLE DATA ===')
cursor.execute('SELECT * FROM sectors LIMIT 5')
rows = cursor.fetchall()
for row in rows:
    print(f'  {row}')

print('\n=== SECTOR DISTRIBUTION ===')
cursor.execute('SELECT broad_sector, COUNT(*) FROM sectors GROUP BY broad_sector ORDER BY COUNT(*) DESC')
sectors = cursor.fetchall()
for sector, count in sectors:
    print(f'  {sector}: {count}')

print('\n=== ORPHAN FINANCIAL RATIOS ===')
cursor.execute('''
    SELECT DISTINCT fr.company_id 
    FROM financial_ratios fr 
    LEFT JOIN companies c ON fr.company_id = c.company_id 
    WHERE c.company_id IS NULL
    LIMIT 10
''')
orphans = cursor.fetchall()
print(f'Orphan company IDs (first 10): {[o[0] for o in orphans]}')

conn.close()
