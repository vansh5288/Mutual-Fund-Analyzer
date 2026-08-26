"""
Documents Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
import requests
from fastapi import APIRouter, HTTPException

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/companies/{ticker}/documents")
async def get_company_documents(ticker: str):
    """Get document URLs for a company with validity check."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            'annual_report' as document_type,
            annual_report_url as document_url,
            year
        FROM documents
        WHERE company_id = ?
        ORDER BY year DESC
        """

        df = pd.read_sql_query(query, conn, params=[ticker])
        conn.close()

        if df.empty:
            return []

        # Check URL validity
        documents = []
        for _, row in df.iterrows():
            try:
                response = requests.head(
                    row["document_url"], timeout=5, allow_redirects=True
                )
                is_valid = response.status_code == 200
            except:
                is_valid = False

            documents.append(
                {
                    "document_type": row["document_type"],
                    "document_url": row["document_url"],
                    "year": row["year"],
                    "is_url_valid": is_valid,
                }
            )

        return documents

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")
