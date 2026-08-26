import requests
import json

# Test sectors endpoint
try:
    response = requests.get("http://localhost:8000/api/v1/sectors", timeout=5)
    print(f"Sectors Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Sectors Error: {e}")

# Test screener endpoint
try:
    response = requests.get("http://localhost:8000/api/v1/screener", timeout=5)
    print(f"Screener Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Screener Error: {e}")
