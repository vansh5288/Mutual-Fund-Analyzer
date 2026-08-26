# N100 Financial Intelligence Platform - Analyst Guide

## Table of Contents
1. [Overview](#overview)
2. [Dashboard Usage](#dashboard-usage)
3. [Screen Navigation](#screen-navigation)
4. [Screener](#screener)
5. [Peer Comparison](#peer-comparison)
6. [Valuation](#valuation)
7. [Cash Flow Intelligence](#cash-flow-intelligence)
8. [NLP Pros/Cons](#nlp-proscons)
9. [PDF Tearsheets](#pdf-tearsheets)
10. [API Usage](#api-usage)
11. [Troubleshooting](#troubleshooting)
12. [Common Errors](#common-errors)

---

## Overview

The N100 Financial Intelligence Platform is a comprehensive financial analysis tool for Nifty 100 companies. It provides:

- **Interactive Dashboard**: Streamlit-based UI for visual analysis
- **Advanced Screener**: Filter companies by financial metrics
- **Peer Comparison**: Benchmark against industry peers
- **Valuation Analysis**: Historical valuation metrics
- **Cash Flow Intelligence**: Deep cash flow analysis
- **NLP Insights**: AI-generated pros and cons
- **PDF Reports**: Professional tearsheet generation
- **REST API**: Programmatic access to all data

---

## Dashboard Usage

### Starting the Dashboard

```bash
streamlit run src/dashboard/app.py --server.port 8501
```

The dashboard will open at `http://localhost:8501`

### Navigation

Use the sidebar to navigate between screens:
- **Home**: Overview and quick stats
- **Screener**: Filter and screen companies
- **Company Profile**: Detailed company analysis
- **Peers**: Peer group comparison
- **Sectors**: Sector-wise analysis
- **Trends**: Historical trend analysis
- **Capital Allocation**: Capital deployment analysis
- **Reports**: Generate PDF tearsheets

---

## Screen Navigation

### 1. Home Screen

Displays portfolio-level statistics:
- Total companies: 92
- Sector distribution
- Market cap distribution
- Key portfolio metrics (P10, P25, P50, P75, P90)

### 2. Screener Screen

Filter companies using:
- **ROE**: Return on Equity (%)
- **Debt to Equity**: Leverage ratio
- **Free Cash Flow**: Cash generation
- **Sector**: Industry filter
- **Revenue CAGR**: Growth rate
- **PAT CAGR**: Profit growth
- **P/E Ratio**: Valuation metric

**Usage**:
1. Select filters from sidebar
2. Click "Apply Filters"
3. View results in table
4. Export to CSV

### 3. Company Profile Screen

Select a company to view:
- **Overview**: Company details, sector, market cap
- **Financial Statements**: P&L, Balance Sheet, Cash Flow
- **Ratios**: ROE, D/E, margins, CAGR
- **Valuation**: P/E, P/B, EV/EBITDA
- **Peer Comparison**: Radar chart vs peers
- **Trends**: 10-year historical trends

**Usage**:
1. Select company from dropdown
2. Navigate tabs for different views
3. Click "Generate PDF" for tearsheet

### 4. Peers Screen

Compare companies within peer groups:
- **11 Peer Groups**: Pre-defined industry groups
- **Radar Charts**: 8-metric comparison
- **Percentile Ranks**: Relative performance
- **Benchmark**: Compare to group average

**Usage**:
1. Select peer group from dropdown
2. View companies in table
3. Click company for detailed comparison

### 5. Sectors Screen

Analyze sector performance:
- **11 Broad Sectors**: Financials, IT, Healthcare, etc.
- **Sector Stats**: Company count, median ROE, D/E
- **Sector Companies**: List companies by sector
- **Comparison**: Compare sector metrics

**Usage**:
1. Select sector from dropdown
2. View sector statistics
3. Drill down to companies

### 6. Trends Screen

Analyze historical trends:
- **Multi-Metric**: Track up to 3 metrics simultaneously
- **10-Year History**: 2014-2024 data
- **Annotations**: Key events marked
- **Dual Y-Axis**: Compare different scales

**Usage**:
1. Select company
2. Choose metrics from dropdown
3. View trends with annotations

### 7. Capital Allocation Screen

Analyze capital deployment:
- **Capex Intensity**: Investment as % of revenue
- **Dividend Payout**: Shareholder returns
- **Debt Repayment**: Leverage reduction
- **Share Buybacks**: Equity reduction

**Usage**:
1. Select company
2. View capital allocation trends
3. Compare to sector averages

### 8. Reports Screen

Generate professional PDF tearsheets:
- **Company Selection**: Choose company
- **Format Selection**: Standard or detailed
- **Generate**: Create PDF
- **Download**: Save to local system

**Usage**:
1. Select company
2. Choose format
3. Click "Generate Tearsheet"
4. Download PDF

---

## Screener

### Presets

The platform includes pre-built screener presets:

1. **Quality Compounders**: High ROE, low debt, strong growth
2. **Value Stocks**: Low P/E, high dividend yield
3. **Growth Stocks**: High revenue CAGR, high ROE
4. **Turnaround Candidates**: Improving metrics
5. **Defensive Stocks**: Stable earnings, low volatility

### Custom Filters

Build custom screens using:
- **min_roe**: Minimum ROE percentage
- **max_de**: Maximum debt-to-equity ratio
- **min_fcf**: Minimum free cash flow
- **sector**: Filter by sector
- **min_rev_cagr_5yr**: Minimum 5-year revenue CAGR
- **min_pat_cagr_5yr**: Minimum 5-year PAT CAGR
- **max_pe**: Maximum P/E ratio

### Example Queries

```python
# High quality compounders
min_roe=15, max_de=50, min_rev_cagr_5yr=10

# Value stocks
max_pe=20, min_fcf=0

# Growth stocks
min_roe=20, min_rev_cagr_5yr=15, min_pat_cagr_5yr=15
```

---

## Peer Comparison

### Peer Groups

The platform uses 11 peer groups:
1. Large Cap Banks
2. IT Services
3. Pharmaceuticals
4. FMCG
5. Automobiles
6. Capital Goods
7. Oil & Gas
8. Consumer Durables
9. Telecom
10. Power
11. Metals & Mining

### Radar Metrics

8 metrics for peer comparison:
1. ROE (%)
2. Debt to Equity
3. Operating Margin (%)
4. Revenue CAGR 5Y (%)
5. PAT CAGR 5Y (%)
6. P/E Ratio
7. P/B Ratio
8. Dividend Yield (%)

### Usage

```python
# Get peer group data
GET /api/v1/peers/{group_name}

# Compare company to peers
GET /api/v1/companies/{ticker}/peers/compare
```

---

## Valuation

### Valuation Metrics

- **P/E Ratio**: Price to Earnings
- **P/B Ratio**: Price to Book
- **EV/EBITDA**: Enterprise Value to EBITDA
- **Dividend Yield**: Annual dividend / Price

### Historical Data

Valuation data available for 2019-2024:
- Annual valuation ratios
- Industry comparison
- Historical trends
- Valuation bands

### Usage

```python
# Get historical valuation
GET /api/v1/market-cap/{ticker}
```

---

## Cash Flow Intelligence

### Cash Flow Metrics

- **Operating Cash Flow**: Cash from operations
- **Free Cash Flow**: OCF - Capex
- **FCF Margin**: FCF / Revenue
- **CFO Quality**: OCF / Net Income
- **FCF Conversion**: FCF / OCF

### Analysis

- **Cash Flow Trends**: 10-year history
- **Quality Assessment**: High vs low quality
- **Sector Comparison**: Relative to peers
- **Sustainability**: Consistent cash generation

---

## NLP Pros/Cons

### AI-Generated Insights

The platform uses NLP to generate:
- **Pros**: Company strengths and opportunities
- **Cons**: Weaknesses and risks
- **Key Themes**: Major business drivers
- **Sentiment**: Overall sentiment score

### Data Sources

- Annual reports
- Quarterly results
- Management commentary
- News articles

### Usage

Pros and cons are displayed on the Company Profile screen under the "NLP Insights" tab.

---

## PDF Tearsheets

### Tearsheet Contents

Each tearsheet includes:
- Company overview
- Financial highlights
- Key ratios
- Valuation metrics
- Peer comparison
- Historical trends
- NLP insights
- Investment thesis

### Generation

```python
# Generate tearsheet
GET /api/v1/companies/{ticker}/tearsheet
```

### Format

- **PDF Format**: Professional layout
- **Size**: Typically 30-50 KB
- **Pages**: 2-4 pages per company
- **Branding**: N100 platform branding

---

## API Usage

### Base URL

```
http://localhost:8000/api/v1
```

### Authentication

Currently no authentication required (development mode).

### Endpoints

#### Health Check
```bash
GET /health
```

#### Companies
```bash
# List all companies
GET /companies

# Get company details
GET /companies/{ticker}

# Get P&L data
GET /companies/{ticker}/pl

# Get Balance Sheet
GET /companies/{ticker}/bs

# Get Cash Flow
GET /companies/{ticker}/cashflow

# Get Ratios
GET /companies/{ticker}/ratios?year=2024
```

#### Screener
```bash
GET /screener?min_roe=15&max_de=50
```

#### Sectors
```bash
# List sectors
GET /sectors

# Get sector companies
GET /sectors/{sector}/companies
```

#### Peers
```bash
# Get peer group
GET /peers/{group_name}

# Compare to peers
GET /companies/{ticker}/peers/compare
```

#### Valuation
```bash
GET /market-cap/{ticker}
```

#### Portfolio
```bash
GET /portfolio/stats
```

#### Documents
```bash
GET /companies/{ticker}/documents
```

### Example cURL Commands

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Get companies
curl http://localhost:8000/api/v1/companies

# Screener
curl "http://localhost:8000/api/v1/screener?min_roe=15&max_de=50"

# Company details
curl http://localhost:8000/api/v1/companies/HDFCBANK

# Peer comparison
curl http://localhost:8000/api/v1/companies/HDFCBANK/peers/compare
```

### Python Example

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Get companies
response = requests.get(f"{BASE_URL}/companies")
companies = response.json()

# Screener
response = requests.get(f"{BASE_URL}/screener?min_roe=15")
screened = response.json()

# Company details
response = requests.get(f"{BASE_URL}/companies/HDFCBANK")
company = response.json()
```

---

## Troubleshooting

### Dashboard Issues

**Dashboard won't load**
- Check Streamlit is running: `streamlit run src/dashboard/app.py`
- Verify port 8501 is not in use
- Check browser console for errors

**Data not displaying**
- Verify database exists: `bluestock_mf.db`
- Check database connection in `src/dashboard/utils/db.py`
- Refresh the page

**Slow performance**
- Reduce data range in filters
- Clear browser cache
- Check system resources

### API Issues

**API won't start**
- Check Uvicorn is running: `uvicorn src.api.main:app --port 8000`
- Verify port 8000 is not in use
- Check Python dependencies

**500 errors**
- Check database connection
- Verify SQL queries are correct
- Check server logs

**422 errors**
- Invalid parameter values
- Check parameter ranges in API docs
- Verify data types

### Database Issues

**Database not found**
- Verify `bluestock_mf.db` exists in project root
- Check database path in `src/api/db_config.py`
- Re-run ETL if needed

**Empty results**
- Check data exists in tables
- Verify query parameters
- Check for NULL values

---

## Common Errors

### 1. ModuleNotFoundError

**Error**: `ModuleNotFoundError: No module named 'src'`

**Solution**:
```bash
# Add project root to Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### 2. SQLite OperationalError

**Error**: `sqlite3.OperationalError: no such table`

**Solution**:
- Run ETL to create tables
- Verify database schema
- Check table names in queries

### 3. Connection Refused

**Error**: `Connection refused` on API calls

**Solution**:
- Start FastAPI server: `uvicorn src.api.main:app --port 8000`
- Check firewall settings
- Verify correct port

### 4. Timeout Errors

**Error**: Request timeout

**Solution**:
- Increase timeout value
- Optimize queries
- Check network connectivity

### 5. NaN in JSON Response

**Error**: `ValueError: Out of range float values are not JSON compliant: nan`

**Solution**:
- API handles NaN by converting to None
- Check for null values in client code
- Use proper null handling

---

## Support

For issues or questions:
1. Check this guide
2. Review API documentation at `/docs`
3. Check test files for examples
4. Review error logs

---

## Version

**Platform Version**: Sprint 6
**Last Updated**: August 2026
**Database Version**: bluestock_mf.db
**API Version**: v1
