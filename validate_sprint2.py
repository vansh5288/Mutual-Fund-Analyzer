#!/usr/bin/env python3
"""Sprint 2 Final Validation Script"""

import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "bluestock_mf.db"
OUTPUT = ROOT / "output"

def validate_all():
    """Validate all Sprint 2 requirements"""
    
    print("=" * 60)
    print("SPRINT 2 VALIDATION REPORT")
    print("=" * 60)
    
    results = {}
    
    # 1. SQLite row count
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM financial_ratios")
    row_count = cur.fetchone()[0]
    results['row_count'] = row_count >= 1100
    print(f"\n1. SQLite financial_ratios row count: {row_count}")
    print(f"   Requirement: >=1100 - {'PASSED' if results['row_count'] else 'FAILED'}")
    
    # 2. KPI columns populated
    kpi_columns = [
        'net_profit_margin_pct',
        'operating_profit_margin_pct',
        'return_on_equity_pct',
        'return_on_capital_employed_pct',
        'return_on_assets_pct',
        'debt_to_equity',
        'interest_coverage',
        'net_debt',
        'asset_turnover',
        'free_cash_flow',
        'revenue_cagr_3yr',
        'revenue_cagr_5yr',
        'revenue_cagr_10yr',
        'pat_cagr_3yr',
        'pat_cagr_5yr',
        'pat_cagr_10yr',
        'eps_cagr_3yr',
        'eps_cagr_5yr',
        'eps_cagr_10yr',
        'capex_intensity',
        'cfo_quality_score',
        'fcf_conversion',
        'composite_quality_score'
    ]
    
    print(f"\n2. KPI Columns Populated (14+ required):")
    populated_count = 0
    for col in kpi_columns:
        cur.execute(f"SELECT COUNT(*) FROM financial_ratios WHERE {col} IS NOT NULL")
        count = cur.fetchone()[0]
        if count > 0:
            populated_count += 1
            print(f"   ✓ {col}: {count} rows")
        else:
            print(f"   ✗ {col}: 0 rows")
    
    results['kpi_columns'] = populated_count >= 14
    print(f"   Total populated: {populated_count}/22 - {'PASSED' if results['kpi_columns'] else 'FAILED'}")
    
    conn.close()
    
    # 3. CSV files generated
    print(f"\n3. CSV Files Generated:")
    cap_alloc = OUTPUT / "capital_allocation.csv"
    edge_cases = OUTPUT / "ratio_edge_cases.log"
    
    results['capital_allocation'] = cap_alloc.exists()
    results['edge_cases'] = edge_cases.exists()
    
    print(f"   capital_allocation.csv: {'EXISTS' if results['capital_allocation'] else 'MISSING'}")
    print(f"   ratio_edge_cases.log: {'EXISTS' if results['edge_cases'] else 'MISSING'}")
    
    if cap_alloc.exists():
        df_cap = pd.read_csv(cap_alloc)
        print(f"   capital_allocation.csv rows: {len(df_cap)}")
    
    # 4. Unit tests
    print(f"\n4. Unit Tests:")
    test_dir = ROOT / "tests" / "kpi"
    test_files = list(test_dir.glob("test_*.py"))
    test_count = len(test_files)
    
    # Count test functions
    total_tests = 0
    for test_file in test_files:
        with open(test_file) as f:
            content = f.read()
            total_tests += content.count("def test_")
    
    results['unit_tests'] = total_tests >= 20
    print(f"   Test files: {test_count}")
    print(f"   Total test functions: {total_tests}")
    print(f"   Requirement: 20+ - {'PASSED' if results['unit_tests'] else 'FAILED'}")
    
    # 5. Notebooks executed
    print(f"\n5. Notebooks Executed:")
    perf_nb = OUTPUT / "executed_Performance_Analytics.ipynb"
    adv_nb = OUTPUT / "executed_Advanced_Analytics.ipynb"
    
    results['notebooks'] = perf_nb.exists() and adv_nb.exists()
    print(f"   executed_Performance_Analytics.ipynb: {'EXISTS' if perf_nb.exists() else 'MISSING'}")
    print(f"   executed_Advanced_Analytics.ipynb: {'EXISTS' if adv_nb.exists() else 'MISSING'}")
    
    # 6. Source files validation
    print(f"\n6. Source Files:")
    ratios_py = ROOT / "src" / "analytics" / "ratios.py"
    cagr_py = ROOT / "src" / "analytics" / "cagr.py"
    cashflow_py = ROOT / "src" / "analytics" / "cashflow_kpis.py"
    
    results['ratios_py'] = ratios_py.exists()
    results['cagr_py'] = cagr_py.exists()
    results['cashflow_py'] = cashflow_py.exists()
    
    print(f"   src/analytics/ratios.py: {'EXISTS' if results['ratios_py'] else 'MISSING'}")
    print(f"   src/analytics/cagr.py: {'EXISTS' if results['cagr_py'] else 'MISSING'}")
    print(f"   src/analytics/cashflow_kpis.py: {'EXISTS' if results['cashflow_py'] else 'MISSING'}")
    
    # Final summary
    print("\n" + "=" * 60)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 60)
    
    all_passed = all(results.values())
    print(f"\nOverall Status: {'ALL CRITERIA PASSED ✓' if all_passed else 'SOME CRITERIA FAILED ✗'}")
    
    print("\nDetailed Results:")
    for criterion, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {criterion}: {status}")
    
    return all_passed

if __name__ == "__main__":
    validate_all()
