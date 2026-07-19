import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.trend import add_trend_indicators


def test_add_trend_indicators_calculates_moving_averages_and_alignment():
    dates = pd.date_range("2020-01-01", periods=220, freq="B")
    prices = pd.DataFrame(
        {
            "adj_close": range(1, 221),
            "open": range(1, 221),
            "high": range(2, 222),
            "low": range(0, 220),
            "close": range(1, 221),
            "volume": 1000,
        },
        index=dates,
    )

    result = add_trend_indicators(prices)

    assert result.loc[dates[-1], "ma20"] == 210.5
    assert result.loc[dates[-1], "ma60"] == 190.5
    assert result.loc[dates[-1], "ma120"] == 160.5
    assert result.loc[dates[-1], "ma200"] == 120.5
    assert bool(result.loc[dates[-1], "ma_bullish_alignment"]) is True
