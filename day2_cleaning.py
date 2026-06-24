import pandas as pd
import os

# Create processed folder if not exists
os.makedirs("data/processed", exist_ok=True)

# NAV History
nav = pd.read_csv("data/raw/02_nav_history.csv")

nav = nav.drop_duplicates()

if "date" in nav.columns:
    nav["date"] = pd.to_datetime(nav["date"], errors="coerce")

nav.to_csv("data/processed/nav_history_clean.csv", index=False)

print("NAV cleaned")

# Investor Transactions
txn = pd.read_csv("data/raw/08_investor_transactions.csv")

txn = txn.drop_duplicates()

txn.to_csv(
    "data/processed/investor_transactions_clean.csv",
    index=False
)

print("Transactions cleaned")

# Scheme Performance
perf = pd.read_csv("data/raw/07_scheme_performance.csv")

perf = perf.drop_duplicates()

perf.to_csv(
    "data/processed/scheme_performance_clean.csv",
    index=False
)

print("Performance cleaned")