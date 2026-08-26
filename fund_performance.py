from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS_DIR = ROOT / "reports"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def build_scorecard() -> pd.DataFrame:
    """Create a weighted fund scorecard from the generated performance reports."""
    cagr = pd.read_csv(REPORTS_DIR / "cagr.csv")
    sharpe = pd.read_csv(REPORTS_DIR / "sharpe_ratio.csv")
    sortino = pd.read_csv(REPORTS_DIR / "sortino_ratio.csv")
    alpha = pd.read_csv(REPORTS_DIR / "alpha_beta.csv")
    drawdown = pd.read_csv(REPORTS_DIR / "maximum_drawdown.csv")

    scorecard = (
        cagr.merge(sharpe, on="amfi_code", how="left")
        .merge(sortino, on="amfi_code", how="left")
        .merge(alpha, on="amfi_code", how="left")
        .merge(drawdown, on="amfi_code", how="left")
    )

    scorecard["Score"] = (
        scorecard["CAGR"] * 2
        + scorecard["Sharpe_Ratio"] * 20
        + scorecard["Sortino_Ratio"] * 15
        + scorecard["Alpha"] * 5
        - scorecard["Maximum_Drawdown"].abs()
    )

    scorecard = scorecard.sort_values("Score", ascending=False).reset_index(drop=True)
    scorecard.to_csv(REPORTS_DIR / "fund_scorecard.csv", index=False)
    return scorecard


def main() -> None:
    """Generate the fund scorecard and print the top-ranked funds."""
    scorecard = build_scorecard()
    LOGGER.info("Fund scorecard generated successfully")
    print(scorecard.head().to_string(index=False))


if __name__ == "__main__":
    main()