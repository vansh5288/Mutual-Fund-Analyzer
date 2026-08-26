"""
Portfolio Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
from fastapi import APIRouter, HTTPException

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/portfolio/stats")
async def get_portfolio_stats():
    """Get portfolio percentile statistics (P10, P25, P50, P75, P90, Mean, Std) for 10 core KPIs."""
    try:
        conn = sqlite3.connect(DB_PATH)

        kpi_columns = [
            "return_on_equity_pct",
            "debt_to_equity",
            "revenue_cagr_5yr",
            "pat_cagr_5yr",
            "operating_profit_margin_pct",
            "net_profit_margin_pct",
            "return_on_capital_employed_pct",
            "return_on_assets_pct",
            "interest_coverage",
            "asset_turnover",
        ]

        query = """
        SELECT 
            return_on_equity_pct,
            debt_to_equity,
            revenue_cagr_5yr,
            pat_cagr_5yr,
            operating_profit_margin_pct,
            net_profit_margin_pct,
            return_on_capital_employed_pct,
            return_on_assets_pct,
            interest_coverage,
            asset_turnover
        FROM financial_ratios
        WHERE year = (SELECT MAX(year) FROM financial_ratios)
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail="No financial ratios data found"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        stats_data = []

        for kpi in kpi_columns:
            stats = {
                "kpi": kpi,
                "P10": df[kpi].quantile(0.10),
                "P25": df[kpi].quantile(0.25),
                "P50": df[kpi].quantile(0.50),
                "P75": df[kpi].quantile(0.75),
                "P90": df[kpi].quantile(0.90),
                "Mean": df[kpi].mean(),
                "Std": df[kpi].std(),
                "Min": df[kpi].min(),
                "Max": df[kpi].max(),
            }
            stats_data.append(stats)

        return stats_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")
