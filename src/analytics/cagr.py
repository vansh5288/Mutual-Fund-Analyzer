from __future__ import annotations

import logging

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)


def _compute_cagr_value(start: float, end: float, years: int) -> float | None:
    try:
        start = float(start)
        end = float(end)
    except Exception:
        return None

    if years <= 0:
        return None

    if start == 0.0:
        return None

    try:
        ratio = end / start
    except Exception:
        return None

    if ratio <= 0:
        return None

    try:
        val = ratio ** (1.0 / years) - 1.0
    except Exception:
        return None
    if np.isfinite(val):
        return float(val)
    return None


def compute_cagr_flag(start: float, end: float, years: int) -> tuple[float | None, str]:
    """Compute CAGR value and a flag describing the pattern."""
    if years <= 0:
        return None, "INSUFFICIENT_DATA"

    if start is None or end is None:
        return None, "INSUFFICIENT_DATA"

    try:
        s = float(start)
        e = float(end)
    except Exception:
        return None, "INSUFFICIENT_DATA"

    if s == 0.0:
        return None, "ZERO_BASE"

    if s * e < 0:
        if s < 0 and e > 0:
            return None, "TURNAROUND"
        if s > 0 and e < 0:
            return None, "DECLINE_TO_LOSS"

    if s < 0 and e < 0:
        cagr = _compute_cagr_value(abs(s), abs(e), years)
        return cagr, "BOTH_NEGATIVE"

    cagr = _compute_cagr_value(s, e, years)
    if cagr is None:
        return None, "INSUFFICIENT_DATA"
    return cagr, "NORMAL"


def multi_year_cagr(series: pd.Series, years: int) -> pd.DataFrame:
    """Compute CAGR values and flags for a time series grouped by entity."""
    if years <= 0:
        raise ValueError("years must be > 0")

    df = series.copy()
    required = {"company_id", "year", "value"}
    if not required.issubset(set(df.columns)):
        raise ValueError("Input must contain company_id, year, value columns")

    out_rows = []
    for cid, group in df.groupby("company_id"):
        group_sorted = group.sort_values("year")
        if group_sorted.shape[0] < years + 1:
            out_rows.append(
                {
                    "company_id": cid,
                    "years": years,
                    "cagr": None,
                    "flag": "INSUFFICIENT_DATA",
                }
            )
            continue

        start_row = group_sorted.iloc[-(years + 1)]
        end_row = group_sorted.iloc[-1]
        cagr_val, flag = compute_cagr_flag(start_row["value"], end_row["value"], years)
        out_rows.append(
            {"company_id": cid, "years": years, "cagr": cagr_val, "flag": flag}
        )

    return pd.DataFrame(out_rows)
