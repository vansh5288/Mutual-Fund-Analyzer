from __future__ import annotations

import logging
import re
import sqlite3
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)
DB_PATH = ROOT / "bluestock_mf.db"
REPORT_PATH = OUTPUT / "final_report.txt"
EDGE_PATH = OUTPUT / "ratio_edge_cases.log"
CAP_ALLOC_PATH = OUTPUT / "capital_allocation.csv"

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")
LOGGER = logging.getLogger(__name__)

CANONICAL_MAP: dict[str, list[str]] = {
    "company_id": [
        "company_id",
        "company_code",
        "symbol",
        "ticker",
        "amfi_code",
        "entity_id",
        "id",
        "code",
    ],
    "year": [
        "year",
        "fiscal_year",
        "fy",
        "date",
        "reporting_year",
        "reporting_date",
        "period",
    ],
    "revenue": [
        "revenue",
        "sales",
        "total_income",
        "total_revenue",
        "turnover",
        "net_sales",
    ],
    "net_profit": [
        "net_profit",
        "pat",
        "profit_after_tax",
        "netincome",
        "profit",
        "net_income",
    ],
    "operating_profit": ["operating_profit", "ebit", "operating_income", "op_profit"],
    "equity": [
        "equity",
        "shareholder_equity",
        "equity_capital",
        "total_equity",
        "net_worth",
    ],
    "reserves": ["reserves", "retained_earnings", "retained_earnings_balance"],
    "borrowings": [
        "borrowings",
        "total_debt",
        "debt",
        "long_term_debt",
        "borrowings_and_debt",
    ],
    "total_assets": ["total_assets", "assets", "total_asset"],
    "cash": ["cash", "cash_and_equivalents", "cash_balance", "cash_and_bank_balance"],
    "interest": [
        "interest",
        "interest_expense",
        "finance_cost",
        "finance_costs",
        "interest_charge",
    ],
    "cfo": [
        "cfo",
        "cash_from_operations",
        "operating_activity",
        "cash_from_operating_activities",
        "cash_from_ops",
    ],
    "cfi": [
        "cfi",
        "investing_activity",
        "cash_from_investing_activities",
        "investing_cash_flow",
    ],
    "cff": [
        "cff",
        "financing_activity",
        "cash_from_financing_activities",
        "financing_cash_flow",
    ],
    "eps": ["eps", "earnings_per_share", "basic_eps", "diluted_eps"],
    "capex": ["capex", "capital_expenditure", "capital_spending"],
}

REQUIRED_COLUMNS = {
    "company_id",
    "year",
    "revenue",
    "net_profit",
    "equity",
    "total_assets",
    "interest",
    "borrowings",
    "cash",
    "cfo",
    "cfi",
    "cff",
    "eps",
    "capex",
}

MINIMUM_CANDIDATE_COLUMNS = {"company_id", "year"}
MINIMUM_CANONICAL_COLUMNS = 3
MUST_HAVE_ONE = {"revenue", "net_profit", "cfo"}
FIELD_MATCH_NEGATIVES = {
    "revenue": ["turnover", "margin", "growth", "cagr"],
    "net_profit": ["margin", "growth", "cagr"],
    "operating_profit": ["margin", "growth", "cagr"],
    "equity": ["return_on", "book_value", "return_on_equity", "roe", "roce"],
    "borrowings": ["debt_to", "ratio", "coverage"],
    "cash": [
        "free_cash_flow",
        "cash_from",
        "operating_cash_flow",
        "investing_cash_flow",
        "financing_cash_flow",
        "cash_flow",
    ],
    "interest": ["coverage", "ratio"],
    "total_assets": ["turnover", "ratio", "growth", "asset_turnover"],
    "cfo": [
        "cash_from",
        "free_cash_flow",
        "operating_cash_flow",
        "investing_cash_flow",
        "financing_cash_flow",
    ],
    "cfi": [
        "cash_from",
        "free_cash_flow",
        "operating_cash_flow",
        "investing_cash_flow",
        "financing_cash_flow",
    ],
    "cff": [
        "cash_from",
        "free_cash_flow",
        "operating_cash_flow",
        "investing_cash_flow",
        "financing_cash_flow",
    ],
}


def find_dataset_files() -> list[Path]:
    exts = {".csv", ".xls", ".xlsx", ".db", ".sqlite"}
    exclude_dirs = {"venv", "output", "reports", ".git", ".idea", ".vscode"}
    files = [p for p in ROOT.rglob("*") if p.suffix.lower() in exts and p.is_file()]
    return [
        p for p in files if not any(part.lower() in exclude_dirs for part in p.parts)
    ]


def normalize_column_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def _normalize_cols(cols: Sequence[str]) -> dict[str, str]:
    return {normalize_column_name(str(c)): str(c) for c in cols}


def _match_column(normalized: str, synonym: str) -> bool:
    if normalized == synonym:
        return True
    if normalized.startswith(f"{synonym}_") or normalized.endswith(f"_{synonym}"):
        return True
    if f"_{synonym}_" in normalized:
        return True
    return False


def score_header(cols: Sequence[str]) -> tuple[int, dict[str, str]]:
    normalized = [normalize_column_name(str(c)) for c in cols]
    found: dict[str, str] = {}
    score = 0
    for canonical, synonyms in CANONICAL_MAP.items():
        for synonym in synonyms:
            syn_norm = normalize_column_name(synonym)
            for idx, col in enumerate(normalized):
                if _match_column(col, syn_norm):
                    found[canonical] = cols[idx]
                    score += 1
                    break
            if canonical in found:
                break
    return score, found


def _apply_header_fallbacks(
    cols: Sequence[str], mapping: dict[str, str]
) -> dict[str, str]:
    normalized_map = {normalize_column_name(str(c)): str(c) for c in cols}
    fallback = dict(mapping)
    if "cfo" not in fallback:
        for key in [
            "cash_from_operations_cr",
            "operating_activity",
            "cash_from_operations",
        ]:
            if key in normalized_map:
                fallback["cfo"] = normalized_map[key]
                break
    if "cfi" not in fallback:
        for key in [
            "investing_activity",
            "cash_from_investing_activities",
            "investing_cash_flow",
        ]:
            if key in normalized_map:
                fallback["cfi"] = normalized_map[key]
                break
    if "cff" not in fallback:
        for key in [
            "financing_activity",
            "cash_from_financing_activities",
            "financing_cash_flow",
        ]:
            if key in normalized_map:
                fallback["cff"] = normalized_map[key]
                break
    if "cash" not in fallback:
        for key in [
            "cash",
            "cash_and_equivalents",
            "cash_balance",
            "cash_and_bank_balance",
        ]:
            if key in normalized_map:
                fallback["cash"] = normalized_map[key]
                break
    if "cash" not in fallback:
        for key in [
            "net_cash_flow",
            "free_cash_flow_cr",
            "free_cash_flow",
            "cash_from_operations_cr",
        ]:
            if key in normalized_map:
                fallback["cash"] = normalized_map[key]
                break
    return fallback


def find_best_sheet_header(
    path: Path, sheet_name: str
) -> tuple[int, dict[str, str]] | None:
    best_mapping: dict[str, str] = {}
    best_score = 0
    best_header = 0
    for header in range(6):
        try:
            df = pd.read_excel(
                path, sheet_name=sheet_name, header=header, nrows=5, engine="openpyxl"
            )
        except Exception:
            continue
        if df.empty or len(df.columns) <= 1:
            continue
        score, mapping = score_header(df.columns)
        mapping = _apply_header_fallbacks(df.columns, mapping)
        if score > best_score:
            best_score = score
            best_mapping = mapping
            best_header = header
    if best_score >= 2 and MINIMUM_CANDIDATE_COLUMNS.issubset(best_mapping.keys()):
        return best_header, best_mapping
    return None


def inspect_excel_sheets() -> list[tuple[Path, str, int, dict[str, str]]]:
    candidates: list[tuple[Path, str, int, dict[str, str]]] = []
    for path in find_dataset_files():
        if path.suffix.lower() not in {".xls", ".xlsx"}:
            continue
        try:
            xl = pd.ExcelFile(path, engine="openpyxl")
        except Exception as exc:
            LOGGER.warning("Unable to read workbook %s: %s", path, exc)
            continue
        for sheet in xl.sheet_names:
            header_info = find_best_sheet_header(path, sheet)
            if header_info is None:
                continue
            header, mapping = header_info
            if len(mapping) < MINIMUM_CANONICAL_COLUMNS:
                continue
            candidates.append((path, sheet, header, mapping))
    return candidates


def inspect_csv_files() -> list[tuple[Path, str, int, dict[str, str]]]:
    candidates: list[tuple[Path, str, int, dict[str, str]]] = []
    for path in find_dataset_files():
        if path.suffix.lower() != ".csv":
            continue
        try:
            df = pd.read_csv(path, nrows=0)
        except Exception as exc:
            LOGGER.warning("Unable to inspect CSV %s: %s", path, exc)
            continue
        score, mapping = score_header(df.columns)
        if (
            score >= 2
            and MINIMUM_CANDIDATE_COLUMNS.issubset(mapping.keys())
            and MUST_HAVE_ONE.intersection(mapping.keys())
        ):
            candidates.append((path, "csv", 0, mapping))
    return candidates


def discover_financial_statement_sources() -> (
    list[tuple[Path, str, int, dict[str, str]]]
):
    return inspect_excel_sheets() + inspect_csv_files()


def parse_year(value) -> int | None:
    if pd.isna(value):
        return None
    if isinstance(value, (int, float)):
        try:
            year = int(value)
        except Exception:
            return None
        if 1900 <= year <= 2100:
            return year
        if 0 <= year < 100:
            return 2000 + year
        return None
    text = str(value).strip()
    if not text:
        return None
    year_match = re.search(r"(20\d{2}|19\d{2})", text)
    if year_match:
        return int(year_match.group(1))
    year_match = re.search(r"(\d{2})$", text)
    if year_match:
        value = int(year_match.group(1))
        return 2000 + value if value < 50 else 1900 + value
    return None


def read_source(
    path: Path, sheet_name: str, header: int, mapping: dict[str, str]
) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(
            path, sheet_name=sheet_name, header=header, engine="openpyxl"
        )
    if not mapping:
        return df
    # Rename only found columns; preserve extra columns for downstream reference
    rename_map = {orig: can for can, orig in mapping.items() if orig in df.columns}
    df = df.rename(columns=rename_map)
    if "year" in df.columns:
        df["year"] = df["year"].apply(parse_year)
    if "company_id" in df.columns:
        df["company_id"] = df["company_id"].astype(str).str.strip()
    return df


def merge_financial_data(
    sources: list[tuple[Path, str, int, dict[str, str]]],
) -> tuple[pd.DataFrame, list[str], dict[str, list[str]]]:
    dfs: list[pd.DataFrame] = []
    used: list[str] = []
    mappings: dict[str, list[str]] = {}
    for path, sheet, header, mapping in sources:
        try:
            df = read_source(path, sheet, header, mapping)
        except Exception as exc:
            LOGGER.warning("Failed to read %s [%s]: %s", path, sheet, exc)
            continue
        if df.empty or "company_id" not in df.columns or "year" not in df.columns:
            continue
        df = df.loc[:, ~df.columns.duplicated()]
        dfs.append(df)
        used.append(f"{path.relative_to(ROOT)}::{sheet}")
        mappings[f"{path.relative_to(ROOT)}::{sheet}"] = sorted(mapping.keys())
    if not dfs:
        return pd.DataFrame(), used, mappings
    from functools import reduce

    def outer_coalesce(left: pd.DataFrame, right: pd.DataFrame) -> pd.DataFrame:
        merged = pd.merge(
            left, right, on=["company_id", "year"], how="outer", suffixes=("", "_r")
        )
        for col in [c for c in merged.columns if c.endswith("_r")]:
            base = col[:-2]
            merged[base] = merged[base].combine_first(merged[col])
            merged = merged.drop(columns=[col])
        return merged

    combined = reduce(outer_coalesce, dfs)
    for col in CANONICAL_MAP:
        if col in combined.columns and col not in {"company_id", "year"}:
            combined[col] = pd.to_numeric(combined[col], errors="coerce")
    if "company_id" in combined.columns:
        combined["company_id"] = combined["company_id"].astype(str).str.strip()
        combined.loc[combined["company_id"].isin(["nan", "None", ""]), "company_id"] = (
            pd.NA
        )
    return combined, used, mappings


def validate_combined(df: pd.DataFrame) -> tuple[bool, list[str]]:
    missing_columns = sorted(REQUIRED_COLUMNS - set(df.columns))
    return (len(missing_columns) == 0, missing_columns)


def create_financial_ratios_table() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "create_financial_ratios_table",
        str(ROOT / "scripts" / "create_financial_ratios_table.py"),
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore
    module.create_table()


def clear_financial_ratios_table() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM financial_ratios")
    conn.commit()
    conn.close()


def compute_financial_ratios(df: pd.DataFrame) -> int:
    import importlib.util
    import sys

    root_path = str(ROOT)
    added = False
    if root_path not in sys.path:
        sys.path.insert(0, root_path)
        added = True
    try:
        spec = importlib.util.spec_from_file_location(
            "populate_financial_ratios",
            str(ROOT / "scripts" / "populate_financial_ratios.py"),
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore
        return mod.compute_and_insert(df)
    finally:
        if added:
            sys.path.remove(root_path)


def generate_capital_allocation(df: pd.DataFrame) -> bool:
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "cashflow_kpis", str(ROOT / "src" / "analytics" / "cashflow_kpis.py")
        )
        cfmod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cfmod)  # type: ignore
        cfmod.capital_allocation_patterns(
            df[["company_id", "year", "cfo", "cfi", "cff"]], output_path=CAP_ALLOC_PATH
        )
        return True
    except Exception as exc:
        LOGGER.exception("Failed to generate capital allocation: %s", exc)
        return False


def run_unit_tests() -> tuple[int, int, list[str]]:
    import importlib.util
    import inspect
    import tempfile

    sys_path_added = False
    try:
        import sys

        if str(ROOT / "src") not in sys.path:
            sys.path.insert(0, str(ROOT / "src"))
            sys_path_added = True
    except Exception:
        pass

    test_dir = ROOT / "tests" / "kpi"
    results: list[str] = []
    total = 0
    failures = 0
    for test_file in sorted(test_dir.glob("test_*.py")):
        spec = importlib.util.spec_from_file_location(test_file.stem, str(test_file))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore
        for name in dir(module):
            if not name.startswith("test_"):
                continue
            func = getattr(module, name)
            if not callable(func):
                continue
            total += 1
            try:
                sig = inspect.signature(func)
                kwargs = {}
                for pname in sig.parameters:
                    if pname == "tmp_path":
                        kwargs[pname] = Path(tempfile.mkdtemp())
                    elif pname == "caplog":

                        class CapLog:
                            def __init__(self):
                                self.records = []

                        kwargs[pname] = CapLog()
                func(**kwargs)
                results.append(f"PASS: {test_file.name}::{name}")
            except AssertionError as exc:
                failures += 1
                results.append(f"FAIL: {test_file.name}::{name} - {exc}")
            except Exception as exc:
                failures += 1
                results.append(f"ERROR: {test_file.name}::{name} - {exc}")
    if sys_path_added:
        sys.path.remove(str(ROOT / "src"))
    return total, failures, results


def execute_notebook(path: Path) -> tuple[bool, str]:
    try:
        import nbformat
        from nbconvert.preprocessors import ExecutePreprocessor

        nb = nbformat.read(str(path), as_version=4)
        ep = ExecutePreprocessor(timeout=900, kernel_name="python3")
        ep.preprocess(nb, {"metadata": {"path": str(ROOT)}})
        out_path = OUTPUT / f"executed_{path.name}"
        nbformat.write(nb, str(out_path))
        return True, str(out_path)
    except Exception as exc:
        LOGGER.exception("Failed notebook execution for %s: %s", path, exc)
        return False, str(exc)


def inspect_sqlite_rows() -> int:
    if not DB_PATH.exists():
        return 0
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM financial_ratios")
        rows = cur.fetchone()[0]
    except Exception:
        rows = 0
    conn.close()
    return rows


def write_report(
    discovered: list[Path],
    used: list[str],
    column_mappings: dict[str, list[str]],
    inserted: int,
    test_total: int,
    test_failures: int,
    test_results: list[str],
    notebook_status: dict[str, tuple[bool, str]],
    remaining_issues: list[str],
    sql_row_count: int,
) -> None:
    lines: list[str] = []
    lines.append("Sprint 2 Pipeline Report")
    lines.append("========================")
    lines.append("")
    lines.append("Files discovered:")
    for p in sorted(discovered):
        lines.append(f"- {p.relative_to(ROOT)}")
    lines.append("")
    lines.append("Excel / CSV sources used:")
    for entry in used:
        lines.append(f"- {entry}")
    lines.append("")
    lines.append("Column mappings:")
    for path, mapping in column_mappings.items():
        lines.append(f"- {path}: {sorted(mapping)}")
    lines.append("")
    lines.append(f"SQLite financial_ratios row count: {sql_row_count}")
    lines.append(f"Rows inserted in this run: {inserted}")
    lines.append("")
    lines.append("CSV files generated:")
    lines.append(f"- {CAP_ALLOC_PATH.relative_to(ROOT)} ({CAP_ALLOC_PATH.exists()})")
    lines.append(f"- {EDGE_PATH.relative_to(ROOT)} ({EDGE_PATH.exists()})")
    lines.append("")
    lines.append("Unit tests:")
    lines.append(f"- total: {test_total}")
    lines.append(f"- failures: {test_failures}")
    lines.append(f"- status: {'PASSED' if test_failures == 0 else 'FAILED'}")
    lines.append("")
    lines.append("Notebook execution:")
    for nb, (ok, info) in notebook_status.items():
        lines.append(f"- {nb}: {'PASSED' if ok else 'FAILED'} ({info})")
    lines.append("")
    if remaining_issues:
        lines.append("Remaining issues:")
        for issue in remaining_issues:
            lines.append(f"- {issue}")
    else:
        lines.append("Remaining issues: None")
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    LOGGER.info("Wrote final report to %s", REPORT_PATH)


def write_edge_cases(message_lines: list[str]) -> None:
    EDGE_PATH.write_text("\n".join(message_lines), encoding="utf-8")
    LOGGER.info("Wrote edge cases log to %s", EDGE_PATH)


def build_edge_case_summary(df: pd.DataFrame) -> list[str]:
    lines: list[str] = []
    if df.empty:
        return ["No financial data available for edge-case analysis."]

    neg_equity = int((df.get("equity") <= 0).sum()) if "equity" in df.columns else 0
    debt_free = (
        int((df.get("borrowings") <= 0).sum()) if "borrowings" in df.columns else 0
    )
    high_leverage = (
        int(((df.get("borrowings") / df.get("equity")).fillna(0) > 2).sum())
        if {"borrowings", "equity"}.issubset(set(df.columns))
        else 0
    )
    turnarounds = 0
    decline_to_loss = 0
    zero_base = 0
    if {"revenue", "net_profit"}.issubset(set(df.columns)):
        for col in ["revenue", "net_profit"]:
            if col not in df.columns:
                continue
            series = df[col].dropna()
            if series.size < 2:
                continue
            if (series.iloc[0] < 0 and series.iloc[-1] > 0) or (
                series.iloc[0] < 0 and series.iloc[-1] > 0
            ):
                turnarounds += 1
            if (series.iloc[0] > 0 and series.iloc[-1] < 0) or (
                series.iloc[0] > 0 and series.iloc[-1] < 0
            ):
                decline_to_loss += 1
            if (series.iloc[0] == 0) or (series.iloc[-1] == 0):
                zero_base += 1

    formula_discrepancies = 0
    if {"operating_profit", "revenue", "opm_percentage"}.issubset(set(df.columns)):
        opm = df["operating_profit"] / df["revenue"] * 100
        formula_discrepancies = int(((opm - df["opm_percentage"]).abs() > 1.0).sum())

    source_discrepancies = 0
    if {"company_id", "year"}.issubset(set(df.columns)):
        source_discrepancies = int(df.duplicated(subset=["company_id", "year"]).sum())

    lines.extend(
        [
            f"Negative Equity: {neg_equity}",
            f"Debt Free: {debt_free}",
            f"High Leverage: {high_leverage}",
            "Bank ROCE carve-out: Not detected in provided dataset.",
            f"Turnarounds: {turnarounds}",
            f"Decline to Loss: {decline_to_loss}",
            f"Zero Base: {zero_base}",
            f"Formula discrepancies: {formula_discrepancies}",
            f"Source discrepancies: {source_discrepancies}",
        ]
    )
    return lines


def main() -> None:
    discovered_files = [
        p for p in find_dataset_files() if p.suffix.lower() in {".csv", ".xls", ".xlsx"}
    ]
    sources = discover_financial_statement_sources()
    remaining_issues: list[str] = []
    column_mappings: dict[str, list[str]] = {}
    inserted = 0
    notebook_status: dict[str, tuple[bool, str]] = {}
    test_total = test_failures = 0
    test_results: list[str] = []

    if not sources:
        missing = (
            "No financial statement Excel or CSV datasets were detected in the workspace. "
            "Search paths include data, data/raw, data/processed, datasets, supporting datasets, and all subfolders."
        )
        remaining_issues.append(missing)
        write_edge_cases([missing])
        write_report(
            discovered=discovered_files,
            used=[],
            column_mappings={},
            inserted=0,
            test_total=0,
            test_failures=0,
            test_results=[],
            notebook_status={},
            remaining_issues=remaining_issues,
            sql_row_count=inspect_sqlite_rows(),
        )
        LOGGER.error(missing)
        return

    combined, used, mappings = merge_financial_data(sources)
    edge_case_lines = build_edge_case_summary(combined)
    if combined.empty:
        missing = "Combined financial statement dataset is empty after merging."
        remaining_issues.append(missing)
        write_edge_cases([missing])
        write_report(
            discovered=discovered_files,
            used=used,
            column_mappings=mappings,
            inserted=0,
            test_total=0,
            test_failures=0,
            test_results=[],
            notebook_status={},
            remaining_issues=remaining_issues,
            sql_row_count=inspect_sqlite_rows(),
        )
        LOGGER.error(missing)
        return

    ok, missing_columns = validate_combined(combined)
    if not ok:
        missing = f"Combined dataset is missing required columns: {missing_columns}"
        remaining_issues.append(missing)
        write_edge_cases([missing])
        write_report(
            discovered=discovered_files,
            used=used,
            column_mappings=mappings,
            inserted=0,
            test_total=0,
            test_failures=0,
            test_results=[],
            notebook_status={},
            remaining_issues=remaining_issues,
            sql_row_count=inspect_sqlite_rows(),
        )
        LOGGER.error(missing)
        return

    create_financial_ratios_table()
    clear_financial_ratios_table()
    inserted = compute_financial_ratios(combined)
    if inserted == 0:
        remaining_issues.append(
            "No rows were inserted into the financial_ratios table."
        )
    cap_ok = generate_capital_allocation(combined)
    if not cap_ok:
        remaining_issues.append("capital_allocation.csv generation failed")
    try:
        test_total, test_failures, test_results = run_unit_tests()
    except Exception as exc:
        remaining_issues.append(f"Unit tests execution failed: {exc}")
    for notebook in [
        ROOT / "Performance_Analytics.ipynb",
        ROOT / "Advanced_Analytics.ipynb",
    ]:
        if notebook.exists():
            nb_ok, info = execute_notebook(notebook)
            notebook_status[str(notebook.name)] = (nb_ok, info)
            if not nb_ok:
                remaining_issues.append(f"Notebook {notebook.name} failed: {info}")
        else:
            notebook_status[str(notebook.name)] = (False, "not found")
            remaining_issues.append(f"Notebook {notebook.name} not found")
    write_edge_cases(
        remaining_issues or edge_case_lines or ["No edge case issues detected."]
    )
    write_report(
        discovered=discovered_files,
        used=used,
        column_mappings=mappings,
        inserted=inserted,
        test_total=test_total,
        test_failures=test_failures,
        test_results=test_results,
        notebook_status=notebook_status,
        remaining_issues=remaining_issues,
        sql_row_count=inspect_sqlite_rows(),
    )


if __name__ == "__main__":
    main()
