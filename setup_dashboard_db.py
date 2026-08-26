"""
Load all processed Excel data into SQLite tables for dashboard use.
Sprint 4 - Data Layer Setup
"""
import sqlite3
import pandas as pd
from pathlib import Path
import logging
import re

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "bluestock_mf.db"
DATA_DIR = ROOT / "data" / "processed"


def parse_year(y):
    """Parse various year formats to integer."""
    if pd.isna(y):
        return None
    s = str(y).strip()
    # "Mar 2014" -> 2014
    m = re.search(r'(\d{4})', s)
    if m:
        return int(m.group(1))
    return None


def load_companies():
    path = DATA_DIR / "companies.xlsx"
    df = pd.read_excel(path, sheet_name="Companies", header=1)
    df.columns = ['company_id', 'company_logo', 'company_name', 'chart_link',
                   'about_company', 'website', 'nse_profile', 'bse_profile',
                   'face_value', 'book_value', 'roce_percentage', 'roe_percentage']
    return df


def load_sectors():
    path = DATA_DIR / "sectors.xlsx"
    df = pd.read_excel(path, sheet_name="Sheet1", header=0)
    return df


def load_profitandloss():
    path = DATA_DIR / "profitandloss.xlsx"
    df = pd.read_excel(path, sheet_name="Profit & Loss", header=1)
    df.columns = ['id', 'company_id', 'year', 'sales', 'expenses',
                   'operating_profit', 'opm_percentage', 'other_income',
                   'interest', 'depreciation', 'profit_before_tax',
                   'tax_percentage', 'net_profit', 'eps', 'dividend_payout']
    df['year_int'] = df['year'].apply(parse_year)
    return df


def load_balancesheet():
    path = DATA_DIR / "balancesheet.xlsx"
    df = pd.read_excel(path, sheet_name="Balance Sheet", header=1)
    df.columns = ['id', 'company_id', 'year', 'equity_capital', 'reserves',
                   'borrowings', 'other_liabilities', 'total_liabilities',
                   'fixed_assets', 'cwip', 'investments', 'other_asset', 'total_assets']
    df['year_int'] = df['year'].apply(parse_year)
    return df


def load_cashflow():
    path = DATA_DIR / "cashflow.xlsx"
    df = pd.read_excel(path, sheet_name="Cash Flow", header=1)
    df.columns = ['id', 'company_id', 'year', 'operating_activity',
                   'investing_activity', 'financing_activity', 'net_cash_flow']
    df['year_int'] = df['year'].apply(parse_year)
    return df


def load_market_cap():
    path = DATA_DIR / "market_cap.xlsx"
    df = pd.read_excel(path, sheet_name="Sheet1", header=0)
    return df


def load_documents():
    path = DATA_DIR / "documents.xlsx"
    df = pd.read_excel(path, sheet_name="Documents", header=1)
    df.columns = ['id', 'company_id', 'year', 'annual_report_url']
    return df


def load_prosandcons():
    path = DATA_DIR / "prosandcons.xlsx"
    df = pd.read_excel(path, sheet_name="Pros & Cons", header=1)
    df.columns = ['id', 'company_id', 'pros', 'cons']
    return df


def load_peer_groups():
    path = DATA_DIR / "peer_groups.xlsx"
    df = pd.read_excel(path, sheet_name="Sheet1", header=0)
    return df


def load_financial_ratios_excel():
    path = DATA_DIR / "financial_ratios.xlsx"
    df = pd.read_excel(path, sheet_name="Sheet1", header=0)
    df['year_int'] = df['year'].apply(parse_year) if 'year' in df.columns else None
    return df


def main():
    conn = sqlite3.connect(DB_PATH)
    
    # Companies
    companies = load_companies()
    companies.to_sql('companies', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d companies", len(companies))
    
    # Sectors
    sectors = load_sectors()
    sectors.to_sql('sectors', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d sectors", len(sectors))
    
    # Profit & Loss
    pl = load_profitandloss()
    pl.to_sql('profitandloss', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d P&L records", len(pl))
    
    # Balance Sheet
    bs = load_balancesheet()
    bs.to_sql('balancesheet', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d balance sheet records", len(bs))
    
    # Cash Flow
    cf = load_cashflow()
    cf.to_sql('cashflow', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d cash flow records", len(cf))
    
    # Market Cap
    mc = load_market_cap()
    mc.to_sql('market_cap', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d market cap records", len(mc))
    
    # Documents
    docs = load_documents()
    docs.to_sql('documents', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d document records", len(docs))
    
    # Pros and Cons
    pc = load_prosandcons()
    pc.to_sql('prosandcons', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d pros/cons records", len(pc))
    
    # Peer Groups
    pg = load_peer_groups()
    pg.to_sql('peer_groups', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d peer group records", len(pg))
    
    # Financial Ratios Excel
    fr = load_financial_ratios_excel()
    fr.to_sql('financial_ratios_excel', conn, if_exists='replace', index=False)
    LOGGER.info("Loaded %d financial ratios from Excel", len(fr))
    
    # Create indexes
    idx_stmts = [
        "CREATE INDEX IF NOT EXISTS idx_companies_id ON companies(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_sectors_company ON sectors(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_pl_company ON profitandloss(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_bs_company ON balancesheet(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_cf_company ON cashflow(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_mc_company ON market_cap(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_docs_company ON documents(company_id)",
        "CREATE INDEX IF NOT EXISTS idx_fr_company ON financial_ratios(company_id)",
    ]
    for stmt in idx_stmts:
        try:
            conn.execute(stmt)
        except Exception as e:
            LOGGER.warning("Index creation: %s", e)
    
    conn.commit()
    
    # Verify
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    LOGGER.info("All tables: %s", [t[0] for t in tables])
    
    conn.close()
    LOGGER.info("Database setup complete")


if __name__ == "__main__":
    main()
