"""
KMeans Clustering for Nifty 100 Companies
Sprint 6: Advanced Analytics
"""

import sqlite3
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Add project root to path
# File is at: src/analytics/clustering.py
# Project root is 2 levels up: src/analytics -> src -> project root
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Database path - use absolute path
DB_PATH = ROOT / "bluestock_mf.db"
print(f"Database path: {DB_PATH}")
print(f"Database exists: {DB_PATH.exists()}")
print(f"Absolute path: {DB_PATH.resolve()}")

# Verify database has the expected table

if DB_PATH.exists():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"Tables in database: {tables}")
    conn.close()

# Output paths
OUTPUT_DIR = ROOT / "output"
REPORTS_DIR = ROOT / "reports"


def get_clustering_data():
    """Fetch clustering features from database."""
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
        fr.operating_profit_margin_pct
    FROM financial_ratios fr
    JOIN companies c ON fr.company_id = c.company_id
    JOIN sectors s ON fr.company_id = s.company_id
    WHERE fr.year = (SELECT MAX(year) FROM financial_ratios)
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


def impute_by_sector(df, feature_columns):
    """Impute missing values using sector median."""
    df_imputed = df.copy()

    for col in feature_columns:
        # Calculate sector median for each sector
        sector_medians = df_imputed.groupby("broad_sector")[col].transform("median")
        # Fill missing with sector median
        df_imputed[col] = df_imputed[col].fillna(sector_medians)
        # If still missing (sector had all NaN), use global median
        if df_imputed[col].isna().any():
            global_median = df_imputed[col].median()
            df_imputed[col] = df_imputed[col].fillna(global_median)

    return df_imputed


def handle_outliers(df, feature_columns):
    """Handle extreme outliers using log transformation for skewed data."""
    df_clean = df.copy()

    for col in feature_columns:
        # For ratios that can be negative, use different approach
        if col in ["operating_profit_margin_pct", "return_on_equity_pct"]:
            # Cap at reasonable bounds
            df_clean[col] = df_clean[col].clip(lower=-100, upper=100)
        elif col == "debt_to_equity":
            # Cap debt to equity at reasonable levels
            df_clean[col] = df_clean[col].clip(lower=0, upper=100)
        else:  # CAGR metrics
            # Cap CAGR at reasonable bounds
            df_clean[col] = df_clean[col].clip(lower=-50, upper=100)

    return df_clean


def perform_clustering(df, n_clusters=5, random_state=42):
    """Perform KMeans clustering."""
    feature_columns = [
        "return_on_equity_pct",
        "debt_to_equity",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "operating_profit_margin_pct",
    ]

    # Impute missing values
    df_imputed = impute_by_sector(df, feature_columns)

    # Handle extreme outliers
    df_clean = handle_outliers(df_imputed, feature_columns)

    # Extract features
    X = df_clean[feature_columns].values

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Perform KMeans
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)

    # Calculate distances from centroids
    distances = kmeans.transform(X_scaled)
    min_distances = np.min(distances, axis=1)

    # Add cluster information to dataframe
    df_clean["cluster_id"] = clusters
    df_clean["distance_from_centroid"] = min_distances

    return df_clean, kmeans, scaler, X_scaled


def generate_elbow_plot(X_scaled, max_k=10):
    """Generate elbow plot for optimal k selection."""
    inertias = []
    k_range = range(2, max_k + 1)

    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)

    # Plot elbow curve
    plt.figure(figsize=(10, 6))
    plt.plot(k_range, inertias, "bo-", markersize=8)
    plt.xlabel("Number of Clusters (k)", fontsize=12)
    plt.ylabel("Inertia", fontsize=12)
    plt.title("Elbow Plot for Optimal k Selection", fontsize=14, fontweight="bold")
    plt.grid(True, alpha=0.3)

    # Mark k=5
    plt.axvline(x=5, color="red", linestyle="--", alpha=0.7, label="k=5 (selected)")
    plt.legend()

    # Save plot
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(REPORTS_DIR / "elbow_plot.png", dpi=300, bbox_inches="tight")
    plt.close()

    return inertias


def assign_cluster_names(df_clustered):
    """Assign meaningful names to clusters based on characteristics."""
    cluster_stats = (
        df_clustered.groupby("cluster_id")
        .agg(
            {
                "return_on_equity_pct": ["mean", "median"],
                "debt_to_equity": ["mean", "median"],
                "revenue_cagr_5yr": ["mean", "median"],
                "pat_cagr_5yr": ["mean", "median"],
                "operating_profit_margin_pct": ["mean", "median"],
            }
        )
        .round(2)
    )

    print("Cluster Statistics:")
    print(cluster_stats)
    print()

    # Assign names based on cluster characteristics
    cluster_names = {}

    for cluster_id in range(5):
        stats = cluster_stats.loc[cluster_id]
        roe_mean = stats[("return_on_equity_pct", "mean")]
        de_mean = stats[("debt_to_equity", "mean")]
        rev_cagr_mean = stats[("revenue_cagr_5yr", "mean")]
        pat_cagr_mean = stats[("pat_cagr_5yr", "mean")]
        opm_mean = stats[("operating_profit_margin_pct", "mean")]

        # Assign name based on actual observed characteristics
        # Cluster 0: Very high ROE (97.9%), moderate debt (10.56), good margins (65.32%)
        if roe_mean > 50 and de_mean < 20:
            cluster_names[cluster_id] = "High-Quality Compounders"
        # Cluster 1: Moderate ROE (12.29%), high debt (50.32), good margins (77.25%)
        elif de_mean > 30 and opm_mean > 50:
            cluster_names[cluster_id] = "High Leverage / Distressed"
        # Cluster 2: Low ROE (7.23%), low debt (13.26), very high margins (97.96%)
        elif opm_mean > 80 and de_mean < 20:
            cluster_names[cluster_id] = "High Margin Businesses"
        # Cluster 3: Low ROE (9.66%), very high debt (95.23), very high margins (100%)
        elif de_mean > 80:
            cluster_names[cluster_id] = "High Leverage / Distressed"
        # Cluster 4: Very low ROE (1.84%), high debt (80.00), negative margins (-100%)
        elif opm_mean < 0:
            cluster_names[cluster_id] = "Low Quality / Turnaround"
        # Default fallback
        elif roe_mean > 15 and de_mean < 3:
            cluster_names[cluster_id] = "Defensive Dividend Payers"
        elif rev_cagr_mean > 0.05 and pat_cagr_mean > 0.05:
            cluster_names[cluster_id] = "Emerging Growth"
        else:
            cluster_names[cluster_id] = f"Cluster {cluster_id}"

    return cluster_names


def save_cluster_labels(df_clustered, cluster_names):
    """Save cluster labels to CSV."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Create output dataframe
    output_df = df_clustered[
        ["company_id", "cluster_id", "distance_from_centroid"]
    ].copy()
    output_df["cluster_name"] = output_df["cluster_id"].map(cluster_names)

    # Save to CSV
    output_path = OUTPUT_DIR / "cluster_labels.csv"
    output_df.to_csv(output_path, index=False)

    print(f"Cluster labels saved to: {output_path}")
    print(f"Total companies: {len(output_df)}")
    print(f"Unique clusters: {output_df['cluster_id'].nunique()}")

    # Verify
    assert len(output_df) == 92, f"Expected 92 companies, got {len(output_df)}"
    assert (
        output_df["cluster_id"].nunique() == 5
    ), f"Expected 5 clusters, got {output_df['cluster_id'].nunique()}"
    assert output_df["cluster_id"].min() == 0, "Cluster IDs should start from 0"
    assert output_df["cluster_id"].max() == 4, "Cluster IDs should end at 4"

    return output_df


def main():
    """Main execution function."""
    print("=== KMEANS CLUSTERING ANALYSIS ===")
    print()

    # Fetch data
    print("Fetching clustering data...")
    df = get_clustering_data()
    print(f"Companies fetched: {len(df)}")
    print()

    # Perform clustering
    print("Performing KMeans clustering with k=5...")
    df_clustered, kmeans, scaler, X_scaled = perform_clustering(df, n_clusters=5)
    print("Clustering complete. Cluster distribution:")
    print(df_clustered["cluster_id"].value_counts().sort_index())
    print()

    # Generate elbow plot
    print("Generating elbow plot...")
    inertias = generate_elbow_plot(X_scaled, max_k=10)
    print(f"Elbow plot saved to: {REPORTS_DIR / 'elbow_plot.png'}")
    print()

    # Assign cluster names
    print("Assigning cluster names...")
    cluster_names = assign_cluster_names(df_clustered)
    print("Cluster names:")
    for cluster_id, name in cluster_names.items():
        count = (df_clustered["cluster_id"] == cluster_id).sum()
        print(f"_cluster {cluster_id}: {name} ({count} companies)")
    print()

    # Save cluster labels
    print("Saving cluster labels...")
    output_df = save_cluster_labels(df_clustered, cluster_names)
    print()

    print("=== CLUSTERING COMPLETE ===")
    return df_clustered, cluster_names


if __name__ == "__main__":
    main()
