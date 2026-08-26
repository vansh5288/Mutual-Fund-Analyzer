"""
Health Check Router
Sprint 6: API Development
"""

import sqlite3
import sys
import time
from pathlib import Path

from fastapi import APIRouter

# Add project root to path
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "bluestock_mf.db"

router = APIRouter()

# Track startup time
START_TIME = time.time()


@router.get("/health")
async def health_check():
    """Comprehensive health check endpoint."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Get row counts for all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        db_row_counts = {}
        for table in tables:
            table_name = table[0]
            if table_name != "sqlite_sequence":
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                db_row_counts[table_name] = count

        conn.close()

        uptime_seconds = time.time() - START_TIME

        return {
            "status": "healthy",
            "db_row_counts": db_row_counts,
            "uptime_seconds": round(uptime_seconds, 2),
            "version": "1.0.0",
            "database_connected": True,
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "database_connected": False,
            "uptime_seconds": round(time.time() - START_TIME, 2),
        }
