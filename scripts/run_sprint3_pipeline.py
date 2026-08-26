from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)


def export_screener_output(results: dict, output_path: Path):
    """Export screener results to Excel with conditional formatting."""
    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet

    kpi_columns = [
        "company_id",
        "year",
        "net_profit_margin_pct",
        "operating_profit_margin_pct",
        "return_on_equity_pct",
        "return_on_capital_employed_pct",
        "return_on_assets_pct",
        "debt_to_equity",
        "interest_coverage",
        "net_debt",
        "asset_turnover",
        "free_cash_flow",
        "revenue_cagr_5yr",
        "pat_cagr_5yr",
        "eps_cagr_5yr",
        "capex_intensity",
        "cfo_quality_score",
        "fcf_conversion",
        "composite_quality_score",
        "debt_free_label",
    ]

    for preset_name, df in results.items():
        if df.empty:
            LOGGER.warning("No results for preset '%s', skipping sheet", preset_name)
            continue

        ws = wb.create_sheet(title=preset_name.replace("_", " ").title())

        # Select available KPI columns
        available_cols = [col for col in kpi_columns if col in df.columns]
        export_df = df[available_cols].copy()

        # Write dataframe to sheet
        for r_idx, row in enumerate(
            dataframe_to_rows(export_df, index=False, header=True), 1
        ):
            for c_idx, value in enumerate(row, 1):
                ws.cell(row=r_idx, column=c_idx, value=value)

        # Apply conditional formatting
        if "composite_quality_score" in df.columns:
            for row in range(2, len(df) + 2):
                cell = ws.cell(
                    row=row, column=available_cols.index("composite_quality_score") + 1
                )
                if cell.value:
                    if cell.value >= 75:
                        cell.fill = PatternFill(
                            start_color="90EE90", end_color="90EE90", fill_type="solid"
                        )
                    elif cell.value >= 50:
                        cell.fill = PatternFill(
                            start_color="FFD700", end_color="FFD700", fill_type="solid"
                        )
                    else:
                        cell.fill = PatternFill(
                            start_color="FFB6C1", end_color="FFB6C1", fill_type="solid"
                        )

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # Freeze header row
        ws.freeze_panes = "A2"

        # Format header row
        header_fill = PatternFill(
            start_color="4472C4", end_color="4472C4", fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF")
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        LOGGER.info("Exported preset '%s' with %d rows", preset_name, len(df))

    wb.save(output_path)
    LOGGER.info("Saved screener output to %s", output_path)


def generate_peer_comparison(peer_analytics, output_path: Path):
    """Generate peer comparison Excel with 11 worksheets."""
    import sqlite3

    conn = sqlite3.connect(ROOT / "bluestock_mf.db")

    # Get unique peer groups
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT peer_group_name FROM peer_percentiles ORDER BY peer_group_name"
    )
    peer_groups = [row[0] for row in cursor.fetchall()]

    conn.close()

    wb = Workbook()
    wb.remove(wb.active)

    # Limit to 11 peer groups as per requirement
    peer_groups = peer_groups[:11]

    for peer_group in peer_groups:
        ws = wb.create_sheet(
            title=str(peer_group)[:31]
        )  # Excel sheet name max 31 chars

        # Get peer comparison data
        conn = sqlite3.connect(ROOT / "bluestock_mf.db")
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
        peer_data = pd.read_sql_query(query, conn, params=(year, peer_group))
        conn.close()

        if peer_data.empty:
            continue

        # Write data
        df = peer_data
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                ws.cell(row=r_idx, column=c_idx, value=value)

        # Apply conditional formatting for percentile ranks
        if "avg_percentile" in df.columns:
            for row in range(2, len(df) + 2):
                cell = ws.cell(
                    row=row, column=list(df.columns).index("avg_percentile") + 1
                )
                if cell.value:
                    if cell.value >= 75:
                        cell.fill = PatternFill(
                            start_color="90EE90", end_color="90EE90", fill_type="solid"
                        )
                    elif cell.value >= 25:
                        cell.fill = PatternFill(
                            start_color="FFD700", end_color="FFD700", fill_type="solid"
                        )
                    else:
                        cell.fill = PatternFill(
                            start_color="FFB6C1", end_color="FFB6C1", fill_type="solid"
                        )

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # Freeze header
        ws.freeze_panes = "A2"

        # Format header
        header_fill = PatternFill(
            start_color="4472C4", end_color="4472C4", fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF")
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

    wb.save(output_path)
    LOGGER.info(
        "Saved peer comparison to %s with %d worksheets", output_path, len(peer_groups)
    )


def generate_radar_charts(peer_analytics, output_dir: Path):
    """Generate radar charts for each company."""
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=True)

    # Get unique companies
    conn = sqlite3.connect(ROOT / "bluestock_mf.db")
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT company_id FROM financial_ratios")
    companies = [row[0] for row in cursor.fetchall()]
    conn.close()

    metrics = [
        "ROE",
        "ROCE",
        "NPM",
        "D/E",
        "FCF",
        "PAT CAGR",
        "Revenue CAGR",
        "Composite",
    ]

    for company_id in companies[:50]:  # Limit to 50 for performance
        try:
            # Get company data
            conn = sqlite3.connect(ROOT / "bluestock_mf.db")
            query = """
            SELECT 
                return_on_equity_pct,
                return_on_capital_employed_pct,
                net_profit_margin_pct,
                debt_to_equity,
                free_cash_flow,
                pat_cagr_5yr,
                revenue_cagr_5yr,
                composite_quality_score
            FROM financial_ratios
            WHERE company_id = ? AND year = (SELECT MAX(year) FROM financial_ratios WHERE company_id = ?)
            """
            df = pd.read_sql_query(query, conn, params=(company_id, company_id))
            conn.close()

            if df.empty:
                continue

            values = df.iloc[0].tolist()

            # Normalize values to 0-100 scale
            normalized = []
            for i, val in enumerate(values):
                if val is None or pd.isna(val):
                    normalized.append(0)
                elif i == 3:  # D/E - lower is better
                    normalized.append(max(0, 100 - min(val * 10, 100)))
                else:
                    normalized.append(min(abs(val), 100))

            # Create radar chart
            fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection="polar"))

            angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
            normalized += normalized[:1]
            angles += angles[:1]

            ax.plot(angles, normalized, "o-", linewidth=2, label=company_id)
            ax.fill(angles, normalized, alpha=0.25)

            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(metrics)
            ax.set_ylim(0, 100)
            ax.set_title(f"{company_id} - Radar Chart", size=14, weight="bold")
            ax.grid(True)

            plt.tight_layout()
            plt.savefig(
                output_dir / f"{company_id}_radar.png", dpi=150, bbox_inches="tight"
            )
            plt.close()

        except Exception as e:
            LOGGER.error("Error generating radar chart for %s: %s", company_id, e)

    LOGGER.info("Generated radar charts in %s", output_dir)


def main():
    """Main Sprint 3 pipeline execution."""
    LOGGER.info("Starting Sprint 3 Pipeline")

    # Import modules
    import sys

    sys.path.insert(0, str(ROOT))

    from src.analytics.peer import PeerAnalytics
    from src.screener import ScreenerEngine

    # Initialize engines
    screener = ScreenerEngine()
    peer_analytics = PeerAnalytics()

    # Run all presets
    LOGGER.info("Running preset screeners...")
    preset_results = screener.run_all_presets()

    # Validate presets
    validation_results = {}
    for preset_name in screener.get_all_presets():
        is_valid, message = screener.validate_preset(preset_name)
        validation_results[preset_name] = (is_valid, message)
        LOGGER.info("Preset '%s': %s", preset_name, message)

    # Export screener output
    screener_output_path = OUTPUT / "screener_output.xlsx"
    export_screener_output(preset_results, screener_output_path)

    # Compute and save peer percentiles
    LOGGER.info("Computing peer percentiles...")
    percentiles_df = peer_analytics.compute_peer_percentiles()
    peer_analytics.save_to_sqlite(percentiles_df)

    # Generate peer comparison
    LOGGER.info("Generating peer comparison report...")
    peer_comparison_path = OUTPUT / "peer_comparison.xlsx"
    generate_peer_comparison(peer_analytics, peer_comparison_path)

    # Generate radar charts
    LOGGER.info("Generating radar charts...")
    radar_output_dir = REPORTS / "radar_charts"
    generate_radar_charts(peer_analytics, radar_output_dir)

    LOGGER.info("Sprint 3 Pipeline completed successfully")


if __name__ == "__main__":
    main()
