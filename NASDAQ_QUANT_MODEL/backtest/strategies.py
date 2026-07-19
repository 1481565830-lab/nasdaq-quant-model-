import pandas as pd


def buy_and_hold_positions(index: pd.Index) -> pd.Series:
    return pd.Series(1.0, index=index, dtype="float64")


def fixed_position(index: pd.Index, position: float = 0.7) -> pd.Series:
    return pd.Series(float(position), index=index, dtype="float64")
