"""
06 — Sector Analysis
Sector dropdown, bubble chart (Revenue × ROE × Market Cap), median KPI bar chart.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.utils.chart_theme import (
    COLORS,
)
from src.dashboard.utils.db import (
    get_companies,
    get_market_cap,
    get_pl,
    get_ratios,
    get_sectors,
)


def render() -> None:
    st.markdown("# 🏭 Sector Analysis")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    ratios = get_ratios()
    sectors = get_sectors()
    companies = get_companies()
    pl_df = get_pl()
    mc_df = get_market_cap()

    name_map = dict(zip(companies["company_id"], companies["company_name"]))

    if sectors.empty or "broad_sector" not in sectors.columns:
        st.warning("Sector data not available.")
        return

    # ── Sector dropdown ──
    all_sectors = sorted(sectors["broad_sector"].dropna().unique().tolist())
    selected_sector = st.selectbox("🏭 Select Sector", ["All Sectors"] + all_sectors)

    # ── Latest ratios per company ──
    latest_ratios = (
        ratios.sort_values("year", ascending=False)
        .drop_duplicates(subset=["company_id"], keep="first")
        .copy()
    )

    # Merge sectors
    sec_map = dict(zip(sectors["company_id"], sectors["broad_sector"]))
    subsec_map = dict(
        zip(
            sectors["company_id"],
            sectors.get("sub_sector", pd.Series("N/A", index=sectors.index)),
        )
    )
    latest_ratios["Sector"] = latest_ratios["company_id"].map(sec_map).fillna("Other")
    latest_ratios["Sub-Sector"] = (
        latest_ratios["company_id"].map(subsec_map).fillna("N/A")
    )
    latest_ratios["Company"] = (
        latest_ratios["company_id"].map(name_map).fillna(latest_ratios["company_id"])
    )

    # Merge latest PL for Revenue
    if not pl_df.empty and "year_int" in pl_df.columns:
        pl_latest = pl_df.sort_values("year_int", ascending=False).drop_duplicates(
            subset=["company_id"], keep="first"
        )
        rev_map = dict(
            zip(
                pl_latest["company_id"],
                pd.to_numeric(pl_latest["sales"], errors="coerce"),
            )
        )
        latest_ratios["Revenue"] = latest_ratios["company_id"].map(rev_map)
    else:
        latest_ratios["Revenue"] = float("nan")

    # Merge market cap
    if not mc_df.empty:
        mc_latest = mc_df.sort_values("year", ascending=False).drop_duplicates(
            subset=["company_id"], keep="first"
        )
        mcap_map = dict(zip(mc_latest["company_id"], mc_latest["market_cap_crore"]))
        latest_ratios["Market Cap"] = latest_ratios["company_id"].map(mcap_map)
    else:
        latest_ratios["Market Cap"] = float("nan")

    # Filter by sector
    if selected_sector != "All Sectors":
        sector_data = latest_ratios[latest_ratios["Sector"] == selected_sector].copy()
    else:
        sector_data = latest_ratios.copy()

    if sector_data.empty:
        st.info("No data available for this sector.")
        return

    # ── Bubble Chart ──
    st.markdown(
        '<div class="section-header">🫧 Sector Bubble Chart</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
    st.markdown(
        f"<div style='color: {COLORS['secondary_text']}; font-size: 0.875rem; font-family: Inter, sans-serif;'>X: Revenue (₹ Cr) | Y: ROE % | Bubble Size: Market Cap | Color: Sub-Sector</div>",
        unsafe_allow_html=True,
    )

    bubble_data = sector_data.dropna(subset=["Revenue", "return_on_equity_pct"]).copy()
    bubble_data["Market Cap"] = bubble_data["Market Cap"].fillna(1000)
    bubble_data["ROE %"] = pd.to_numeric(
        bubble_data["return_on_equity_pct"], errors="coerce"
    )

    if not bubble_data.empty:
        fig = px.scatter(
            bubble_data,
            x="Revenue",
            y="ROE %",
            size="Market Cap",
            color="Sub-Sector",
            hover_name="Company",
            hover_data={
                "company_id": True,
                "Revenue": ":.0f",
                "ROE %": ":.2f",
                "Market Cap": ":.0f",
            },
            size_max=60,
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig.update_layout(
            height=500,
            xaxis_title="Revenue (₹ Crore)",
            yaxis_title="ROE %",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.25,
                xanchor="center",
                x=0.5,
            ),
            font=dict(family="Inter, sans-serif", size=11),
            paper_bgcolor=COLORS["card_bg"],
            plot_bgcolor=COLORS["card_bg"],
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Insufficient data for bubble chart.")

    # ── Median KPI Bar Chart ──
    st.markdown(
        '<div class="section-header">📊 Sector Median KPIs</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    kpi_metrics = {
        "return_on_equity_pct": "ROE %",
        "return_on_capital_employed_pct": "ROCE %",
        "net_profit_margin_pct": "Net Margin %",
        "debt_to_equity": "D/E",
    }

    available_metrics = {
        k: v for k, v in kpi_metrics.items() if k in sector_data.columns
    }

    if available_metrics:
        if selected_sector == "All Sectors":
            # Show medians per sector
            median_data = []
            for sector in all_sectors:
                s_data = latest_ratios[latest_ratios["Sector"] == sector]
                for col, label in available_metrics.items():
                    val = pd.to_numeric(s_data[col], errors="coerce").median()
                    median_data.append(
                        {"Sector": sector, "Metric": label, "Value": val}
                    )
            median_df = pd.DataFrame(median_data)

            fig2 = px.bar(
                median_df,
                x="Sector",
                y="Value",
                color="Metric",
                barmode="group",
                color_discrete_sequence=[
                    COLORS["primary_accent"],
                    COLORS["success"],
                    COLORS["warning"],
                    COLORS["danger"],
                ],
            )
        else:
            # Show medians for companies within sector
            median_vals = {}
            for col, label in available_metrics.items():
                median_vals[label] = pd.to_numeric(
                    sector_data[col], errors="coerce"
                ).median()
            median_s = pd.DataFrame(
                [{"Metric": k, "Value": v} for k, v in median_vals.items()]
            )

            fig2 = px.bar(
                median_s,
                x="Metric",
                y="Value",
                color="Metric",
                color_discrete_sequence=[
                    COLORS["primary_accent"],
                    COLORS["success"],
                    COLORS["warning"],
                    COLORS["danger"],
                ],
            )

        fig2.update_layout(
            height=400,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.3,
                xanchor="center",
                x=0.5,
            ),
            font=dict(family="Inter, sans-serif", size=11),
            paper_bgcolor=COLORS["card_bg"],
            plot_bgcolor=COLORS["card_bg"],
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Sector Companies Table ──
    st.markdown(
        '<div class="section-header">📋 Companies in Sector</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    display_cols = ["company_id", "Company", "Sub-Sector"]
    rename = {"company_id": "Ticker"}
    for col, label in kpi_metrics.items():
        if col in sector_data.columns:
            display_cols.append(col)
            rename[col] = label

    table = sector_data[display_cols].rename(columns=rename).reset_index(drop=True)
    for col in table.columns:
        if col not in ["Ticker", "Company", "Sub-Sector"]:
            table[col] = pd.to_numeric(table[col], errors="coerce").round(2)

    st.dataframe(table, use_container_width=True, hide_index=True)
    st.markdown(
        f"<div style='color: {COLORS['secondary_text']}; font-size: 0.875rem; font-family: Inter, sans-serif; margin-top: 0.5rem;'>Companies in selection: {len(sector_data)}</div>",
        unsafe_allow_html=True,
    )
