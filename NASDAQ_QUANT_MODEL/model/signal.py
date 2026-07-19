import pandas as pd


def add_rebalance_signals(df: pd.DataFrame, frequency: str = "W-FRI") -> pd.DataFrame:
    result = df.copy()
    rebalance_dates = result.index.to_series().resample(frequency).last().dropna()
    result["rebalance_signal"] = result.index.isin(rebalance_dates)
    return result
