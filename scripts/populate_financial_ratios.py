from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from src.analytics import cagr, ratios
from src.analytics import cashflow_kpis as cf

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "bluestock_mf.db"
PROCESSED = ROOT / "data" / "processed"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def _resolve_series(df: pd.DataFrame, names: list[str]) -> pd.Series:
    for name in names:
        if name in df.columns:
            return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index)


def _to_int(value: float | None) -> int | None:
    if pd.isna(value):
        return None
    try:
        return int(value)
    except Exception:
        try:
            return int(str(value).split()[0])
        except Exception:
            return None


def _prepare_frame(df: pd.DataFrame) -> pd.DataFrame:
    prepared = df.copy()
    prepared = prepared.loc[:, ~prepared.columns.duplicated()]
    if "company_id" in prepared.columns:
        prepared["company_id"] = prepared["company_id"].apply(
            lambda x: str(x).strip() if pd.notna(x) else pd.NA
        )
        prepared["company_id"] = prepared["company_id"].replace(
            {"nan": pd.NA, "None": pd.NA, "": pd.NA}
        )
    if "year" in prepared.columns:
        prepared["year"] = pd.to_numeric(prepared["year"], errors="coerce")
    prepared = prepared.dropna(subset=["year"]).copy()
    prepared = prepared.dropna(subset=["company_id"]).copy()
    prepared = prepared.drop_duplicates(subset=["company_id", "year"], keep="last")

    prepared["revenue"] = _resolve_series(
        prepared, ["revenue", "sales", "total_income", "turnover", "net_sales"]
    )
    prepared["net_profit"] = _resolve_series(
        prepared,
        ["net_profit", "pat", "profit_after_tax", "net_income", "netincome", "profit"],
    )
    prepared["operating_profit"] = _resolve_series(
        prepared, ["operating_profit", "ebit", "operating_income", "op_profit"]
    )
    prepared["equity"] = _resolve_series(
        prepared,
        ["equity", "shareholder_equity", "total_equity", "net_worth", "equity_capital"],
    )
    prepared["assets"] = _resolve_series(
        prepared, ["assets", "total_assets", "total_asset"]
    )
    prepared["total_debt"] = _resolve_series(
        prepared,
        ["total_debt", "borrowings", "debt", "long_term_debt", "borrowings_and_debt"],
    )
    prepared["cash"] = _resolve_series(
        prepared,
        ["cash", "cash_and_equivalents", "cash_balance", "cash_and_bank_balance"],
    )
    prepared["interest"] = _resolve_series(
        prepared,
        [
            "interest",
            "interest_expense",
            "finance_cost",
            "finance_costs",
            "interest_charge",
        ],
    )
    prepared["cfo"] = _resolve_series(
        prepared,
        [
            "cfo",
            "cash_from_operations",
            "operating_activity",
            "cash_from_operating_activities",
        ],
    )
    prepared["cfi"] = _resolve_series(
        prepared,
        [
            "cfi",
            "investing_activity",
            "cash_from_investing_activities",
            "investing_cash_flow",
        ],
    )
    prepared["cff"] = _resolve_series(
        prepared,
        [
            "cff",
            "financing_activity",
            "cash_from_financing_activities",
            "financing_cash_flow",
        ],
    )
    prepared["eps"] = _resolve_series(
        prepared, ["eps", "earnings_per_share", "basic_eps", "diluted_eps"]
    )
    prepared["capex"] = _resolve_series(
        prepared, ["capex", "capital_expenditure", "capital_spending"]
    )
    return prepared


def _compute_cagr_columns(df: pd.DataFrame) -> pd.DataFrame:
    for metric, col_name in (
        ("revenue", "revenue"),
        ("pat", "net_profit"),
        ("eps", "eps"),
    ):
        for years in (3, 5, 10):
            values = []
            for cid, group in df.groupby("company_id"):
                grp = group.sort_values("year")
                if grp.shape[0] < years + 1:
                    values.extend([None] * len(group))
                    continue
                start = grp.iloc[-(years + 1)][col_name]
                end = grp.iloc[-1][col_name]
                val, _ = cagr.compute_cagr_flag(start, end, years)
                values.extend([val] * len(group))
            df[f"{metric}_cagr_{years}yr"] = values
    return df


def compute_and_insert(df: pd.DataFrame) -> int:
    import sqlite3

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    df = _prepare_frame(df)
    if df.empty:
        conn.close()
        return 0

    capital_employed = df["equity"] + df["total_debt"]
    df["net_profit_margin_pct"] = ratios.net_profit_margin(
        df["revenue"], df["net_profit"]
    )
    df["operating_profit_margin_pct"] = ratios.operating_profit_margin(
        df["operating_profit"], df["revenue"]
    )
    df["return_on_equity_pct"] = ratios.return_on_equity(df["net_profit"], df["equity"])
    df["return_on_capital_employed_pct"] = ratios.return_on_capital_employed(
        df["operating_profit"], capital_employed
    )
    df["return_on_assets_pct"] = ratios.return_on_assets(df["net_profit"], df["assets"])
    df["debt_to_equity"] = ratios.debt_to_equity(
        df["total_debt"], df["equity"], borrowings_col=df["total_debt"]
    )
    df["interest_coverage"] = ratios.interest_coverage_ratio(
        df["operating_profit"], df["interest"]
    )
    df["net_debt"] = ratios.net_debt(df["total_debt"], df["cash"])
    df["asset_turnover"] = ratios.asset_turnover(df["revenue"], df["assets"])
    df["debt_free_label"] = ratios.debt_free_label(df["total_debt"])
    df["high_leverage_flag"] = ratios.high_leverage_flag(df["total_debt"], df["equity"])
    df["icr_warning"] = ratios.icr_warning(df["operating_profit"], df["interest"])
    df["free_cash_flow"] = cf.free_cash_flow(df["cfo"], df["cfi"])
    df["cfo_quality_score"] = cf.cfo_quality_score(df["cfo"], df["net_profit"])
    df["capex_intensity"] = cf.capex_intensity(df["capex"], df["revenue"])
    df["fcf_conversion"] = cf.fcf_conversion(df["free_cash_flow"], df["net_profit"])
    capex_component = 1.0 / (
        1.0 + np.maximum(np.abs(df["capex_intensity"].fillna(0.0)), 1e-9)
    )
    df["composite_quality_score"] = (
        df["cfo_quality_score"].fillna(0.0)
        + df["fcf_conversion"].fillna(0.0)
        + capex_component
    ) / 3.0
    df = _compute_cagr_columns(df)

    insert_cols = [
        "company_id",
        "year",
        "net_profit_margin_pct",
        "operating_profit_margin_pct",
        "return_on_equity_pct",
        "return_on_capital_employed_pct",
        "return_on_assets_pct",
        "debt_to_equity",
        "interest_coverage",
        "net_debt",
        "asset_turnover",
        "free_cash_flow",
        "revenue_cagr_3yr",
        "revenue_cagr_5yr",
        "revenue_cagr_10yr",
        "pat_cagr_3yr",
        "pat_cagr_5yr",
        "pat_cagr_10yr",
        "eps_cagr_3yr",
        "eps_cagr_5yr",
        "eps_cagr_10yr",
        "capex_intensity",
        "cfo_quality_score",
        "fcf_conversion",
        "composite_quality_score",
        "debt_free_label",
        "high_leverage_flag",
        "icr_warning",
    ]

    rows = []
    for _, r in df.iterrows():
        rows.append(
            (
                r.get("company_id"),
                _to_int(r.get("year")),
                (
                    float(r.get("net_profit_margin_pct"))
                    if pd.notna(r.get("net_profit_margin_pct"))
                    else None
                ),
                (
                    float(r.get("operating_profit_margin_pct"))
                    if pd.notna(r.get("operating_profit_margin_pct"))
                    else None
                ),
                (
                    float(r.get("return_on_equity_pct"))
                    if pd.notna(r.get("return_on_equity_pct"))
                    else None
                ),
                (
                    float(r.get("return_on_capital_employed_pct"))
                    if pd.notna(r.get("return_on_capital_employed_pct"))
                    else None
                ),
                (
                    float(r.get("return_on_assets_pct"))
                    if pd.notna(r.get("return_on_assets_pct"))
                    else None
                ),
                (
                    float(r.get("debt_to_equity"))
                    if pd.notna(r.get("debt_to_equity"))
                    else None
                ),
                (
                    float(r.get("interest_coverage"))
                    if pd.notna(r.get("interest_coverage"))
                    else None
                ),
                float(r.get("net_debt")) if pd.notna(r.get("net_debt")) else None,
                (
                    float(r.get("asset_turnover"))
                    if pd.notna(r.get("asset_turnover"))
                    else None
                ),
                (
                    float(r.get("free_cash_flow"))
                    if pd.notna(r.get("free_cash_flow"))
                    else None
                ),
                (
                    float(r.get("revenue_cagr_3yr"))
                    if pd.notna(r.get("revenue_cagr_3yr"))
                    else None
                ),
                (
                    float(r.get("revenue_cagr_5yr"))
                    if pd.notna(r.get("revenue_cagr_5yr"))
                    else None
                ),
                (
                    float(r.get("revenue_cagr_10yr"))
                    if pd.notna(r.get("revenue_cagr_10yr"))
                    else None
                ),
                (
                    float(r.get("pat_cagr_3yr"))
                    if pd.notna(r.get("pat_cagr_3yr"))
                    else None
                ),
                (
                    float(r.get("pat_cagr_5yr"))
                    if pd.notna(r.get("pat_cagr_5yr"))
                    else None
                ),
                (
                    float(r.get("pat_cagr_10yr"))
                    if pd.notna(r.get("pat_cagr_10yr"))
                    else None
                ),
                (
                    float(r.get("eps_cagr_3yr"))
                    if pd.notna(r.get("eps_cagr_3yr"))
                    else None
                ),
                (
                    float(r.get("eps_cagr_5yr"))
                    if pd.notna(r.get("eps_cagr_5yr"))
                    else None
                ),
                (
                    float(r.get("eps_cagr_10yr"))
                    if pd.notna(r.get("eps_cagr_10yr"))
                    else None
                ),
                (
                    float(r.get("capex_intensity"))
                    if pd.notna(r.get("capex_intensity"))
                    else None
                ),
                (
                    float(r.get("cfo_quality_score"))
                    if pd.notna(r.get("cfo_quality_score"))
                    else None
                ),
                (
                    float(r.get("fcf_conversion"))
                    if pd.notna(r.get("fcf_conversion"))
                    else None
                ),
                (
                    float(r.get("composite_quality_score"))
                    if pd.notna(r.get("composite_quality_score"))
                    else None
                ),
                r.get("debt_free_label"),
                (
                    float(r.get("high_leverage_flag"))
                    if pd.notna(r.get("high_leverage_flag"))
                    else None
                ),
                r.get("icr_warning"),
            )
        )

    placeholders = ",".join(["?"] * len(insert_cols))
    query = f"INSERT INTO financial_ratios ({', '.join(insert_cols)}) VALUES ({placeholders})"
    cur.executemany(query, rows)
    conn.commit()
    inserted = cur.rowcount
    conn.close()
    return inserted


def main():
    files = [p for p in PROCESSED.glob("*.csv") if p.exists()]
    if not files:
        LOGGER.error(
            "No financial input CSVs found under %s. Aborting population.", PROCESSED
        )
        return

    total_inserted = 0
    for f in files:
        LOGGER.info("Processing input file %s", f)
        df = pd.read_csv(f)
        inserted = compute_and_insert(df)
        LOGGER.info("Inserted %d rows from %s", inserted, f)
        total_inserted += inserted

    cap_path = OUTPUT / "capital_allocation.csv"
    try:
        parts = [
            pd.read_csv(f)[["company_id", "year", "cfo", "cfi", "cff"]]
            for f in files
            if {"company_id", "year", "cfo", "cfi", "cff"}.issubset(
                set(pd.read_csv(f).columns)
            )
        ]
        if parts:
            combined = pd.concat(parts, ignore_index=True)
            cf.capital_allocation_patterns(combined, output_path=cap_path)
    except Exception:
        LOGGER.exception("Failed to write capital allocation patterns")

    LOGGER.info("Population complete. Total rows inserted: %d", total_inserted)


if __name__ == "__main__":
    main()
