"""
ETL Loader Tests (10 tests)
Sprint 6: Testing
"""

import sqlite3
import sys
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "bluestock_mf.db"


class TestLoader:
    """Test data loading processes."""

    def test_01_market_cap_table_exists(self):
        """Test that market_cap table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='market_cap'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Market cap table should exist"

    def test_02_market_cap_row_count(self):
        """Test market_cap table has sufficient rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM market_cap")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 100, f"Expected >= 100 market cap records, got {count}"

    def test_03_documents_table_exists(self):
        """Test that documents table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='documents'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Documents table should exist"

    def test_04_documents_row_count(self):
        """Test documents table has sufficient rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM documents")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 1000, f"Expected >= 1000 document records, got {count}"

    def test_05_documents_url_format(self):
        """Test that document URLs are in valid format."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT annual_report_url FROM documents WHERE annual_report_url IS NOT NULL LIMIT 10"
        )
        urls = cursor.fetchall()
        conn.close()
        for url in urls:
            assert url[0].startswith("http"), f"URL should start with http: {url[0]}"

    def test_06_prosandcons_table_exists(self):
        """Test that prosandcons table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='prosandcons'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Pros and Cons table should exist"

    def test_07_peer_percentiles_table_exists(self):
        """Test that peer_percentiles table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='peer_percentiles'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Peer percentiles table should exist"

    def test_08_peer_percentiles_row_count(self):
        """Test peer_percentiles table has sufficient rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM peer_percentiles")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 500, f"Expected >= 500 peer percentile records, got {count}"

    def test_09_peer_percentiles_percentile_range(self):
        """Test that percentile_rank values are between 0 and 100."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT MIN(percentile_rank), MAX(percentile_rank) FROM peer_percentiles"
        )
        min_pct, max_pct = cursor.fetchone()
        conn.close()
        assert min_pct >= 0, f"Min percentile should be >= 0, got {min_pct}"
        assert max_pct <= 100, f"Max percentile should be <= 100, got {max_pct}"

    def test_10_database_file_size(self):
        """Test that database file has reasonable size (> 1MB)."""
        file_size = DB_PATH.stat().st_size
        assert (
            file_size > 1024 * 1024
        ), f"Database file should be > 1MB, got {file_size} bytes"
