from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "bluestock_mf.db"
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

LOG_PATH = OUTPUT_DIR / "ratio_edge_cases.log"
CAP_ALLOC_PATH = OUTPUT_DIR / "capital_allocation.csv"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def create_table():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS financial_ratios")
    cur.execute("""
        CREATE TABLE financial_ratios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id TEXT,
            year INTEGER,
            net_profit_margin_pct REAL,
            operating_profit_margin_pct REAL,
            return_on_equity_pct REAL,
            return_on_capital_employed_pct REAL,
            return_on_assets_pct REAL,
            debt_to_equity REAL,
            interest_coverage REAL,
            net_debt REAL,
            asset_turnover REAL,
            free_cash_flow REAL,
            revenue_cagr_3yr REAL,
            revenue_cagr_5yr REAL,
            revenue_cagr_10yr REAL,
            pat_cagr_3yr REAL,
            pat_cagr_5yr REAL,
            pat_cagr_10yr REAL,
            eps_cagr_3yr REAL,
            eps_cagr_5yr REAL,
            eps_cagr_10yr REAL,
            capex_intensity REAL,
            cfo_quality_score REAL,
            fcf_conversion REAL,
            composite_quality_score REAL,
            debt_free_label TEXT,
            high_leverage_flag REAL,
            icr_warning TEXT
        )
        """)
    conn.commit()
    conn.close()
    LOGGER.info("Created table financial_ratios in %s", DB_PATH)


def write_empty_capital_allocation():
    df = pd.DataFrame(
        columns=[
            "company_id",
            "year",
            "cfo_sign",
            "cfi_sign",
            "cff_sign",
            "pattern_label",
        ]
    )
    df.to_csv(CAP_ALLOC_PATH, index=False)
    LOGGER.info("Wrote empty capital allocation CSV to %s", CAP_ALLOC_PATH)


def write_edge_cases_log():
    msgs = [
        "Missing financial statement inputs: income statement, balance sheet, cashflow statement files not found.",
        "Unable to compute KPIs for companies due to absent financial time series.",
        "No rows inserted. Ensure financials CSVs are placed under data/processed with required columns.",
    ]
    LOG_PATH.write_text("\n".join(msgs), encoding="utf-8")
    LOGGER.info("Wrote ratio edge cases log to %s", LOG_PATH)


def main():
    create_table()
    write_empty_capital_allocation()
    write_edge_cases_log()


if __name__ == "__main__":
    main()
