"""
API Endpoint Tests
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


class TestAPIEndpoints:
    """Test FastAPI endpoints."""

    def test_01_health_endpoint(self):
        """Test health endpoint returns 200."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "db_row_counts" in data

    def test_02_health_endpoint_database_connected(self):
        """Test health endpoint shows database is connected."""
        response = client.get("/api/v1/health")
        data = response.json()
        assert data.get("database_connected") == True

    def test_03_root_endpoint(self):
        """Test root endpoint returns API information."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data

    def test_04_get_companies(self):
        """Test get companies endpoint."""
        response = client.get("/api/v1/companies")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_05_get_companies_with_sector_filter(self):
        """Test get companies with sector filter."""
        response = client.get("/api/v1/companies?sector=Financials")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        for company in data:
            assert company.get("broad_sector") == "Financials"

    def test_06_get_company_by_ticker(self):
        """Test get company by ticker."""
        response = client.get("/api/v1/companies/HDFCBANK")
        assert response.status_code == 200
        data = response.json()
        assert data.get("company_id") == "HDFCBANK"

    def test_07_get_invalid_ticker(self):
        """Test get company with invalid ticker returns 404."""
        response = client.get("/api/v1/companies/INVALIDTICKER")
        assert response.status_code == 404

    def test_08_get_company_pl(self):
        """Test get company P&L endpoint."""
        response = client.get("/api/v1/companies/HDFCBANK/pl")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_09_get_company_bs(self):
        """Test get company Balance Sheet endpoint."""
        response = client.get("/api/v1/companies/HDFCBANK/bs")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_10_get_company_cashflow(self):
        """Test get company Cash Flow endpoint."""
        response = client.get("/api/v1/companies/HDFCBANK/cashflow")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_11_get_company_ratios(self):
        """Test get company ratios endpoint."""
        response = client.get("/api/v1/companies/HDFCBANK/ratios")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_12_get_company_ratios_with_year(self):
        """Test get company ratios with year filter."""
        response = client.get("/api/v1/companies/HDFCBANK/ratios?year=2024")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_13_get_sectors(self):
        """Test get sectors endpoint."""
        response = client.get("/api/v1/sectors")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_14_get_sector_companies(self):
        """Test get companies in a sector."""
        response = client.get("/api/v1/sectors/Financials/companies")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_15_get_invalid_sector(self):
        """Test get companies with invalid sector returns 404."""
        response = client.get("/api/v1/sectors/InvalidSector/companies")
        assert response.status_code == 404

    def test_16_screener_endpoint(self):
        """Test screener endpoint."""
        response = client.get("/api/v1/screener")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_17_screener_with_filters(self):
        """Test screener with filters."""
        response = client.get("/api/v1/screener?min_roe=10&max_de=50")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_18_screener_invalid_parameters(self):
        """Test screener with invalid parameters."""
        response = client.get("/api/v1/screener?min_roe=invalid")
        # FastAPI will handle validation
        assert response.status_code in [422, 200]

    def test_19_portfolio_stats(self):
        """Test portfolio stats endpoint."""
        response = client.get("/api/v1/portfolio/stats")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 10  # 10 KPIs

    def test_20_documents_endpoint(self):
        """Test documents endpoint."""
        response = client.get("/api/v1/companies/HDFCBANK/documents")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
