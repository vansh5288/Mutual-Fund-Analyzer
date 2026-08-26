import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('=== FIXING ORPHAN FINANCIAL RATIOS RECORDS ===')
print()

# First, identify all orphan records
cursor.execute('''
    SELECT DISTINCT fr.company_id 
    FROM financial_ratios fr 
    LEFT JOIN companies c ON fr.company_id = c.company_id 
    WHERE c.company_id IS NULL
''')
orphans = cursor.fetchall()
print(f'Found {len(orphans)} orphan company IDs:')
for orphan in orphans:
    print(f'  {orphan[0]}')

# Delete orphan records
cursor.execute('''
    DELETE FROM financial_ratios 
    WHERE company_id NOT IN (SELECT company_id FROM companies)
''')
deleted = cursor.rowcount
print(f'\nDeleted {deleted} orphan records from financial_ratios')

conn.commit()

# Verify
cursor.execute('SELECT COUNT(*) FROM financial_ratios')
new_count = cursor.fetchone()[0]
print(f'New financial_ratios count: {new_count}')

# Check for remaining orphans
cursor.execute('''
    SELECT COUNT(*) 
    FROM financial_ratios fr 
    LEFT JOIN companies c ON fr.company_id = c.company_id 
    WHERE c.company_id IS NULL
''')
remaining = cursor.fetchone()[0]
print(f'Remaining orphan records: {remaining}')
print(f'Status: {"PASS" if remaining == 0 else "FAIL"}')

conn.close()
