import pandas as pd

from src.analytics import cagr


def test_compute_cagr_normal_positive_to_positive():
    val, flag = cagr.compute_cagr_flag(100.0, 200.0, 4)
    assert flag == "NORMAL"
    assert pytest_approx(val, 0.189)  # ~18.9% CAGR


def pytest_approx(value, expected, tol=1e-3):
    return abs(value - expected) < tol


def test_compute_cagr_turnaround():
    _val, flag = cagr.compute_cagr_flag(-50.0, 100.0, 5)
    assert flag == "TURNAROUND"


def test_compute_cagr_zero_base():
    val, flag = cagr.compute_cagr_flag(0.0, 100.0, 3)
    assert flag == "ZERO_BASE"
    assert val is None


def test_multi_year_cagr_insufficient():
    df = pd.DataFrame(
        {"company_id": [1, 1], "year": [2019, 2020], "value": [100.0, 110.0]}
    )
    out = cagr.multi_year_cagr(df, years=3)
    assert out.iloc[0]["flag"] == "INSUFFICIENT_DATA"


def test_both_negative_flag():
    _val, flag = cagr.compute_cagr_flag(-100.0, -50.0, 2)
    assert flag == "BOTH_NEGATIVE"
