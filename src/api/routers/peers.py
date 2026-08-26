"""
Peers Router
Sprint 6: API Development
"""

import sqlite3

import pandas as pd
from fastapi import APIRouter, HTTPException

from src.api.db_config import DB_PATH

router = APIRouter()


@router.get("/peers/{group_name}")
async def get_peer_group(group_name: str):
    """Get all companies in a peer group with percentile ranks."""
    try:
        conn = sqlite3.connect(DB_PATH)

        query = """
        SELECT 
            pp.company_id,
            c.company_name,
            pp.peer_group_name,
            pp.metric,
            pp.value,
            pp.percentile_rank,
            pp.year
        FROM peer_percentiles pp
        JOIN companies c ON pp.company_id = c.company_id
        WHERE pp.peer_group_name = ?
        ORDER BY pp.metric, pp.percentile_rank DESC
        """

        df = pd.read_sql_query(query, conn, params=[group_name])
        conn.close()

        if df.empty:
            raise HTTPException(
                status_code=404, detail=f"Peer group '{group_name}' not found"
            )

        # Replace NaN with None for JSON serialization
        df = df.replace({float("nan"): None})

        return df.to_dict(orient="records")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")


@router.get("/companies/{ticker}/peers/compare")
async def compare_with_peers(ticker: str):
    """Compare company with its peer group."""
    try:
        conn = sqlite3.connect(DB_PATH)

        # Get peer group for the company
        peer_query = """
        SELECT DISTINCT peer_group_name
        FROM peer_groups
        WHERE company_id = ?
        """

        peer_df = pd.read_sql_query(peer_query, conn, params=[ticker])

        if peer_df.empty:
            raise HTTPException(
                status_code=404, detail=f"No peer group found for {ticker}"
            )

        peer_group_name = peer_df["peer_group_name"].iloc[0]

        # Get company values
        company_query = """
        SELECT 
            pp.metric,
            pp.value as company_value,
            pp.percentile_rank as company_percentile
        FROM peer_percentiles pp
        WHERE pp.company_id = ? AND pp.peer_group_name = ?
        """

        company_df = pd.read_sql_query(
            company_query, conn, params=[ticker, peer_group_name]
        )
        company_df = company_df.replace({float("nan"): None})

        # Get peer average
        peer_avg_query = """
        SELECT 
            metric,
            AVG(value) as peer_average,
            AVG(percentile_rank) as peer_avg_percentile
        FROM peer_percentiles
        WHERE peer_group_name = ?
        GROUP BY metric
        """

        peer_avg_df = pd.read_sql_query(peer_avg_query, conn, params=[peer_group_name])
        peer_avg_df = peer_avg_df.replace({float("nan"): None})

        # Get benchmark company (is_benchmark = 1)
        benchmark_query = """
        SELECT 
            pg.company_id,
            c.company_name as benchmark_name,
            pp.metric,
            pp.value as benchmark_value,
            pp.percentile_rank as benchmark_percentile
        FROM peer_groups pg
        JOIN companies c ON pg.company_id = c.company_id
        JOIN peer_percentiles pp ON pg.company_id = pp.company_id
        WHERE pg.peer_group_name = ? AND pg.is_benchmark = 1
        """

        benchmark_df = pd.read_sql_query(
            benchmark_query, conn, params=[peer_group_name]
        )
        benchmark_df = benchmark_df.replace({float("nan"): None})

        conn.close()

        # Combine results
        result = {
            "company_id": ticker,
            "peer_group_name": peer_group_name,
            "company_values": company_df.to_dict(orient="records"),
            "peer_average": peer_avg_df.to_dict(orient="records"),
            "benchmark": (
                benchmark_df.to_dict(orient="records")
                if not benchmark_df.empty
                else None
            ),
        }

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e!s}")
