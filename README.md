# Mutual Fund & Nifty 100 Analytics

A Python and SQLite portfolio project with two financial analytics workflows: a **mutual-fund data pipeline** and a **Nifty 100 company dashboard**. The fund pipeline runs from the CSVs included in this repository; the company dashboard requires a separate set of Excel inputs.

## Start here

| Workflow | What it does | What you can open now |
| --- | --- | --- |
| Mutual-fund analytics | Cleans NAV and fund data, loads SQLite tables, and compares fund performance in SQL. | [SQLite schema](sql/schema.sql) · [SQL examples](sql/queries.sql) · [Performance notebook](Performance_Analytics.ipynb) |
| Nifty 100 Financial Intelligence Platform | Screens companies and compares return on equity, debt-to-equity, and revenue growth across peers. Uses Streamlit, Plotly, SQLite, and FastAPI. | [Analyst guide](docs/analyst_guide.md) · [Dashboard source](src/dashboard/app.py) · [API specification](docs/openapi.json) |

## Run the mutual-fund pipeline

Use a fresh clone and Python 3.12. This demo only needs pandas.

```bash
git clone https://github.com/vansh5288/Mutual-Fund-Analyzer.git
cd Mutual-Fund-Analyzer
python -m venv .venv
```

Activate the environment: `source .venv/bin/activate` on macOS/Linux or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Then run:

```bash
python -m pip install pandas==2.2.3
python data_ingestion.py
python load_to_sqlite.py
```

The first script parses dates, drops duplicate rows, and writes cleaned CSVs to `data/processed/`. The second loads the cleaned records into `bluestock_mf.db` using the repository’s SQLite schema.

A clean run on the checked-in CSVs loaded **40 funds** and **46,000 NAV observations**. To verify the NAV count without installing the SQLite CLI:

```bash
python -c "import sqlite3; db = sqlite3.connect('bluestock_mf.db'); print(db.execute('SELECT COUNT(*) FROM fact_nav').fetchone()[0])"
```

For a deeper look, open the [performance notebook](Performance_Analytics.ipynb) or the [fund scorecard implementation](fund_performance.py). The scorecard script expects generated performance reports and is not part of the quick start.

## Explore the Nifty 100 dashboard

A sample workflow: shortlist companies in **Screener**, use **Peer Comparison** to see whether return on equity and leverage differ from the peer group, then use **Trend Analysis** to check how the metrics changed over time.

- [Dashboard pages](src/dashboard/_pages) include the company profile, screener, peer comparison, sector analysis, and capital allocation views.
- [Analytics code](src/analytics) covers financial ratios, growth, valuation, and clustering.
- [FastAPI source](src/api/main.py) and the [API specification](docs/openapi.json) show how to query company data programmatically.

To run the dashboard, use a separate working copy. The [database setup script](setup_dashboard_db.py) expects processed company workbooks such as `companies.xlsx`, `financial_ratios.xlsx`, and `peer_groups.xlsx` under `data/processed/`. These workbooks are **not included** in the public clone; the mutual-fund CSVs do not replace them. Both workflows use the same SQLite filename with different tables, so keep their databases separate.

If you have the required workbooks and have installed the dependencies in [requirements.txt](requirements.txt), run:

```bash
python setup_dashboard_db.py
python -m streamlit run src/dashboard/app.py
```

See the [analyst guide](docs/analyst_guide.md) for the dashboard and API workflows.

## Tests and limitations

- [Tests](tests) cover parts of the data pipeline, analytics, and API. Some tests require local data or a configured database.
- Dataset coverage varies by company and metric. This project is for research and education, not investment advice.
- No license has been selected.
