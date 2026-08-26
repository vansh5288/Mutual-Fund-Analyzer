from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "screener_config.yaml"
DB_PATH = ROOT / "bluestock_mf.db"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


class ScreenerEngine:
    """Financial screener engine with configurable filters and preset screeners."""

    def __init__(self, config_path: Path | None = None):
        """Initialize screener engine with configuration."""
        self.config_path = config_path or CONFIG_PATH
        self.config = self._load_config()
        self.financial_sectors = self.config.get("financial_sectors", [])
        self._data: pd.DataFrame | None = None
        self._sectors_df: pd.DataFrame | None = None

    def _load_config(self) -> dict:
        """Load screener configuration from YAML file."""
        if not self.config_path.exists():
            LOGGER.warning(
                "Config file not found at %s, using defaults", self.config_path
            )
            return self._default_config()

        with open(self.config_path, "r") as f:
            return yaml.safe_load(f)

    def _default_config(self) -> dict:
        """Return default configuration if file not found."""
        return {
            "filters": {
                "roe_minimum": 15.0,
                "debt_to_equity_maximum": 2.0,
                "free_cash_flow_minimum": 0,
                "revenue_cagr_5yr_minimum": 5.0,
                "pat_cagr_5yr_minimum": 5.0,
                "operating_margin_minimum": 10.0,
                "pe_maximum": 30.0,
                "pb_maximum": 5.0,
                "dividend_yield_minimum": 1.0,
                "interest_coverage_minimum": 2.0,
                "market_cap_minimum": 1000,
                "net_profit_minimum": 100,
                "eps_cagr_minimum": 5.0,
                "asset_turnover_minimum": 0.5,
                "sales_minimum": 1000,
            },
            "presets": {},
            "financial_sectors": ["Financials", "Banks", "Financial Services"],
            "composite_score": {
                "profitability_weight": 0.35,
                "cash_quality_weight": 0.30,
                "growth_weight": 0.20,
                "leverage_weight": 0.15,
            },
        }

    def load_data(self) -> pd.DataFrame:
        """Load financial ratios data from SQLite database."""
        import sqlite3

        conn = sqlite3.connect(DB_PATH)
        query = """
        SELECT 
            company_id,
            year,
            net_profit_margin_pct,
            operating_profit_margin_pct,
            return_on_equity_pct,
            return_on_capital_employed_pct,
            return_on_assets_pct,
            debt_to_equity,
            interest_coverage,
            net_debt,
            asset_turnover,
            free_cash_flow,
            revenue_cagr_3yr,
            revenue_cagr_5yr,
            revenue_cagr_10yr,
            pat_cagr_3yr,
            pat_cagr_5yr,
            pat_cagr_10yr,
            eps_cagr_3yr,
            eps_cagr_5yr,
            eps_cagr_10yr,
            capex_intensity,
            cfo_quality_score,
            fcf_conversion,
            composite_quality_score,
            debt_free_label,
            high_leverage_flag,
            icr_warning
        FROM financial_ratios
        """
        df = pd.read_sql_query(query, conn)
        conn.close()

        # Load sector information
        sectors_path = ROOT / "data" / "processed" / "sectors.xlsx"
        if sectors_path.exists():
            self._sectors_df = pd.read_excel(
                sectors_path, sheet_name="Sheet1", header=0
            )
            self._sectors_df.columns = self._sectors_df.columns.str.lower().str.replace(
                " ", "_"
            )
            if "company_id" in self._sectors_df.columns:
                df = df.merge(
                    self._sectors_df[["company_id", "broad_sector"]],
                    on="company_id",
                    how="left",
                )

        # Load market cap and valuation data
        market_cap_path = ROOT / "data" / "processed" / "market_cap.xlsx"
        if market_cap_path.exists():
            mc_df = pd.read_excel(market_cap_path, sheet_name="Sheet1", header=0)
            mc_df.columns = mc_df.columns.str.lower().str.replace(" ", "_")
            if "company_id" in mc_df.columns and "year" in mc_df.columns:
                # Get latest year data for each company
                latest_mc = (
                    mc_df.sort_values("year").groupby("company_id").last().reset_index()
                )
                df = df.merge(
                    latest_mc[
                        [
                            "company_id",
                            "market_cap_crore",
                            "pe_ratio",
                            "pb_ratio",
                            "dividend_yield_pct",
                        ]
                    ],
                    on="company_id",
                    how="left",
                )

        self._data = df
        LOGGER.info("Loaded %d records from financial_ratios", len(df))
        return df

    def _is_financial_sector(self, sector: str | None) -> bool:
        """Check if company belongs to financial sector."""
        if pd.isna(sector):
            return False
        sector_lower = str(sector).lower()
        for fin_sector in self.financial_sectors:
            if fin_sector.lower() in sector_lower:
                return True
        return False

    def _apply_filters(self, df: pd.DataFrame, filters: dict) -> pd.DataFrame:
        """Apply filter criteria to dataframe."""
        filtered = df.copy()

        # ROE minimum
        if "roe_minimum" in filters and filters["roe_minimum"] is not None:
            filtered = filtered[
                filtered["return_on_equity_pct"] >= filters["roe_minimum"]
            ]

        # Debt to Equity maximum (with financial sector exception)
        if (
            "debt_to_equity_maximum" in filters
            and filters["debt_to_equity_maximum"] is not None
        ):
            non_financial = ~filtered.apply(
                lambda row: self._is_financial_sector(row.get("broad_sector")), axis=1
            )
            de_filter = (
                filtered["debt_to_equity"] <= filters["debt_to_equity_maximum"]
            ) | (~non_financial)
            filtered = filtered[de_filter]

        # Free Cash Flow minimum
        if (
            "free_cash_flow_minimum" in filters
            and filters["free_cash_flow_minimum"] is not None
        ):
            filtered = filtered[
                filtered["free_cash_flow"] >= filters["free_cash_flow_minimum"]
            ]

        # Revenue CAGR 5yr minimum
        if (
            "revenue_cagr_5yr_minimum" in filters
            and filters["revenue_cagr_5yr_minimum"] is not None
        ):
            filtered = filtered[
                filtered["revenue_cagr_5yr"] >= filters["revenue_cagr_5yr_minimum"]
            ]

        # PAT CAGR 5yr minimum
        if (
            "pat_cagr_5yr_minimum" in filters
            and filters["pat_cagr_5yr_minimum"] is not None
        ):
            filtered = filtered[
                filtered["pat_cagr_5yr"] >= filters["pat_cagr_5yr_minimum"]
            ]

        # Operating Margin minimum
        if (
            "operating_margin_minimum" in filters
            and filters["operating_margin_minimum"] is not None
        ):
            filtered = filtered[
                filtered["operating_profit_margin_pct"]
                >= filters["operating_margin_minimum"]
            ]

        # PE maximum
        if "pe_maximum" in filters and filters["pe_maximum"] is not None:
            if "pe_ratio" in filtered.columns:
                filtered = filtered[filtered["pe_ratio"] <= filters["pe_maximum"]]

        # PB maximum
        if "pb_maximum" in filters and filters["pb_maximum"] is not None:
            if "pb_ratio" in filtered.columns:
                filtered = filtered[filtered["pb_ratio"] <= filters["pb_maximum"]]

        # Dividend Yield minimum
        if (
            "dividend_yield_minimum" in filters
            and filters["dividend_yield_minimum"] is not None
        ):
            if "dividend_yield_pct" in filtered.columns:
                filtered = filtered[
                    filtered["dividend_yield_pct"] >= filters["dividend_yield_minimum"]
                ]

        # Interest Coverage minimum (debt-free companies treated as infinity)
        if (
            "interest_coverage_minimum" in filters
            and filters["interest_coverage_minimum"] is not None
        ):
            debt_free = filtered["debt_free_label"] == "Debt Free"
            ic_filter = (
                filtered["interest_coverage"] >= filters["interest_coverage_minimum"]
            ) | debt_free
            filtered = filtered[ic_filter]

        # Market Cap minimum
        if (
            "market_cap_minimum" in filters
            and filters["market_cap_minimum"] is not None
        ):
            if "market_cap_crore" in filtered.columns:
                filtered = filtered[
                    filtered["market_cap_crore"] >= filters["market_cap_minimum"]
                ]

        # Net Profit minimum
        if (
            "net_profit_minimum" in filters
            and filters["net_profit_minimum"] is not None
        ):
            # Need to load net profit from source data
            pass  # Will handle in data loading

        # EPS CAGR minimum
        if "eps_cagr_minimum" in filters and filters["eps_cagr_minimum"] is not None:
            filtered = filtered[filtered["eps_cagr_5yr"] >= filters["eps_cagr_minimum"]]

        # Asset Turnover minimum
        if (
            "asset_turnover_minimum" in filters
            and filters["asset_turnover_minimum"] is not None
        ):
            filtered = filtered[
                filtered["asset_turnover"] >= filters["asset_turnover_minimum"]
            ]

        # Sales minimum
        if "sales_minimum" in filters and filters["sales_minimum"] is not None:
            pass  # Will handle in data loading

        return filtered

    def _compute_composite_score(self, df: pd.DataFrame) -> pd.DataFrame:
        """Compute composite quality score if missing."""
        if (
            "composite_quality_score" in df.columns
            and df["composite_quality_score"].notna().all()
        ):
            return df

        weights = self.config.get("composite_score", {})
        prof_weight = weights.get("profitability_weight", 0.35)
        cash_weight = weights.get("cash_quality_weight", 0.30)
        growth_weight = weights.get("growth_weight", 0.20)
        lev_weight = weights.get("leverage_weight", 0.15)

        df = df.copy()

        # Profitability component
        prof_metrics = [
            "return_on_equity_pct",
            "return_on_capital_employed_pct",
            "net_profit_margin_pct",
        ]
        prof_scores = []
        for metric in prof_metrics:
            if metric in df.columns:
                series = df[metric].fillna(0)
                # Winsorize at P10/P90
                p10, p90 = series.quantile([0.1, 0.9])
                winsorized = series.clip(lower=p10, upper=p90)
                # Normalize to 0-100
                if p90 > p10:
                    normalized = ((winsorized - p10) / (p90 - p10)) * 100
                else:
                    normalized = pd.Series(50, index=df.index)
                prof_scores.append(normalized)

        if prof_scores:
            prof_component = pd.concat(prof_scores, axis=1).mean(axis=1)
        else:
            prof_component = pd.Series(50, index=df.index)

        # Cash quality component
        cash_metrics = ["cfo_quality_score", "fcf_conversion", "free_cash_flow"]
        cash_scores = []
        for metric in cash_metrics:
            if metric in df.columns:
                series = df[metric].fillna(0)
                if metric == "free_cash_flow":
                    # For FCF, positive is good
                    series = series.where(series > 0, 0)
                p10, p90 = series.quantile([0.1, 0.9])
                winsorized = series.clip(lower=p10, upper=p90)
                if p90 > p10:
                    normalized = ((winsorized - p10) / (p90 - p10)) * 100
                else:
                    normalized = pd.Series(50, index=df.index)
                cash_scores.append(normalized)

        if cash_scores:
            cash_component = pd.concat(cash_scores, axis=1).mean(axis=1)
        else:
            cash_component = pd.Series(50, index=df.index)

        # Growth component
        growth_metrics = ["revenue_cagr_5yr", "pat_cagr_5yr", "eps_cagr_5yr"]
        growth_scores = []
        for metric in growth_metrics:
            if metric in df.columns:
                series = df[metric].fillna(0)
                p10, p90 = series.quantile([0.1, 0.9])
                winsorized = series.clip(lower=p10, upper=p90)
                if p90 > p10:
                    normalized = ((winsorized - p10) / (p90 - p10)) * 100
                else:
                    normalized = pd.Series(50, index=df.index)
                growth_scores.append(normalized)

        if growth_scores:
            growth_component = pd.concat(growth_scores, axis=1).mean(axis=1)
        else:
            growth_component = pd.Series(50, index=df.index)

        # Leverage component (inverse for D/E)
        lev_metrics = ["debt_to_equity", "interest_coverage"]
        lev_scores = []
        for metric in lev_metrics:
            if metric in df.columns:
                series = df[metric].fillna(0)
                if metric == "debt_to_equity":
                    # Lower is better, so invert
                    series = -series
                p10, p90 = series.quantile([0.1, 0.9])
                winsorized = series.clip(lower=p10, upper=p90)
                if p90 > p10:
                    normalized = ((winsorized - p10) / (p90 - p10)) * 100
                else:
                    normalized = pd.Series(50, index=df.index)
                lev_scores.append(normalized)

        if lev_scores:
            lev_component = pd.concat(lev_scores, axis=1).mean(axis=1)
        else:
            lev_component = pd.Series(50, index=df.index)

        # Composite score
        df["composite_quality_score"] = (
            prof_component * prof_weight
            + cash_component * cash_weight
            + growth_component * growth_weight
            + lev_component * lev_weight
        )

        return df

    def run_preset(self, preset_name: str) -> pd.DataFrame:
        """Run a preset screener and return filtered results."""
        if self._data is None:
            self.load_data()

        presets = self.config.get("presets", {})
        if preset_name not in presets:
            raise ValueError(f"Preset '{preset_name}' not found in configuration")

        preset_config = presets[preset_name]
        filters = preset_config.get("filters", {})

        # Get latest year data for each company
        df = self._data.copy()
        latest_year = df["year"].max()
        df_latest = df[df["year"] == latest_year].copy()

        # Apply filters
        filtered = self._apply_filters(df_latest, filters)

        # Compute composite score if missing
        filtered = self._compute_composite_score(filtered)

        # Sort by composite score descending
        filtered = filtered.sort_values("composite_quality_score", ascending=False)

        # Get unique companies
        filtered = filtered.drop_duplicates(subset=["company_id"])

        LOGGER.info("Preset '%s' returned %d companies", preset_name, len(filtered))

        return filtered

    def validate_preset(self, preset_name: str) -> tuple[bool, str]:
        """Validate preset results are within expected range."""
        try:
            result = self.run_preset(preset_name)
            count = len(result)

            presets = self.config.get("presets", {})
            if preset_name not in presets:
                return False, f"Preset '{preset_name}' not found"

            expected_range = presets[preset_name].get("expected_range", [5, 50])
            min_expected, max_expected = expected_range

            if min_expected <= count <= max_expected:
                return True, f"Within range: {count} companies"
            else:
                return (
                    False,
                    f"Out of range: {count} companies (expected {min_expected}-{max_expected})",
                )

        except Exception as e:
            return False, f"Error: {e!s}"

    def get_all_presets(self) -> list[str]:
        """Return list of available preset names."""
        presets = self.config.get("presets", {})
        return list(presets.keys())

    def run_all_presets(self) -> dict[str, pd.DataFrame]:
        """Run all presets and return results dictionary."""
        results = {}
        for preset_name in self.get_all_presets():
            try:
                results[preset_name] = self.run_preset(preset_name)
            except Exception as e:
                LOGGER.error("Error running preset '%s': %s", preset_name, e)
                results[preset_name] = pd.DataFrame()
        return results
