from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS_DIR = ROOT / 'reports'
SQL_DIR = ROOT / 'sql'


def check_csv(path: Path) -> dict:
    df = pd.read_csv(path)
    return {
        'rows': len(df),
        'columns': list(df.columns),
        'missing_values': int(df.isna().sum().sum()),
        'duplicate_rows': int(df.duplicated().sum()),
        'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
    }


if __name__ == '__main__':
    required_files = [
        ROOT / 'data_ingestion.py',
        ROOT / 'day2_cleaning.py',
        ROOT / 'load_to_sqlite.py',
        ROOT / 'live_nav_fetch.py',
        ROOT / 'fund_performance.py',
        ROOT / 'recommender.py',
        ROOT / 'advanced_analytics_pipeline.py',
        ROOT / 'Performance_Analytics.ipynb',
        ROOT / 'Advanced_Analytics.ipynb',
        ROOT / 'sql' / 'schema.sql',
        ROOT / 'sql' / 'queries.sql',
        ROOT / 'bluestock_mf.db',
    ]
    missing = [str(path) for path in required_files if not path.exists()]
    print('MISSING_FILES', missing)

    report_files = [
        REPORTS_DIR / 'fund_scorecard.csv',
        REPORTS_DIR / 'var_cvar_report.csv',
        REPORTS_DIR / 'rolling_sharpe.csv',
        REPORTS_DIR / 'investor_cohort_analysis.csv',
        REPORTS_DIR / 'sip_continuity.csv',
        REPORTS_DIR / 'hhi_analysis.csv',
    ]
    for report_file in report_files:
        print(report_file.name, check_csv(report_file))

    conn = sqlite3.connect(ROOT / 'bluestock_mf.db')
    cur = conn.cursor()
    for query_path in [SQL_DIR / 'queries.sql']:
        sql_text = query_path.read_text(encoding='utf-8')
        for statement in [s.strip() for s in sql_text.split(';') if s.strip()]:
            cur.execute(statement)
            print('QUERY_OK', statement.splitlines()[0])
    conn.close()
