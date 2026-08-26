"""
02 — Company Profile
Autocomplete search, KPI cards, 10-year charts, pros & cons.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.chart_theme import (
    COLORS,
    create_company_card,
    create_kpi_card,
)
from src.dashboard.utils.db import (
    get_companies,
    get_market_cap,
    get_pl,
    get_prosandcons,
    get_ratios,
    get_ratios_excel,
    get_sectors,
    get_ticker_search_options,
    safe_value,
)


def _kpi_card(
    label: str, value: str, trend: str = None, trend_value: str = None
) -> str:
    return create_kpi_card(label, value, trend, trend_value)


def render() -> None:
    st.markdown("# 🏢 Company Profile")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    # ── Autocomplete search ──
    options = get_ticker_search_options()
    selection = st.selectbox(
        "🔍 Search Company (Ticker or Name)",
        [""] + options,
        index=0,
        placeholder="Type to search...",
    )

    if not selection:
        st.info("Select a company to view its profile.")
        return

    # Parse ticker from selection
    ticker = selection.split(" — ")[0].strip()

    # ── Load data ──
    companies = get_companies()
    sectors = get_sectors()
    ratios = get_ratios()
    ratios_xl = get_ratios_excel()
    pl_df = get_pl()
    market_cap = get_market_cap()
    proscons = get_prosandcons()

    # ── Company Info ──
    comp = companies[companies["company_id"] == ticker]
    if comp.empty:
        st.error(f"Ticker **{ticker}** not found in the database.")
        return

    comp = comp.iloc[0]
    sect = sectors[sectors["company_id"] == ticker]
    sector_name = (
        sect.iloc[0]["broad_sector"]
        if not sect.empty and "broad_sector" in sect.columns
        else "N/A"
    )
    sub_sector = sect.iloc[0].get("sub_sector", "N/A") if not sect.empty else "N/A"

    # Company card
    about = comp.get("about_company", "")
    if pd.isna(about):
        about = ""
    st.markdown(
        create_company_card(
            comp.get("company_name", ticker),
            ticker,
            sector_name,
            sub_sector,
            about[:500] if about else "No description available.",
        ),
        unsafe_allow_html=True,
    )

    # ── Latest ratios for KPIs ──
    comp_ratios = ratios[ratios["company_id"] == ticker].sort_values(
        "year", ascending=False
    )
    comp_ratios_xl = ratios_xl[ratios_xl["company_id"] == ticker].sort_values(
        "year_int" if "year_int" in ratios_xl.columns else "year", ascending=False
    )

    if not comp_ratios.empty:
        latest = comp_ratios.iloc[0]
    elif not comp_ratios_xl.empty:
        latest = comp_ratios_xl.iloc[0]
    else:
        latest = pd.Series(dtype=float)

    # ── 6 KPI Cards ──
    st.markdown(
        '<div class="section-header">📊 Key Financial Metrics (Latest Year)</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    roe_val = latest.get("return_on_equity_pct", None)
    roce_val = latest.get("return_on_capital_employed_pct", None)
    npm_val = latest.get("net_profit_margin_pct", None)
    de_val = latest.get("debt_to_equity", None)
    cagr_val = latest.get("revenue_cagr_5yr", None)
    fcf_val = latest.get("free_cash_flow", None)
    if fcf_val is None:
        fcf_val = latest.get("free_cash_flow_cr", None)

    c1, c2, c3, c4, c5, c6 = st.columns(6, gap="small")
    with c1:
        st.markdown(_kpi_card("ROE", safe_value(roe_val)), unsafe_allow_html=True)
    with c2:
        st.markdown(_kpi_card("ROCE", safe_value(roce_val)), unsafe_allow_html=True)
    with c3:
        st.markdown(
            _kpi_card("Net Margin", safe_value(npm_val)), unsafe_allow_html=True
        )
    with c4:
        st.markdown(
            _kpi_card("Debt/Equity", safe_value(de_val)), unsafe_allow_html=True
        )
    with c5:
        cagr_s = safe_value(cagr_val, ".1f")
        if cagr_s != "N/A":
            cagr_s += "%"
        st.markdown(_kpi_card("Rev CAGR 5yr", cagr_s), unsafe_allow_html=True)
    with c6:
        st.markdown(
            _kpi_card("FCF (₹ Cr)", safe_value(fcf_val, ".0f")), unsafe_allow_html=True
        )

    st.markdown("")

    # ── Charts ──
    chart_left, chart_right = st.columns(2)

    # P&L data for Revenue vs Net Profit
    comp_pl = pl_df[pl_df["company_id"] == ticker].copy()
    if "year_int" in comp_pl.columns:
        comp_pl = comp_pl.dropna(subset=["year_int"]).sort_values("year_int")
        comp_pl = comp_pl.drop_duplicates(subset=["year_int"], keep="last")

    with chart_left:
        st.markdown(
            '<div class="section-header">💰 Revenue vs Net Profit (10-Year)</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
        if not comp_pl.empty and "sales" in comp_pl.columns:
            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    x=comp_pl["year_int"],
                    y=pd.to_numeric(comp_pl["sales"], errors="coerce"),
                    name="Revenue",
                    marker=dict(
                        color=COLORS["primary_accent"],
                        line=dict(color=COLORS["card_bg"], width=1),
                    ),
                    opacity=0.8,
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=comp_pl["year_int"],
                    y=pd.to_numeric(comp_pl["net_profit"], errors="coerce"),
                    name="Net Profit",
                    mode="lines+markers",
                    line=dict(color=COLORS["success"], width=3),
                    marker=dict(size=8, color=COLORS["success"]),
                )
            )
            fig.update_layout(
                height=400,
                xaxis_title="Year",
                yaxis_title="₹ Crore",
                xaxis=dict(dtick=1),
                hovermode="x unified",
                font=dict(family="Inter, sans-serif", size=11),
                paper_bgcolor=COLORS["card_bg"],
                plot_bgcolor=COLORS["card_bg"],
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Revenue / Net Profit data not available.")

    # ROE vs ROCE over time
    with chart_right:
        st.markdown(
            '<div class="section-header">📈 ROE vs ROCE (10-Year)</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
        if not comp_ratios.empty:
            r_sorted = comp_ratios.sort_values("year")
            r_sorted = r_sorted.drop_duplicates(subset=["year"], keep="last")
            fig2 = go.Figure()
            fig2.add_trace(
                go.Scatter(
                    x=r_sorted["year"],
                    y=pd.to_numeric(r_sorted["return_on_equity_pct"], errors="coerce"),
                    name="ROE",
                    mode="lines+markers",
                    line=dict(color=COLORS["primary_green"], width=3),
                    marker=dict(size=8, color=COLORS["primary_green"]),
                )
            )
            fig2.add_trace(
                go.Scatter(
                    x=r_sorted["year"],
                    y=pd.to_numeric(
                        r_sorted["return_on_capital_employed_pct"], errors="coerce"
                    ),
                    name="ROCE",
                    mode="lines+markers",
                    line=dict(color=COLORS["warning"], width=3),
                    marker=dict(size=8, color=COLORS["warning"]),
                )
            )
            fig2.update_layout(
                height=400,
                xaxis_title="Year",
                yaxis_title="%",
                xaxis=dict(dtick=1),
                hovermode="x unified",
                font=dict(family="Inter, sans-serif", size=11),
                paper_bgcolor=COLORS["card_bg"],
                plot_bgcolor=COLORS["card_bg"],
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("ROE / ROCE trend data not available.")

    # ── Pros & Cons ──
    st.markdown(
        '<div class="section-header">✅ Pros & ❌ Cons</div>', unsafe_allow_html=True
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
    comp_pc = proscons[proscons["company_id"] == ticker]

    if not comp_pc.empty:
        pro_col, con_col = st.columns(2)
        with pro_col:
            st.markdown("**Pros:**")
            for _, row in comp_pc.iterrows():
                pro = row.get("pros", "")
                if pd.notna(pro) and str(pro).strip():
                    st.markdown(
                        f'<span class="badge-pro">✓ {pro}</span>',
                        unsafe_allow_html=True,
                    )
        with con_col:
            st.markdown("**Cons:**")
            for _, row in comp_pc.iterrows():
                con = row.get("cons", "")
                if pd.notna(con) and str(con).strip():
                    st.markdown(
                        f'<span class="badge-con">✗ {con}</span>',
                        unsafe_allow_html=True,
                    )
    else:
        st.caption("No pros/cons data available for this company.")
