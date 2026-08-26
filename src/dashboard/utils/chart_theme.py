"""
Enterprise Fintech Design System — Chart Theme & UI Components
Provides consistent styling across all dashboard pages: colors, Plotly templates,
KPI cards, company cards, badges, and layout utilities.
"""

from __future__ import annotations

import pandas as pd

# ──────────────────────────────────────────────
# DESIGN TOKENS — Enterprise Color Palette
# ──────────────────────────────────────────────
COLORS: dict[str, str] = {
    # Brand
    "primary_accent": "#00D09C",
    "primary_green": "#00D09C",
    "primary_dark": "#064E3B",
    "background": "#F7F9FC",
    "surface": "#FFFFFF",
    "text": "#111827",
    "muted": "#9CA3AF",
    "border": "#E5E7EB",
    "danger": "#EF4444",
    "warning": "#F59E0B",
    "success": "#10B981",
    "primary_accent_hover": "#00B386",
    "primary_accent_light": "rgba(0, 208, 156, 0.08)",
    "primary_accent_medium": "rgba(0, 208, 156, 0.15)",
    # Backgrounds
    "page_bg": "#F7F9FC",
    "card_bg": "#FFFFFF",
    "sidebar_bg": "#FFFFFF",
    "header_bg": "#FFFFFF",
    # Text
    "primary_text": "#111827",
    "secondary_text": "#6B7280",
    "muted_text": "#9CA3AF",
    "inverse_text": "#FFFFFF",
    # Borders
    "border_color": "#E5E7EB",
    "border_light": "#F3F4F6",
    # Semantic
    "success": "#10B981",
    "success_light": "rgba(16, 185, 129, 0.08)",
    "warning": "#F59E0B",
    "warning_light": "rgba(245, 158, 11, 0.08)",
    "danger": "#EF4444",
    "danger_light": "rgba(239, 68, 68, 0.08)",
    "info": "#3B82F6",
    "info_light": "rgba(59, 130, 246, 0.08)",
    # Chart
    "chart_grid": "#F1F5F9",
    "chart_zero_line": "#E5E7EB",
    # Shadows
    "shadow_xs": "0 1px 2px rgba(0,0,0,0.04)",
    "shadow_sm": "0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04)",
    "shadow_md": "0 4px 6px -1px rgba(0,0,0,0.06), 0 2px 4px -1px rgba(0,0,0,0.04)",
    "shadow_lg": "0 10px 15px -3px rgba(0,0,0,0.08), 0 4px 6px -2px rgba(0,0,0,0.04)",
    "shadow_xl": "0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04)",
}

# Chart color palette for multi-series plots
CHART_COLORS: list[str] = [
    "#00D09C",
    "#10B981",
    "#3B82F6",
    "#8B5CF6",
    "#F59E0B",
    "#EF4444",
    "#EC4899",
    "#06B6D4",
    "#F97316",
    "#6366F1",
]

# Sector colors for consistent mapping
SECTOR_COLORS: dict[str, str] = {
    "Financials": "#00D09C",
    "Information Technology": "#3B82F6",
    "Healthcare": "#10B981",
    "Consumer Goods": "#F59E0B",
    "Energy": "#EF4444",
    "Industrials": "#8B5CF6",
    "Automobile": "#EC4899",
    "Utilities": "#06B6D4",
    "Materials": "#F97316",
    "Real Estate": "#6366F1",
    "Communication": "#0EA5E9",
    "Services": "#14B8A6",
    "Others": "#6B7280",
}


def get_sector_color(sector: str) -> str:
    """Return a consistent color for a given sector name."""
    return SECTOR_COLORS.get(sector, COLORS["primary_accent"])


# ──────────────────────────────────────────────
# PLOTLY LAYOUT TEMPLATE
# ──────────────────────────────────────────────


def get_layout_template() -> dict:
    """
    Returns a Plotly layout dict with enterprise fintech styling.

    Use with: ``fig.update_layout(**get_layout_template())``

    Override specific keys after calling this for fine-grained control.
    """
    return {
        "font": {
            "family": "Inter, -apple-system, BlinkMacSystemFont, sans-serif",
            "size": 12,
            "color": COLORS["primary_text"],
        },
        "paper_bgcolor": COLORS["card_bg"],
        "plot_bgcolor": COLORS["card_bg"],
        "hoverlabel": {
            "bgcolor": COLORS["card_bg"],
            "bordercolor": COLORS["border_color"],
            "font": {
                "family": "Inter, sans-serif",
                "size": 12,
                "color": COLORS["primary_text"],
            },
        },
        "hovermode": "x unified",
        "xaxis": {
            "gridcolor": COLORS["chart_grid"],
            "linecolor": COLORS["border_color"],
            "zerolinecolor": COLORS["chart_zero_line"],
            "showgrid": True,
            "gridwidth": 1,
            "title_font": {
                "family": "Inter, sans-serif",
                "size": 11,
                "color": COLORS["secondary_text"],
            },
            "tickfont": {
                "family": "Inter, sans-serif",
                "size": 11,
                "color": COLORS["secondary_text"],
            },
            "automargin": True,
        },
        "yaxis": {
            "gridcolor": COLORS["chart_grid"],
            "linecolor": COLORS["border_color"],
            "zerolinecolor": COLORS["chart_zero_line"],
            "showgrid": True,
            "gridwidth": 1,
            "title_font": {
                "family": "Inter, sans-serif",
                "size": 11,
                "color": COLORS["secondary_text"],
            },
            "tickfont": {
                "family": "Inter, sans-serif",
                "size": 11,
                "color": COLORS["secondary_text"],
            },
            "automargin": True,
        },
        "margin": {"t": 24, "b": 48, "l": 64, "r": 32},
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": -0.25,
            "xanchor": "center",
            "x": 0.5,
            "font": {
                "family": "Inter, sans-serif",
                "size": 11,
                "color": COLORS["secondary_text"],
            },
        },
        "dragmode": False,
        "separators": ".,",
    }


def update_chart_layout(
    fig,
    height: int = 400,
    title: str | None = None,
    xaxis_title: str | None = None,
    yaxis_title: str | None = None,
    showlegend: bool = True,
    **kwargs,
) -> None:
    """Apply consistent layout to a Plotly figure with sensible overrides."""
    layout = get_layout_template()
    layout.update({"height": height, "showlegend": showlegend})
    if title:
        layout["title"] = {
            "text": title,
            "font": {
                "family": "Inter, sans-serif",
                "size": 14,
                "weight": 600,
                "color": COLORS["primary_text"],
            },
            "x": 0,
            "xanchor": "left",
        }
    if xaxis_title:
        layout["xaxis"]["title"] = xaxis_title
    if yaxis_title:
        layout["yaxis"]["title"] = yaxis_title
    layout.update(kwargs)
    fig.update_layout(**layout)


# ──────────────────────────────────────────────
# KPI CARD HTML GENERATOR
# ──────────────────────────────────────────────


def create_kpi_card(
    title: str,
    value: str,
    trend: str | None = None,
    trend_value: str | None = None,
    icon: str | None = None,
    tooltip: str | None = None,
) -> str:
    """
    Generate HTML for an enterprise KPI card.

    Parameters
    ----------
    title : str
        Metric label (e.g., "Avg ROE").
    value : str
        Formatted value (e.g., "18.45%").
    trend : str, optional
        Direction — ``'positive'`` or ``'negative'``.
    trend_value : str, optional
        Formatted change (e.g., "+2.3%").
    icon : str, optional
        Lucide SVG markup for the card icon.
    tooltip : str, optional
        Tooltip text shown on hover.

    Returns
    -------
    str
        HTML fragment.
    """
    trend_html = ""
    if trend and trend_value:
        cls = "kpi-trend positive" if trend == "positive" else "kpi-trend negative"
        arrow = "\u2191" if trend == "positive" else "\u2193"
        trend_html = f'<div class="{cls}">{arrow} {trend_value}</div>'
    icon_html = f'<div class="kpi-icon">{icon}</div>' if icon else ""
    tooltip_attr = f' title="{tooltip}"' if tooltip else ""
    return f'<div class="kpi-card"{tooltip_attr}>{icon_html}<div class="kpi-label">{title}</div><div class="kpi-value">{value}</div>{trend_html}</div>'


# ──────────────────────────────────────────────
# COMPANY CARD HTML GENERATOR
# ──────────────────────────────────────────────


def create_company_card(
    name: str,
    ticker: str,
    sector: str,
    sub_sector: str,
    about: str | None = None,
    market_cap: str | None = None,
    pe_ratio: str | None = None,
) -> str:
    """
    Generate HTML for an enterprise company profile card.
    """
    about_html = f'<p class="company-meta">{about}</p>' if about else ""
    tags = f'<div class="company-tags"><span class="badge-pro">{ticker}</span><span class="badge-pro">{sector}</span><span class="badge-pro">{sub_sector}</span></div>'
    extra = ""
    if market_cap or pe_ratio:
        items = []
        if market_cap:
            items.append(
                f'<div class="company-stat"><span class="company-stat-label">Market Cap</span><span class="company-stat-value">{market_cap}</span></div>'
            )
        if pe_ratio:
            items.append(
                f'<div class="company-stat"><span class="company-stat-label">P/E</span><span class="company-stat-value">{pe_ratio}</span></div>'
            )
        extra = f'<div class="company-stats">{"".join(items)}</div>'
    return f'<div class="company-card"><div class="company-card-header"><div><div class="company-name">{name}</div>{tags}</div>{extra}</div>{about_html}</div>'


# ──────────────────────────────────────────────
# BADGE GENERATORS
# ──────────────────────────────────────────────


def create_badge(text: str, variant: str = "pro") -> str:
    """Generate HTML for a badge/tag element. Variant: pro, con, info, warning."""
    cls_map = {
        "pro": "badge-pro",
        "con": "badge-con",
        "info": "badge-info",
        "warning": "badge-warning",
    }
    return f'<span class="{cls_map.get(variant, "badge-pro")}">{text}</span>'


# ──────────────────────────────────────────────
# BAR CHART COLOR UTILITY
# ──────────────────────────────────────────────


def get_bar_colors(
    values: list[float | int | None], positive_is_good: bool = True
) -> list[str]:
    """Return a list of hex colors for bar traces based on value sign."""
    colors = []
    for v in values:
        if v is None or (isinstance(v, float) and v != v):
            colors.append(COLORS["muted_text"])
        elif positive_is_good:
            colors.append(COLORS["success"] if v >= 0 else COLORS["danger"])
        else:
            colors.append(COLORS["danger"] if v >= 0 else COLORS["success"])
    return colors


# ──────────────────────────────────────────────
# TABLE STYLING
# ──────────────────────────────────────────────


def style_dataframe(
    df: pd.DataFrame, precision: int = 2, highlight_cols: list[str] | None = None
) -> pd.io.formats.style.Styler:
    """Apply professional styling to a Pandas DataFrame for display."""
    styler = df.style.set_table_attributes('class="dataframe"')
    styler = styler.set_precision(precision)
    styler = styler.set_table_styles(
        [
            {
                "selector": "thead th",
                "props": [
                    ("background-color", "#F9FAFB"),
                    ("color", COLORS["primary_text"]),
                    ("font-weight", "600"),
                    ("font-size", "0.75rem"),
                    ("text-transform", "uppercase"),
                    ("letter-spacing", "0.05em"),
                    ("padding", "0.75rem 1rem"),
                    ("border-bottom", f'1px solid {COLORS["border_color"]}'),
                    ("white-space", "nowrap"),
                    ("position", "sticky"),
                    ("top", "0"),
                    ("z-index", "10"),
                ],
            },
            {
                "selector": "tbody td",
                "props": [
                    ("padding", "0.625rem 1rem"),
                    ("border-bottom", f'1px solid {COLORS["border_light"]}'),
                    ("color", COLORS["primary_text"]),
                    ("font-size", "0.8125rem"),
                ],
            },
            {
                "selector": "tbody tr:nth-child(even)",
                "props": [("background-color", "#FAFBFC")],
            },
            {
                "selector": "tbody tr:hover",
                "props": [("background-color", "rgba(0, 208, 156, 0.03)")],
            },
        ]
    )
    if highlight_cols:
        for col in highlight_cols:
            if col in df.columns:
                styler = styler.background_gradient(subset=[col], cmap="RdYlGn")
    return styler


# ──────────────────────────────────────────────
# CARD CONTAINER HELPERS
# ──────────────────────────────────────────────


def card_container(header: str | None = None, header_icon: str | None = None) -> str:
    """Open a styled card container. Close with ``card_container_close()``."""
    icon = f'<span class="card-header-icon">{header_icon}</span>' if header_icon else ""
    hdr = (
        f'<div class="card-header">{icon}<span>{header}</span></div>' if header else ""
    )
    return f'<div class="card-widget">{hdr}<div class="card-body">'


def card_container_close() -> str:
    """Close a card container opened with ``card_container()``."""
    return "</div>"


# ──────────────────────────────────────────────
# SECTION HEADER
# ──────────────────────────────────────────────


def section_header(title: str, subtitle: str | None = None) -> str:
    """Generate HTML for a section header with optional subtitle."""
    sub = f'<span class="section-subtitle">{subtitle}</span>' if subtitle else ""
    return f'<div class="section-header"><span class="section-title">{title}</span>{sub}</div>'
