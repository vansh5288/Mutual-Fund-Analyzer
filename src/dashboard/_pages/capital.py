"""
07 — Capital Allocation
Treemap of 8 capital allocation patterns, click to view companies.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.dashboard.utils.chart_theme import (
    COLORS,
)
from src.dashboard.utils.db import (
    get_capital_allocation,
    get_companies,
    get_sectors,
)

PATTERN_COLORS = {
    "Reinvestor": COLORS["primary_accent"],
    "Mature Cash Cow": COLORS["success"],
    "Acquirer": COLORS["warning"],
    "Leveraged Growth": COLORS["danger"],
    "Deleveraging": COLORS["primary_text"],
    "Startup/Distressed": COLORS["success"],
    "Equity Raiser": COLORS["danger"],
    "Liquidator": COLORS["secondary_text"],
}

PATTERN_DESC = {
    "Reinvestor": "CFO+, CFI−, CFF−: Generates cash from ops, invests in growth, pays down financing",
    "Mature Cash Cow": "CFO+, CFI−, CFF+: Strong ops, investing, also raising capital",
    "Acquirer": "CFO+, CFI+, CFF−: Ops positive, selling assets, repaying debt",
    "Leveraged Growth": "CFO−, CFI−, CFF+: Negative ops, investing, funded by debt/equity",
    "Deleveraging": "CFO+, CFI+, CFF+: All positive — unusual pattern",
    "Startup/Distressed": "CFO−, CFI−, CFF−: Burning cash across all activities",
    "Equity Raiser": "CFO−, CFI+, CFF+: Negative ops, funded by asset sales & financing",
    "Liquidator": "CFO−, CFI+, CFF−: Negative ops, selling assets, repaying debt",
}


def render() -> None:
    st.markdown("# 💰 Capital Allocation Patterns")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    cap_alloc = get_capital_allocation()
    companies = get_companies()
    sectors = get_sectors()

    if cap_alloc.empty:
        st.warning("Capital allocation data not available.")
        return

    name_map = dict(zip(companies["company_id"], companies["company_name"]))

    # ── Latest year per company ──
    latest = (
        cap_alloc.sort_values("year", ascending=False)
        .drop_duplicates(subset=["company_id"], keep="first")
        .copy()
    )

    latest["Company"] = latest["company_id"].map(name_map).fillna(latest["company_id"])

    # Merge sector
    if not sectors.empty:
        sec_map = dict(zip(sectors["company_id"], sectors["broad_sector"]))
        latest["Sector"] = latest["company_id"].map(sec_map).fillna("Other")
    else:
        latest["Sector"] = "Other"

    # ── Pattern counts ──
    pattern_counts = latest["pattern_label"].value_counts().reset_index()
    pattern_counts.columns = ["Pattern", "Count"]

    # ── Treemap ──
    st.markdown(
        '<div class="section-header">🗺️ Capital Allocation Treemap</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
    st.markdown(
        f"<div style='color: {COLORS['secondary_text']}; font-size: 0.875rem; font-family: Inter, sans-serif;'>Size represents number of companies in each pattern. Click a pattern to view companies.</div>",
        unsafe_allow_html=True,
    )

    # Build treemap data with sector breakdown
    treemap_data = (
        latest.groupby(["pattern_label", "Sector"]).size().reset_index(name="Count")
    )
    treemap_data.columns = ["Pattern", "Sector", "Count"]

    fig = px.treemap(
        treemap_data,
        path=["Pattern", "Sector"],
        values="Count",
        color="Pattern",
        color_discrete_map=PATTERN_COLORS,
    )
    fig.update_layout(
        height=500,
        font=dict(family="Inter, sans-serif", size=11),
        paper_bgcolor=COLORS["card_bg"],
    )
    fig.update_traces(
        textinfo="label+value",
        hovertemplate="<b>%{label}</b><br>Companies: %{value}<extra></extra>",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Pattern selector ──
    st.markdown(
        '<div class="section-header">🔎 Explore Pattern</div>', unsafe_allow_html=True
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    patterns = sorted(latest["pattern_label"].dropna().unique().tolist())
    selected_pattern = st.selectbox("Select Pattern", patterns)

    if selected_pattern:
        desc = PATTERN_DESC.get(selected_pattern, "")
        if desc:
            st.markdown(
                f"<div class='info-card' style='padding: 1rem; margin-bottom: 1rem;'><strong>{selected_pattern}</strong>: {desc}</div>",
                unsafe_allow_html=True,
            )

        pattern_companies = latest[latest["pattern_label"] == selected_pattern].copy()

        display = pattern_companies[
            [
                "company_id",
                "Company",
                "Sector",
                "year",
                "cfo_sign",
                "cfi_sign",
                "cff_sign",
            ]
        ].copy()
        display = display.rename(
            columns={
                "company_id": "Ticker",
                "cfo_sign": "CFO",
                "cfi_sign": "CFI",
                "cff_sign": "CFF",
                "year": "Year",
            }
        )
        display["CFO"] = (
            display["CFO"].map({1: "➕ Positive", -1: "➖ Negative"}).fillna("N/A")
        )
        display["CFI"] = (
            display["CFI"].map({1: "➕ Positive", -1: "➖ Negative"}).fillna("N/A")
        )
        display["CFF"] = (
            display["CFF"].map({1: "➕ Positive", -1: "➖ Negative"}).fillna("N/A")
        )

        st.dataframe(
            display.reset_index(drop=True), use_container_width=True, hide_index=True
        )
        st.markdown(
            f"<div style='color: {COLORS['secondary_text']}; font-size: 0.875rem; font-family: Inter, sans-serif; margin-top: 0.5rem;'>Companies with <strong>{selected_pattern}</strong> pattern: {len(pattern_companies)}</div>",
            unsafe_allow_html=True,
        )

    # ── Summary bar chart ──
    st.markdown(
        '<div class="section-header">📊 Pattern Distribution</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    fig_bar = px.bar(
        pattern_counts,
        x="Pattern",
        y="Count",
        color="Pattern",
        color_discrete_map=PATTERN_COLORS,
        text="Count",
    )
    fig_bar.update_layout(
        height=350,
        showlegend=False,
        xaxis_tickangle=-45,
        font=dict(family="Inter, sans-serif", size=11),
        paper_bgcolor=COLORS["card_bg"],
        plot_bgcolor=COLORS["card_bg"],
    )
    fig_bar.update_traces(textposition="outside")
    st.plotly_chart(fig_bar, use_container_width=True)
