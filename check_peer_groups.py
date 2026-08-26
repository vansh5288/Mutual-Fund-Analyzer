import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('=== PEER GROUPS TABLE STRUCTURE ===')
cursor.execute('PRAGMA table_info(peer_groups)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

print('\n=== PEER GROUPS SAMPLE DATA ===')
cursor.execute('SELECT * FROM peer_groups LIMIT 5')
rows = cursor.fetchall()
for row in rows:
    print(f'  {row}')

print('\n=== PEER PERCENTILES TABLE STRUCTURE ===')
cursor.execute('PRAGMA table_info(peer_percentiles)')
columns = cursor.fetchall()
for col in columns:
    print(f'  {col[1]} ({col[2]})')

conn.close()
