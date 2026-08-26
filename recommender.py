from __future__ import annotations

from pathlib import Path

from advanced_analytics_pipeline import load_project_data, recommend_funds


def main() -> None:
    """CLI entry point to recommend funds based on risk appetite."""
    risk_appetite = input("Enter risk appetite (Low / Moderate / High): ").strip()
    data = load_project_data()
    recommendations = recommend_funds(risk_appetite, data, top_n=3)
    print("\nTop 3 Recommended Funds")
    print(recommendations.to_string(index=False))


if __name__ == "__main__":
    main()
