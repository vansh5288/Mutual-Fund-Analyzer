import pandas as pd

from src.analytics import cashflow_kpis as cf


def test_free_cash_flow_and_conversion():
    cfo = pd.Series([100.0, 50.0])
    cfi = pd.Series([-30.0, -20.0])
    net = pd.Series([60.0, 30.0])
    fcf = cf.free_cash_flow(cfo, cfi)
    assert fcf.iloc[0] == 70.0
    conv = cf.fcf_conversion(fcf, net)
    assert conv.iloc[0] == 70.0 / 60.0


def test_cfo_quality_and_capex_intensity():
    cfo = pd.Series([100.0, 0.0])
    net = pd.Series([50.0, 0.0])
    capex = pd.Series([10.0, 5.0])
    sales = pd.Series([200.0, 0.0])
    q = cf.cfo_quality_score(cfo, net)
    assert q.iloc[0] == 2.0
    assert pd.isna(q.iloc[1])
    ci = cf.capex_intensity(capex, sales)
    assert ci.iloc[0] == 10.0 / 200.0
    assert pd.isna(ci.iloc[1])


def test_capital_allocation_patterns_output(tmp_path):
    df = pd.DataFrame(
        {
            "company_id": [1, 2, 3, 4],
            "year": [2020, 2020, 2020, 2020],
            "cfo": [100.0, 100.0, -50.0, -10.0],
            "cfi": [-50.0, -10.0, 20.0, 5.0],
            "cff": [-20.0, -30.0, 10.0, 20.0],
        }
    )
    out = cf.capital_allocation_patterns(df, output_path=tmp_path / "cap_alloc.csv")
    assert out.shape[0] == 4
    assert "pattern_label" in out.columns
    # specific pattern checks
    assert out.loc[out["company_id"] == 1, "pattern_label"].iloc[0] == "Reinvestor"
    assert (
        out.loc[out["company_id"] == 3, "pattern_label"].iloc[0] == "Liquidating Assets"
    )
