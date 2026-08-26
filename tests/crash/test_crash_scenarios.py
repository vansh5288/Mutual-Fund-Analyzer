"""
Crash & Bug Hunt Tests - Test All Failure Conditions
Sprint 6: Testing
"""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Add project root to path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.api.main import app

client = TestClient(app)


class TestCrashScenarios:
    """Test all failure conditions and edge cases."""

    def test_01_invalid_ticker(self):
        """Test invalid ticker returns 404."""
        response = client.get("/api/v1/companies/INVALIDTICKER")
        assert response.status_code == 404

    def test_02_missing_ticker(self):
        """Test missing ticker parameter."""
        response = client.get("/api/v1/companies/")
        # FastAPI redirects /companies/ to /companies (307), then returns 200
        assert response.status_code in [200, 307]  # Redirect or OK

    def test_03_empty_search(self):
        """Test empty search parameter."""
        response = client.get("/api/v1/companies?search=")
        assert response.status_code == 200  # Empty search should return all companies

    def test_04_invalid_year(self):
        """Test invalid year parameter."""
        response = client.get("/api/v1/companies/HDFCBANK/ratios?year=9999")
        # Returns 404 when no data found for that year - this is acceptable
        assert response.status_code in [200, 404]  # Empty list or not found

    def test_05_invalid_sector(self):
        """Test invalid sector returns 404."""
        response = client.get("/api/v1/sectors/InvalidSector/companies")
        assert response.status_code == 404

    def test_06_invalid_peer_group(self):
        """Test invalid peer group returns 404."""
        response = client.get("/api/v1/peers/InvalidGroup")
        assert response.status_code == 404

    def test_07_invalid_screener_parameters(self):
        """Test invalid screener parameters."""
        response = client.get("/api/v1/screener?min_roe=999999")
        # API correctly validates and returns 422 for out-of-range values
        assert response.status_code == 422  # Validation error - correct behavior

    def test_08_negative_roe(self):
        """Test negative ROE parameter."""
        response = client.get("/api/v1/screener?min_roe=-999")
        # API correctly validates and returns 422 for out-of-range values
        assert response.status_code == 422  # Validation error - correct behavior

    def test_09_extreme_debt_ratio(self):
        """Test extreme debt ratio parameter."""
        response = client.get("/api/v1/screener?max_de=999999")
        # API correctly validates and returns 422 for out-of-range values
        assert response.status_code == 422  # Validation error - correct behavior

    def test_10_null_kpi_handling(self):
        """Test handling of NULL KPI values in database."""
        response = client.get("/api/v1/companies/HDFCBANK/ratios")
        assert response.status_code == 200
        data = response.json()
        # Should handle None/NaN values gracefully
        assert isinstance(data, list)

    def test_11_empty_api_response(self):
        """Test empty API response handling."""
        # Use valid parameter range to test empty result
        response = client.get("/api/v1/screener?min_roe=200")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # May return empty list if no companies match

    def test_12_malformed_query_parameter(self):
        """Test malformed query parameter."""
        response = client.get("/api/v1/screener?invalid_param=value")
        assert response.status_code == 200  # Should ignore invalid params

    def test_13_portfolio_stats_empty(self):
        """Test portfolio stats with no data."""
        response = client.get("/api/v1/portfolio/stats")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_14_documents_invalid_ticker(self):
        """Test documents endpoint with invalid ticker."""
        response = client.get("/api/v1/companies/INVALID/documents")
        assert response.status_code == 200  # Should return empty list
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_15_health_endpoint_always_works(self):
        """Test health endpoint always works even if DB has issues."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    def test_16_companies_list_pagination(self):
        """Test companies list doesn't crash on large result sets."""
        response = client.get("/api/v1/companies")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_17_sector_companies_empty(self):
        """Test sector companies with no matching companies."""
        response = client.get("/api/v1/sectors/NonExistent/companies")
        assert response.status_code == 404

    def test_18_peer_compare_invalid_ticker(self):
        """Test peer compare with invalid ticker."""
        response = client.get("/api/v1/companies/INVALID/peers/compare")
        assert response.status_code == 404

    def test_19_market_cap_invalid_ticker(self):
        """Test market cap history with invalid ticker."""
        response = client.get("/api/v1/market-cap/INVALID")
        assert response.status_code == 404

    def test_20_special_characters_in_search(self):
        """Test search with special characters."""
        response = client.get("/api/v1/companies?search=*&^%$#@")
        assert response.status_code == 200  # Should handle gracefully
