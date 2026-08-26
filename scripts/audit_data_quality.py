import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "bluestock_mf.db"
OUTPUT_DIR = ROOT / "output"
OUTPUT_PATH = OUTPUT_DIR / "final_data_quality_report.csv"


def run_audit():
    conn = sqlite3.connect(DB_PATH)

    reports = []

    try:
        # Check companies
        comp = pd.read_sql("SELECT * FROM companies", conn)
        missing_ids = comp["company_id"].isna().sum()
        missing_tickers = comp["ticker"].isna().sum() if "ticker" in comp.columns else 0
        duplicates = comp["company_id"].duplicated().sum()
        reports.append(
            {
                "Metric": "Companies - Missing IDs",
                "Value": missing_ids,
                "Status": "PASS" if missing_ids == 0 else "FAIL",
            }
        )
        reports.append(
            {
                "Metric": "Companies - Duplicates",
                "Value": duplicates,
                "Status": "PASS" if duplicates == 0 else "FAIL",
            }
        )

        # Check financial ratios
        ratios = pd.read_sql("SELECT * FROM financial_ratios", conn)
        # Using typical columns like roe, roce since raw denominators might not be present
        if "roe" in ratios.columns:
            missing_roe = ratios["roe"].isna().sum()
            reports.append({"Metric": "Ratios - Missing ROE", "Value": missing_roe, "Status": "WARN" if missing_roe > 0 else "PASS"})
        if "roce" in ratios.columns:
            missing_roce = ratios["roce"].isna().sum()
            reports.append({"Metric": "Ratios - Missing ROCE", "Value": missing_roce, "Status": "WARN"})

        # Check report registry
        reg_path = OUTPUT_DIR / "report_registry.csv"
        if reg_path.exists():
            reg = pd.read_csv(reg_path)
            invalid_urls = reg[
                reg["status"].isin(["INVALID", "NOT_FOUND", "UNAVAILABLE"])
            ]
            reports.append(
                {
                    "Metric": "Reports - Invalid URLs",
                    "Value": len(invalid_urls),
                    "Status": "WARN" if len(invalid_urls) > 0 else "PASS",
                }
            )
            duplicates_reg = reg.duplicated(
                subset=["company_id", "financial_year"]
            ).sum()
            reports.append(
                {
                    "Metric": "Reports - Duplicates",
                    "Value": duplicates_reg,
                    "Status": "PASS" if duplicates_reg == 0 else "FAIL",
                }
            )

    finally:
        conn.close()

    df = pd.DataFrame(reports)
    OUTPUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(df)
    print("Data quality report generated.")


if __name__ == "__main__":
    run_audit()
