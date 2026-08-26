"""
Valuation Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
from fastapi import APIRouter, HTTPException

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/market-cap/{ticker}")
async def get_market_cap_history(ticker: str):
    """Get historical market cap valuation metrics (P/E, P/B, EV/EBITDA, Dividend Yield)."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            year,
            pe_ratio,
            pb_ratio,
            ev_ebitda,
            dividend_yield_pct
        FROM market_cap
        WHERE company_id = ?
        AND year BETWEEN 2019 AND 2024
        ORDER BY year
        """

        df = pd.read_sql_query(query, conn, params=[ticker])
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail=f"No market cap data found for {ticker}"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")
