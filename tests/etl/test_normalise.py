"""
ETL Normalization Tests (20 tests)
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


class TestNormalization:
    """Test data normalization processes."""

    def test_01_companies_table_exists(self):
        """Test that companies table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='companies'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Companies table should exist"

    def test_02_companies_row_count(self):
        """Test companies table has 92 rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM companies")
        count = cursor.fetchone()[0]
        conn.close()
        assert count == 92, f"Expected 92 companies, got {count}"

    def test_03_companies_required_columns(self):
        """Test companies table has required columns."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(companies)")
        columns = [col[1] for col in cursor.fetchall()]
        conn.close()
        required_cols = ["company_id", "company_name", "about_company", "website"]
        for col in required_cols:
            assert col in columns, f"Column {col} should exist in companies table"

    def test_04_financial_ratios_table_exists(self):
        """Test that financial_ratios table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='financial_ratios'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Financial ratios table should exist"

    def test_05_financial_ratios_row_count(self):
        """Test financial_ratios table has >= 1000 rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM financial_ratios")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 1000, f"Expected >= 1000 financial ratios, got {count}"

    def test_06_financial_ratios_year_range(self):
        """Test financial_ratios years are within valid range."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT MIN(year), MAX(year) FROM financial_ratios")
        min_year, max_year = cursor.fetchone()
        conn.close()
        assert min_year >= 2010, f"Min year should be >= 2010, got {min_year}"
        assert max_year <= 2025, f"Max year should be <= 2025, got {max_year}"

    def test_07_sectors_table_exists(self):
        """Test that sectors table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='sectors'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Sectors table should exist"

    def test_08_sectors_row_count(self):
        """Test sectors table has 92 rows (one per company)."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sectors")
        count = cursor.fetchone()[0]
        conn.close()
        assert count == 92, f"Expected 92 sector entries, got {count}"

    def test_09_sectors_broad_sector_not_null(self):
        """Test that broad_sector column has no null values."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sectors WHERE broad_sector IS NULL")
        null_count = cursor.fetchone()[0]
        conn.close()
        assert null_count == 0, f"Expected 0 null broad_sector values, got {null_count}"

    def test_10_profitandloss_table_exists(self):
        """Test that profitandloss table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='profitandloss'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Profit & Loss table should exist"

    def test_11_profitandloss_row_count(self):
        """Test profitandloss table has sufficient rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM profitandloss")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 1000, f"Expected >= 1000 P&L records, got {count}"

    def test_12_balancesheet_table_exists(self):
        """Test that balancesheet table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='balancesheet'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Balance Sheet table should exist"

    def test_13_balancesheet_row_count(self):
        """Test balancesheet table has sufficient rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM balancesheet")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 1000, f"Expected >= 1000 Balance Sheet records, got {count}"

    def test_14_cashflow_table_exists(self):
        """Test that cashflow table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='cashflow'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Cash Flow table should exist"

    def test_15_cashflow_row_count(self):
        """Test cashflow table has sufficient rows."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM cashflow")
        count = cursor.fetchone()[0]
        conn.close()
        assert count >= 1000, f"Expected >= 1000 Cash Flow records, got {count}"

    def test_16_no_duplicate_company_ids(self):
        """Test that companies table has no duplicate company_ids."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT company_id, COUNT(*) FROM companies GROUP BY company_id HAVING COUNT(*) > 1"
        )
        duplicates = cursor.fetchall()
        conn.close()
        assert (
            len(duplicates) == 0
        ), f"Expected no duplicate company_ids, found {len(duplicates)}"

    def test_17_company_id_foreign_key_consistency(self):
        """Test that financial_ratios company_ids reference valid companies."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) 
            FROM financial_ratios fr 
            LEFT JOIN companies c ON fr.company_id = c.company_id 
            WHERE c.company_id IS NULL
        """)
        orphan_count = cursor.fetchone()[0]
        conn.close()
        assert (
            orphan_count == 0
        ), f"Expected no orphan financial_ratios records, found {orphan_count}"

    def test_18_year_format_consistency(self):
        """Test that year column is integer type."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT year FROM financial_ratios LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Year column should have data"
        assert isinstance(result[0], int), "Year should be integer type"

    def test_19_peer_groups_table_exists(self):
        """Test that peer_groups table exists."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='peer_groups'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None, "Peer groups table should exist"

    def test_20_peer_groups_count(self):
        """Test that there are 11 distinct peer groups."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(DISTINCT peer_group_name) FROM peer_groups")
        count = cursor.fetchone()[0]
        conn.close()
        assert count == 11, f"Expected 11 peer groups, got {count}"
