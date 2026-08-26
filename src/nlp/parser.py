from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd

LOGGER = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

METRIC_ALIASES = {
    "compounded_sales_growth": ["sales growth", "compounded sales growth", "sales"],
    "compounded_profit_growth": ["profit growth", "compounded profit growth", "profit"],
    "stock_price_cagr": ["stock price", "price cagr", "stock price cagr"],
    "roe": ["roe", "return on equity"],
}


def _normalize_value(value: object) -> str:
    if pd.isna(value):
        return ""
    text = str(value).strip()
    return re.sub(r"\s+", " ", text)


def _extract_metric_and_period(text: str) -> tuple[str, str, float | None]:
    text = _normalize_value(text)
    if not text:
        return "", "", None

    period_match = re.search(
        r"(10\s+Years?|5\s+Years?|3\s+Years?|TTM|1\s+Year|Last\s+Year)",
        text,
        flags=re.IGNORECASE,
    )
    period = period_match.group(1).strip() if period_match else "Unknown"

    value_match = re.search(r"([-+]?\d+(?:\.\d+)?)\s*%?", text)
    value = None
    if value_match:
        value = float(value_match.group(1))

    lowered = text.lower()
    metric_name = ""
    if "sales" in lowered:
        metric_name = "compounded_sales_growth"
    elif "profit" in lowered:
        metric_name = "compounded_profit_growth"
    elif "stock" in lowered or "price" in lowered:
        metric_name = "stock_price_cagr"
    elif "roe" in lowered:
        metric_name = "roe"
    return metric_name, period, value


def parse_analysis_workbook(
    workbook_path: str | Path | None = None, output_dir: str | Path | None = None
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse the analysis workbook into structured rows and failure rows."""
    workbook_path = Path(workbook_path or ROOT / "data" / "processed" / "analysis.xlsx")
    output_dir = Path(output_dir or OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not workbook_path.exists():
        raise FileNotFoundError(f"Analysis workbook not found: {workbook_path}")

    df = pd.read_excel(workbook_path, sheet_name="Analysis")
    if df.empty:
        return pd.DataFrame(
            columns=["company_id", "metric_name", "period", "value_pct", "raw_value"]
        ), pd.DataFrame(columns=["company_id", "reason"])

    # The workbook ships with a header row and one row per company/period combination.
    # The company IDs sit in the second column and the metric values occupy the remaining columns.
    header = list(df.columns)
    rows = []
    failures = []

    for index, row in df.iterrows():
        if index == 0:
            continue
        values = [row.iloc[i] for i in range(min(len(header), len(row)))]
        if not values:
            continue

        company_id = None
        if len(values) > 1:
            candidate = str(values[1]).strip()
            if re.fullmatch(r"[A-Z0-9._-]+", candidate):
                company_id = candidate

        if company_id is None:
            continue

        for idx, raw_value in enumerate(values[2:], start=2):
            text = _normalize_value(raw_value)
            if not text:
                continue
            metric_name = ""
            if idx == 2:
                metric_name = "compounded_sales_growth"
            elif idx == 3:
                metric_name = "compounded_profit_growth"
            elif idx == 4:
                metric_name = "stock_price_cagr"
            elif idx == 5:
                metric_name = "roe"
            _, period, value = _extract_metric_and_period(text)
            if metric_name and value is not None:
                rows.append(
                    {
                        "company_id": company_id,
                        "metric_name": metric_name,
                        "period": period,
                        "value_pct": value,
                        "raw_value": text,
                    }
                )
            else:
                failures.append(
                    {"company_id": company_id, "reason": f"Unable to parse: {text}"}
                )

    parsed_df = pd.DataFrame(rows)
    failures_df = pd.DataFrame(failures, columns=["company_id", "reason"])

    parsed_df.to_csv(output_dir / "analysis_parsed.csv", index=False)
    failures_df.to_csv(output_dir / "parse_failures.csv", index=False)

    LOGGER.info(
        "Parsed %d rows and wrote %s and %s",
        len(parsed_df),
        output_dir / "analysis_parsed.csv",
        output_dir / "parse_failures.csv",
    )
    return parsed_df, failures_df
