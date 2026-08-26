"""
01 — Home Screen
Enterprise KPI overview, sector donut chart, top quality companies.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.utils.chart_theme import create_kpi_card, get_sector_color
from src.dashboard.utils.db import (
    get_available_years,
    get_companies,
    get_market_cap,
    get_ratios,
    get_sectors,
    safe_value,
)


def _icon(symbol: str) -> str:
    icons = {
        "roe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19h16"/><path d="M7 15l3-3 3 2 4-6"/><path d="M17 8h2v2"/></svg>',
        "pe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h18"/><path d="M7 7v10"/><path d="M17 7v10"/></svg>',
        "de": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v18"/><rect x="4" y="7" width="16" height="10" rx="2"/></svg>',
        "companies": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
        "growth": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 17l4-4 3 3 7-8 4 4"/><path d="M20 8h-4V4"/></svg>',
        "debt": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14"/><path d="M12 5l7 7-7 7-7-7z"/></svg>',
    }
    return icons.get(symbol, "")


def render() -> None:
    years = get_available_years()
    if years:
        if (
            "selected_year" not in st.session_state
            or st.session_state.selected_year not in years
        ):
            st.session_state.selected_year = years[-1]
        yr = st.session_state.selected_year
    else:
        yr = None

    ratios = get_ratios()
    sectors_df = get_sectors()
    companies = get_companies()
    market_cap = get_market_cap()

    if yr is not None:
        r_yr = ratios[ratios["year"] == yr]
    else:
        r_yr = ratios

    if r_yr.empty:
        st.warning("No data available for the selected year.")
        return

    latest = r_yr.sort_values("year", ascending=False).drop_duplicates(
        subset=["company_id"], keep="first"
    )
    mc_yr = market_cap[market_cap["year"] == yr] if yr else market_cap
    mc_latest = (
        mc_yr.sort_values("year", ascending=False).drop_duplicates(
            subset=["company_id"], keep="first"
        )
        if not mc_yr.empty
        else pd.DataFrame()
    )

    avg_roe = latest["return_on_equity_pct"].median()
    median_de = latest["debt_to_equity"].median()
    total_co = latest["company_id"].nunique()
    rev_cagr = (
        latest["revenue_cagr_5yr"].median()
        if "revenue_cagr_5yr" in latest.columns
        else None
    )
    debt_free = (
        (latest["debt_free_label"] == "Debt Free").sum()
        if "debt_free_label" in latest.columns
        else 0
    )
    median_pe = (
        mc_latest["pe_ratio"].median()
        if not mc_latest.empty and "pe_ratio" in mc_latest.columns
        else None
    )

    cagr_str = safe_value(rev_cagr, ".1f")
    if cagr_str != "N/A":
        cagr_str += "%"

    st.markdown(
        f'<div class="section-header"><span class="section-title">Key Metrics</span><span class="section-subtitle">FY {yr}</span></div>',
        unsafe_allow_html=True,
    )

    kpis = [
        ("ROE", safe_value(avg_roe, ".1f") + "%", None, None, _icon("roe")),
        ("P/E", safe_value(median_pe, ".1f"), None, None, _icon("pe")),
        ("D/E", safe_value(median_de, ".2f"), None, None, _icon("de")),
        ("Companies", str(total_co), None, None, _icon("companies")),
        ("Rev CAGR", cagr_str, None, None, _icon("growth")),
        ("Debt Free", str(debt_free), None, None, _icon("debt")),
    ]

    cols = st.columns(6, gap="small")
    for i, (label, val, trend, tv, icon) in enumerate(kpis):
        with cols[i]:
            st.markdown(
                create_kpi_card(label, val, trend, tv, icon=icon),
                unsafe_allow_html=True,
            )

    col_left, col_right = st.columns([1.1, 0.9], gap="large")

    with col_left:
        st.markdown(
            '<div class="section-header"><span class="section-title">Sector Distribution</span></div>',
            unsafe_allow_html=True,
        )
        if not sectors_df.empty and "broad_sector" in sectors_df.columns:
            sc = sectors_df["broad_sector"].value_counts().reset_index()
            sc.columns = ["Sector", "Count"]
            sc_colors = [get_sector_color(s) for s in sc["Sector"]]

            fig = px.pie(
                sc,
                values="Count",
                names="Sector",
                hole=0.5,
                color_discrete_sequence=sc_colors,
            )
            fig.update_layout(
                height=380,
                margin=dict(t=10, b=10, l=10, r=10),
                legend=dict(
                    orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5
                ),
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                marker=dict(line=dict(color="white", width=2)),
                hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>",
            )
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": True, "displaylogo": False},
            )
        else:
            st.info("Sector data not available")

    with col_right:
        st.markdown(
            '<div class="section-header"><span class="section-title">Top Quality Companies</span></div>',
            unsafe_allow_html=True,
        )
        if "composite_quality_score" in latest.columns:
            top5 = latest.nlargest(5, "composite_quality_score")[
                [
                    "company_id",
                    "composite_quality_score",
                    "return_on_equity_pct",
                    "return_on_capital_employed_pct",
                    "debt_to_equity",
                ]
            ].copy()
            name_map = dict(zip(companies["company_id"], companies["company_name"]))
            top5["Company"] = (
                top5["company_id"].map(name_map).fillna(top5["company_id"])
            )
            top5["ROE %"] = pd.to_numeric(
                top5["return_on_equity_pct"], errors="coerce"
            ).round(1)
            top5["ROCE %"] = pd.to_numeric(
                top5["return_on_capital_employed_pct"], errors="coerce"
            ).round(1)
            top5["D/E"] = pd.to_numeric(top5["debt_to_equity"], errors="coerce").round(
                2
            )
            table = top5[
                ["Company", "composite_quality_score", "ROE %", "ROCE %", "D/E"]
            ].rename(columns={"composite_quality_score": "Quality Score"})
            table["Quality Score"] = table["Quality Score"].round(2)
            st.dataframe(
                table.reset_index(drop=True),
                use_container_width=True,
                hide_index=True,
                height=280,
            )
        else:
            st.info("Quality score data not available.")
