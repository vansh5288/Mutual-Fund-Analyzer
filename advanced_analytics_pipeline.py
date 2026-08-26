from __future__ import annotations

import warnings
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore", category=RuntimeWarning)

ROOT = Path(__file__).resolve().parent
DATA_PROCESSED_DIR = ROOT / "data" / "processed"
DATA_RAW_DIR = ROOT / "data" / "raw"
REPORTS_DIR = ROOT / "reports"


def read_csv(path: Path) -> pd.DataFrame:
    """Load a CSV file with a clear error if the file is missing."""
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.read_csv(path)


def ensure_reports_dir() -> None:
    """Ensure the reports directory exists before writing outputs."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def load_project_data() -> Dict[str, pd.DataFrame]:
    """Load all project datasets used for the analytics workflow."""
    nav = read_csv(DATA_PROCESSED_DIR / "nav_with_daily_returns.csv")
    transactions = read_csv(DATA_PROCESSED_DIR / "investor_transactions_clean.csv")
    schemes = read_csv(DATA_PROCESSED_DIR / "scheme_performance_clean.csv")
    portfolio = read_csv(DATA_RAW_DIR / "09_portfolio_holdings.csv")

    report_files = {
        "cagr": ROOT / "reports" / "cagr.csv",
        "sharpe": ROOT / "reports" / "sharpe_ratio.csv",
        "sortino": ROOT / "reports" / "sortino_ratio.csv",
        "alpha": ROOT / "reports" / "alpha_beta.csv",
        "drawdown": ROOT / "reports" / "maximum_drawdown.csv",
    }

    reports = {name: read_csv(path) for name, path in report_files.items()}
    return {
        "nav": nav,
        "transactions": transactions,
        "schemes": schemes,
        "portfolio": portfolio,
        **reports,
    }


def calculate_var_cvar(nav: pd.DataFrame, schemes: pd.DataFrame) -> pd.DataFrame:
    """Calculate historical VaR and CVaR at the 95% confidence level for each fund."""
    nav = nav.copy()
    nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
    nav = nav.sort_values(["amfi_code", "date"])

    records: List[Dict[str, float]] = []
    for amfi_code, group in nav.groupby("amfi_code"):
        returns = pd.to_numeric(group["daily_return"], errors="coerce").dropna()
        if returns.empty:
            continue

        var_95 = float(np.percentile(returns, 5))
        cvar_95 = float(returns[returns <= var_95].mean()) if (returns <= var_95).any() else np.nan
        records.append({
            "amfi_code": int(amfi_code),
            "VaR_95": var_95,
            "CVaR_95": cvar_95,
        })

    var_report = pd.DataFrame(records)
    var_report = var_report.merge(schemes[["amfi_code", "scheme_name"]], on="amfi_code", how="left")
    var_report = var_report[["amfi_code", "scheme_name", "VaR_95", "CVaR_95"]].sort_values("amfi_code")
    return var_report


def calculate_rolling_sharpe(nav: pd.DataFrame, schemes: pd.DataFrame) -> pd.DataFrame:
    """Compute 90-day rolling Sharpe ratios using daily returns."""
    nav = nav.copy()
    nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
    nav = nav.sort_values(["amfi_code", "date"])

    frames: List[pd.DataFrame] = []
    for amfi_code, group in nav.groupby("amfi_code"):
        group = group.sort_values("date").set_index("date")
        group["daily_return"] = pd.to_numeric(group["daily_return"], errors="coerce")
        group["rolling_mean_90"] = group["daily_return"].rolling(window=90, min_periods=90).mean()
        group["rolling_std_90"] = group["daily_return"].rolling(window=90, min_periods=90).std()
        group["rolling_sharpe_90d"] = (group["rolling_mean_90"] / group["rolling_std_90"]) * np.sqrt(252)
        group = group.reset_index()
        group["amfi_code"] = int(amfi_code)
        frames.append(group[["amfi_code", "date", "rolling_sharpe_90d"]])

    rolling_df = pd.concat(frames, ignore_index=True)
    rolling_df = rolling_df.merge(schemes[["amfi_code", "scheme_name"]], on="amfi_code", how="left")
    return rolling_df[["amfi_code", "scheme_name", "date", "rolling_sharpe_90d"]].sort_values(["amfi_code", "date"])


def plot_rolling_sharpe(rolling_df: pd.DataFrame, cagr_df: pd.DataFrame, schemes: pd.DataFrame) -> None:
    """Create a chart of rolling Sharpe for the top 5 funds by CAGR."""
    cagr_lookup = cagr_df.merge(schemes[["amfi_code", "scheme_name"]], on="amfi_code", how="left")
    top_funds = cagr_lookup.sort_values("CAGR", ascending=False).head(5)

    plt.figure(figsize=(12, 6))
    for _, row in top_funds.iterrows():
        subset = rolling_df[rolling_df["amfi_code"] == row["amfi_code"]].sort_values("date")
        label = f"{row['scheme_name']}"
        plt.plot(subset["date"], subset["rolling_sharpe_90d"], label=label, linewidth=1.8)

    plt.title("Rolling 90-Day Sharpe Ratio for Top 5 CAGR Funds")
    plt.xlabel("Date")
    plt.ylabel("Rolling Sharpe Ratio")
    plt.legend(loc="best", fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "rolling_sharpe_chart.png", dpi=300)
    plt.close()


def calculate_investor_cohorts(transactions: pd.DataFrame, schemes: pd.DataFrame) -> pd.DataFrame:
    """Summarize investors by their first transaction year."""
    tx = transactions.copy()
    tx["transaction_date"] = pd.to_datetime(tx["transaction_date"], errors="coerce")
    tx = tx.dropna(subset=["transaction_date"]).copy()

    tx["first_transaction_year"] = (
        tx.groupby("investor_id")["transaction_date"]
        .transform("min")
        .dt.year
    )

    investor_years = (
        tx.groupby("investor_id")["first_transaction_year"]
        .first()
        .reset_index()
    )

    sip_amounts = (
        tx.loc[tx["transaction_type"] == "SIP"]
        .groupby("investor_id")["amount_inr"]
        .mean()
        .rename("average_sip_amount")
        .reset_index()
    )

    invested_amounts = (
        tx.loc[tx["transaction_type"].isin(["SIP", "Lumpsum"])]
        .groupby("investor_id")["amount_inr"]
        .sum()
        .rename("total_invested_amount")
        .reset_index()
    )

    transaction_counts = (
        tx.groupby("investor_id")
        .size()
        .rename("transaction_count")
        .reset_index()
    )

    investor_summary = (
        investor_years.merge(sip_amounts, on="investor_id", how="left")
        .merge(invested_amounts, on="investor_id", how="left")
        .merge(transaction_counts, on="investor_id", how="left")
    )

    cohort_summary = investor_summary.groupby("first_transaction_year").agg(
        number_of_investors=("investor_id", "nunique"),
        average_sip_amount=("average_sip_amount", "mean"),
        total_invested_amount=("total_invested_amount", "sum"),
        average_transactions=("transaction_count", "mean"),
    ).reset_index()

    top_funds: List[Dict[str, object]] = []
    for year, group in tx.groupby("first_transaction_year"):
        fund_counts = group["amfi_code"].value_counts()
        top_code = int(fund_counts.index[0]) if not fund_counts.empty else np.nan
        scheme_name = (
            schemes.loc[schemes["amfi_code"] == top_code, "scheme_name"].iloc[0]
            if pd.notna(top_code) and (schemes["amfi_code"] == top_code).any()
            else np.nan
        )
        top_funds.append({"first_transaction_year": year, "top_preferred_fund": top_code, "top_preferred_fund_name": scheme_name})

    cohort_summary = cohort_summary.merge(pd.DataFrame(top_funds), on="first_transaction_year", how="left")
    return cohort_summary.sort_values("first_transaction_year")


def calculate_sip_continuity(transactions: pd.DataFrame) -> pd.DataFrame:
    """Identify investors with frequent SIP transactions and flag continuity risk."""
    tx = transactions.copy()
    tx["transaction_date"] = pd.to_datetime(tx["transaction_date"], errors="coerce")
    tx = tx.dropna(subset=["transaction_date"])
    sip_transactions = tx.loc[tx["transaction_type"] == "SIP"].copy()

    if sip_transactions.empty:
        return pd.DataFrame(columns=["Investor_ID", "Average_Gap", "Status", "Number_of_SIPs"])

    sip_transactions = sip_transactions.sort_values(["investor_id", "transaction_date"])
    sip_counts = sip_transactions.groupby("investor_id").size().rename("Number_of_SIPs")
    eligible_ids = sip_counts[sip_counts >= 6].index.tolist()

    rows: List[Dict[str, object]] = []
    for investor_id in eligible_ids:
        dates = pd.to_datetime(sip_transactions.loc[sip_transactions["investor_id"] == investor_id, "transaction_date"]).sort_values()
        if len(dates) < 2:
            avg_gap = np.nan
        else:
            gaps = (dates.diff().dropna() / np.timedelta64(1, "D")).astype(float)
            avg_gap = float(gaps.mean()) if not gaps.empty else np.nan
        status = "At Risk" if pd.notna(avg_gap) and avg_gap > 35 else "Stable"
        rows.append({
            "Investor_ID": investor_id,
            "Average_Gap": avg_gap,
            "Status": status,
            "Number_of_SIPs": int(sip_counts.loc[investor_id]),
        })

    return pd.DataFrame(rows).sort_values("Investor_ID")


def build_recommendation_frame(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Create a unified fund performance table for the recommender."""
    merged = (
        data["schemes"][["amfi_code", "scheme_name", "fund_house", "risk_grade"]]
        .merge(data["cagr"], on="amfi_code", how="left")
        .merge(data["sharpe"], on="amfi_code", how="left")
        .merge(data["sortino"], on="amfi_code", how="left")
        .merge(data["alpha"], on="amfi_code", how="left")
        .merge(data["drawdown"], on="amfi_code", how="left")
    )
    merged = merged.rename(columns={
        "CAGR": "CAGR",
        "Sharpe_Ratio": "Sharpe",
        "Sortino_Ratio": "Sortino",
        "Alpha": "Alpha",
        "Beta": "Beta",
        "Maximum_Drawdown": "Maximum_Drawdown",
    })
    return merged


def recommend_funds(risk_appetite: str, data: Dict[str, pd.DataFrame], top_n: int = 3) -> pd.DataFrame:
    """Recommend the top funds based on the specified risk appetite."""
    ranked = build_recommendation_frame(data).copy()
    appetite = (risk_appetite or "").strip().lower()

    if appetite == "low":
        ranked["risk_score"] = (
            -stats.zscore(ranked["Maximum_Drawdown"].abs().fillna(0))
            + stats.zscore(ranked["Sortino"].fillna(0))
        )
        ranked = ranked.sort_values(["risk_score", "Sharpe", "Sortino"], ascending=[False, False, False])
    elif appetite == "moderate":
        ranked["beta_distance"] = (ranked["Beta"] - 1).abs()
        ranked["risk_score"] = (
            stats.zscore(ranked["Sharpe"].fillna(0))
            - stats.zscore(ranked["beta_distance"].fillna(0))
        )
        ranked = ranked.sort_values(["risk_score", "Sharpe", "Sortino"], ascending=[False, False, False])
    elif appetite == "high":
        ranked["risk_score"] = (
            stats.zscore(ranked["CAGR"].fillna(0))
            + stats.zscore(ranked["Alpha"].fillna(0))
            + stats.zscore(ranked["Sharpe"].fillna(0))
        )
        ranked = ranked.sort_values(["risk_score", "CAGR", "Sharpe"], ascending=[False, False, False])
    else:
        raise ValueError("Risk appetite must be one of: Low, Moderate, High")

    recommendations = ranked.head(top_n)[[
        "scheme_name",
        "fund_house",
        "risk_grade",
        "Sharpe",
        "Sortino",
        "CAGR",
        "Maximum_Drawdown",
    ]].copy()
    recommendations.insert(0, "Risk_Appetite", risk_appetite.title())
    return recommendations.reset_index(drop=True)


def calculate_hhi(portfolio: pd.DataFrame, schemes: pd.DataFrame) -> pd.DataFrame:
    """Compute portfolio concentration using the Herfindahl-Hirschman Index."""
    portfolio = portfolio.copy()
    portfolio["portfolio_date"] = pd.to_datetime(portfolio["portfolio_date"], errors="coerce")
    portfolio = portfolio.dropna(subset=["portfolio_date", "weight_pct"])

    latest_dates = portfolio.groupby("amfi_code")["portfolio_date"].max().reset_index()
    latest_portfolio = portfolio.merge(latest_dates, on=["amfi_code", "portfolio_date"], how="inner")

    hhi_series = (latest_portfolio["weight_pct"] / 100.0).pow(2).groupby(latest_portfolio["amfi_code"]).sum().rename("HHI")
    hhi_df = hhi_series.reset_index()
    hhi_df = hhi_df.merge(schemes[["amfi_code", "scheme_name"]], on="amfi_code", how="left")

    def classify_hhi(value: float) -> str:
        if value < 0.20:
            return "Low Concentration"
        if value < 0.35:
            return "Moderate Concentration"
        return "Highly Concentrated"

    hhi_df["Concentration_Class"] = hhi_df["HHI"].apply(classify_hhi)
    return hhi_df[["amfi_code", "scheme_name", "HHI", "Concentration_Class"]].sort_values("HHI", ascending=False)


def build_advanced_insights(var_df: pd.DataFrame, hhi_df: pd.DataFrame, cohort_df: pd.DataFrame, sip_df: pd.DataFrame, transactions: pd.DataFrame, schemes: pd.DataFrame) -> str:
    """Generate a professional markdown summary of the key findings."""
    var_df = var_df.copy()
    var_df["absolute_var"] = var_df["VaR_95"].abs()
    highest_var = var_df.sort_values("absolute_var", ascending=False).iloc[0]

    lowest_risk = var_df.sort_values(["VaR_95", "CVaR_95"], ascending=[True, True]).iloc[0]
    highest_cohort = cohort_df.sort_values(["total_invested_amount", "average_transactions"], ascending=[False, False]).iloc[0]
    avg_sip_gap = sip_df["Average_Gap"].mean() if not sip_df.empty else np.nan
    fund_house_counts = (
        transactions.merge(schemes[["amfi_code", "fund_house"]], on="amfi_code", how="left")
        .groupby("fund_house")
        .size()
        .sort_values(ascending=False)
    )
    most_preferred_house = fund_house_counts.index[0] if not fund_house_counts.empty else "N/A"

    insights = []
    insights.append("# Advanced Insights")
    insights.append("")
    insights.append(f"- Highest VaR fund: {highest_var['scheme_name']} (VaR 95% = {highest_var['VaR_95']:.3f}; CVaR 95% = {highest_var['CVaR_95']:.3f}).")
    insights.append(f"- Lowest risk fund: {lowest_risk['scheme_name']} with the most favorable downside profile in the available data.")
    insights.append(f"- Highest performing cohort: first-transaction year {int(highest_cohort['first_transaction_year'])} with {int(highest_cohort['number_of_investors'])} investors and {highest_cohort['total_invested_amount']:,.0f} invested.")
    insights.append(f"- Average SIP continuity gap: {avg_sip_gap:.1f} days across the eligible SIP investors.")
    insights.append(f"- Most preferred fund house: {most_preferred_house} based on transaction frequency.")
    insights.append("")
    insights.append("## Notes")
    insights.append("These insights are generated directly from the project datasets and the derived analytics outputs.")
    return "\n".join(insights)


def generate_all_outputs() -> Dict[str, Path]:
    """Generate all requested outputs for the capstone project."""
    ensure_reports_dir()
    data = load_project_data()

    var_df = calculate_var_cvar(data["nav"], data["schemes"])
    var_df.to_csv(REPORTS_DIR / "var_cvar_report.csv", index=False)

    rolling_df = calculate_rolling_sharpe(data["nav"], data["schemes"])
    rolling_df.to_csv(REPORTS_DIR / "rolling_sharpe.csv", index=False)
    plot_rolling_sharpe(rolling_df, data["cagr"], data["schemes"])

    cohort_df = calculate_investor_cohorts(data["transactions"], data["schemes"])
    cohort_df.to_csv(REPORTS_DIR / "investor_cohort_analysis.csv", index=False)

    sip_df = calculate_sip_continuity(data["transactions"])
    sip_df.to_csv(REPORTS_DIR / "sip_continuity.csv", index=False)

    hhi_df = calculate_hhi(data["portfolio"], data["schemes"])
    hhi_df.to_csv(REPORTS_DIR / "hhi_analysis.csv", index=False)

    insights_md = build_advanced_insights(var_df, hhi_df, cohort_df, sip_df, data["transactions"], data["schemes"])
    (REPORTS_DIR / "advanced_insights.md").write_text(insights_md, encoding="utf-8")

    return {
        "var": REPORTS_DIR / "var_cvar_report.csv",
        "rolling": REPORTS_DIR / "rolling_sharpe.csv",
        "chart": REPORTS_DIR / "rolling_sharpe_chart.png",
        "cohorts": REPORTS_DIR / "investor_cohort_analysis.csv",
        "sip": REPORTS_DIR / "sip_continuity.csv",
        "hhi": REPORTS_DIR / "hhi_analysis.csv",
        "insights": REPORTS_DIR / "advanced_insights.md",
    }


if __name__ == "__main__":
    generate_all_outputs()
    print("Analytics outputs generated successfully.")
