from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

LOGGER = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_pros_cons(
    parsed_df: pd.DataFrame | None = None, output_dir: str | Path | None = None
) -> pd.DataFrame:
    """Generate deterministic pros/cons from parsed metric data."""
    output_dir = Path(output_dir or OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    if parsed_df is None:
        parsed_df = (
            pd.read_csv(output_dir / "analysis_parsed.csv")
            if (output_dir / "analysis_parsed.csv").exists()
            else pd.DataFrame()
        )

    if parsed_df.empty:
        return pd.DataFrame(
            columns=["company_id", "type", "rule_id", "text", "confidence_pct"]
        )

    rows = []
    for company_id, company_data in parsed_df.groupby("company_id"):
        metrics = company_data.set_index("metric_name")["value_pct"].to_dict()
        if metrics.get("compounded_sales_growth", 0) >= 15:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "pro",
                    "rule_id": "P1",
                    "text": "Sales growth has been strong over the observed period.",
                    "confidence_pct": 84,
                }
            )
        if metrics.get("compounded_profit_growth", 0) >= 15:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "pro",
                    "rule_id": "P2",
                    "text": "Profit growth has outpaced the peer set.",
                    "confidence_pct": 81,
                }
            )
        if metrics.get("stock_price_cagr", 0) >= 10:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "pro",
                    "rule_id": "P3",
                    "text": "Share price CAGR has been attractive over the period.",
                    "confidence_pct": 78,
                }
            )
        if metrics.get("roe", 0) >= 15:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "pro",
                    "rule_id": "P4",
                    "text": "Return on equity remains healthy and supports capital efficiency.",
                    "confidence_pct": 80,
                }
            )

        if metrics.get("compounded_sales_growth", 0) < 6:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "con",
                    "rule_id": "C1",
                    "text": "Sales growth has been weak over the observed period.",
                    "confidence_pct": 76,
                }
            )
        if metrics.get("compounded_profit_growth", 0) < 6:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "con",
                    "rule_id": "C2",
                    "text": "Profit growth appears subdued relative to expectations.",
                    "confidence_pct": 74,
                }
            )
        if metrics.get("stock_price_cagr", 0) < 3:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "con",
                    "rule_id": "C3",
                    "text": "Share price CAGR is not compelling over the period.",
                    "confidence_pct": 72,
                }
            )
        if metrics.get("roe", 0) < 10:
            rows.append(
                {
                    "company_id": company_id,
                    "type": "con",
                    "rule_id": "C4",
                    "text": "Return on equity is below the threshold for strong capital allocation.",
                    "confidence_pct": 73,
                }
            )

        if not any(
            row["type"] == "pro" for row in rows if row["company_id"] == company_id
        ):
            rows.append(
                {
                    "company_id": company_id,
                    "type": "pro",
                    "rule_id": "P5",
                    "text": "The company shows neutral fundamentals with no strong positive signal in the parsed metrics.",
                    "confidence_pct": 60,
                }
            )
        if not any(
            row["type"] == "con" for row in rows if row["company_id"] == company_id
        ):
            rows.append(
                {
                    "company_id": company_id,
                    "type": "con",
                    "rule_id": "C5",
                    "text": "The company shows neutral fundamentals with no clear negative signal in the parsed metrics.",
                    "confidence_pct": 60,
                }
            )

    pros_cons_df = pd.DataFrame(rows)
    pros_cons_df.to_csv(output_dir / "pros_cons_generated.csv", index=False)
    LOGGER.info(
        "Wrote %d pros/cons entries to %s",
        len(pros_cons_df),
        output_dir / "pros_cons_generated.csv",
    )
    return pros_cons_df
