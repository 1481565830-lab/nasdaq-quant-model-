import pandas as pd


def resample_ohlcv(df: pd.DataFrame, frequency: str) -> pd.DataFrame:
    if frequency == "M":
        frequency = "ME"
    aggregations = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "adj_close": "last",
        "volume": "sum",
    }
    result = df.resample(frequency).agg(aggregations)
    return result.dropna(subset=["open", "high", "low", "close", "adj_close"])
