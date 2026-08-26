from pathlib import Path

from src.analytics.cashflow_kpis import generate_cashflow_intelligence
from src.nlp.parser import parse_analysis_workbook
from src.nlp.pros_cons_generator import generate_pros_cons
from src.reports.tearsheet import build_tearsheet

ROOT = Path(__file__).resolve().parents[1]


def test_parse_analysis_workbook_creates_structured_rows_and_failures(tmp_path):
    workbook = ROOT / "data" / "processed" / "analysis.xlsx"
    parsed_df, failures_df = parse_analysis_workbook(workbook, output_dir=tmp_path)

    assert not parsed_df.empty
    assert {"company_id", "metric_name", "period", "value_pct", "raw_value"}.issubset(
        parsed_df.columns
    )
    assert "company_id" in failures_df.columns
    assert parsed_df["company_id"].notna().all()


def test_generate_pros_cons_outputs_rule_backed_entries():
    parsed_df, _ = parse_analysis_workbook(
        ROOT / "data" / "processed" / "analysis.xlsx"
    )
    pros_cons_df = generate_pros_cons(parsed_df)

    assert not pros_cons_df.empty
    assert {"company_id", "type", "rule_id", "text", "confidence_pct"}.issubset(
        pros_cons_df.columns
    )
    assert pros_cons_df[pros_cons_df["type"] == "pro"].shape[0] >= 1
    assert pros_cons_df[pros_cons_df["type"] == "con"].shape[0] >= 1


def test_generate_cashflow_intelligence_outputs_files(tmp_path):
    output_df = generate_cashflow_intelligence(output_dir=tmp_path)

    assert not output_df.empty
    assert {
        "company_id",
        "cfo_quality_score",
        "capex_intensity",
        "fcf_conversion",
        "distress_signal",
        "deleveraging_signal",
        "capital_allocation_label",
    }.issubset(output_df.columns)
    assert (tmp_path / "cashflow_intelligence.xlsx").exists()
    assert (tmp_path / "distress_alerts.csv").exists()


def test_build_tearsheet_creates_pdf(tmp_path):
    output_path = build_tearsheet("HDFCBANK", output_dir=tmp_path)

    assert output_path.exists()
    assert output_path.suffix.lower() == ".pdf"
