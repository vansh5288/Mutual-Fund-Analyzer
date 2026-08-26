from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)

FUNDS: Dict[str, int] = {
    "sbi_bluechip": 119551,
    "icici_bluechip": 120503,
    "nippon_largecap": 118632,
    "axis_bluechip": 119092,
    "kotak_bluechip": 120841,
}


def fetch_fund_data(code: int, output_path: Path) -> None:
    """Fetch fund NAV data from the public MF API and store it locally."""
    url = f"https://api.mfapi.in/mf/{code}"
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        payload = response.json()
        df = pd.DataFrame(payload.get("data", []))
        if df.empty:
            raise ValueError(f"No data returned for fund code {code}")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        LOGGER.info("Saved %s", output_path)
    except requests.RequestException as exc:
        LOGGER.warning("Request failed for fund %s: %s", code, exc)
    except ValueError as exc:
        LOGGER.warning("Failed to parse data for fund %s: %s", code, exc)


def main() -> None:
    """Download the configured fund NAV datasets into the raw data folder."""
    for name, code in FUNDS.items():
        fetch_fund_data(code, RAW_DIR / f"{name}.csv")


if __name__ == "__main__":
    main()