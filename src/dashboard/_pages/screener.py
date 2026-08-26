"""
03 — Screener
10 sidebar sliders, preset buttons, live filtering, CSV export.
"""

from __future__ import annotations

import io

import pandas as pd
import streamlit as st

from src.dashboard.utils.db import (
    get_companies,
    get_market_cap,
    get_ratios,
    get_ratios_excel,
    get_sectors,
)

# ── Preset Definitions ──
PRESETS: dict[str, dict[str, tuple[float, float]]] = {
    "Quality": {
        "ROE %": (15.0, 100.0),
        "Debt/Equity": (0.0, 0.5),
        "Revenue CAGR %": (10.0, 100.0),
    },
    "Value": {
        "P/E": (0.0, 20.0),
        "P/B": (0.0, 3.0),
        "Dividend Yield %": (1.0, 20.0),
    },
    "Growth": {
        "Revenue CAGR %": (15.0, 100.0),
        "PAT CAGR %": (15.0, 100.0),
        "ROE %": (12.0, 100.0),
    },
    "Dividend": {
        "Dividend Yield %": (2.0, 20.0),
        "ROE %": (10.0, 100.0),
    },
    "Debt Free": {
        "Debt/Equity": (0.0, 0.01),
    },
    "Turnaround": {
        "ROE %": (-50.0, 10.0),
        "Revenue CAGR %": (5.0, 100.0),
    },
}


def render() -> None:
    st.markdown("# 🔍 Stock Screener")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    # ── Load & merge data ──
    ratios = get_ratios()
    ratios_xl = get_ratios_excel()
    companies = get_companies()
    sectors = get_sectors()
    market_cap = get_market_cap()

    # Get latest year per company from ratios
    latest_ratios = (
        ratios.sort_values("year", ascending=False)
        .drop_duplicates(subset=["company_id"], keep="first")
        .copy()
    )

    # Get latest year per company from market cap
    mc_latest = market_cap.sort_values("year", ascending=False).drop_duplicates(
        subset=["company_id"], keep="first"
    )

    # Get latest from ratios_xl for FCF and other missing fields
    if not ratios_xl.empty and "year_int" in ratios_xl.columns:
        rxl_latest = ratios_xl.sort_values("year_int", ascending=False).drop_duplicates(
            subset=["company_id"], keep="first"
        )
    else:
        rxl_latest = pd.DataFrame()

    # Merge everything
    merged = latest_ratios.copy()

    # Merge company names
    name_map = dict(zip(companies["company_id"], companies["company_name"]))
    merged["Company"] = merged["company_id"].map(name_map).fillna(merged["company_id"])

    # Merge sectors
    if not sectors.empty:
        sec_map = dict(zip(sectors["company_id"], sectors["broad_sector"]))
        merged["Sector"] = merged["company_id"].map(sec_map).fillna("N/A")
    else:
        merged["Sector"] = "N/A"

    # Merge market cap fields
    if not mc_latest.empty:
        mc_cols = {}
        for col in [
            "pe_ratio",
            "pb_ratio",
            "dividend_yield_pct",
            "ev_ebitda",
            "market_cap_crore",
        ]:
            if col in mc_latest.columns:
                mc_cols[col] = dict(zip(mc_latest["company_id"], mc_latest[col]))
        for col, mapping in mc_cols.items():
            merged[col] = merged["company_id"].map(mapping)

    # Merge FCF from Excel ratios if missing
    if not rxl_latest.empty and "free_cash_flow_cr" in rxl_latest.columns:
        fcf_map = dict(zip(rxl_latest["company_id"], rxl_latest["free_cash_flow_cr"]))
        if (
            "free_cash_flow" not in merged.columns
            or merged["free_cash_flow"].isna().all()
        ):
            merged["free_cash_flow"] = merged["company_id"].map(fcf_map)

    # ── Normalize column access ──
    def _col(df: pd.DataFrame, name: str) -> pd.Series:
        if name in df.columns:
            return pd.to_numeric(df[name], errors="coerce")
        return pd.Series(float("nan"), index=df.index)

    # ── Sidebar Presets ──
    st.sidebar.markdown(
        "<div style='font-size: 1.1rem; font-weight: 600; margin-bottom: 0.75rem;'>⚡ Presets</div>",
        unsafe_allow_html=True,
    )
    preset_cols = st.sidebar.columns(3)
    active_preset = None
    for i, (preset_name, _) in enumerate(PRESETS.items()):
        with preset_cols[i % 3]:
            if st.button(
                preset_name, key=f"preset_{preset_name}", use_container_width=True
            ):
                active_preset = preset_name
                st.rerun()

    st.sidebar.markdown("<div style='margin: 1rem 0;'></div>", unsafe_allow_html=True)
    st.sidebar.markdown(
        "<div style='font-size: 1.1rem; font-weight: 600; margin-bottom: 0.75rem;'>🎚️ Filters</div>",
        unsafe_allow_html=True,
    )

    # Determine ranges
    def _range(series: pd.Series) -> tuple[float, float]:
        s = series.dropna()
        if s.empty:
            return 0.0, 100.0
        return float(s.min()), float(s.max())

    roe_series = _col(merged, "return_on_equity_pct")
    de_series = _col(merged, "debt_to_equity")
    fcf_series = _col(merged, "free_cash_flow")
    rev_cagr = _col(merged, "revenue_cagr_5yr")
    pat_cagr = _col(merged, "pat_cagr_5yr")
    opm_series = (
        _col(merged, "operating_profit_margin_pct")
        if "operating_profit_margin_pct" in merged.columns
        else _col(merged, "net_profit_margin_pct")
    )
    pe_series = _col(merged, "pe_ratio")
    pb_series = _col(merged, "pb_ratio")
    div_series = _col(merged, "dividend_yield_pct")
    icr_series = _col(merged, "interest_coverage")

    # Apply preset defaults
    preset_vals = PRESETS.get(active_preset, {}) if active_preset else {}

    def _slider(
        label: str, series: pd.Series, key: str, preset_key: str
    ) -> tuple[float, float]:
        lo, hi = _range(series)
        if hi - lo < 0.01:
            hi = lo + 1.0
        default = preset_vals.get(preset_key, (lo, hi))
        d_lo = max(lo, default[0])
        d_hi = min(hi, default[1])
        if d_lo > d_hi:
            d_lo, d_hi = lo, hi
        return st.sidebar.slider(label, lo, hi, (d_lo, d_hi), key=key)

    roe_range = _slider("ROE %", roe_series, "s_roe", "ROE %")
    de_range = _slider("Debt/Equity", de_series, "s_de", "Debt/Equity")
    fcf_range = _slider("FCF (₹ Cr)", fcf_series, "s_fcf", "FCF (₹ Cr)")
    rev_cagr_range = _slider("Revenue CAGR %", rev_cagr, "s_rev", "Revenue CAGR %")
    pat_cagr_range = _slider("PAT CAGR %", pat_cagr, "s_pat", "PAT CAGR %")
    opm_range = _slider("Operating Margin %", opm_series, "s_opm", "Operating Margin %")
    pe_range = _slider("P/E", pe_series, "s_pe", "P/E")
    pb_range = _slider("P/B", pb_series, "s_pb", "P/B")
    div_range = _slider("Dividend Yield %", div_series, "s_div", "Dividend Yield %")
    icr_range = _slider("Interest Coverage", icr_series, "s_icr", "Interest Coverage")

    # ── Apply filters ──
    mask = pd.Series(True, index=merged.index)

    def _apply(series: pd.Series, rng: tuple[float, float]) -> pd.Series:
        return series.fillna(rng[0]).between(rng[0], rng[1])

    mask &= _apply(roe_series, roe_range)
    mask &= _apply(de_series, de_range)
    mask &= _apply(fcf_series, fcf_range)
    mask &= _apply(rev_cagr, rev_cagr_range)
    mask &= _apply(pat_cagr, pat_cagr_range)
    mask &= _apply(opm_series, opm_range)
    mask &= _apply(pe_series, pe_range)
    mask &= _apply(pb_series, pb_range)
    mask &= _apply(div_series, div_range)
    mask &= _apply(icr_series, icr_range)

    filtered = merged[mask].copy()

    # ── Results ──
    if active_preset:
        st.markdown(
            f"<div class='info-card' style='padding: 1rem; margin-bottom: 1rem;'>🎯 Preset: <strong>{active_preset}</strong> applied</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        f"<div class='section-header' style='margin-top: 0;'>📋 Results: <strong>{len(filtered)}</strong> companies match</div>",
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    # Display table
    display_cols = ["company_id", "Company", "Sector"]
    optional_cols = [
        ("return_on_equity_pct", "ROE %"),
        ("return_on_capital_employed_pct", "ROCE %"),
        ("debt_to_equity", "D/E"),
        ("free_cash_flow", "FCF"),
        ("revenue_cagr_5yr", "Rev CAGR"),
        ("pat_cagr_5yr", "PAT CAGR"),
        ("pe_ratio", "P/E"),
        ("pb_ratio", "P/B"),
        ("dividend_yield_pct", "Div Yield %"),
        ("interest_coverage", "ICR"),
    ]

    rename_map = {"company_id": "Ticker"}
    for orig, label in optional_cols:
        if orig in filtered.columns:
            display_cols.append(orig)
            rename_map[orig] = label

    display_df = (
        filtered[display_cols].rename(columns=rename_map).reset_index(drop=True)
    )

    # Format numeric columns
    for col in display_df.columns:
        if col not in ["Ticker", "Company", "Sector"]:
            display_df[col] = pd.to_numeric(display_df[col], errors="coerce").round(2)

    st.dataframe(display_df, use_container_width=True, hide_index=True, height=500)

    # ── CSV Export ──
    csv_buffer = io.StringIO()
    display_df.to_csv(csv_buffer, index=False, encoding="utf-8-sig")
    st.download_button(
        label="📥 Download CSV",
        data=csv_buffer.getvalue(),
        file_name="screener_results.csv",
        mime="text/csv",
        use_container_width=True,
    )
