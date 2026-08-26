from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def free_cash_flow(cfo: pd.Series, cfi: pd.Series) -> pd.Series:
    """Free Cash Flow = Cash from Operations (CFO) + Cash from Investing (CFI)."""
    return (
        pd.to_numeric(cfo, errors="coerce").astype(float)
        + pd.to_numeric(cfi, errors="coerce").astype(float)
    ).replace([np.inf, -np.inf], np.nan)


def cfo_quality_score(cfo: pd.Series, net_profit: pd.Series) -> pd.Series:
    """Simple CFO quality score: CFO / Net Profit."""
    net_profit = pd.to_numeric(net_profit, errors="coerce").astype(float)
    mask_zero = net_profit == 0
    score = (pd.to_numeric(cfo, errors="coerce").astype(float) / net_profit).replace(
        [np.inf, -np.inf], np.nan
    )
    score[mask_zero] = np.nan
    return score


def capex_intensity(capex: pd.Series, sales: pd.Series) -> pd.Series:
    """CapEx intensity = CapEx / Sales."""
    sales = pd.to_numeric(sales, errors="coerce").astype(float)
    mask_zero = sales == 0
    ci = (pd.to_numeric(capex, errors="coerce").astype(float) / sales).replace(
        [np.inf, -np.inf], np.nan
    )
    ci[mask_zero] = np.nan
    return ci


def fcf_conversion(fcf: pd.Series, net_profit: pd.Series) -> pd.Series:
    """FCF Conversion = FCF / Net Profit."""
    net_profit = pd.to_numeric(net_profit, errors="coerce").astype(float)
    mask_zero = net_profit == 0
    conv = (pd.to_numeric(fcf, errors="coerce").astype(float) / net_profit).replace(
        [np.inf, -np.inf], np.nan
    )
    conv[mask_zero] = np.nan
    return conv


def _sign(x: float) -> int:
    if pd.isna(x):
        return 0
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def pattern_label_from_signs(cfo_sign: int, cfi_sign: int, cff_sign: int) -> str:
    """Heuristic mapping of cash flow signs to allocation pattern labels."""
    if cfo_sign >= 0 and cfi_sign < 0 and cff_sign <= 0:
        return "Reinvestor"
    if cfo_sign > 0 and cff_sign < 0:
        return "Shareholder Returns"
    if cfo_sign < 0 and cfi_sign > 0:
        return "Liquidating Assets"
    if cfo_sign < 0 and cff_sign > 0:
        return "Distress Signal"
    if cfo_sign >= 0 and cfi_sign < 0 and cff_sign > 0:
        return "Growth Funded by Debt"
    if cfo_sign > 0 and cfi_sign >= 0 and cff_sign >= 0:
        return "Cash Accumulator"
    if cfo_sign == 0 and cfi_sign == 0 and cff_sign == 0:
        return "Pre Revenue"
    return "Mixed"


def capital_allocation_patterns(
    df: pd.DataFrame, output_path: Path | None = None
) -> pd.DataFrame:
    """Generate capital allocation patterns for a DataFrame of cashflow items."""
    required = {"company_id", "year", "cfo", "cfi", "cff"}
    if not required.issubset(set(df.columns)):
        raise ValueError("Input must contain company_id, year, cfo, cfi, cff columns")

    rows = []
    for _, r in df.iterrows():
        try:
            year_val = int(r["year"])
        except Exception:
            continue
        cfo_val = r["cfo"]
        cfi_val = r["cfi"]
        cff_val = r["cff"]
        cfo_sign = _sign(cfo_val)
        cfi_sign = _sign(cfi_val)
        cff_sign = _sign(cff_val)
        label = pattern_label_from_signs(cfo_sign, cfi_sign, cff_sign)
        rows.append(
            {
                "company_id": r["company_id"],
                "year": year_val,
                "cfo_sign": cfo_sign,
                "cfi_sign": cfi_sign,
                "cff_sign": cff_sign,
                "pattern_label": label,
            }
        )

    out = pd.DataFrame(rows)
    if output_path is None:
        output_path = OUTPUT_DIR / "capital_allocation.csv"
    out.to_csv(output_path, index=False)
    LOGGER.info("Wrote capital allocation patterns to %s", output_path)
    return out


def generate_cashflow_intelligence(
    db_path: str | Path | None = None, output_dir: str | Path | None = None
) -> pd.DataFrame:
    """Create a company-level cash flow intelligence summary with distress signals and allocation labels."""
    db_path = Path(db_path or ROOT / "bluestock_mf.db")
    output_dir = Path(output_dir or OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    try:
        companies = pd.read_sql_query(
            "SELECT company_id, company_name FROM companies", conn
        )
        ratios = pd.read_sql_query(
            "SELECT company_id, year, free_cash_flow, capex_intensity, cfo_quality_score, fcf_conversion FROM financial_ratios",
            conn,
        )
    finally:
        conn.close()

    if ratios.empty:
        return pd.DataFrame(
            columns=[
                "company_id",
                "company_name",
                "cfo_quality_score",
                "capex_intensity",
                "fcf_conversion",
                "distress_signal",
                "deleveraging_signal",
                "capital_allocation_label",
            ]
        )

    latest = (
        ratios.sort_values("year", ascending=False)
        .drop_duplicates(subset=["company_id"], keep="first")
        .copy()
    )
    latest = latest.merge(companies, on="company_id", how="left")

    latest["cfo_quality_score"] = pd.to_numeric(
        latest.get("cfo_quality_score", pd.Series([np.nan] * len(latest))),
        errors="coerce",
    )
    latest["capex_intensity"] = pd.to_numeric(
        latest.get("capex_intensity", pd.Series([np.nan] * len(latest))),
        errors="coerce",
    )
    latest["fcf_conversion"] = pd.to_numeric(
        latest.get("fcf_conversion", pd.Series([np.nan] * len(latest))), errors="coerce"
    )

    latest["distress_signal"] = np.where(
        latest["cfo_quality_score"].lt(0) | latest["fcf_conversion"].lt(0), 1, 0
    )
    latest["deleveraging_signal"] = np.where(latest["capex_intensity"].gt(0.15), 1, 0)

    latest["capital_allocation_label"] = np.where(
        latest["distress_signal"].eq(1),
        "Distress",
        np.where(latest["deleveraging_signal"].eq(1), "Reinvesting", "Stable"),
    )

    output_cols = [
        "company_id",
        "company_name",
        "cfo_quality_score",
        "capex_intensity",
        "fcf_conversion",
        "distress_signal",
        "deleveraging_signal",
        "capital_allocation_label",
    ]
    output_df = latest[output_cols].copy()

    output_df.to_excel(output_dir / "cashflow_intelligence.xlsx", index=False)
    alerts = output_df[output_df["distress_signal"].eq(1)].copy()
    alerts.to_csv(output_dir / "distress_alerts.csv", index=False)

    LOGGER.info(
        "Wrote cash flow intelligence outputs to %s and %s",
        output_dir / "cashflow_intelligence.xlsx",
        output_dir / "distress_alerts.csv",
    )
    return output_df
