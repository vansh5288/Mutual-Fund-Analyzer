import math

import pandas as pd

from src.analytics import ratios


def test_net_profit_margin_basic():
    s = pd.Series([100.0, 0.0, 200.0])
    np = pd.Series([10.0, 5.0, -20.0])
    res = ratios.net_profit_margin(s, np)
    assert math.isclose(res.iloc[0], 10.0)
    assert pd.isna(res.iloc[1])
    assert math.isclose(res.iloc[2], -10.0)


def test_operating_profit_margin_and_crosscheck(caplog):
    s = pd.Series([100.0, 200.0])
    op = pd.Series([10.0, 40.0])
    existing = pd.Series([9.0, 39.0])
    res = ratios.operating_profit_margin(op, s, existing_opm=existing)
    assert math.isclose(res.iloc[0], 10.0)
    assert math.isclose(res.iloc[1], 20.0)


def test_return_on_equity_negative_or_zero():
    net = pd.Series([10.0, 20.0, 30.0])
    eq = pd.Series([100.0, 0.0, -50.0])
    res = ratios.return_on_equity(net, eq)
    assert math.isclose(res.iloc[0], 10.0)
    assert pd.isna(res.iloc[1])
    assert pd.isna(res.iloc[2])


def test_roce_and_roa_zero_denoms():
    ebit = pd.Series([10.0, 5.0])
    ce = pd.Series([100.0, 0.0])
    roce = ratios.return_on_capital_employed(ebit, ce)
    assert math.isclose(roce.iloc[0], 10.0)
    assert pd.isna(roce.iloc[1])

    net = pd.Series([5.0, 5.0])
    assets = pd.Series([50.0, 0.0])
    roa = ratios.return_on_assets(net, assets)
    assert math.isclose(roa.iloc[0], 10.0)
    assert pd.isna(roa.iloc[1])


def test_debt_to_equity_and_net_debt():
    debt = pd.Series([0.0, 100.0])
    eq = pd.Series([50.0, 100.0])
    de = ratios.debt_to_equity(debt, eq)
    assert de.iloc[0] == 0.0
    assert math.isclose(de.iloc[1], 1.0)

    cash = pd.Series([10.0, 20.0])
    nd = ratios.net_debt(debt, cash)
    assert math.isclose(nd.iloc[0], -10.0)


def test_asset_turnover():
    sales = pd.Series([100.0, 0.0])
    assets = pd.Series([50.0, 0.0])
    at = ratios.asset_turnover(sales, assets)
    assert math.isclose(at.iloc[0], 2.0)
    assert pd.isna(at.iloc[1])
