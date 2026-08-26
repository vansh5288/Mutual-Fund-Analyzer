# Data Dictionary

## fact_nav

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| amfi_code | INTEGER | Unique mutual fund scheme code |
| nav | FLOAT | Net Asset Value of the scheme |
| date | DATE | Date of NAV |

---

## fact_transactions

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| investor_id | INTEGER | Unique investor ID |
| transaction_type | TEXT | SIP, Lumpsum or Redemption |
| amount | FLOAT | Transaction amount |
| transaction_date | DATE | Date of transaction |

---

## fact_performance

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| amfi_code | INTEGER | Mutual fund scheme code |
| return_1y | FLOAT | One year return (%) |
| return_3y | FLOAT | Three year return (%) |
| return_5y | FLOAT | Five year return (%) |

---

## portfolio_holdings

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| amfi_code | INTEGER | Mutual fund scheme code |
| sector | TEXT | Investment sector |
| weight | FLOAT | Portfolio allocation percentage |

---

## benchmark_returns

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| date | DATE | Trading date |
| nifty50_return | FLOAT | Nifty 50 daily return |
| nifty100_return | FLOAT | Nifty 100 daily return |