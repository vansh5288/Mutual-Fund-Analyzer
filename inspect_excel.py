import openpyxl
import os

data_dir = 'data/processed'
files = ['companies.xlsx', 'financial_ratios.xlsx', 'market_cap.xlsx', 'peer_groups.xlsx',
         'balancesheet.xlsx', 'profitandloss.xlsx', 'cashflow.xlsx', 'documents.xlsx',
         'prosandcons.xlsx', 'sectors.xlsx', 'stock_prices.xlsx']

for f in files:
    path = os.path.join(data_dir, f)
    if os.path.exists(path):
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        print(f"\n=== {f} ===")
        print(f"Sheets: {wb.sheetnames}")
        for sn in wb.sheetnames:
            ws = wb[sn]
            headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
            print(f"  Sheet '{sn}': {headers}")
            count = 0
            for row in ws.iter_rows(min_row=2, max_row=4, values_only=True):
                print(f"    Row: {row}")
                count += 1
            # Count total rows
            total = ws.max_row - 1 if ws.max_row else 0
            print(f"  Total rows (approx): {total}")
        wb.close()
    else:
        print(f"\n=== {f} === NOT FOUND")
