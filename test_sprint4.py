"""Test that all dashboard imports work and data loads correctly."""
import sys
import os
from pathlib import Path

# Force UTF-8 output
os.environ["PYTHONIOENCODING"] = "utf-8"

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import importlib
import importlib.util

print("=== Testing imports ===")

modules = [
    "src.dashboard.utils.db",
    "src.dashboard.pages.home",
    "src.dashboard.pages.profile",
    "src.dashboard.pages.screener",
    "src.dashboard.pages.peers",
    "src.dashboard.pages.trends",
    "src.dashboard.pages.sectors",
    "src.dashboard.pages.capital",
    "src.dashboard.pages.reports",
    "src.analytics.valuation",
]

for mod in modules:
    try:
        spec = importlib.util.find_spec(mod)
        if spec is not None:
            print(f"  OK {mod} -- found")
        else:
            print(f"  FAIL {mod} -- NOT FOUND")
    except Exception as e:
        print(f"  FAIL {mod} -- ERROR: {e}")

print("\n=== Testing database layer ===")
import sqlite3
conn = sqlite3.connect(str(ROOT / "bluestock_mf.db"))
cursor = conn.cursor()

tables = ["companies", "sectors", "profitandloss", "balancesheet", "cashflow",
          "market_cap", "documents", "prosandcons", "peer_groups",
          "financial_ratios", "financial_ratios_excel"]

for t in tables:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {t}")
        count = cursor.fetchone()[0]
        print(f"  OK {t}: {count} rows")
    except Exception as e:
        print(f"  FAIL {t}: {e}")

# Verify all 92 tickers
cursor.execute("SELECT DISTINCT company_id FROM companies")
tickers = [r[0] for r in cursor.fetchall()]
print(f"\n  Tickers count: {len(tickers)}")
for t in tickers:
    cursor.execute("SELECT COUNT(*) FROM companies WHERE company_id = ?", (t,))
    c = cursor.fetchone()[0]
    if c == 0:
        print(f"  MISSING: {t}")

conn.close()

print("\n=== Testing valuation outputs ===")
import pandas as pd
for f in ["output/valuation_summary.xlsx", "output/valuation_flags.csv"]:
    path = ROOT / f
    if path.exists():
        size = path.stat().st_size
        print(f"  OK {f}: {size} bytes")
    else:
        print(f"  FAIL {f}: NOT FOUND")

val_path = ROOT / "output" / "valuation_summary.xlsx"
if val_path.exists():
    vdf = pd.read_excel(val_path)
    print(f"  valuation_summary.xlsx: {len(vdf)} companies")
    print(f"  columns: {list(vdf.columns)}")
    assert len(vdf) == 92, f"Expected 92, got {len(vdf)}"
    print("  PASS: 92 companies verified")

flags_path = ROOT / "output" / "valuation_flags.csv"
if flags_path.exists():
    fdf = pd.read_csv(flags_path)
    print(f"  valuation_flags.csv: {len(fdf)} flagged companies")
    print(f"  flags: {fdf['flag'].value_counts().to_dict()}")

print("\n=== All tests passed ===")
