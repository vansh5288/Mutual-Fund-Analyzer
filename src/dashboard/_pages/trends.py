"""
05 — Trend Analysis
Multi-metric overlay, 10-year line charts, YoY annotations.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.chart_theme import (
    COLORS as THEME_COLORS,
)
from src.dashboard.utils.chart_theme import (
    get_layout_template,
)
from src.dashboard.utils.db import (
    get_bs,
    get_cf,
    get_companies,
    get_market_cap,
    get_pl,
    get_ratios,
    get_ticker_search_options,
)

METRIC_MAP = {
    "ROE %": ("ratios", "return_on_equity_pct"),
    "ROCE %": ("ratios", "return_on_capital_employed_pct"),
    "Net Profit Margin %": ("ratios", "net_profit_margin_pct"),
    "Operating Profit Margin %": ("ratios", "operating_profit_margin_pct"),
    "Debt/Equity": ("ratios", "debt_to_equity"),
    "Interest Coverage": ("ratios", "interest_coverage"),
    "Asset Turnover": ("ratios", "asset_turnover"),
    "Revenue (₹ Cr)": ("pl", "sales"),
    "Net Profit (₹ Cr)": ("pl", "net_profit"),
    "Operating Profit (₹ Cr)": ("pl", "operating_profit"),
    "EPS": ("pl", "eps"),
    "Total Assets (₹ Cr)": ("bs", "total_assets"),
    "Borrowings (₹ Cr)": ("bs", "borrowings"),
    "Reserves (₹ Cr)": ("bs", "reserves"),
    "CFO (₹ Cr)": ("cf", "operating_activity"),
    "Net Cash Flow (₹ Cr)": ("cf", "net_cash_flow"),
    "P/E Ratio": ("mc", "pe_ratio"),
    "P/B Ratio": ("mc", "pb_ratio"),
    "Market Cap (₹ Cr)": ("mc", "market_cap_crore"),
}

COLORS = [
    THEME_COLORS["primary_accent"],
    THEME_COLORS["success"],
    THEME_COLORS["warning"],
    THEME_COLORS["danger"],
    THEME_COLORS["primary_text"],
]


def _get_series(
    ticker: str,
    source: str,
    column: str,
    ratios: pd.DataFrame,
    pl: pd.DataFrame,
    bs: pd.DataFrame,
    cf: pd.DataFrame,
    mc: pd.DataFrame,
) -> pd.DataFrame:
    """Extract a time series for a given metric."""
    if source == "ratios":
        df = ratios[ratios["company_id"] == ticker][["year", column]].copy()
        df = df.rename(columns={"year": "year_val"})
    elif source == "pl":
        df = pl[pl["company_id"] == ticker][["year_int", column]].copy()
        df = df.rename(columns={"year_int": "year_val"})
    elif source == "bs":
        df = bs[bs["company_id"] == ticker][["year_int", column]].copy()
        df = df.rename(columns={"year_int": "year_val"})
    elif source == "cf":
        df = cf[cf["company_id"] == ticker][["year_int", column]].copy()
        df = df.rename(columns={"year_int": "year_val"})
    elif source == "mc":
        df = mc[mc["company_id"] == ticker][["year", column]].copy()
        df = df.rename(columns={"year": "year_val"})
    else:
        return pd.DataFrame()

    df = df.dropna(subset=["year_val"])
    df["year_val"] = df["year_val"].astype(int)
    df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.drop_duplicates(subset=["year_val"], keep="last").sort_values("year_val")
    return df


def render() -> None:
    st.markdown("# 📈 Trend Analysis")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    # ── Company selector ──
    options = get_ticker_search_options()
    selection = st.selectbox(
        "🔍 Select Company",
        [""] + options,
        index=0,
        placeholder="Type to search...",
    )

    if not selection:
        st.info("Select a company to view trend analysis.")
        return

    ticker = selection.split(" — ")[0].strip()

    # ── Metric selector (up to 3) ──
    metric_names = list(METRIC_MAP.keys())
    selected_metrics = st.multiselect(
        "📊 Select Metrics (up to 3)",
        metric_names,
        default=["ROE %", "Revenue (₹ Cr)"],
        max_selections=3,
    )

    if not selected_metrics:
        st.info("Select at least one metric.")
        return

    # ── Load data ──
    ratios = get_ratios()
    pl = get_pl()
    bs = get_bs()
    cf = get_cf()
    mc = get_market_cap()
    companies = get_companies()

    name_map = dict(zip(companies["company_id"], companies["company_name"]))
    company_name = name_map.get(ticker, ticker)

    st.markdown(
        f"<div style='font-size: 1.25rem; font-weight: 600; margin-bottom: 1rem;'>{company_name} ({ticker})</div>",
        unsafe_allow_html=True,
    )

    # ── Build chart ──
    fig = go.Figure()

    for i, metric_name in enumerate(selected_metrics):
        source, column = METRIC_MAP[metric_name]
        series_df = _get_series(ticker, source, column, ratios, pl, bs, cf, mc)

        if series_df.empty:
            st.caption(f"⚠️ No data for: {metric_name}")
            continue

        color = COLORS[i % len(COLORS)]
        yaxis = "y" if i == 0 else f"y{i + 1}"

        fig.add_trace(
            go.Scatter(
                x=series_df["year_val"],
                y=series_df[column],
                name=metric_name,
                mode="lines+markers",
                line=dict(color=color, width=3),
                marker=dict(size=8, color=color),
                yaxis=yaxis,
                hovertemplate=f"{metric_name}: %{{y:.2f}}<extra></extra>",
            )
        )

        # YoY annotation on last point
        if len(series_df) >= 2:
            last = series_df.iloc[-1][column]
            prev = series_df.iloc[-2][column]
            if pd.notna(last) and pd.notna(prev) and prev != 0:
                yoy = ((last - prev) / abs(prev)) * 100
                arrow_color = (
                    THEME_COLORS["success"] if yoy >= 0 else THEME_COLORS["danger"]
                )
                fig.add_annotation(
                    x=series_df.iloc[-1]["year_val"],
                    y=last,
                    text=f"{'↑' if yoy >= 0 else '↓'}{abs(yoy):.1f}% YoY",
                    showarrow=True,
                    arrowhead=2,
                    arrowcolor=arrow_color,
                    font=dict(color=arrow_color, size=11),
                    yref=yaxis,
                )

    # Layout with multiple y-axes
    layout_args = get_layout_template()
    layout_args.update(
        height=500,
        margin=dict(t=20, b=40, l=60, r=60),
        xaxis=dict(title="Year", dtick=1),
        hovermode="x unified",
    )

    if len(selected_metrics) >= 1:
        layout_args["yaxis"] = dict(title=selected_metrics[0])
    if len(selected_metrics) >= 2:
        layout_args["yaxis2"] = dict(
            title=selected_metrics[1],
            overlaying="y",
            side="right",
        )
    if len(selected_metrics) >= 3:
        layout_args["yaxis3"] = dict(
            title=selected_metrics[2],
            overlaying="y",
            side="right",
            anchor="free",
            position=0.95,
        )

    fig.update_layout(**layout_args)
    st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})

    st.markdown(
        f"<div style='color: {THEME_COLORS['secondary_text']}; font-size: 0.875rem; font-family: Inter, sans-serif; margin-top: 0.5rem;'>💡 Hover over data points for details. Use scroll to zoom.</div>",
        unsafe_allow_html=True,
    )
