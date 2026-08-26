"""
Nifty 100 Analytics Dashboard — Main Application Entry Point.
Enterprise Fintech Platform — Sprint 4

Launch: streamlit run src/dashboard/app.py
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

# ──────────────────────────────────────────────
# PAGE CONFIGURATION
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Nifty 100 Analytics",
    page_icon="\U0001f4ca",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "Nifty 100 Financial Intelligence Platform — Sprint 4"},
)

# ──────────────────────────────────────────────
# SESSION STATE INIT
# ──────────────────────────────────────────────
if "selected_year" not in st.session_state:
    from src.dashboard.utils.db import get_available_years

    yrs = get_available_years()
    st.session_state.selected_year = yrs[-1] if yrs else None

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Home"

if "last_updated" not in st.session_state:
    st.session_state.last_updated = datetime.now().strftime("%d %b %Y, %I:%M %p")


# ──────────────────────────────────────────────
# PAGE / NAV DEFINITIONS
# ──────────────────────────────────────────────
PAGES = [
    "Home",
    "Company Profile",
    "Screener",
    "Peer Comparison",
    "Trend Analysis",
    "Sector Analysis",
    "Capital Allocation",
    "Reports",
]
PAGE_KEYS = {
    "Home": "home",
    "Company Profile": "profile",
    "Screener": "screener",
    "Peer Comparison": "peers",
    "Trend Analysis": "trends",
    "Sector Analysis": "sectors",
    "Capital Allocation": "capital",
    "Reports": "reports",
}
NAV_ICONS = {
    "Home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "Company Profile": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>',
    "Screener": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "Peer Comparison": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "Trend Analysis": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
    "Sector Analysis": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
    "Capital Allocation": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "Reports": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
}


def inject_enterprise_css() -> None:
    """Inject enterprise-grade design system CSS."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

:root {
  --accent: #00D09C;
  --accent-hover: #00B386;
  --accent-light: rgba(0,208,156,0.08);
  --accent-medium: rgba(0,208,156,0.15);
  --bg: #F7F9FC;
  --white: #FFFFFF;
  --text: #111827;
  --text-sec: #6B7280;
  --text-muted: #9CA3AF;
  --border: #E5E7EB;
  --border-light: #F3F4F6;
  --green: #10B981;
  --red: #EF4444;
  --amber: #F59E0B;
  --blue: #3B82F6;
  --shadow-xs: 0 1px 2px rgba(0,0,0,0.04);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.06),0 1px 2px rgba(0,0,0,0.04);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.06),0 2px 4px -1px rgba(0,0,0,0.04);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.08),0 4px 6px -2px rgba(0,0,0,0.04);
  --sidebar-w: 240px;
  --header-h: 56px;
}
* { box-sizing: border-box; }
body { font-family: 'Inter',sans-serif; background: var(--bg); color: var(--text); -webkit-font-smoothing: antialiased; }
.main .block-container { padding: 0 !important; max-width: 100%; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] { background: var(--white) !important; border-right: 1px solid var(--border) !important; width: var(--sidebar-w) !important; min-width: var(--sidebar-w) !important; }
section[data-testid="stSidebar"] > div { background: transparent !important; padding: 0 !important; display: flex; flex-direction: column; height: 100%; }
.sidebar-logo { padding: 1.25rem 1rem 0.75rem 1rem; border-bottom: 1px solid var(--border); }
.sidebar-logo-title { font-size: 1rem; font-weight: 700; letter-spacing: -0.02em; }
.sidebar-logo-subtitle { font-size: 0.6875rem; color: var(--text-sec); margin-top: 0.125rem; }
.sidebar-nav { padding: 0.5rem 0; flex: 1; overflow-y: auto; }
.sidebar-nav-label { font-size: 0.6875rem; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; padding: 0.75rem 1rem 0.5rem 1rem; }
.nav-item { display: flex; align-items: center; gap: 0.75rem; padding: 0.625rem 1rem; margin: 0.125rem 0.5rem; border-radius: 8px; font-size: 0.875rem; font-weight: 400; color: var(--text); cursor: pointer; transition: all 0.12s ease; border: none; background: transparent; width: calc(100% - 1rem); text-align: left; font-family: 'Inter',sans-serif; border-left: 3px solid transparent; }
.nav-item:hover { background: var(--accent-light); }
.nav-item.active { background: var(--accent-light); font-weight: 600; border-left-color: var(--accent); }
.nav-item svg { width: 18px; height: 18px; stroke: currentColor; stroke-width: 1.8; fill: none; flex-shrink: 0; color: var(--text-sec); }
.nav-item.active svg { color: var(--accent); }
.nav-item:hover svg { color: var(--text); }
.sidebar-section { padding: 0.75rem 1rem; border-top: 1px solid var(--border-light); }
.sidebar-section-label { font-size: 0.6875rem; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; padding-bottom: 0.5rem; }
.sidebar-footer { padding: 0.75rem 1rem; border-top: 1px solid var(--border); }
.sidebar-footer-item { display: flex; align-items: center; gap: 0.5rem; font-size: 0.75rem; color: var(--text-sec); margin-bottom: 0.25rem; }
.status-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); flex-shrink: 0; }

/* ── Header ── */
.dashboard-header { background: var(--white); border-bottom: 1px solid var(--border); padding: 0 1.5rem; height: var(--header-h); display: flex; align-items: center; justify-content: space-between; position: sticky; top: 0; z-index: 999; box-shadow: var(--shadow-xs); }
.dashboard-header-left { display: flex; align-items: center; gap: 0.75rem; }
.dashboard-header-title { font-size: 1rem; font-weight: 600; }
.dashboard-header-right { display: flex; align-items: center; gap: 0.75rem; }
.header-timestamp { font-size: 0.75rem; color: var(--text-muted); white-space: nowrap; }

/* ── KPI Cards ── */
.kpi-card { background: var(--white); border: 1px solid var(--border); border-radius: 10px; padding: 1.125rem; box-shadow: var(--shadow-xs); transition: all 0.2s ease; position: relative; overflow: hidden; min-height: 110px; display: flex; flex-direction: column; justify-content: space-between; }
.kpi-card:hover { box-shadow: var(--shadow-md); border-color: var(--accent); transform: translateY(-1px); }
.kpi-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: var(--accent); opacity: 0; transition: opacity 0.2s ease; }
.kpi-card:hover::before { opacity: 1; }
.kpi-icon { width: 28px; height: 28px; border-radius: 6px; display: flex; align-items: center; justify-content: center; background: var(--accent-light); margin-bottom: 0.5rem; color: var(--accent); }
.kpi-icon svg { width: 16px; height: 16px; stroke: currentColor; stroke-width: 2; fill: none; }
.kpi-label { font-size: 0.6875rem; color: var(--text-sec); font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.25rem; }
.kpi-value { font-size: 1.375rem; font-weight: 700; line-height: 1.2; }
.kpi-trend { font-size: 0.75rem; font-weight: 500; display: inline-flex; align-items: center; gap: 0.25rem; margin-top: 0.25rem; }
.kpi-trend.positive { color: var(--green); }
.kpi-trend.negative { color: var(--red); }

/* ── Company Card ── */
.company-card { background: var(--white); border: 1px solid var(--border); border-radius: 10px; padding: 1.5rem; margin-bottom: 1rem; box-shadow: var(--shadow-xs); }
.company-card:hover { box-shadow: var(--shadow-md); }
.company-card-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; margin-bottom: 0.75rem; }
.company-name { font-size: 1.25rem; font-weight: 600; margin-bottom: 0.5rem; }
.company-meta { color: var(--text-sec); font-size: 0.875rem; line-height: 1.6; }
.company-tags { display: flex; flex-wrap: wrap; gap: 0.375rem; }
.company-stats { display: flex; gap: 1.5rem; flex-shrink: 0; }
.company-stat { text-align: right; }
.company-stat-label { font-size: 0.6875rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.05em; display: block; }
.company-stat-value { font-size: 0.9375rem; font-weight: 600; }

/* ── Badges ── */
.badge-pro, .badge-con, .badge-info, .badge-warning { display: inline-flex; align-items: center; padding: 0.25rem 0.625rem; border-radius: 4px; font-size: 0.75rem; font-weight: 500; }
.badge-pro { background: rgba(16,185,129,0.08); color: var(--green); border: 1px solid rgba(16,185,129,0.15); }
.badge-con { background: rgba(239,68,68,0.08); color: var(--red); border: 1px solid rgba(239,68,68,0.15); }
.badge-info { background: rgba(59,130,246,0.08); color: var(--blue); border: 1px solid rgba(59,130,246,0.15); }
.badge-warning { background: rgba(245,158,11,0.08); color: var(--amber); border: 1px solid rgba(245,158,11,0.15); }

/* ── Section Header ── */
.section-header { display: flex; align-items: baseline; gap: 0.75rem; margin: 1.5rem 0 0.75rem 0; padding-bottom: 0.5rem; border-bottom: 1px solid var(--border); }
.section-title { font-size: 1rem; font-weight: 600; }
.section-subtitle { font-size: 0.75rem; color: var(--text-muted); }

/* ── Card Widget ── */
.card-widget { background: var(--white); border: 1px solid var(--border); border-radius: 10px; box-shadow: var(--shadow-xs); margin-bottom: 1rem; overflow: hidden; }
.card-header { padding: 0.875rem 1.25rem; border-bottom: 1px solid var(--border-light); font-size: 0.9375rem; font-weight: 600; display: flex; align-items: center; gap: 0.5rem; }
.card-body { padding: 1.25rem; }

/* ── Tables ── */
.dataframe { font-size: 0.8125rem !important; font-family: 'Inter',sans-serif !important; border-radius: 8px; overflow: hidden; box-shadow: var(--shadow-xs); border: 1px solid var(--border); width: 100%; }
.dataframe thead { background: #F9FAFB; }
.dataframe th { background: #F9FAFB; color: var(--text); font-weight: 600; font-size: 0.6875rem; text-transform: uppercase; letter-spacing: 0.05em; padding: 0.75rem 1rem; border-bottom: 1px solid var(--border); white-space: nowrap; position: sticky; top: 0; z-index: 10; }
.dataframe td { padding: 0.625rem 1rem; border-bottom: 1px solid var(--border-light); }
.dataframe tr:nth-child(even) { background: #FAFBFC; }
.dataframe tr:hover { background: var(--accent-light); }

/* ── Charts ── */
.stPlotlyChart { border-radius: 10px; overflow: hidden; border: 1px solid var(--border); box-shadow: var(--shadow-xs); background: var(--white); }

/* ── Buttons ── */
.stButton > button { background: var(--accent); color: white; border: none; border-radius: 6px; padding: 0.5rem 1rem; font-weight: 500; font-family: 'Inter',sans-serif; font-size: 0.8125rem; transition: all 0.15s ease; cursor: pointer; }
.stButton > button:hover { background: var(--accent-hover); box-shadow: var(--shadow-sm); }
.stButton > button[kind="secondary"] { background: white; color: var(--accent); border: 1px solid var(--accent); }
.stButton > button[kind="secondary"]:hover { background: var(--accent-light); }

/* ── Inputs ── */
.stSelectbox > div > div > div, .stTextInput > div > div > div { background: white; border: 1px solid var(--border); border-radius: 6px; font-family: 'Inter',sans-serif; font-size: 0.875rem; }
.stSelectbox > div > div > div:focus, .stTextInput > div > div > div:focus { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-light); }

/* ── Slider ── */
.stSlider [data-baseweb="slider"] > div > div > div > div { background: var(--accent); }

/* ── Metrics ── */
.stMetric { background: var(--white); border: 1px solid var(--border); border-radius: 8px; padding: 1rem; box-shadow: var(--shadow-xs); }
.stMetric label { color: var(--text-sec); font-weight: 500; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; }
.stMetric div { font-weight: 600; font-size: 1.375rem; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab"] { background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 0.5rem 1rem; font-family: 'Inter',sans-serif; font-weight: 500; font-size: 0.8125rem; color: var(--text-sec); }
.stTabs [aria-selected="true"] { background: var(--accent); color: white; border-color: var(--accent); }

/* ── Info/Warning/Error ── */
.info-card, .warning-card, .error-card { border-radius: 8px; padding: 1rem; font-size: 0.875rem; margin-bottom: 1rem; }
.info-card { background: var(--accent-light); border: 1px solid var(--accent-medium); }
.warning-card { background: rgba(245,158,11,0.08); border: 1px solid rgba(245,158,11,0.15); color: var(--amber); }
.error-card { background: rgba(239,68,68,0.08); border: 1px solid rgba(239,68,68,0.15); color: var(--red); }

/* ── Hide Branding ── */
#MainMenu, footer, header, .stAppDeployButton, div[data-testid="stToolbar"] { display: none !important; }

/* ── Misc ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }
.stSpinner { color: var(--accent); }
hr { border: none; border-top: 1px solid var(--border); margin: 1.5rem 0; }

/* ── Responsive ── */
@media (max-width: 1024px) { .dashboard-header { padding: 0 1rem; } }
@media (max-width: 768px) { section[data-testid="stSidebar"] { width: 200px !important; min-width: 200px !important; } }
</style>
""",
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────
# INJECT CSS
# ──────────────────────────────────────────────
inject_enterprise_css()


# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
st.sidebar.markdown(
    """
<div class="sidebar-logo">
  <div class="sidebar-logo-title">Nifty 100 Analytics</div>
  <div class="sidebar-logo-subtitle">Financial Intelligence Platform</div>
<div class="sidebar-nav-label">Navigation</div>
""",
    unsafe_allow_html=True,
)

current = st.session_state.nav_page

selection = st.sidebar.radio(
    "nav",
    PAGES,
    label_visibility="collapsed",
    key="nav_radio",
    index=PAGES.index(current) if current in PAGES else 0,
    format_func=lambda x: x,
)
st.session_state.nav_page = selection
page_key = PAGE_KEYS[selection]

# Year selector
from src.dashboard.utils.db import get_available_years

years_avail = get_available_years()
if years_avail:
    st.sidebar.markdown(
        '<div class="sidebar-section"><div class="sidebar-section-label">Fiscal Year</div>',
        unsafe_allow_html=True,
    )

    def _upd_year():
        st.session_state.selected_year = st.session_state.sy

    si = (
        years_avail.index(st.session_state.selected_year)
        if st.session_state.selected_year in years_avail
        else len(years_avail) - 1
    )
    st.sidebar.selectbox(
        "Year",
        years_avail,
        index=si,
        key="sy",
        label_visibility="collapsed",
        on_change=_upd_year,
    )

st.sidebar.markdown(
    """
<div class="sidebar-footer">
  <div class="sidebar-footer-item"><span class="status-dot"></span>Database Connected</div>
  <div class="sidebar-footer-item">v2.0.0 · Enterprise</div>
""",
    unsafe_allow_html=True,
)


# ──────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────

st.markdown(
    f"""
<div class="dashboard-header">
  <div class="dashboard-header-left">
    <span class="dashboard-header-title">{selection}</span>
  </div>
  <div class="dashboard-header-right">
    <span class="header-timestamp">Updated: {st.session_state.last_updated}</span>
  </div>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────
# PAGE ROUTING
# ──────────────────────────────────────────────
if page_key == "home":
    from src.dashboard._pages import home

    home.render()
elif page_key == "profile":
    from src.dashboard._pages import profile

    profile.render()
elif page_key == "screener":
    from src.dashboard._pages import screener

    screener.render()
elif page_key == "peers":
    from src.dashboard._pages import peers

    peers.render()
elif page_key == "trends":
    from src.dashboard._pages import trends

    trends.render()
elif page_key == "sectors":
    from src.dashboard._pages import sectors

    sectors.render()
elif page_key == "capital":
    from src.dashboard._pages import capital

    capital.render()
elif page_key == "reports":
    from src.dashboard._pages import reports

    reports.render()
