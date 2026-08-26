"""
Database configuration for API
Sprint 6: API Development
"""

from pathlib import Path

# Get project root - this works from any location
ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "bluestock_mf.db"
