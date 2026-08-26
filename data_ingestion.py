from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def read_csv(path: Path) -> pd.DataFrame:
    """Read a CSV file and return it as a DataFrame."""
    try:
        return pd.read_csv(path)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Required file is missing: {path}") from exc


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicate rows and remove rows missing essential identifiers."""
    df = df.drop_duplicates().copy()
    for column in df.columns:
        if "date" in column.lower():
            df[column] = pd.to_datetime(df[column], errors="coerce")

    required_columns = []
    if "amfi_code" in df.columns:
        required_columns.append("amfi_code")
    if "investor_id" in df.columns:
        required_columns.append("investor_id")
    if "transaction_date" in df.columns:
        required_columns.append("transaction_date")
    if "nav" in df.columns:
        required_columns.append("nav")
    if "transaction_type" in df.columns:
        required_columns.append("transaction_type")

    if required_columns:
        df = df.dropna(subset=required_columns)
    return df


def save_dataframe(df: pd.DataFrame, destination: Path) -> None:
    """Persist a cleaned DataFrame to disk."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destination, index=False)


def ingest_and_clean() -> Dict[str, Path]:
    """Ingest the key raw fund datasets and write cleaned versions to the processed folder."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    configs: List[tuple[str, str, List[str]]] = [
        ("01_fund_master.csv", "fund_master_clean.csv", ["launch_date"]),
        ("02_nav_history.csv", "nav_history_clean.csv", ["date"]),
        ("07_scheme_performance.csv", "scheme_performance_clean.csv", []),
        ("08_investor_transactions.csv", "investor_transactions_clean.csv", ["transaction_date"]),
        ("09_portfolio_holdings.csv", "portfolio_holdings_clean.csv", ["portfolio_date"]),
        ("10_benchmark_indices.csv", "benchmark_indices_clean.csv", ["date"]),
    ]

    outputs: Dict[str, Path] = {}
    for source_name, target_name, date_columns in configs:
        source_path = RAW_DIR / source_name
        target_path = PROCESSED_DIR / target_name
        df = read_csv(source_path)
        cleaned_df = clean_dataframe(df)
        save_dataframe(cleaned_df, target_path)
        outputs[source_name] = target_path
        LOGGER.info("Saved %s", target_path.name)

    return outputs


def main() -> None:
    """Run the ingestion pipeline."""
    outputs = ingest_and_clean()
    LOGGER.info("ETL completed successfully. Processed files: %s", list(outputs.values()))


if __name__ == "__main__":
    main()