"""
Integration Tests - Streamlit + FastAPI Compatibility
Sprint 6: Testing
"""

import sys
import time
from pathlib import Path

import pytest
import requests

# Add project root to path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class TestStreamlitAPIIntegration:
    """Test Streamlit dashboard and FastAPI API compatibility."""

    @pytest.fixture(scope="class")
    def api_base_url(self):
        """Base URL for FastAPI API."""
        return "http://127.0.0.1:8000"

    def test_01_api_health_check(self, api_base_url):
        """Test FastAPI health endpoint is accessible."""
        response = requests.get(f"{api_base_url}/api/v1/health", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"

    def test_02_api_companies_endpoint(self, api_base_url):
        """Test FastAPI companies endpoint is accessible."""
        response = requests.get(f"{api_base_url}/api/v1/companies", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_03_api_sectors_endpoint(self, api_base_url):
        """Test FastAPI sectors endpoint is accessible."""
        response = requests.get(f"{api_base_url}/api/v1/sectors", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_04_api_screener_endpoint(self, api_base_url):
        """Test FastAPI screener endpoint is accessible."""
        response = requests.get(f"{api_base_url}/api/v1/screener", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_05_api_portfolio_stats_endpoint(self, api_base_url):
        """Test FastAPI portfolio stats endpoint is accessible."""
        response = requests.get(f"{api_base_url}/api/v1/portfolio/stats", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 10  # 10 KPIs

    def test_06_api_company_detail_endpoint(self, api_base_url):
        """Test FastAPI company detail endpoint is accessible."""
        response = requests.get(f"{api_base_url}/api/v1/companies/HDFCBANK", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert data.get("company_id") == "HDFCBANK"

    def test_07_api_documentation_accessible(self, api_base_url):
        """Test FastAPI documentation is accessible."""
        response = requests.get(f"{api_base_url}/docs", timeout=5)
        assert response.status_code == 200

    def test_08_api_openapi_schema(self, api_base_url):
        """Test FastAPI OpenAPI schema is accessible."""
        response = requests.get(f"{api_base_url}/openapi.json", timeout=5)
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema

    def test_09_api_response_time_health(self, api_base_url):
        """Test API health endpoint response time is acceptable (< 3s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/health", timeout=5)
        response_time = time.time() - start_time
        assert response.status_code == 200
        assert (
            response_time < 3.0
        ), f"Response time {response_time}s exceeds 3s threshold"

    def test_10_api_response_time_companies(self, api_base_url):
        """Test API companies endpoint response time is acceptable (< 5s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/companies", timeout=10)
        response_time = time.time() - start_time
        assert response.status_code == 200
        assert (
            response_time < 5.0
        ), f"Response time {response_time}s exceeds 5s threshold"
