import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.momentum import add_momentum_indicators


def test_add_momentum_indicators_calculates_roc_and_up_day_ratios():
    dates = pd.date_range("2020-01-01", periods=80, freq="B")
    close = pd.Series(range(100, 180), index=dates, dtype="float64")
    prices = pd.DataFrame({"adj_close": close}, index=dates)

    result = add_momentum_indicators(prices)

    assert round(result.loc[dates[-1], "roc20"], 6) == round((179 / 159) - 1, 6)
    assert round(result.loc[dates[-1], "roc60"], 6) == round((179 / 119) - 1, 6)
    assert result.loc[dates[-1], "up_day_ratio_20"] == 1.0
    assert result.loc[dates[-1], "up_day_ratio_60"] == 1.0
    assert 0.9 < result.loc[dates[-1], "long_term_up_day_ratio"] <= 1.0


def test_add_momentum_indicators_rsi_stays_between_zero_and_100_after_warmup():
    dates = pd.date_range("2020-01-01", periods=80, freq="B")
    close = pd.Series([100, 101, 100, 102, 101, 103, 104, 103] * 10, index=dates, dtype="float64")
    prices = pd.DataFrame({"adj_close": close}, index=dates)

    result = add_momentum_indicators(prices)

    warm = result["rsi14"].dropna()
    assert ((warm >= 0) & (warm <= 100)).all()
