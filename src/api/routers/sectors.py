"""
Sectors Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
from fastapi import APIRouter, HTTPException

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/sectors")
async def get_sectors():
    """Get all sectors with summary statistics."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            s.broad_sector,
            COUNT(DISTINCT s.company_id) as company_count,
            AVG(fr.return_on_equity_pct) as median_roe,
            AVG(fr.debt_to_equity) as median_de,
            AVG(fr.operating_profit_margin_pct) as median_opm
        FROM sectors s
        JOIN financial_ratios fr ON s.company_id = fr.company_id
        WHERE fr.year = (SELECT MAX(year) FROM financial_ratios)
        GROUP BY s.broad_sector
        ORDER BY company_count DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            return []

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/sectors/{sector}/companies")
async def get_sector_companies(sector: str):
    """Get all companies in a specific sector."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            c.company_id,
            c.company_name,
            s.sub_sector,
            s.market_cap_category,
            s.index_weight_pct,
            fr.return_on_equity_pct,
            fr.debt_to_equity,
            fr.operating_profit_margin_pct
        FROM companies c
        JOIN sectors s ON c.company_id = s.company_id
        JOIN financial_ratios fr ON c.company_id = fr.company_id
        WHERE s.broad_sector = ?
        AND fr.year = (SELECT MAX(year) FROM financial_ratios)
        ORDER BY c.company_name
        """

        df = pd.read_sql_query(query, conn, params=[sector])
        conn.close()

        if df.empty:
            raise HTTPException(status_code=404, detail=f"Sector '{sector}' not found")

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")
