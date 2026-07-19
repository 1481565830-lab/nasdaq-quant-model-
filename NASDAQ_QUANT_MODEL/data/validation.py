import pandas as pd


REQUIRED_PRICE_COLUMNS = ["open", "high", "low", "close", "adj_close", "volume"]


def validate_price_frame(df: pd.DataFrame) -> pd.DataFrame:
    missing = [column for column in REQUIRED_PRICE_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"missing required columns: {missing}")

    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("price data index must be a DatetimeIndex")

    if df.index.has_duplicates:
        raise ValueError("price data contains duplicate dates")

    result = df.loc[:, REQUIRED_PRICE_COLUMNS].copy()
    result = result.sort_index()

    if result[["open", "high", "low", "close", "adj_close"]].isna().any().any():
        raise ValueError("price columns contain missing values")

    if (result["adj_close"] <= 0).any():
        raise ValueError("adjusted close must be positive")

    return result
