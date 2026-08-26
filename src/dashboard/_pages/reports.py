"""
08 — Reports
Annual report links, BSE PDF links, 404 detection.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.dashboard.utils.chart_theme import COLORS
from src.dashboard.utils.db import (
    get_companies,
    get_reports,
    get_ticker_search_options,
)

def format_published_date(pub_date):
    if pd.isna(pub_date) or str(pub_date).strip().lower() in ["nan", "none", "", "nat"]:
        return "Not available"
    return str(pub_date)

def get_status_ui(status):
    if status == "VERIFIED":
        return f"<span style='color: {COLORS['success']}; font-weight: 500;'>✓ Verified</span>"
    elif status == "URL_AVAILABLE_UNVERIFIED":
        return f"<span style='color: {COLORS['primary_accent']}; font-weight: 500;'>◉ URL Available</span> <span style='font-size: 0.8em; color: {COLORS['secondary_text']}'>— verification pending</span>"
    elif status == "YEAR_MISMATCH":
        return f"<span style='color: {COLORS['danger']}; font-weight: 500;'>⚠ Report year mismatch</span>"
    elif status == "NOT_ANNUAL_REPORT":
        return f"<span style='color: {COLORS['danger']}; font-weight: 500;'>⚠ Not an Annual Report</span>"
    else:
        return f"<span style='color: {COLORS['danger']}; font-weight: 500;'>✕ Unavailable</span>"

def render() -> None:
    st.markdown("# 📄 Annual Reports")
    st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

    # ── Company search ──
    options = get_ticker_search_options()
    selection = st.selectbox(
        "🔍 Search Company",
        [""] + options,
        index=0,
        placeholder="Type to search...",
    )

    if not selection:
        st.info("Select a company to view available annual reports.")
        return

    ticker = selection.split(" — ")[0].strip()

    docs = get_reports(ticker)
    companies = get_companies()

    comp = companies[companies["company_id"] == ticker]
    if comp.empty:
        st.error(f"Company **{ticker}** not found.")
        return

    company_name = comp.iloc[0].get("company_name", ticker)
    st.markdown(
        f"<div class='company-card' style='padding: 1.5rem; margin-bottom: 1.5rem;'><div class='company-name' style='font-size: 1.25rem; font-weight: 600; color: {COLORS['text']}'>📁 {company_name} ({ticker})</div></div>",
        unsafe_allow_html=True,
    )

    if docs.empty:
        st.warning("No usable annual report URL is currently available.")
        return

    # Sort by year descending (assuming financial_year is format FY2023-24)
    docs = docs.sort_values("financial_year", ascending=False)

    valid_docs = docs[
        docs["status"].isin(
            ["VERIFIED", "URL_AVAILABLE_UNVERIFIED", "YEAR_MISMATCH", "NOT_ANNUAL_REPORT", "UNAVAILABLE", "PENDING"]
        )
    ]
    
    # Check if there are any usable URLs at all
    usable_urls = valid_docs[valid_docs["url"].notna() & valid_docs["url"].str.startswith("http", na=False)]
    if usable_urls.empty:
        st.warning("No usable annual report URL is currently available.")
        return

    st.markdown(
        f"<div style='font-size: 1.1rem; font-weight: 600; margin-bottom: 1rem;'>📋 {len(valid_docs)} annual report records found</div>",
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)

    # ── Display reports ──
    latest_report = True
    older_reports_started = False
    for _, row in valid_docs.iterrows():
        fy_str = row.get("financial_year", "N/A")
        url_str = str(row.get("url", "")).strip()
        published_date = format_published_date(row.get("publication_date"))
        source = str(row.get("source", "Unknown"))
        is_latest_flag = row.get("is_latest", False)
        status = str(row.get("status", "UNAVAILABLE"))
        report_type = str(row.get("report_type", "Annual Report"))
        reason = str(row.get("verification_reason", ""))

        is_valid_url = bool(url_str and url_str.startswith("http"))
        status_html = get_status_ui(status)

        if latest_report:
            st.markdown(
                f"<div style='color: {COLORS['secondary_text']}; font-weight: 500; margin-bottom: 0.5rem;'>LATEST AVAILABLE</div>",
                unsafe_allow_html=True,
            )

            # Build exact requested UI for LATEST
            pdf_link = ""
            if is_valid_url and status != "UNAVAILABLE":
                pdf_link = f"<a href='{url_str}' target='_blank' style='display: inline-block; padding: 0.5rem 1rem; border: 1px solid {COLORS['primary_accent']}; color: {COLORS['primary_accent']}; text-decoration: none; border-radius: 4px; font-weight: 600; background: transparent; transition: all 0.2s; margin-top: 1rem;'>[ OPEN PDF ]</a>"

            st.markdown(
                f"""
                <div style="border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem; background-color: {COLORS['background']}; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
                    <div style="font-size: 1.4rem; font-weight: 600; margin-bottom: 1rem; color: {COLORS['text']}">{report_type} — {fy_str}</div>
                    <div style="color: {COLORS['secondary_text']}; margin-bottom: 0.25rem;">Published: {published_date}</div>
                    <div style="color: {COLORS['secondary_text']}; margin-bottom: 0.25rem;">Source: {source}</div>
                    <div style="margin-bottom: 0.25rem;">Status: {status_html}</div>
                    {"<div style='color: " + COLORS['secondary_text'] + "; font-size: 0.85em; margin-top: 0.5rem;'>" + reason + "</div>" if reason and status != "VERIFIED" else ""}
                    {pdf_link}
                </div>
                """,
                unsafe_allow_html=True,
            )
            latest_report = False
        else:
            if not older_reports_started:
                st.markdown(
                    f"<div style='font-size: 1.2rem; font-weight: 600; margin-bottom: 1rem; color: {COLORS['secondary_text']}'>OLDER REPORTS</div>",
                    unsafe_allow_html=True,
                )
                older_reports_started = True

            pdf_link = ""
            if is_valid_url and status != "UNAVAILABLE":
                pdf_link = f"<a href='{url_str}' target='_blank' style='color: {COLORS['primary_accent']}; text-decoration: none; font-weight: 500; float: right;'>[Open PDF]</a>"

            st.markdown(
                f"""
                <div style="margin-bottom: 0.75rem; border-bottom: 1px solid {COLORS['border']}; padding-bottom: 0.5rem;">
                    <span style="display: inline-block; width: 120px; font-weight: 500; color: {COLORS['text']}">{fy_str}</span>
                    <span style="display: inline-block; width: 250px;">{status_html}</span>
                    {pdf_link}
                    {"<div style='color: " + COLORS['secondary_text'] + "; font-size: 0.85em; margin-top: 0.2rem;'>" + reason + "</div>" if reason and status != "VERIFIED" else ""}
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ── BSE Profile Link ──
    st.markdown("<div style='margin: 2rem 0;'></div>", unsafe_allow_html=True)
    st.markdown(
        '<div class="section-header">🔗 Company Profiles</div>', unsafe_allow_html=True
    )
    st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
    bse_profile = comp.iloc[0].get("bse_profile", "")
    nse_profile = comp.iloc[0].get("nse_profile", "")

    col_bse, col_nse = st.columns(2)
    with col_bse:
        if pd.notna(bse_profile) and str(bse_profile).strip():
            st.markdown(
                f"<a href='{bse_profile}' target='_blank' style='color: {COLORS['primary_accent']}; text-decoration: none; font-weight: 500;'>🔗 BSE Company Profile</a>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<span style='color: {COLORS['secondary_text']};'>BSE profile not available</span>",
                unsafe_allow_html=True,
            )
    with col_nse:
        if pd.notna(nse_profile) and str(nse_profile).strip():
            st.markdown(
                f"<a href='{nse_profile}' target='_blank' style='color: {COLORS['primary_accent']}; text-decoration: none; font-weight: 500;'>🔗 NSE Company Profile</a>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<span style='color: {COLORS['secondary_text']};'>NSE profile not available</span>",
                unsafe_allow_html=True,
            )
