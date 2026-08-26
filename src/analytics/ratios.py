from __future__ import annotations

import logging

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)


def _safe_divide(num: pd.Series, den: pd.Series) -> pd.Series:
    with np.errstate(divide="ignore", invalid="ignore"):
        out = num.astype(float) / den.astype(float)
    out = out.replace([np.inf, -np.inf], np.nan)
    return out


def net_profit_margin(sales: pd.Series, net_profit: pd.Series) -> pd.Series:
    """Compute Net Profit Margin (%) as (Net Profit / Sales) * 100."""
    sales = pd.to_numeric(sales, errors="coerce").astype(float).copy()
    net_profit = pd.to_numeric(net_profit, errors="coerce").astype(float)
    mask_zero = sales == 0
    npm = _safe_divide(net_profit, sales) * 100
    npm[mask_zero] = np.nan
    return npm


def operating_profit_margin(
    operating_profit: pd.Series, sales: pd.Series, existing_opm: pd.Series | None = None
) -> pd.Series:
    """Compute Operating Profit Margin (%) and optionally cross-check with an existing column."""
    sales = pd.to_numeric(sales, errors="coerce").astype(float)
    operating_profit = pd.to_numeric(operating_profit, errors="coerce").astype(float)
    mask_zero = sales == 0
    opm = _safe_divide(operating_profit, sales) * 100
    opm[mask_zero] = np.nan

    if existing_opm is not None:
        try:
            diff = (opm - existing_opm).abs()
            large = diff > 1.0
            if large.any():
                LOGGER.warning(
                    "Operating margin differences >1%% for %d rows", int(large.sum())
                )
        except Exception:
            LOGGER.exception("Failed to compare existing OPM column")

    return opm


def return_on_equity(net_profit: pd.Series, equity: pd.Series) -> pd.Series:
    """Return on Equity (%) = Net Profit / Equity * 100."""
    equity = pd.to_numeric(equity, errors="coerce").astype(float)
    net_profit = pd.to_numeric(net_profit, errors="coerce").astype(float)
    mask_nonpos = equity <= 0
    roe = _safe_divide(net_profit, equity) * 100
    roe[mask_nonpos] = np.nan
    return roe


def return_on_capital_employed(
    ebit: pd.Series, capital_employed: pd.Series
) -> pd.Series:
    """Return on Capital Employed (%) = EBIT / Capital Employed * 100."""
    ce = pd.to_numeric(capital_employed, errors="coerce").astype(float)
    ebit = pd.to_numeric(ebit, errors="coerce").astype(float)
    mask_zero = ce == 0
    roce = _safe_divide(ebit, ce) * 100
    roce[mask_zero] = np.nan
    return roce


def return_on_assets(net_profit: pd.Series, assets: pd.Series) -> pd.Series:
    """Return on Assets (%) = Net Profit / Assets * 100."""
    assets = pd.to_numeric(assets, errors="coerce").astype(float)
    net_profit = pd.to_numeric(net_profit, errors="coerce").astype(float)
    mask_zero = assets == 0
    roa = _safe_divide(net_profit, assets) * 100
    roa[mask_zero] = np.nan
    return roa


def debt_to_equity(
    total_debt: pd.Series, equity: pd.Series, borrowings_col: pd.Series | None = None
) -> pd.Series:
    """Debt to Equity ratio."""
    equity = pd.to_numeric(equity, errors="coerce").astype(float)
    total_debt = pd.to_numeric(total_debt, errors="coerce").astype(float)
    if borrowings_col is not None:
        borrowings_col = pd.to_numeric(borrowings_col, errors="coerce").astype(float)
        zero_debt = borrowings_col == 0
    else:
        zero_debt = total_debt == 0

    mask_nonpos_equity = equity <= 0
    de = _safe_divide(total_debt, equity)
    de[zero_debt] = 0.0
    de[mask_nonpos_equity] = np.nan
    return de


def interest_coverage_ratio(ebit: pd.Series, interest: pd.Series) -> pd.Series:
    """Interest Coverage Ratio = EBIT / Interest Expense."""
    interest = pd.to_numeric(interest, errors="coerce").astype(float)
    ebit = pd.to_numeric(ebit, errors="coerce").astype(float)
    mask_zero = interest == 0
    icr = _safe_divide(ebit, interest)
    icr[mask_zero] = np.nan
    return icr


def net_debt(total_debt: pd.Series, cash: pd.Series) -> pd.Series:
    """Net Debt = Total Debt - Cash and Equivalents."""
    return (
        pd.to_numeric(total_debt, errors="coerce").astype(float)
        - pd.to_numeric(cash, errors="coerce").astype(float)
    ).replace([np.inf, -np.inf], np.nan)


def asset_turnover(sales: pd.Series, assets: pd.Series) -> pd.Series:
    """Asset Turnover = Sales / Assets. Assets == 0 -> NaN."""
    assets = pd.to_numeric(assets, errors="coerce").astype(float)
    sales = pd.to_numeric(sales, errors="coerce").astype(float)
    mask_zero = assets == 0
    at = _safe_divide(sales, assets)
    at[mask_zero] = np.nan
    return at


def debt_free_label(total_debt: pd.Series) -> pd.Series:
    """Label a debt series as Debt Free or Debt."""
    debt = pd.to_numeric(total_debt, errors="coerce").astype(float)
    labels = pd.Series("Unknown", index=debt.index, dtype=object)
    labels[debt.fillna(0) <= 0] = "Debt Free"
    labels[debt > 0] = "Debt"
    return labels


def high_leverage_flag(total_debt: pd.Series, equity: pd.Series) -> pd.Series:
    """Flag a row as high leverage when debt/equity exceeds 2.0."""
    debt = pd.to_numeric(total_debt, errors="coerce").astype(float)
    equity = pd.to_numeric(equity, errors="coerce").astype(float)
    flags = pd.Series(np.nan, index=debt.index, dtype=float)
    valid = equity.notna() & equity.ne(0) & debt.notna()
    if valid.any():
        ratio = debt[valid] / equity[valid]
        flags.loc[valid] = (ratio > 2.0).astype(int)
    return flags


def icr_warning(ebit: pd.Series, interest: pd.Series) -> pd.Series:
    """Provide a simple interest coverage warning label."""
    ebit = pd.to_numeric(ebit, errors="coerce").astype(float)
    interest = pd.to_numeric(interest, errors="coerce").astype(float)
    labels = pd.Series("At Risk", index=ebit.index, dtype=object)
    labels[interest.fillna(0) <= 0] = "Debt Free"

    valid = interest.notna() & interest.ne(0) & ebit.notna()
    if valid.any():
        ratio = ebit[valid] / interest[valid]
        labels.loc[valid & (ratio >= 2.0)] = "Safe"
        labels.loc[valid & (ratio >= 1.0) & (ratio < 2.0)] = "Monitor"
    return labels
