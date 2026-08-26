# Nifty 100 Financial Intelligence Platform

An end-to-end financial analytics platform for screening, comparing, valuing, and researching Nifty 100 companies. It combines a Streamlit dashboard, FastAPI service, SQLite data layer, valuation models, and reproducible analytics workflows.

> Research and educational software. It is not investment advice.

## Features

### Dashboard (8 Interactive Pages)

| # | Page | Description |
|---|------|-------------|
| 1 | **Home** | KPI overview (ROE, PE, D/E, Revenue CAGR, Debt-Free count), Sector donut chart, Top 5 quality companies |
| 2 | **Company Profile** | Autocomplete search, 6 KPI cards (ROE, ROCE, Net Margin, D/E, Revenue CAGR, FCF), 10-year Revenue vs Net Profit chart, ROE vs ROCE trend, Pros & Cons badges |
| 3 | **Screener** | 10 sidebar sliders (ROE, D/E, FCF, Rev CAGR, PAT CAGR, OPM, PE, PB, Div Yield, ICR), 6 preset buttons (Quality, Value, Growth, Dividend, Debt Free, Turnaround), CSV export |
| 4 | **Peer Comparison** | 11 peer group dropdown, Plotly radar chart (company vs peer average), comparison table with benchmark highlighting |
| 5 | **Trend Analysis** | Multi-metric overlay (up to 3 metrics), 10-year interactive Plotly line charts, YoY annotations, zoom & hover |
| 6 | **Sector Analysis** | Sector dropdown, bubble chart (Revenue × ROE × Market Cap × Sub-sector), median KPI bar charts |
| 7 | **Capital Allocation** | Treemap of 8 capital allocation patterns, click-to-explore companies, pattern distribution chart |
| 8 | **Reports** | Company search, annual report links (BSE PDFs), download support, 404 detection |

### FastAPI Backend (Sprint 6)

RESTful API with 16 endpoints for programmatic access:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check with database status |
| `/companies` | GET | List all 92 companies with filters |
| `/companies/{ticker}` | GET | Get company details |
| `/companies/{ticker}/pl` | GET | Profit & Loss data |
| `/companies/{ticker}/bs` | GET | Balance Sheet data |
| `/companies/{ticker}/cashflow` | GET | Cash Flow data |
| `/companies/{ticker}/ratios` | GET | Financial ratios |
| `/companies/{ticker}/tearsheet` | GET | Generate PDF tearsheet |
| `/screener` | GET | Screen companies by metrics |
| `/sectors` | GET | List all sectors |
| `/sectors/{sector}/companies` | GET | Get companies in sector |
| `/peers/{group_name}` | GET | Get peer group data |
| `/companies/{ticker}/peers/compare` | GET | Compare to peers |
| `/market-cap/{ticker}` | GET | Historical valuation |
| `/portfolio/stats` | GET | Portfolio statistics |
| `/companies/{ticker}/documents` | GET | Document URLs |

**API Documentation**: Available at `http://localhost:8000/docs` (Swagger UI)

### Valuation Engine

- FCF Yield computation
- Sector Median PE analysis
- PE vs Sector Median %
- 5-year Median PE
- PB, EV/EBITDA multiples
- Valuation flags: **Discount**, **Fair**, **Caution**
- Outputs: `output/valuation_summary.xlsx` (92 companies), `output/valuation_flags.csv`

### Clustering (Sprint 6)

- **KMeans Clustering**: 5 clusters based on ROE, D/E, Revenue CAGR, FCF CAGR, OPM
- **Cluster Profiling**: Mean/median statistics for each cluster
- **Cluster Names**: High-Quality Compounders, Defensive Dividend Payers, Value Cyclicals, Distressed/Turnaround, Emerging Growth
- **Output**: `output/cluster_labels.csv` with 92 companies
- **Visualization**: `reports/elbow_plot.png` for optimal k selection

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd MutualFundAnalytics

python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Load data into SQLite (if not already done)
python setup_dashboard_db.py

# Run valuation engine
python -m src.analytics.valuation

# Run clustering (Sprint 6)
python -m src.analytics.clustering
```

## Launch Dashboard

```bash
# Start Streamlit Dashboard
streamlit run src/dashboard/app.py --server.port 8501
```

The dashboard will be available at `http://localhost:8501`.

## Launch FastAPI Backend

```bash
# Start FastAPI Server
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test suites
pytest tests/etl/ -v
pytest tests/kpi/ -v
pytest tests/dq/ -v
pytest tests/api/ -v
pytest tests/integration/ -v
pytest tests/performance/ -v
pytest tests/crash/ -v

# Run with HTML report
pytest tests/ --html=reports/pytest_report.html
```

### Verified status

- Dashboard import path verified.
- Valuation outputs generated: `output/valuation_summary.xlsx` and `output/valuation_flags.csv`.
- Local launch verified successfully on `http://localhost:8501`.
- FastAPI backend operational with 16 endpoints.
- Comprehensive test suite: 60+ tests across ETL, KPI, DQ, API, Integration, Performance, and Crash scenarios.
- Clustering analysis complete with 5 clusters for 92 companies.

## Project Architecture

```
MutualFundAnalytics/
├── src/
│   ├── analytics/
│   │   ├── cagr.py              # CAGR computations
│   │   ├── cashflow_kpis.py     # Cash flow KPIs
│   │   ├── peer.py              # Peer group analytics
│   │   ├── ratios.py            # Financial ratio calculations
│   │   ├── valuation.py         # Valuation engine (Sprint 4)
│   │   ├── clustering.py        # KMeans clustering (Sprint 6)
│   │   └── stats_analysis.py    # Statistics and outliers (Sprint 6)
│   ├── api/
│   │   ├── main.py              # FastAPI application (Sprint 6)
│   │   ├── db_config.py         # Database configuration (Sprint 6)
│   │   └── routers/
│   │       ├── health.py        # Health endpoint
│   │       ├── companies.py     # Company endpoints
│   │       ├── screener.py      # Screener endpoint
│   │       ├── sectors.py       # Sector endpoints
│   │       ├── peers.py         # Peer endpoints
│   │       ├── valuation.py     # Valuation endpoint
│   │       ├── portfolio.py     # Portfolio endpoint
│   │       └── documents.py     # Document endpoint
│   ├── dashboard/
│   │   ├── app.py               # Streamlit main app entry point
│   │   ├── pages/
│   │   │   ├── home.py          # Home / Overview
│   │   │   ├── profile.py       # Company Profile
│   │   │   ├── screener.py      # Stock Screener
│   │   │   ├── peers.py         # Peer Comparison
│   │   │   ├── trends.py        # Trend Analysis
│   │   │   ├── sectors.py       # Sector Analysis
│   │   │   ├── capital.py       # Capital Allocation
│   │   │   └── reports.py       # Annual Reports
│   │   └── utils/
│   │       └── db.py            # Database access layer (cached)
│   ├── nlp/
│   │   ├── parser.py            # NLP parser
│   │   └── pros_cons_generator.py # Pros/Cons generator
│   ├── reports/
│   │   └── tearsheet.py         # PDF tearsheet generator
│   └── screener/
│       └── engine.py            # Screener engine
├── tests/
│   ├── etl/                     # ETL tests (30 tests)
│   ├── kpi/                     # KPI edge case tests (20 tests)
│   ├── dq/                      # Data quality tests (14 tests)
│   ├── api/                     # API tests (20 tests)
│   ├── integration/             # Integration tests (10 tests)
│   ├── performance/             # Performance tests (8 tests)
│   └── crash/                   # Crash scenario tests (20 tests)
├── data/
│   ├── raw/                     # Raw CSV datasets
│   └── processed/               # Processed Excel workbooks
│       ├── companies.xlsx       # 92 Nifty 100 companies
│       ├── financial_ratios.xlsx
│       ├── market_cap.xlsx
│       ├── peer_groups.xlsx     # 11 peer groups
│       ├── balancesheet.xlsx
│       ├── profitandloss.xlsx
│       ├── cashflow.xlsx
│       ├── documents.xlsx       # Annual report URLs
│       ├── prosandcons.xlsx
│       └── sectors.xlsx
├── output/
│   ├── valuation_summary.xlsx   # 92-company valuation report
│   ├── valuation_flags.csv      # Flagged companies (Caution/Discount)
│   ├── capital_allocation.csv
│   ├── peer_comparison.xlsx
│   ├── screener_output.xlsx
│   ├── cluster_labels.csv       # Clustering results (Sprint 6)
│   ├── outlier_report.csv       # Outlier analysis (Sprint 6)
│   └── portfolio_stats.csv      # Portfolio statistics (Sprint 6)
├── reports/
│   ├── elbow_plot.png           # Clustering elbow plot (Sprint 6)
│   └── correlation_heatmap.png  # Correlation heatmap (Sprint 6)
├── docs/
│   ├── analyst_guide.md         # Analyst guide (Sprint 6)
│   ├── openapi.json             # OpenAPI specification (Sprint 6)
│   └── postman_collection.json   # Postman collection (Sprint 6)
├── bluestock_mf.db              # SQLite database
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── requirements.txt
└── README.md
```

## Contributing

Focused pull requests are welcome. Please add or update tests for behavior changes, run the relevant test suite, and never commit credentials or generated artifacts.

## License

No license has been selected yet. Until a license is added, all rights are reserved by the copyright holder.

## Data Sources

- **92 Nifty 100 companies** with 10+ years of financial data
- **Financial Ratios**: ROE, ROCE, NPM, OPM, D/E, ICR, FCF, CAGR
- **Market Data**: PE, PB, EV/EBITDA, Dividend Yield, Market Cap
- **Balance Sheet**: Assets, Liabilities, Equity, Borrowings
- **Profit & Loss**: Revenue, Expenses, Operating Profit, Net Profit, EPS
- **Cash Flow**: Operating, Investing, Financing activities
- **11 Peer Groups** with benchmark companies
- **1,585 Annual Report** links (BSE India PDFs)

## Technology Stack

- **Frontend**: Streamlit (wide layout, responsive)
- **Charting**: Plotly (interactive charts, radar, treemap, bubble)
- **Database**: SQLite with cached queries (`@st.cache_data`)
- **Data Processing**: Pandas, NumPy
- **Output**: Excel (openpyxl/xlsxwriter), CSV

## Performance

- All database queries cached with 600s TTL
- Lazy loading of page-specific data
- Minimal SQL queries (one per data table)
- Company Profile target: < 3 seconds

## Known Limitations

- Pros & Cons data available for select companies only (16 records)
- Some companies may have incomplete 10-year historical data
- Annual report link availability depends on BSE India
- Capital allocation patterns derived from cash flow sign analysis
