from __future__ import annotations

import logging
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
LOGGER = logging.getLogger(__name__)

# Canonical column synonyms
CANONICAL_MAP: dict[str, list[str]] = {
    "company_id": ["company_id", "amfi_code", "company", "entity_id", "id", "code"],
    "year": ["year", "fiscal_year", "fy", "date", "reporting_year"],
    "revenue": ["revenue", "sales", "total_revenue", "net_sales"],
    "net_profit": ["net_profit", "pat", "profit_after_tax", "netincome", "profit"],
    "operating_profit": ["operating_profit", "ebit", "operating_income", "op_profit"],
    "equity": ["equity", "shareholder_equity", "total_equity", "shareholders_equity"],
    "reserves": ["reserves", "retained_earnings"],
    "borrowings": ["borrowings", "total_debt", "debt", "long_term_debt"],
    "total_assets": ["total_assets", "assets", "gross_assets"],
    "cash": ["cash", "cash_and_equivalents", "cash_balance"],
    "cfo": [
        "cfo",
        "cash_from_operations",
        "cash_from_operating_activities",
        "operating_cash_flow",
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


def match_columns(cols: list[str]) -> dict[str, str]:
    cols_lc = [c.lower() for c in cols]
    found: dict[str, str] = {}
    for can, synonyms in CANONICAL_MAP.items():
        for s in synonyms:
            if s.lower() in cols_lc:
                found[can] = cols[cols_lc.index(s.lower())]
                break
    return found


def discover_financial_files() -> list[tuple[Path, dict[str, str]]]:
    files = (
        list(ROOT.rglob("*.csv"))
        + list(ROOT.rglob("*.xls"))
        + list(ROOT.rglob("*.xlsx"))
    )
    candidates: list[tuple[Path, dict[str, str]]] = []
    for p in files:
        try:
            if p.suffix.lower() == ".csv":
                df = pd.read_csv(p, nrows=0)
            else:
                df = pd.read_excel(p, nrows=0)
            cols = list(df.columns)
            found = match_columns(cols)
            if (
                "company_id" in found
                and "year" in found
                and ("revenue" in found or "net_profit" in found or "cfo" in found)
            ):
                candidates.append((p, found))
        except Exception:
            continue
    return candidates


def normalize_and_merge(
    paths_and_maps: list[tuple[Path, dict[str, str]]],
) -> pd.DataFrame:
    dfs: list[pd.DataFrame] = []
    for p, found in paths_and_maps:
        try:
            if p.suffix.lower() == ".csv":
                df = pd.read_csv(p)
            else:
                df = pd.read_excel(p)
        except Exception:
            LOGGER.exception("Failed to read %s", p)
            continue
        rename_map = {orig: can for can, orig in found.items()}
        df = df.rename(columns=rename_map)
        if "company_id" in df.columns and "year" in df.columns:
            dfs.append(df)

    if not dfs:
        return pd.DataFrame()

    from functools import reduce

    def coalesce_merge(left: pd.DataFrame, right: pd.DataFrame) -> pd.DataFrame:
        merged = pd.merge(
            left, right, on=["company_id", "year"], how="outer", suffixes=("", "_r")
        )
        for c in list(merged.columns):
            if c.endswith("_r"):
                base = c[:-2]
                if base in merged.columns:
                    merged[base] = merged[base].combine_first(merged[c])
                else:
                    merged[base] = merged[c]
                merged = merged.drop(columns=[c])
        return merged

    combined = reduce(coalesce_merge, dfs)
    # coerce numeric columns
    for col in CANONICAL_MAP:
        if col in combined.columns:
            combined[col] = pd.to_numeric(combined[col], errors="coerce")
    return combined


def run_pipeline_on_combined(df: pd.DataFrame) -> None:
    # import populate module and run
    try:
        import importlib.util

        mod_path = ROOT / "scripts" / "populate_financial_ratios.py"
        spec = importlib.util.spec_from_file_location(
            "populate_financial_ratios", str(mod_path)
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        inserted = mod.compute_and_insert(df)
        LOGGER.info("Inserted %d rows into financial_ratios", inserted)

        # write capital allocation if CFO/CFI/CFF present
        if set(["cfo", "cfi", "cff"]).issubset(df.columns):
            cfmod_path = ROOT / "src" / "analytics" / "cashflow_kpis.py"
            spec2 = importlib.util.spec_from_file_location("cfmod", str(cfmod_path))
            cfmod = importlib.util.module_from_spec(spec2)
            spec2.loader.exec_module(cfmod)
            cfmod.capital_allocation_patterns(
                df[["company_id", "year", "cfo", "cfi", "cff"]]
            )
        else:
            LOGGER.info("CF columns missing; skipping capital allocation generation")

        # run unit tests
        import runpy

        try:
            runpy.run_path(
                str(ROOT / "scripts" / "run_unit_tests.py"), run_name="__main__"
            )
        except SystemExit as e:
            LOGGER.info("Unit tests runner exited: %s", e)

        # try to execute notebooks
        try:
            import nbformat
            from nbconvert.preprocessors import ExecutePreprocessor

            nb_paths = [
                ROOT / "Performance_Analytics.ipynb",
                ROOT / "Advanced_Analytics.ipynb",
            ]
            for nbp in nb_paths:
                if nbp.exists():
                    nb = nbformat.read(str(nbp), as_version=4)
                    ep = ExecutePreprocessor(timeout=600, kernel_name="python3")
                    ep.preprocess(nb, {"metadata": {"path": str(ROOT)}})
                    out_nb = OUTPUT / ("executed_" + nbp.name)
                    nbformat.write(nb, str(out_nb))
                    LOGGER.info("Executed notebook wrote to %s", out_nb)
                else:
                    LOGGER.info("Notebook not found: %s", nbp)
        except Exception:
            LOGGER.exception("Notebook execution failed")

    except Exception:
        LOGGER.exception("Pipeline execution failed")


def monitor_loop(poll_seconds: int = 20) -> None:
    LOGGER.info("Starting watch loop, polling every %d seconds", poll_seconds)
    while True:
        try:
            candidates = discover_financial_files()
            if candidates:
                LOGGER.info("Detected %d financial-statement file(s)", len(candidates))
                for p, found in candidates:
                    LOGGER.info(
                        " - %s -> mapped columns: %s", p.relative_to(ROOT), found
                    )
                combined = normalize_and_merge(candidates)
                if combined.empty:
                    LOGGER.warning("No usable rows after merge; will continue watching")
                else:
                    LOGGER.info("Combined dataframe shape %s", combined.shape)
                    run_pipeline_on_combined(combined)
                    LOGGER.info("Pipeline run complete; exiting watch loop")
                    return
            else:
                LOGGER.debug("No financial files yet")
        except Exception:
            LOGGER.exception("Error in watch loop")
        time.sleep(poll_seconds)


if __name__ == "__main__":
    monitor_loop()
