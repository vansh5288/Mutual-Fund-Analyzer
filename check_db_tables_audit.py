import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('=== DATABASE TABLES ===')
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = cursor.fetchall()
for table in tables:
    print(f'  {table[0]}')

print('\n=== ROW COUNTS ===')
for table in tables:
    table_name = table[0]
    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f'  {table_name}: {count} rows')

print('\n=== FOREIGN KEY CHECK ===')
cursor.execute('PRAGMA foreign_key_check')
fk_check = cursor.fetchall()
print(f'  Foreign key violations: {len(fk_check)}')

conn.close()
