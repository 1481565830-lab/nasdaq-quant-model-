import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.cycle import add_cycle_indicators


def test_add_cycle_indicators_labels_breakout_and_overextension_features():
    dates = pd.date_range("2020-01-01", periods=260, freq="B")
    close = pd.Series(range(100, 360), index=dates, dtype="float64")
    prices = pd.DataFrame({"adj_close": close}, index=dates)

    result = add_cycle_indicators(prices)

    last = result.iloc[-1]
    assert last["days_since_60d_low"] == 59
    assert bool(last["new_60d_high"]) is True
    assert last["cycle_return_60d"] > 0
