"""
04 — Peer Comparison
Peer group dropdown, radar chart, comparison table, benchmark highlight.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.chart_theme import (
    COLORS,
)
from src.dashboard.utils.db import (
    get_companies,
    get_peers,
    get_ratios,
    get_sectors,
)

RADAR_METRICS = [
    ("return_on_equity_pct", "ROE %"),
    ("return_on_capital_employed_pct", "ROCE %"),
    ("net_profit_margin_pct", "Net Margin %"),
    ("debt_to_equity", "D/E (inv)"),
    ("revenue_cagr_5yr", "Rev CAGR"),
    ("composite_quality_score", "Quality"),
]


def _normalize(series: pd.Series) -> pd.Series:
    """Min-max normalize a series to 0-100 range."""
    s = pd.to_numeric(series, errors="coerce")
    smin, smax = s.min(), s.max()
    if pd.isna(smin) or pd.isna(smax) or smax == smin:
        return pd.Series(50.0, index=s.index)
    return ((s - smin) / (smax - smin) * 100).fillna(0)


def render() -> None:
    st.markdown("# 👥 Peer Comparison")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    peers = get_peers()
    ratios = get_ratios()
    companies = get_companies()
    sectors = get_sectors()

    name_map = dict(zip(companies["company_id"], companies["company_name"]))

    # ── Peer group dropdown ──
    if not peers.empty and "peer_group_name" in peers.columns:
        peer_groups = sorted(peers["peer_group_name"].dropna().unique().tolist())
    else:
        # Fallback: use sectors as peer groups
        if not sectors.empty and "broad_sector" in sectors.columns:
            peer_groups = sorted(sectors["broad_sector"].dropna().unique().tolist())
        else:
            peer_groups = []

    if not peer_groups:
        st.warning("No peer groups available.")
        return

    selected_group = st.selectbox("📂 Select Peer Group", peer_groups)

    # ── Get peer members ──
    if not peers.empty and "peer_group_name" in peers.columns:
        members = peers[peers["peer_group_name"] == selected_group][
            "company_id"
        ].tolist()
    else:
        members = sectors[sectors["broad_sector"] == selected_group][
            "company_id"
        ].tolist()

    if not members:
        st.info("No companies found in this peer group.")
        return

    # Latest ratios for peer members
    peer_ratios = ratios[ratios["company_id"].isin(members)].copy()
    peer_ratios = peer_ratios.sort_values("year", ascending=False).drop_duplicates(
        subset=["company_id"], keep="first"
    )

    if peer_ratios.empty:
        st.info("No financial data for this peer group.")
        return

    peer_ratios["Company"] = (
        peer_ratios["company_id"].map(name_map).fillna(peer_ratios["company_id"])
    )

    # ── Select company for radar ──
    member_options = [
        f"{m} — {name_map.get(m, m)}"
        for m in members
        if m in peer_ratios["company_id"].values
    ]
    if not member_options:
        st.info("No comparable data available.")
        return

    selected_company_str = st.selectbox("🎯 Select Company to Compare", member_options)
    selected_ticker = selected_company_str.split(" — ")[0].strip()

    # ── Radar Chart ──
    st.markdown(
        '<div class="section-header">🕸️ Radar Comparison</div>', unsafe_allow_html=True
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    company_row = peer_ratios[peer_ratios["company_id"] == selected_ticker]
    if company_row.empty:
        st.warning(f"No data for {selected_ticker}")
        return
    company_row = company_row.iloc[0]

    categories = []
    company_values = []
    avg_values = []

    for col, label in RADAR_METRICS:
        if col not in peer_ratios.columns:
            continue
        series = pd.to_numeric(peer_ratios[col], errors="coerce")
        norm = _normalize(series)

        comp_idx = peer_ratios[peer_ratios["company_id"] == selected_ticker].index
        if len(comp_idx) == 0:
            continue

        # For debt_to_equity, invert (lower is better)
        if col == "debt_to_equity":
            norm = 100 - norm

        comp_val = float(norm.loc[comp_idx[0]]) if comp_idx[0] in norm.index else 50
        avg_val = float(norm.mean())

        categories.append(label)
        company_values.append(round(comp_val, 1))
        avg_values.append(round(avg_val, 1))

    if categories:
        fig = go.Figure()
        fig.add_trace(
            go.Scatterpolar(
                r=company_values + [company_values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                name=selected_ticker,
                line=dict(color=COLORS["primary_accent"], width=2),
                fillcolor="rgba(0, 208, 156, 0.15)",
            )
        )
        fig.add_trace(
            go.Scatterpolar(
                r=avg_values + [avg_values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                name="Peer Average",
                line=dict(color=COLORS["warning"], width=2, dash="dash"),
                fillcolor="rgba(245, 158, 11, 0.08)",
            )
        )
        fig.update_layout(
            polar=dict(
                bgcolor=COLORS["card_bg"],
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    gridcolor=COLORS["chart_grid"],
                    gridwidth=1,
                    linecolor=COLORS["border_color"],
                    tickfont={
                        "family": "Inter, sans-serif",
                        "size": 11,
                        "color": COLORS["secondary_text"],
                    },
                ),
                angularaxis=dict(
                    gridcolor=COLORS["chart_grid"],
                    linecolor=COLORS["border_color"],
                    tickfont={
                        "family": "Inter, sans-serif",
                        "size": 11,
                        "color": COLORS["secondary_text"],
                    },
                ),
            ),
            showlegend=True,
            height=450,
            margin=dict(t=40, b=40, l=80, r=80),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.15,
                xanchor="center",
                x=0.5,
            ),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Comparison Table ──
    st.markdown(
        '<div class="section-header">📊 Peer Comparison Table</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)

    display_cols = ["company_id", "Company"]
    rename = {"company_id": "Ticker"}
    for col, label in RADAR_METRICS:
        if col in peer_ratios.columns:
            display_cols.append(col)
            rename[col] = label

    table_df = peer_ratios[display_cols].rename(columns=rename).reset_index(drop=True)

    # Format numerics
    for col in table_df.columns:
        if col not in ["Ticker", "Company"]:
            table_df[col] = pd.to_numeric(table_df[col], errors="coerce").round(2)

    # Highlight benchmark
    if not peers.empty and "is_benchmark" in peers.columns:
        benchmarks = peers[
            (peers["peer_group_name"] == selected_group)
            & (peers["is_benchmark"] == True)
        ]["company_id"].tolist()
    else:
        benchmarks = []

    def _highlight_benchmark(row):
        if row.get("Ticker") in benchmarks:
            return [f"background-color: {COLORS['primary_text']}10"] * len(row)
        if row.get("Ticker") == selected_ticker:
            return [f"background-color: {COLORS['primary_accent']}15"] * len(row)
        return [""] * len(row)

    styled = table_df.style.apply(_highlight_benchmark, axis=1)
    st.dataframe(styled, use_container_width=True, hide_index=True)

    if benchmarks:
        st.markdown(
            f"<div style='color: {COLORS['secondary_text']}; font-size: 0.875rem; font-family: Inter, sans-serif; margin-top: 0.5rem;'>🔷 Benchmark: {', '.join(benchmarks)} | 🟢 Selected: {selected_ticker}</div>",
            unsafe_allow_html=True,
        )
