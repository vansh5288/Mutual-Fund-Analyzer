import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('Companies per year:')
cursor.execute('SELECT year, COUNT(DISTINCT company_id) as count FROM financial_ratios GROUP BY year ORDER BY year')
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} companies')

print('\nTotal companies in database:')
cursor.execute('SELECT COUNT(*) FROM companies')
print(f'  {cursor.fetchone()[0]}')

print('\nYears available:')
cursor.execute('SELECT DISTINCT year FROM financial_ratios ORDER BY year')
years = cursor.fetchall()
print(f'  {[y[0] for y in years]}')

conn.close()
