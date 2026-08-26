"""
Performance Tests - API Response Times and Concurrent Requests
Sprint 6: Testing
"""

import concurrent.futures
import sys
import time
from pathlib import Path

import pytest
import requests

# Add project root to path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class TestPerformance:
    """Test API performance metrics."""

    @pytest.fixture(scope="class")
    def api_base_url(self):
        """Base URL for FastAPI API."""
        return "http://localhost:8000"

    def test_01_concurrent_screener_requests(self, api_base_url):
        """Test 10 concurrent screener API requests complete within 10 seconds."""

        def make_request():
            start = time.time()
            response = requests.get(f"{api_base_url}/api/v1/screener", timeout=10)
            elapsed = time.time() - start
            return response.status_code, elapsed

        start_time = time.time()

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [
                future.result() for future in concurrent.futures.as_completed(futures)
            ]

        total_time = time.time() - start_time

        # Verify all requests succeeded
        for status_code, elapsed in results:
            assert status_code == 200, f"Request failed with status {status_code}"

        # Verify total time is acceptable
        assert total_time < 10.0, f"Total time {total_time}s exceeds 10s threshold"

    def test_02_health_endpoint_response_time(self, api_base_url):
        """Test health endpoint response time is acceptable (< 3s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/health", timeout=5)
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 3.0
        ), f"Response time {response_time}s exceeds 3s threshold"

    def test_03_companies_endpoint_response_time(self, api_base_url):
        """Test companies endpoint response time is acceptable (< 5s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/companies", timeout=10)
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 5.0
        ), f"Response time {response_time}s exceeds 5s threshold"

    def test_04_company_detail_response_time(self, api_base_url):
        """Test company detail endpoint response time is acceptable (< 3s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/companies/HDFCBANK", timeout=5)
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 3.0
        ), f"Response time {response_time}s exceeds 3s threshold"

    def test_05_screener_with_filters_response_time(self, api_base_url):
        """Test screener with filters response time is acceptable (< 5s)."""
        start_time = time.time()
        response = requests.get(
            f"{api_base_url}/api/v1/screener?min_roe=10&max_de=50", timeout=10
        )
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 5.0
        ), f"Response time {response_time}s exceeds 5s threshold"

    def test_06_sectors_endpoint_response_time(self, api_base_url):
        """Test sectors endpoint response time is acceptable (< 3s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/sectors", timeout=5)
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 3.0
        ), f"Response time {response_time}s exceeds 3s threshold"

    def test_07_portfolio_stats_response_time(self, api_base_url):
        """Test portfolio stats endpoint response time is acceptable (< 5s)."""
        start_time = time.time()
        response = requests.get(f"{api_base_url}/api/v1/portfolio/stats", timeout=10)
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 5.0
        ), f"Response time {response_time}s exceeds 5s threshold"

    def test_08_ratios_endpoint_response_time(self, api_base_url):
        """Test ratios endpoint response time is acceptable (< 3s)."""
        start_time = time.time()
        response = requests.get(
            f"{api_base_url}/api/v1/companies/HDFCBANK/ratios", timeout=5
        )
        response_time = time.time() - start_time

        assert response.status_code == 200
        assert (
            response_time < 3.0
        ), f"Response time {response_time}s exceeds 3s threshold"
