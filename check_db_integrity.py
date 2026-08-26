import sqlite3

conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()

print('=== DETAILED DATABASE INTEGRITY CHECK ===')
print()

# Check companies count
cursor.execute('SELECT COUNT(*) FROM companies')
company_count = cursor.fetchone()[0]
print(f'AC-01: Companies count = {company_count}')
print(f'Expected: 92')
print(f'Status: {"PASS" if company_count == 92 else "FAIL"}')
print()

# Check financial_ratios count
cursor.execute('SELECT COUNT(*) FROM financial_ratios')
ratios_count = cursor.fetchone()[0]
print(f'AC-04: Financial ratios count = {ratios_count}')
print(f'Expected: >= 1100')
print(f'Status: {"PASS" if ratios_count >= 1100 else "FAIL"}')
print()

# Check peer groups
cursor.execute('SELECT COUNT(DISTINCT peer_group_name) FROM peer_groups')
peer_groups = cursor.fetchone()[0]
print(f'Peer groups count = {peer_groups}')
print(f'Expected: 11 groups')
print(f'Status: {"PASS" if peer_groups == 11 else "FAIL"}')
print()

# Check duplicate company IDs
cursor.execute('SELECT company_id, COUNT(*) FROM companies GROUP BY company_id HAVING COUNT(*) > 1')
duplicates = cursor.fetchall()
print(f'Duplicate company IDs: {len(duplicates)}')
print(f'Status: {"PASS" if len(duplicates) == 0 else "FAIL"}')
print()

# Check null identifiers
cursor.execute('SELECT COUNT(*) FROM companies WHERE company_id IS NULL OR company_name IS NULL')
null_ids = cursor.fetchone()[0]
print(f'Null identifiers: {null_ids}')
print(f'Status: {"PASS" if null_ids == 0 else "FAIL"}')
print()

# Check invalid years
cursor.execute('SELECT COUNT(*) FROM financial_ratios WHERE year < 2010 OR year > 2025')
invalid_years = cursor.fetchone()[0]
print(f'Invalid years: {invalid_years}')
print(f'Status: {"PASS" if invalid_years == 0 else "FAIL"}')
print()

# Check years available
cursor.execute('SELECT DISTINCT year FROM financial_ratios ORDER BY year')
years = cursor.fetchall()
print(f'Years available: {[y[0] for y in years]}')
print()

# Check orphan records (financial_ratios without matching company)
cursor.execute('''
    SELECT COUNT(*) 
    FROM financial_ratios fr 
    LEFT JOIN companies c ON fr.company_id = c.company_id 
    WHERE c.company_id IS NULL
''')
orphan_records = cursor.fetchone()[0]
print(f'Orphan financial_ratios records: {orphan_records}')
print(f'Status: {"PASS" if orphan_records == 0 else "FAIL"}')
print()

# Check sector distribution
cursor.execute('SELECT broad_sector, COUNT(*) FROM sectors GROUP BY broad_sector ORDER BY COUNT(*) DESC')
sectors = cursor.fetchall()
print('Sector distribution:')
for sector, count in sectors:
    print(f'  {sector}: {count}')
print()

# Check for required columns in financial_ratios
cursor.execute('PRAGMA table_info(financial_ratios)')
columns = cursor.fetchall()
column_names = [col[1] for col in columns]
required_cols = ['company_id', 'year', 'return_on_equity_pct', 'debt_to_equity', 'revenue_cagr_5yr', 'fcf_cagr_5yr', 'operating_profit_margin_pct']
missing_cols = [col for col in required_cols if col not in column_names]
print(f'Missing required columns in financial_ratios: {missing_cols}')
print(f'Status: {"PASS" if len(missing_cols) == 0 else "FAIL"}')
print()

# Check for fcf_cagr_5yr specifically (might be missing)
if 'fcf_cagr_5yr' not in column_names:
    print('WARNING: fcf_cagr_5yr column not found in financial_ratios')
    print('Available CAGR columns:')
    cagr_cols = [col for col in column_names if 'cagr' in col.lower()]
    print(f'  {cagr_cols}')
    print()

conn.close()
