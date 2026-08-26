"""
Generate OpenAPI specification and Postman collection
Sprint 6: API Development
"""
import json
from pathlib import Path
import sys

# Add project root to path
ROOT = Path(__file__).resolve().parents[0]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.api.main import app

# Generate OpenAPI spec
openapi_schema = app.openapi()

# Save OpenAPI spec
docs_dir = ROOT / "docs"
docs_dir.mkdir(parents=True, exist_ok=True)

openapi_path = docs_dir / "openapi.json"
with open(openapi_path, 'w') as f:
    json.dump(openapi_schema, f, indent=2)

print(f"OpenAPI specification saved to: {openapi_path}")

# Generate Postman collection
postman_collection = {
    "info": {
        "name": "Nifty 100 Financial Intelligence API",
        "description": "RESTful API for Nifty 100 financial analytics",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "item": []
}

# Add endpoints to Postman collection
for path, path_item in openapi_schema["paths"].items():
    for method, details in path_item.items():
        postman_item = {
            "name": details.get("summary", f"{method.upper()} {path}"),
            "request": {
                "method": method.upper(),
                "header": [],
                "url": {
                    "raw": "http://localhost:8000{{path}}",
                    "host": ["localhost"],
                    "port": "8000",
                    "path": [path.lstrip("/").split("/")]
                },
                "description": details.get("description", "")
            },
            "response": []
        }
        postman_collection["item"].append(postman_item)

# Save Postman collection
postman_path = docs_dir / "postman_collection.json"
with open(postman_path, 'w') as f:
    json.dump(postman_collection, f, indent=2)

print(f"Postman collection saved to: {postman_path}")
print("\n=== OpenAPI and Postman Generation Complete ===")
