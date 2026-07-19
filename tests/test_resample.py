import pandas as pd

from NASDAQ_QUANT_MODEL.data.resample import resample_ohlcv


def make_daily_prices():
    dates = pd.to_datetime(
        ["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07", "2020-01-31"]
    )
    return pd.DataFrame(
        {
            "open": [10, 11, 12, 13, 14],
            "high": [11, 12, 13, 14, 15],
            "low": [9, 10, 11, 12, 13],
            "close": [10.5, 11.5, 12.5, 13.5, 14.5],
            "adj_close": [10.4, 11.4, 12.4, 13.4, 14.4],
            "volume": [100, 200, 300, 400, 500],
        },
        index=dates,
    )


def test_resample_ohlcv_weekly_uses_first_high_low_last_and_sum_volume():
    weekly = resample_ohlcv(make_daily_prices(), "W-FRI")

    first_week = weekly.iloc[0]

    assert first_week["open"] == 10
    assert first_week["high"] == 12
    assert first_week["low"] == 9
    assert first_week["close"] == 11.5
    assert first_week["adj_close"] == 11.4
    assert first_week["volume"] == 300


def test_resample_ohlcv_monthly_returns_month_end_bar():
    monthly = resample_ohlcv(make_daily_prices(), "M")

    row = monthly.iloc[0]

    assert row["open"] == 10
    assert row["high"] == 15
    assert row["low"] == 9
    assert row["close"] == 14.5
    assert row["adj_close"] == 14.4
    assert row["volume"] == 1500
