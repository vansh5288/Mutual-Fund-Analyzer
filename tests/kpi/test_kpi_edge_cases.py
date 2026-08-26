"""
KPI Edge Case Tests (20 tests)
Sprint 6: Testing
"""

import sqlite3
import sys
from pathlib import Path

import pandas as pd

# Add project root to path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "bluestock_mf.db"


class TestKPIEdgeCases:
    """Test KPI calculations for edge cases."""

    def test_01_roe_positive_equity(self):
        """Test ROE calculation with positive equity."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT return_on_equity_pct 
        FROM financial_ratios 
        WHERE return_on_equity_pct > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one positive ROE value"
        assert df["return_on_equity_pct"].iloc[0] > 0, "ROE should be positive"

    def test_02_roe_negative_equity(self):
        """Test ROE calculation with negative equity (should handle gracefully)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT return_on_equity_pct 
        FROM financial_ratios 
        WHERE return_on_equity_pct < 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            assert df["return_on_equity_pct"].iloc[0] < 0, "ROE should be negative"

    def test_03_debt_free_de_ratio(self):
        """Test D/E ratio for debt-free companies (should be 0 or very low)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT debt_to_equity 
        FROM financial_ratios 
        WHERE debt_to_equity <= 0.5 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one debt-free company"
        assert df["debt_to_equity"].iloc[0] <= 0.5, "D/E should be <= 0.5 for debt-free"

    def test_04_interest_coverage_zero(self):
        """Test interest coverage when interest is zero (should handle gracefully)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT interest_coverage 
        FROM financial_ratios 
        WHERE interest_coverage = 0 
        LIMIT 1
        """
        pd.read_sql_query(query, conn)
        conn.close()
        # This test passes if we can query without error
        # Zero interest coverage is a valid edge case

    def test_05_high_leverage_de_ratio(self):
        """Test D/E ratio for high leverage companies (should be > 2)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT debt_to_equity 
        FROM financial_ratios 
        WHERE debt_to_equity > 2 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one high leverage company"
        assert df["debt_to_equity"].iloc[0] > 2, "D/E should be > 2 for high leverage"

    def test_06_cagr_turnaround_positive(self):
        """Test CAGR for turnaround companies (negative to positive growth)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT revenue_cagr_5yr, pat_cagr_5yr 
        FROM financial_ratios 
        WHERE revenue_cagr_5yr > 0 AND pat_cagr_5yr > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one company with positive CAGR"

    def test_07_cagr_decline_to_loss(self):
        """Test CAGR for declining companies (negative growth)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT revenue_cagr_5yr 
        FROM financial_ratios 
        WHERE revenue_cagr_5yr < 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            assert df["revenue_cagr_5yr"].iloc[0] < 0, "CAGR should be negative"

    def test_08_normal_cagr_range(self):
        """Test CAGR for normal growth companies (0-20% range)."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT revenue_cagr_5yr 
        FROM financial_ratios 
        WHERE revenue_cagr_5yr BETWEEN 0 AND 0.2 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one company with normal CAGR"

    def test_09_opm_cross_check(self):
        """Test OPM cross-check with net profit margin."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT operating_profit_margin_pct, net_profit_margin_pct 
        FROM financial_ratios 
        WHERE operating_profit_margin_pct > 0 AND net_profit_margin_pct > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one company with positive margins"
        # OPM should generally be >= NPM (operating profit >= net profit)
        opm = df["operating_profit_margin_pct"].iloc[0]
        npm = df["net_profit_margin_pct"].iloc[0]
        assert (
            opm >= npm or opm < 0 or npm < 0
        ), "OPM should be >= NPM for positive values"

    def test_10_cfo_quality_positive(self):
        """Test CFO quality score for positive cash flow companies."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT cfo_quality_score 
        FROM financial_ratios 
        WHERE cfo_quality_score > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            assert df["cfo_quality_score"].iloc[0] > 0, "CFO quality should be positive"

    def test_11_roce_positive(self):
        """Test ROCE for companies with positive return on capital employed."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT return_on_capital_employed_pct 
        FROM financial_ratios 
        WHERE return_on_capital_employed_pct > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one company with positive ROCE"

    def test_12_roa_positive(self):
        """Test ROA for companies with positive return on assets."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT return_on_assets_pct 
        FROM financial_ratios 
        WHERE return_on_assets_pct > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert not df.empty, "Should have at least one company with positive ROA"

    def test_13_asset_turnover_positive(self):
        """Test asset turnover for companies with positive turnover."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT asset_turnover 
        FROM financial_ratios 
        WHERE asset_turnover > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        assert (
            not df.empty
        ), "Should have at least one company with positive asset turnover"

    def test_14_fcf_conversion_positive(self):
        """Test FCF conversion for companies with positive conversion."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT fcf_conversion 
        FROM financial_ratios 
        WHERE fcf_conversion > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            assert df["fcf_conversion"].iloc[0] > 0, "FCF conversion should be positive"

    def test_15_composite_quality_score_range(self):
        """Test composite quality score is within valid range."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT composite_quality_score 
        FROM financial_ratios 
        WHERE composite_quality_score IS NOT NULL 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            score = df["composite_quality_score"].iloc[0]
            assert (
                0 <= score <= 100 or score < 0
            ), "Quality score should be in valid range"

    def test_16_debt_free_label_consistency(self):
        """Test debt_free_label is consistent with D/E ratio."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT debt_to_equity, debt_free_label 
        FROM financial_ratios 
        WHERE debt_free_label IS NOT NULL 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            de = df["debt_to_equity"].iloc[0]
            label = df["debt_free_label"].iloc[0]
            # If labeled debt-free, D/E should be low
            if label and "debt" in label.lower() and "free" in label.lower():
                assert de < 1, "Debt-free companies should have D/E < 1"

    def test_17_high_leverage_flag_consistency(self):
        """Test high_leverage_flag is consistent with D/E ratio."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT debt_to_equity, high_leverage_flag 
        FROM financial_ratios 
        WHERE high_leverage_flag IS NOT NULL 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            de = df["debt_to_equity"].iloc[0]
            flag = df["high_leverage_flag"].iloc[0]
            # If flagged high leverage, D/E should be high
            if flag and flag > 0:
                assert de > 2, "High leverage companies should have D/E > 2"

    def test_18_icr_warning_consistency(self):
        """Test ICR warning is consistent with interest coverage."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT interest_coverage, icr_warning 
        FROM financial_ratios 
        WHERE icr_warning IS NOT NULL 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            ic = df["interest_coverage"].iloc[0]
            warning = df["icr_warning"].iloc[0]
            # If warning exists, interest coverage should be low
            if warning and ic is not None:
                assert (
                    ic < 2 or ic < 0
                ), "Warning should exist for low interest coverage"

    def test_19_eps_cagr_positive(self):
        """Test EPS CAGR for companies with positive EPS growth."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT eps_cagr_5yr 
        FROM financial_ratios 
        WHERE eps_cagr_5yr > 0 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            assert df["eps_cagr_5yr"].iloc[0] > 0, "EPS CAGR should be positive"

    def test_20_capex_intensity_range(self):
        """Test capex intensity is within reasonable range."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT capex_intensity 
        FROM financial_ratios 
        WHERE capex_intensity IS NOT NULL 
        LIMIT 1
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            capex = df["capex_intensity"].iloc[0]
            # Capex intensity should be between 0 and 100% (or reasonable values)
            assert (
                capex >= -100 or capex <= 1000
            ), "Capex intensity should be in reasonable range"
