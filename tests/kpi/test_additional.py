import math

import pandas as pd

from src.analytics import cagr, ratios
from src.analytics import cashflow_kpis as cf


def test_interest_coverage_zero_interest():
    ebit = pd.Series([50.0, 10.0])
    interest = pd.Series([0.0, 5.0])
    icr = ratios.interest_coverage_ratio(ebit, interest)
    assert pd.isna(icr.iloc[0])
    assert math.isclose(icr.iloc[1], 2.0)


def test_cfo_quality_zero_net_profit():
    cfo = pd.Series([10.0])
    net = pd.Series([0.0])
    q = cf.cfo_quality_score(cfo, net)
    assert pd.isna(q.iloc[0])


def test_capital_allocation_other_patterns(tmp_path):
    df = pd.DataFrame(
        {
            "company_id": [10, 11, 12],
            "year": [2021, 2021, 2021],
            "cfo": [100.0, 100.0, 50.0],
            "cfi": [-10.0, 5.0, -20.0],
            "cff": [-50.0, -20.0, 10.0],
        }
    )
    out = cf.capital_allocation_patterns(df, output_path=tmp_path / "cap2.csv")
    assert out.loc[out["company_id"] == 10, "pattern_label"].iloc[0] == "Reinvestor"
    assert (
        out.loc[out["company_id"] == 11, "pattern_label"].iloc[0]
        == "Shareholder Returns"
    )


def test_cagr_multi_year_computation():
    # create a time series for company 1 across 6 years
    years = [2015, 2016, 2017, 2018, 2019, 2020]
    vals = [100, 110, 121, 133.1, 146.41, 161.051]
    df = pd.DataFrame({"company_id": [1] * 6, "year": years, "value": vals})
    out3 = cagr.multi_year_cagr(df, years=3)
    assert out3.iloc[0]["flag"] in {"NORMAL", "INSUFFICIENT_DATA"}


def test_cagr_exact_value():
    v, flag = cagr.compute_cagr_flag(100.0, 200.0, 4)
    # CAGR should be approx 18.92%
    assert abs(v - 0.189207) < 1e-6
    assert flag == "NORMAL"


def test_net_debt_computation():
    nd = ratios.net_debt(pd.Series([100.0]), pd.Series([40.0]))
    assert nd.iloc[0] == 60.0


def test_debt_free_and_leverage_labels():
    debt = pd.Series([0.0, 100.0, 200.0])
    equity = pd.Series([50.0, 50.0, 50.0])
    labels = ratios.debt_free_label(debt)
    leverage = ratios.high_leverage_flag(debt, equity)
    assert labels.iloc[0] == "Debt Free"
    assert labels.iloc[1] == "Debt"
    assert leverage.iloc[0] == 0
    assert leverage.iloc[2] == 1


def test_icr_warning_logic():
    ebit = pd.Series([10.0, 4.0, 0.0])
    interest = pd.Series([3.0, 2.5, 0.0])
    warnings = ratios.icr_warning(ebit, interest)
    assert warnings.iloc[0] == "Safe"
    assert warnings.iloc[1] == "Monitor"
    assert warnings.iloc[2] == "Debt Free"


def test_cagr_edge_case_flags():
    decline_val, decline_flag = cagr.compute_cagr_flag(100.0, -50.0, 3)
    turnaround_val, turnaround_flag = cagr.compute_cagr_flag(-50.0, 100.0, 3)
    assert decline_flag == "DECLINE_TO_LOSS"
    assert turnaround_flag == "TURNAROUND"
    assert decline_val is None
    assert turnaround_val is None
