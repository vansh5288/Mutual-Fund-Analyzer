"""
Screener Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
from fastapi import APIRouter, HTTPException, Query

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/screener")
async def screen_companies(
    min_roe: float | None = Query(None, ge=-100, le=200, description="Minimum ROE %"),
    max_de: float | None = Query(
        None, ge=0, le=1000, description="Maximum Debt to Equity"
    ),
    min_fcf: float | None = Query(
        None, ge=-1000, le=10000, description="Minimum Free Cash Flow"
    ),
    sector: str | None = Query(None, description="Filter by sector"),
    min_rev_cagr_5yr: float | None = Query(
        None, ge=-100, le=200, description="Minimum 5-year Revenue CAGR %"
    ),
    min_pat_cagr_5yr: float | None = Query(
        None, ge=-100, le=200, description="Minimum 5-year PAT CAGR %"
    ),
    max_pe: float | None = Query(None, ge=0, le=1000, description="Maximum P/E ratio"),
):
    """Screen companies based on financial criteria."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            c.company_id,
            c.company_name,
            s.broad_sector,
            s.sub_sector,
            s.market_cap_category,
            fr.return_on_equity_pct,
            fr.debt_to_equity,
            fr.free_cash_flow,
            fr.revenue_cagr_5yr,
            fr.pat_cagr_5yr,
            fr.operating_profit_margin_pct,
            fr.net_profit_margin_pct
        FROM companies c
        JOIN sectors s ON c.company_id = s.company_id
        JOIN financial_ratios fr ON c.company_id = fr.company_id
        WHERE fr.year = (SELECT MAX(year) FROM financial_ratios)
        """

        params = []

        if min_roe is not None:
            query += " AND fr.return_on_equity_pct >= ?"
            params.append(min_roe)

        if max_de is not None:
            query += " AND fr.debt_to_equity <= ?"
            params.append(max_de)

        if min_fcf is not None:
            query += " AND fr.free_cash_flow >= ?"
            params.append(min_fcf)

        if sector:
            query += " AND s.broad_sector = ?"
            params.append(sector)

        if min_rev_cagr_5yr is not None:
            query += " AND fr.revenue_cagr_5yr >= ?"
            params.append(min_rev_cagr_5yr)

        if min_pat_cagr_5yr is not None:
            query += " AND fr.pat_cagr_5yr >= ?"
            params.append(min_pat_cagr_5yr)

        if max_pe is not None:
            query += " AND fr.pe_ratio <= ?"
            params.append(max_pe)

        query += " ORDER BY c.company_name"

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        if df.empty:
            return []

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")
