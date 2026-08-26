from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "bluestock_mf.db"
PEER_GROUPS_PATH = ROOT / "data" / "processed" / "peer_groups.xlsx"
SECTORS_PATH = ROOT / "data" / "processed" / "sectors.xlsx"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


class PeerAnalytics:
    """Peer group analytics and percentile ranking engine."""

    def __init__(self):
        """Initialize peer analytics engine."""
        self.peer_groups_df: pd.DataFrame | None = None
        self.sectors_df: pd.DataFrame | None = None
        self.financial_ratios_df: pd.DataFrame | None = None
        self._load_peer_groups()
        self._load_sectors()
        self._load_financial_ratios()

    def _load_peer_groups(self):
        """Load peer group definitions from Excel."""
        if PEER_GROUPS_PATH.exists():
            self.peer_groups_df = pd.read_excel(
                PEER_GROUPS_PATH, sheet_name="Sheet1", header=0
            )
            self.peer_groups_df.columns = (
                self.peer_groups_df.columns.str.lower().str.replace(" ", "_")
            )
            LOGGER.info("Loaded %d peer group assignments", len(self.peer_groups_df))
        else:
            LOGGER.warning("Peer groups file not found, will infer from sectors")
            self.peer_groups_df = None

    def _load_sectors(self):
        """Load sector information."""
        if SECTORS_PATH.exists():
            self.sectors_df = pd.read_excel(SECTORS_PATH, sheet_name="Sheet1", header=0)
            self.sectors_df.columns = self.sectors_df.columns.str.lower().str.replace(
                " ", "_"
            )
            LOGGER.info("Loaded %d sector assignments", len(self.sectors_df))
        else:
            LOGGER.warning("Sectors file not found")
            self.sectors_df = None

    def _load_financial_ratios(self):
        """Load financial ratios from SQLite."""
        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT 
            company_id,
            year,
            return_on_equity_pct,
            return_on_capital_employed_pct,
            net_profit_margin_pct,
            debt_to_equity,
            free_cash_flow,
            pat_cagr_5yr,
            revenue_cagr_5yr,
            eps_cagr_5yr,
            interest_coverage,
            asset_turnover,
            composite_quality_score
        FROM financial_ratios
        """
        self.financial_ratios_df = pd.read_sql_query(query, conn)
        conn.close()
        LOGGER.info("Loaded %d financial ratio records", len(self.financial_ratios_df))

    def _get_peer_group(self, company_id: str) -> str:
        """Get peer group name for a company."""
        if self.peer_groups_df is not None:
            match = self.peer_groups_df[self.peer_groups_df["company_id"] == company_id]
            if not match.empty:
                return match.iloc[0]["peer_group_name"]

        # Fallback to sector-based peer groups
        if self.sectors_df is not None:
            match = self.sectors_df[self.sectors_df["company_id"] == company_id]
            if not match.empty:
                sector = match.iloc[0].get("broad_sector", "Unknown")
                return f"Sector: {sector}"

        return "No peer group assigned"

    def _compute_percentile_rank(self, series: pd.Series, value: float) -> float:
        """Compute percentile rank of a value within a series."""
        if series.isna().all():
            return np.nan
        valid_values = series.dropna()
        if len(valid_values) == 0:
            return np.nan
        if pd.isna(value):
            return np.nan

        # Percentile rank: percentage of values <= value
        rank = (valid_values <= value).sum() / len(valid_values) * 100
        return rank

    def compute_peer_percentiles(self, year: int | None = None) -> pd.DataFrame:
        """Compute percentile ranks for all companies within their peer groups."""
        if self.financial_ratios_df is None:
            raise ValueError("Financial ratios data not loaded")

        df = self.financial_ratios_df.copy()

        if year is not None:
            df = df[df["year"] == year]
        else:
            # Use latest year
            year = df["year"].max()
            df = df[df["year"] == year]

        metrics = [
            "return_on_equity_pct",
            "return_on_capital_employed_pct",
            "net_profit_margin_pct",
            "debt_to_equity",
            "free_cash_flow",
            "pat_cagr_5yr",
            "revenue_cagr_5yr",
            "eps_cagr_5yr",
            "interest_coverage",
            "asset_turnover",
        ]

        results = []

        for company_id in df["company_id"].unique():
            company_data = df[df["company_id"] == company_id].iloc[0]
            peer_group = self._get_peer_group(company_id)

            # Get peer group members
            if self.peer_groups_df is not None:
                peer_members = self.peer_groups_df[
                    self.peer_groups_df["peer_group_name"] == peer_group
                ]["company_id"].tolist()
            else:
                # Use sector as peer group
                if self.sectors_df is not None:
                    company_sector = (
                        self.sectors_df[self.sectors_df["company_id"] == company_id]
                        .iloc[0]
                        .get("broad_sector")
                    )
                    peer_members = self.sectors_df[
                        self.sectors_df["broad_sector"] == company_sector
                    ]["company_id"].tolist()
                else:
                    peer_members = df["company_id"].tolist()

            # Get peer group data
            peer_data = df[df["company_id"].isin(peer_members)]

            for metric in metrics:
                if metric not in df.columns:
                    continue

                value = company_data.get(metric)
                peer_values = peer_data[metric]

                # Special handling for debt_to_equity (inverse ranking)
                if metric == "debt_to_equity":
                    percentile = (
                        self._compute_percentile_rank(-peer_values, -value)
                        if pd.notna(value)
                        else np.nan
                    )
                else:
                    percentile = self._compute_percentile_rank(peer_values, value)

                results.append(
                    {
                        "company_id": company_id,
                        "peer_group_name": peer_group,
                        "metric": metric,
                        "value": value,
                        "percentile_rank": percentile,
                        "year": year,
                    }
                )

        return pd.DataFrame(results)

    def save_to_sqlite(self, df: pd.DataFrame):
        """Save percentile rankings to SQLite database."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Create table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS peer_percentiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id TEXT,
                peer_group_name TEXT,
                metric TEXT,
                value REAL,
                percentile_rank REAL,
                year INTEGER,
                UNIQUE(company_id, peer_group_name, metric, year)
            )
        """)

        # Clear existing data for the year
        if not df.empty:
            year = df["year"].iloc[0]
            cursor.execute("DELETE FROM peer_percentiles WHERE year = ?", (year,))

        # Insert data
        for _, row in df.iterrows():
            cursor.execute(
                """
                INSERT OR REPLACE INTO peer_percentiles 
                (company_id, peer_group_name, metric, value, percentile_rank, year)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    row["company_id"],
                    row["peer_group_name"],
                    row["metric"],
                    row["value"],
                    row["percentile_rank"],
                    row["year"],
                ),
            )

        conn.commit()
        conn.close()
        LOGGER.info("Saved %d percentile records to peer_percentiles table", len(df))

    def get_peer_comparison(
        self, company_id: str, year: int | None = None
    ) -> pd.DataFrame:
        """Get peer comparison data for a specific company."""
        conn = sqlite3.connect(DB_PATH)

        if year is None:
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(year) FROM peer_percentiles")
            year = cursor.fetchone()[0]

        query = """
        SELECT company_id, peer_group_name, metric, value, percentile_rank, year
        FROM peer_percentiles
        WHERE year = ?
        ORDER BY peer_group_name, metric
        """

        df = pd.read_sql_query(query, conn, params=(year,))
        conn.close()

        # Filter for company's peer group
        company_peer = df[df["company_id"] == company_id]
        if not company_peer.empty:
            peer_group = company_peer.iloc[0]["peer_group_name"]
            peer_df = df[df["peer_group_name"] == peer_group]
        else:
            peer_df = df

        return peer_df

    def get_peer_group_summary(
        self, peer_group_name: str, year: int | None = None
    ) -> dict:
        """Get summary statistics for a peer group."""
        conn = sqlite3.connect(DB_PATH)

        if year is None:
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(year) FROM peer_percentiles")
            year = cursor.fetchone()[0]

        query = """
        SELECT metric, AVG(percentile_rank) as avg_percentile, 
               COUNT(DISTINCT company_id) as company_count
        FROM peer_percentiles
        WHERE year = ? AND peer_group_name = ?
        GROUP BY metric
        """

        df = pd.read_sql_query(query, conn, params=(year, peer_group_name))
        conn.close()

        return df.to_dict("records")
