"""
Companies Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
from fastapi import APIRouter, HTTPException, Query

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/companies")
async def get_companies(
    sector: str | None = Query(None, description="Filter by broad sector"),
    market_cap_category: str | None = Query(
        None, description="Filter by market cap category"
    ),
    search: str | None = Query(None, description="Search by company name or ID"),
):
    """Get all companies with optional filters."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            c.company_id,
            c.company_name,
            c.about_company,
            c.website,
            c.nse_profile,
            c.bse_profile,
            s.broad_sector,
            s.sub_sector,
            s.market_cap_category,
            s.index_weight_pct
        FROM companies c
        JOIN sectors s ON c.company_id = s.company_id
        WHERE 1=1
        """

        params = []

        if sector:
            query += " AND s.broad_sector = ?"
            params.append(sector)

        if market_cap_category:
            query += " AND s.market_cap_category = ?"
            params.append(market_cap_category)

        if search:
            query += " AND (c.company_id LIKE ? OR c.company_name LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])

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


@router.get("/companies/{ticker}")
async def get_company(ticker: str):
    """Get company details by ticker."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            c.company_id,
            c.company_name,
            c.about_company,
            c.website,
            c.nse_profile,
            c.bse_profile,
            c.face_value,
            c.book_value,
            c.roce_percentage,
            c.roe_percentage,
            s.broad_sector,
            s.sub_sector,
            s.market_cap_category,
            s.index_weight_pct
        FROM companies c
        JOIN sectors s ON c.company_id = s.company_id
        WHERE c.company_id = ?
        """

        df = pd.read_sql_query(query, conn, params=[ticker])
        conn.close()

        if df.empty:
            raise HTTPException(status_code=404, detail=f"Company {ticker} not found")

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")[0]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/companies/{ticker}/pl")
async def get_company_pl(
    ticker: str,
    from_year: int | None = Query(None, description="Start year"),
    to_year: int | None = Query(None, description="End year"),
):
    """Get Profit & Loss statement for a company."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT * FROM profitandloss
        WHERE company_id = ?
        """
        params = [ticker]

        if from_year:
            query += " AND year >= ?"
            params.append(from_year)

        if to_year:
            query += " AND year <= ?"
            params.append(to_year)

        query += " ORDER BY year"

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail=f"No P&L data found for {ticker}"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/companies/{ticker}/bs")
async def get_company_bs(ticker: str):
    """Get Balance Sheet for a company."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT * FROM balancesheet
        WHERE company_id = ?
        ORDER BY year
        """

        df = pd.read_sql_query(query, conn, params=[ticker])
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail=f"No Balance Sheet data found for {ticker}"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/companies/{ticker}/cashflow")
async def get_company_cashflow(ticker: str):
    """Get Cash Flow statement for a company."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT * FROM cashflow
        WHERE company_id = ?
        ORDER BY year
        """

        df = pd.read_sql_query(query, conn, params=[ticker])
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail=f"No Cash Flow data found for {ticker}"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/companies/{ticker}/ratios")
async def get_company_ratios(
    ticker: str, year: int | None = Query(None, description="Specific year")
):
    """Get financial ratios for a company."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT * FROM financial_ratios
        WHERE company_id = ?
        """
        params = [ticker]

        if year:
            query += " AND year = ?"
            params.append(year)

        query += " ORDER BY year"

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail=f"No ratio data found for {ticker}"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/companies/{ticker}/tearsheet")
async def get_company_tearsheet(ticker: str):
    """Get PDF tearsheet for a company."""
    try:
        from fastapi.responses import FileResponse

        tearsheet_path = ROOT / "reports" / "tearsheets" / f"{ticker}.pdf"

        if not tearsheet_path.exists():
            raise HTTPException(
                status_code=404, detail=f"Tearsheet not found for {ticker}"
            )

        return FileResponse(
            path=tearsheet_path,
            media_type="application/pdf",
            filename=f"{ticker}_tearsheet.pdf",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error retrieving tearsheet: {e!s}"
        )
