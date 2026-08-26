import sqlite3
conn = sqlite3.connect('bluestock_mf.db')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(financial_ratios)')
cols = cursor.fetchall()
print('financial_ratios columns:')
for col in cols:
    print(f'  {col[1]} ({col[2]})')
cursor.execute('SELECT COUNT(*) FROM financial_ratios')
print(f'\nTotal rows: {cursor.fetchone()[0]}')
cursor.execute('SELECT company_id, year, net_profit_margin_pct, return_on_equity_pct, debt_to_equity, free_cash_flow FROM financial_ratios LIMIT 5')
print('\nSample data:')
for row in cursor.fetchall():
    print(row)
conn.close()
