import sqlite3
import pandas as pd

def audit_docs():
    conn = sqlite3.connect('bluestock_mf.db')
    
    companies = ['ADANIGREEN', 'ADANIENT', 'RELIANCE', 'TCS', 'HDFCBANK', 'SUNPHARMA', 'TATASTEEL']
    
    for comp in companies:
        query = f"SELECT * FROM documents WHERE company_id='{comp}' ORDER BY year DESC"
        df = pd.read_sql(query, conn)
        print(f"--- {comp} ---")
        if df.empty:
            print("NO DOCUMENTS")
        else:
            for idx, row in df.iterrows():
                print(f"Year: {row['year']} | URL: {row['annual_report_url']}")
                
    conn.close()

if __name__ == '__main__':
    audit_docs()
