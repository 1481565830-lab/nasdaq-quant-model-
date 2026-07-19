import pandas as pd
import pytest

from NASDAQ_QUANT_MODEL.data.downloader import normalize_yfinance_columns
from NASDAQ_QUANT_MODEL.data.validation import validate_price_frame


def test_validate_price_frame_accepts_clean_daily_data():
    df = pd.DataFrame(
        {
            "open": [10.0, 11.0],
            "high": [11.0, 12.0],
            "low": [9.5, 10.5],
            "close": [10.5, 11.5],
            "adj_close": [10.4, 11.4],
            "volume": [1000, 1200],
        },
        index=pd.to_datetime(["2020-01-02", "2020-01-03"]),
    )

    result = validate_price_frame(df)

    assert result.index.is_monotonic_increasing
    assert list(result.columns) == ["open", "high", "low", "close", "adj_close", "volume"]


def test_validate_price_frame_rejects_missing_adjusted_close():
    df = pd.DataFrame(
        {"close": [10.0]},
        index=pd.to_datetime(["2020-01-02"]),
    )

    with pytest.raises(ValueError, match="missing required columns"):
        validate_price_frame(df)


def test_validate_price_frame_rejects_duplicate_dates():
    df = pd.DataFrame(
        {
            "open": [10.0, 11.0],
            "high": [11.0, 12.0],
            "low": [9.5, 10.5],
            "close": [10.5, 11.5],
            "adj_close": [10.4, 11.4],
            "volume": [1000, 1200],
        },
        index=pd.to_datetime(["2020-01-02", "2020-01-02"]),
    )

    with pytest.raises(ValueError, match="duplicate dates"):
        validate_price_frame(df)


def test_normalize_yfinance_columns_standardizes_expected_names():
    df = pd.DataFrame(
        {
            "Open": [10.0],
            "High": [11.0],
            "Low": [9.0],
            "Close": [10.5],
            "Adj Close": [10.4],
            "Volume": [1000],
        },
        index=pd.to_datetime(["2020-01-02"]),
    )

    result = normalize_yfinance_columns(df)

    assert list(result.columns) == ["open", "high", "low", "close", "adj_close", "volume"]
