"""
Database utility layer for the Nifty 100 Analytics Dashboard.
Provides cached, parameterized access to the SQLite database.
"""

from __future__ import annotations

import logging
import re
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

LOGGER = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[3]
DB_PATH = ROOT / "bluestock_mf.db"


def _get_connection() -> sqlite3.Connection:
    """Return a reusable SQLite connection."""
    return sqlite3.connect(str(DB_PATH), check_same_thread=False)


def _parse_year(y) -> int | None:
    """Parse year strings like 'Mar 2014', 'Dec 2012', 'Mar-13' to int."""
    if pd.isna(y):
        return None
    s = str(y).strip()
    m = re.search(r"(\d{4})", s)
    if m:
        return int(m.group(1))
    # Handle 'Mar-13' format
    m2 = re.search(r"(\d{2})$", s)
    if m2:
        yr = int(m2.group(1))
        return 2000 + yr if yr < 50 else 1900 + yr
    return None


# ──────────────────────────────────────────────
# CACHED DATA LOADERS
# ──────────────────────────────────────────────


@st.cache_data(ttl=600)
def get_companies() -> pd.DataFrame:
    """Load all 92 Nifty 100 companies."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM companies", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_sectors() -> pd.DataFrame:
    """Load sector & sub-sector mappings."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM sectors", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_ratios() -> pd.DataFrame:
    """Load financial ratios from SQLite (computed analytics table)."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM financial_ratios", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_ratios_excel() -> pd.DataFrame:
    """Load financial ratios from the Excel-sourced table."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM financial_ratios_excel", conn)
    conn.close()
    # Normalize year column
    if "year" in df.columns:
        df["year_int"] = df["year"].apply(_parse_year)
    return df


@st.cache_data(ttl=600)
def get_pl() -> pd.DataFrame:
    """Load Profit & Loss data."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM profitandloss", conn)
    conn.close()
    if "year" in df.columns:
        df["year_int"] = df["year"].apply(_parse_year)
    return df


@st.cache_data(ttl=600)
def get_bs() -> pd.DataFrame:
    """Load Balance Sheet data."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM balancesheet", conn)
    conn.close()
    if "year" in df.columns:
        df["year_int"] = df["year"].apply(_parse_year)
    return df


@st.cache_data(ttl=600)
def get_cf() -> pd.DataFrame:
    """Load Cash Flow data."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM cashflow", conn)
    conn.close()
    if "year" in df.columns:
        df["year_int"] = df["year"].apply(_parse_year)
    return df


@st.cache_data(ttl=600)
def get_market_cap() -> pd.DataFrame:
    """Load Market Cap & valuation multiples."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM market_cap", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_peers() -> pd.DataFrame:
    """Load Peer Group definitions."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM peer_groups", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_peer_percentiles() -> pd.DataFrame:
    """Load peer percentile rankings."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM peer_percentiles", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_report_registry() -> pd.DataFrame:
    """Load the verified report registry."""
    csv_path = ROOT / "output" / "report_registry.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)
    # Fallback to sqlite documents table if registry not built
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM documents", conn)
    conn.close()
    return df


def get_reports(company_id: str) -> pd.DataFrame:
    """Get all verified reports for a specific company."""
    registry = get_report_registry()
    if registry.empty:
        return pd.DataFrame()

    if "company_id" in registry.columns:
        return registry[registry["company_id"] == company_id].copy()
    else:
        # Fallback to old schema
        return registry[
            registry.get("Company Name", registry.get("company_id", "")) == company_id
        ].copy()


@st.cache_data(ttl=600)
def get_prosandcons() -> pd.DataFrame:
    """Load pros & cons data."""
    conn = _get_connection()
    df = pd.read_sql_query("SELECT * FROM prosandcons", conn)
    conn.close()
    return df


@st.cache_data(ttl=600)
def get_capital_allocation() -> pd.DataFrame:
    """Load capital allocation patterns from CSV."""
    csv_path = ROOT / "output" / "capital_allocation.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)
    return pd.DataFrame()


@st.cache_data(ttl=600)
def get_valuation() -> pd.DataFrame:
    """Load valuation summary if available."""
    xlsx_path = ROOT / "output" / "valuation_summary.xlsx"
    if xlsx_path.exists():
        return pd.read_excel(xlsx_path)
    return pd.DataFrame()


# ──────────────────────────────────────────────
# HELPER FUNCTIONS
# ──────────────────────────────────────────────


def get_company_list() -> list[str]:
    """Return sorted list of company_ids."""
    companies = get_companies()
    return sorted(companies["company_id"].dropna().unique().tolist())


def get_company_name_map() -> dict:
    """Return {company_id: company_name} mapping."""
    companies = get_companies()
    return dict(zip(companies["company_id"], companies["company_name"]))


def get_ticker_search_options() -> list[str]:
    """Return formatted options for autocomplete: 'TICKER - Company Name'."""
    companies = get_companies()
    options = []
    for _, row in companies.iterrows():
        cid = row.get("company_id", "")
        cname = row.get("company_name", "")
        options.append(f"{cid} — {cname}")
    return sorted(options)


def get_available_years() -> list[int]:
    """Return sorted list of available years from financial ratios."""
    ratios = get_ratios()
    years = sorted(ratios["year"].dropna().unique().tolist())
    return [int(y) for y in years if pd.notna(y)]


def safe_value(val, fmt: str = ".2f") -> str:
    """Format a numeric value safely, returning 'N/A' for missing."""
    if pd.isna(val) or val is None:
        return "N/A"
    try:
        return f"{float(val):{fmt}}"
    except (ValueError, TypeError):
        return "N/A"
