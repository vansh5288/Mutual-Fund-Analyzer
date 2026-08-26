"""
Test all 92 tickers for profile page data availability.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[0]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.dashboard.utils.db import (
    get_companies, get_ratios, get_pl, get_bs, get_cf,
    get_market_cap, get_sectors, get_prosandcons
)

print("=" * 60)
print("TESTING ALL 92 TICKERS FOR PROFILE DATA")
print("=" * 60)

companies = get_companies()
tickers = companies['company_id'].dropna().unique().tolist()

print(f"Total tickers to test: {len(tickers)}\n")

missing_data = {}
all_good = True

for i, ticker in enumerate(tickers, 1):
    has_ratios = False
    has_pl = False
    has_bs = False
    has_cf = False
    has_mc = False
    has_sector = False
    has_pc = False
    
    # Check ratios
    ratios = get_ratios()
    comp_ratios = ratios[ratios["company_id"] == ticker]
    if not comp_ratios.empty:
        has_ratios = True
    
    # Check P&L
    pl = get_pl()
    comp_pl = pl[pl["company_id"] == ticker]
    if not comp_pl.empty:
        has_pl = True
    
    # Check Balance Sheet
    bs = get_bs()
    comp_bs = bs[bs["company_id"] == ticker]
    if not comp_bs.empty:
        has_bs = True
    
    # Check Cash Flow
    cf = get_cf()
    comp_cf = cf[cf["company_id"] == ticker]
    if not comp_cf.empty:
        has_cf = True
    
    # Check Market Cap
    mc = get_market_cap()
    comp_mc = mc[mc["company_id"] == ticker]
    if not comp_mc.empty:
        has_mc = True
    
    # Check Sector
    sectors = get_sectors()
    comp_sector = sectors[sectors["company_id"] == ticker]
    if not comp_sector.empty:
        has_sector = True
    
    # Check Pros/Cons (optional)
    pc = get_prosandcons()
    comp_pc = pc[pc["company_id"] == ticker]
    if not comp_pc.empty:
        has_pc = True
    
    # Check if essential data is missing
    if not (has_ratios or has_pl or has_mc or has_sector):
        missing_data[ticker] = {
            'ratios': has_ratios,
            'pl': has_pl,
            'bs': has_bs,
            'cf': has_cf,
            'mc': has_mc,
            'sector': has_sector,
            'pc': has_pc
        }
        all_good = False
        print(f"✗ {i:3d}. {ticker:15s} - MISSING ESSENTIAL DATA")
    else:
        status = "✓"
        if not has_ratios: status = "⚠"
        if not has_pl: status = "⚠"
        if not has_mc: status = "⚠"
        if not has_sector: status = "⚠"
        print(f"{status} {i:3d}. {ticker:15s} - R:{has_ratios} P:{has_pl} B:{has_bs} C:{has_cf} M:{has_mc} S:{has_sector} PC:{has_pc}")

print("\n" + "=" * 60)
if all_good:
    print("✓✓✓ ALL 92 TICKERS HAVE ESSENTIAL DATA ✓✓✓")
else:
    print(f"⚠ {len(missing_data)} tickers missing essential data:")
    for ticker, data in missing_data.items():
        print(f"  - {ticker}: {data}")
print("=" * 60)
