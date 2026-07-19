import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.risk import add_risk_indicators


def test_add_risk_indicators_calculates_drawdown_distance_and_volatility():
    dates = pd.date_range("2020-01-01", periods=220, freq="B")
    close = pd.Series(list(range(100, 319)) + [250], index=dates, dtype="float64")
    prices = pd.DataFrame(
        {
            "adj_close": close,
            "high": close + 1,
            "low": close - 1,
            "close": close,
        },
        index=dates,
    )

    result = add_risk_indicators(prices)

    assert round(result.loc[dates[-1], "drawdown"], 6) == round((250 / 318) - 1, 6)
    assert "atr20" in result.columns
    assert "volatility20" in result.columns
    assert "distance_ma200" in result.columns
