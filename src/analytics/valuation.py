"""
Valuation Engine — Sprint 4
Computes FCF Yield, PE vs Sector Median, valuation flags.
Generates: output/valuation_summary.xlsx, output/valuation_flags.csv
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
LOGGER = logging.getLogger(__name__)

DB_PATH = ROOT / "bluestock_mf.db"
DATA_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def load_data() -> dict:
    """Load all required datasets."""
    import sqlite3

    conn = sqlite3.connect(str(DB_PATH))

    companies = pd.read_sql_query("SELECT * FROM companies", conn)
    sectors = pd.read_sql_query("SELECT * FROM sectors", conn)
    market_cap = pd.read_sql_query("SELECT * FROM market_cap", conn)
    ratios = pd.read_sql_query("SELECT * FROM financial_ratios", conn)
    pl = pd.read_sql_query("SELECT * FROM profitandloss", conn)
    bs = pd.read_sql_query("SELECT * FROM balancesheet", conn)

    # Also try financial_ratios_excel for FCF
    try:
        ratios_xl = pd.read_sql_query("SELECT * FROM financial_ratios_excel", conn)
    except Exception:
        ratios_xl = pd.DataFrame()

    conn.close()

    return {
        "companies": companies,
        "sectors": sectors,
        "market_cap": market_cap,
        "ratios": ratios,
        "ratios_xl": ratios_xl,
        "pl": pl,
        "bs": bs,
    }


def compute_valuation(data: dict) -> pd.DataFrame:
    """Compute valuation metrics for all companies."""
    companies = data["companies"]
    sectors = data["sectors"]
    market_cap = data["market_cap"]
    ratios = data["ratios"]
    ratios_xl = data["ratios_xl"]
    pl = data["pl"]
    bs = data["bs"]

    # ── Latest market cap per company ──
    mc_latest = (
        market_cap.sort_values("year", ascending=False)
        .drop_duplicates(subset=["company_id"], keep="first")
        .copy()
    )

    # ── Latest ratios per company ──
    ratios_latest = (
        ratios.sort_values("year", ascending=False)
        .drop_duplicates(subset=["company_id"], keep="first")
        .copy()
    )

    # ── 5-year median PE per company ──
    pe_5yr = market_cap.copy()
    pe_5yr["pe_ratio"] = pd.to_numeric(pe_5yr["pe_ratio"], errors="coerce")
    max_year = pe_5yr["year"].max()
    pe_5yr = pe_5yr[pe_5yr["year"] >= max_year - 4]
    median_pe_5yr = pe_5yr.groupby("company_id")["pe_ratio"].median().reset_index()
    median_pe_5yr.columns = ["company_id", "5yr_median_PE"]

    # ── FCF from ratios or ratios_xl ──
    fcf_map = {}
    if "free_cash_flow" in ratios_latest.columns:
        for _, r in ratios_latest.iterrows():
            cid = r["company_id"]
            fcf = r.get("free_cash_flow")
            if pd.notna(fcf):
                fcf_map[cid] = fcf

    if not ratios_xl.empty and "free_cash_flow_cr" in ratios_xl.columns:
        import re

        def parse_year(y):
            if pd.isna(y):
                return None
            m = re.search(r"(\d{4})", str(y))
            return int(m.group(1)) if m else None

        ratios_xl["year_int"] = ratios_xl["year"].apply(parse_year)
        rxl_latest = ratios_xl.sort_values("year_int", ascending=False).drop_duplicates(
            subset=["company_id"], keep="first"
        )
        for _, r in rxl_latest.iterrows():
            cid = r["company_id"]
            if cid not in fcf_map or pd.isna(fcf_map.get(cid)):
                val = r.get("free_cash_flow_cr")
                if pd.notna(val):
                    fcf_map[cid] = val

    # ── Build valuation summary ──
    results = []

    # Sector map
    sec_map = (
        dict(zip(sectors["company_id"], sectors["broad_sector"]))
        if not sectors.empty
        else {}
    )

    # Merge PE data
    pe_map = dict(
        zip(
            mc_latest["company_id"],
            pd.to_numeric(mc_latest["pe_ratio"], errors="coerce"),
        )
    )
    pb_map = dict(
        zip(
            mc_latest["company_id"],
            pd.to_numeric(mc_latest["pb_ratio"], errors="coerce"),
        )
    )
    ev_ebitda_map = dict(
        zip(
            mc_latest["company_id"],
            pd.to_numeric(mc_latest["ev_ebitda"], errors="coerce"),
        )
    )
    mcap_map = dict(
        zip(
            mc_latest["company_id"],
            pd.to_numeric(mc_latest["market_cap_crore"], errors="coerce"),
        )
    )

    name_map = dict(zip(companies["company_id"], companies["company_name"]))

    all_company_ids = companies["company_id"].dropna().unique().tolist()

    for cid in all_company_ids:
        sector = sec_map.get(cid, "Unknown")
        pe = pe_map.get(cid, np.nan)
        pb = pb_map.get(cid, np.nan)
        ev_eb = ev_ebitda_map.get(cid, np.nan)
        mcap = mcap_map.get(cid, np.nan)
        fcf = fcf_map.get(cid, np.nan)

        # FCF Yield = FCF / Market Cap * 100
        fcf_yield = (
            (fcf / mcap * 100)
            if (pd.notna(fcf) and pd.notna(mcap) and mcap > 0)
            else np.nan
        )

        # 5yr median PE
        med_pe_row = median_pe_5yr[median_pe_5yr["company_id"] == cid]
        med_pe = med_pe_row["5yr_median_PE"].iloc[0] if not med_pe_row.empty else np.nan

        results.append(
            {
                "company_id": cid,
                "company_name": name_map.get(cid, cid),
                "sector": sector,
                "PE": pe,
                "PB": pb,
                "EV_EBITDA": ev_eb,
                "FCF_yield_pct": round(fcf_yield, 2) if pd.notna(fcf_yield) else np.nan,
                "5yr_median_PE": round(med_pe, 2) if pd.notna(med_pe) else np.nan,
                "market_cap_crore": mcap,
            }
        )

    df = pd.DataFrame(results)

    # ── Sector Median PE ──
    sector_median_pe = df.groupby("sector")["PE"].median().to_dict()
    df["sector_median_PE"] = df["sector"].map(sector_median_pe)

    # PE vs Sector Median %
    df["PE_vs_sector_median_pct"] = np.where(
        (df["sector_median_PE"].notna()) & (df["sector_median_PE"] != 0),
        (
            (df["PE"] - df["sector_median_PE"]) / df["sector_median_PE"].abs() * 100
        ).round(2),
        np.nan,
    )

    # ── Valuation Flag ──
    def _flag(row):
        pe = row["PE"]
        pe_vs = row["PE_vs_sector_median_pct"]
        fcf_y = row["FCF_yield_pct"]

        discount_score = 0
        caution_score = 0

        # PE-based signals
        if pd.notna(pe_vs):
            if pe_vs < -20:
                discount_score += 2
            elif pe_vs < -10:
                discount_score += 1
            elif pe_vs > 30:
                caution_score += 2
            elif pe_vs > 15:
                caution_score += 1

        # FCF yield signal
        if pd.notna(fcf_y):
            if fcf_y > 5:
                discount_score += 1
            elif fcf_y < 0:
                caution_score += 1

        # PE absolute
        if pd.notna(pe):
            if pe > 80:
                caution_score += 1
            elif pe < 15 and pe > 0:
                discount_score += 1

        if discount_score > caution_score:
            return "Discount"
        elif caution_score > discount_score:
            return "Caution"
        else:
            return "Fair"

    df["flag"] = df.apply(_flag, axis=1)

    return df


def main():
    """Generate valuation outputs."""
    LOGGER.info("Starting Valuation Engine...")

    data = load_data()
    df = compute_valuation(data)

    LOGGER.info("Valuation computed for %d companies", len(df))

    # ── Output columns ──
    output_cols = [
        "company_id",
        "company_name",
        "sector",
        "PE",
        "PB",
        "EV_EBITDA",
        "FCF_yield_pct",
        "5yr_median_PE",
        "PE_vs_sector_median_pct",
        "flag",
    ]

    summary = df[output_cols].copy()

    # ── Save valuation_summary.xlsx ──
    summary_path = OUTPUT_DIR / "valuation_summary.xlsx"
    summary.to_excel(summary_path, index=False, sheet_name="Valuation Summary")
    LOGGER.info("Saved %s (%d companies)", summary_path.name, len(summary))

    # ── Save valuation_flags.csv (Caution & Discount only) ──
    flags_df = summary[summary["flag"].isin(["Caution", "Discount"])].copy()
    flags_path = OUTPUT_DIR / "valuation_flags.csv"
    flags_df.to_csv(flags_path, index=False, encoding="utf-8-sig")
    LOGGER.info("Saved %s (%d flagged companies)", flags_path.name, len(flags_df))

    # ── Summary stats ──
    flag_counts = summary["flag"].value_counts()
    LOGGER.info("Flag distribution:\n%s", flag_counts.to_string())

    return summary


if __name__ == "__main__":
    result = main()
    print(f"\nValuation complete: {len(result)} companies")
    print(result["flag"].value_counts())
