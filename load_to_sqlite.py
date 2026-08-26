from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Dict

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATABASE_PATH = ROOT / "bluestock_mf.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"
PROCESSED_DIR = ROOT / "data" / "processed"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def load_csv(path: Path) -> pd.DataFrame:
    """Load a processed CSV into a DataFrame."""
    return pd.read_csv(path)


def create_database() -> sqlite3.Connection:
    """Create the SQLite database and apply the project schema."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    return connection


def insert_dataframe(connection: sqlite3.Connection, table_name: str, df: pd.DataFrame) -> None:
    """Insert a DataFrame into a SQLite table using parameterized SQL."""
    if df.empty:
        LOGGER.info("No rows to insert into %s", table_name)
        return

    columns = [column for column in df.columns if column in df.columns]
    placeholders = ", ".join(["?"] * len(columns))
    query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
    rows = [tuple(None if pd.isna(value) else value for value in row) for row in df[columns].itertuples(index=False, name=None)]
    connection.executemany(query, rows)
    connection.commit()


def load_data() -> Dict[str, int]:
    """Load the cleaned datasets into the SQLite database."""
    connection = create_database()
    try:
        counts: Dict[str, int] = {}

        fund_master_path = PROCESSED_DIR / "fund_master_clean.csv"
        if fund_master_path.exists():
            fund_master = load_csv(fund_master_path)
            insert_dataframe(
                connection,
                "dim_fund",
                fund_master[["amfi_code", "scheme_name", "fund_house", "category", "plan", "risk_category"]].rename(columns={"risk_category": "risk_grade"}),
            )
        else:
            performance = load_csv(PROCESSED_DIR / "scheme_performance_clean.csv")
            insert_dataframe(
                connection,
                "dim_fund",
                performance[["amfi_code", "scheme_name", "fund_house", "category", "plan", "risk_grade"]],
            )

        nav = load_csv(PROCESSED_DIR / "nav_history_clean.csv")
        insert_dataframe(connection, "fact_nav", nav[["amfi_code", "date", "nav"]].rename(columns={"date": "nav_date"}))

        transactions = load_csv(PROCESSED_DIR / "investor_transactions_clean.csv")
        insert_dataframe(connection, "fact_transactions", transactions[["investor_id", "transaction_date", "amfi_code", "transaction_type", "amount_inr"]])

        performance = load_csv(PROCESSED_DIR / "scheme_performance_clean.csv")
        insert_dataframe(connection, "fact_performance", performance[["amfi_code", "scheme_name", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio", "max_drawdown_pct"]])

        counts = {
            "dim_fund": connection.execute("SELECT COUNT(*) FROM dim_fund").fetchone()[0],
            "fact_nav": connection.execute("SELECT COUNT(*) FROM fact_nav").fetchone()[0],
            "fact_transactions": connection.execute("SELECT COUNT(*) FROM fact_transactions").fetchone()[0],
            "fact_performance": connection.execute("SELECT COUNT(*) FROM fact_performance").fetchone()[0],
        }
        LOGGER.info("Database loaded successfully with counts: %s", counts)
        return counts
    finally:
        connection.close()


if __name__ == "__main__":
    load_data()