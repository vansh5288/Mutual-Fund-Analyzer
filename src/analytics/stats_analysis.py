"""
Statistics and Outlier Analysis for Nifty 100 Companies
Sprint 6: Advanced Analytics
"""

import sqlite3
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Add project root to path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Database path
DB_PATH = ROOT / "bluestock_mf.db"

# Output paths
OUTPUT_DIR = ROOT / "output"
REPORTS_DIR = ROOT / "reports"


def get_latest_year_data():
    """Fetch latest year financial ratios data."""
    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT 
        fr.company_id,
        c.company_name,
        s.broad_sector,
        fr.return_on_equity_pct,
        fr.debt_to_equity,
        fr.revenue_cagr_5yr,
        fr.pat_cagr_5yr,
        fr.operating_profit_margin_pct,
        fr.net_profit_margin_pct,
        fr.return_on_capital_employed_pct,
        fr.return_on_assets_pct,
        fr.interest_coverage,
        fr.asset_turnover
    FROM financial_ratios fr
    JOIN companies c ON fr.company_id = c.company_id
    JOIN sectors s ON fr.company_id = s.company_id
    WHERE fr.year = (SELECT MAX(year) FROM financial_ratios)
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


def generate_correlation_heatmap(df):
    """Generate correlation heatmap for 10 KPIs."""
    # Select numeric KPI columns
    kpi_columns = [
        "return_on_equity_pct",
        "debt_to_equity",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "operating_profit_margin_pct",
        "net_profit_margin_pct",
        "return_on_capital_employed_pct",
        "return_on_assets_pct",
        "interest_coverage",
        "asset_turnover",
    ]

    # Calculate correlation matrix
    kpi_data = df[kpi_columns].copy()
    correlation_matrix = kpi_data.corr(method="pearson")

    # Create heatmap
    plt.figure(figsize=(14, 12))
    sns.heatmap(
        correlation_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        square=True,
        linewidths=1,
        cbar_kws={"shrink": 0.8},
    )
    plt.title(
        "Correlation Heatmap - Nifty 100 Financial KPIs",
        fontsize=16,
        fontweight="bold",
        pad=20,
    )
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()

    # Save plot
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(REPORTS_DIR / "correlation_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Correlation heatmap saved to: {REPORTS_DIR / 'correlation_heatmap.png'}")

    return correlation_matrix


def calculate_z_score_outliers(df):
    """Calculate Z-scores within broad_sector and flag outliers."""
    kpi_columns = [
        "return_on_equity_pct",
        "debt_to_equity",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "operating_profit_margin_pct",
        "net_profit_margin_pct",
        "return_on_capital_employed_pct",
        "return_on_assets_pct",
        "interest_coverage",
        "asset_turnover",
    ]

    outlier_data = []

    for kpi in kpi_columns:
        # Calculate Z-score within each sector
        df[f"{kpi}_zscore"] = df.groupby("broad_sector")[kpi].transform(
            lambda x: (x - x.mean()) / x.std()
        )

        # Flag outliers (absolute Z-score > 3)
        outliers = df[abs(df[f"{kpi}_zscore"]) > 3]

        for _, row in outliers.iterrows():
            outlier_data.append(
                {
                    "company_id": row["company_id"],
                    "company_name": row["company_name"],
                    "broad_sector": row["broad_sector"],
                    "kpi": kpi,
                    "value": row[kpi],
                    "z_score": row[f"{kpi}_zscore"],
                }
            )

    outlier_df = pd.DataFrame(outlier_data)

    return outlier_df


def save_outlier_report(outlier_df):
    """Save outlier report to CSV."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / "outlier_report.csv"
    outlier_df.to_csv(output_path, index=False)

    print(f"Outlier report saved to: {output_path}")
    print(f"Total outliers detected: {len(outlier_df)}")

    # Summary by KPI
    print("\nOutliers by KPI:")
    print(outlier_df.groupby("kpi").size().sort_values(ascending=False))

    # Summary by sector
    print("\nOutliers by Sector:")
    print(outlier_df.groupby("broad_sector").size().sort_values(ascending=False))

    return outlier_df


def calculate_portfolio_stats(df):
    """Calculate portfolio statistics (P10, P25, P50, P75, P90, Mean, Std)."""
    kpi_columns = [
        "return_on_equity_pct",
        "debt_to_equity",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "operating_profit_margin_pct",
        "net_profit_margin_pct",
        "return_on_capital_employed_pct",
        "return_on_assets_pct",
        "interest_coverage",
        "asset_turnover",
    ]

    stats_data = []

    for kpi in kpi_columns:
        stats = {
            "kpi": kpi,
            "P10": df[kpi].quantile(0.10),
            "P25": df[kpi].quantile(0.25),
            "P50": df[kpi].quantile(0.50),
            "P75": df[kpi].quantile(0.75),
            "P90": df[kpi].quantile(0.90),
            "Mean": df[kpi].mean(),
            "Std": df[kpi].std(),
            "Min": df[kpi].min(),
            "Max": df[kpi].max(),
        }
        stats_data.append(stats)

    stats_df = pd.DataFrame(stats_data)

    return stats_df


def save_portfolio_stats(stats_df):
    """Save portfolio statistics to CSV."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / "portfolio_stats.csv"
    stats_df.to_csv(output_path, index=False)

    print(f"Portfolio statistics saved to: {output_path}")
    print("\nPortfolio Statistics Summary:")
    print(stats_df.round(2))

    return stats_df


def main():
    """Main execution function."""
    print("=== STATISTICS AND OUTLIER ANALYSIS ===")
    print()

    # Fetch data
    print("Fetching latest year data...")
    df = get_latest_year_data()
    print(f"Companies fetched: {len(df)}")
    print()

    # Generate correlation heatmap
    print("Generating correlation heatmap...")
    correlation_matrix = generate_correlation_heatmap(df)
    print()

    # Calculate outliers
    print("Calculating Z-score outliers...")
    outlier_df = calculate_z_score_outliers(df)
    outlier_df = save_outlier_report(outlier_df)
    print()

    # Calculate portfolio statistics
    print("Calculating portfolio statistics...")
    stats_df = calculate_portfolio_stats(df)
    stats_df = save_portfolio_stats(stats_df)
    print()

    print("=== STATISTICS ANALYSIS COMPLETE ===")
    return df, outlier_df, stats_df


if __name__ == "__main__":
    main()
