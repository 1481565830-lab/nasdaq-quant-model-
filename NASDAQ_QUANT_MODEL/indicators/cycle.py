import numpy as np
import pandas as pd


def add_cycle_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    close = result["adj_close"]
    rolling_high = close.rolling(60).max()
    rolling_low = close.rolling(60).min()
    result["new_60d_high"] = close >= rolling_high
    result["cycle_return_60d"] = close / close.shift(60) - 1
    result["cycle_drawdown_60d"] = close / rolling_high - 1
    result["cycle_rebound_from_60d_low"] = close / rolling_low - 1

    days_since_low = []
    values = close.to_numpy()
    for position in range(len(values)):
        start = max(0, position - 59)
        window = values[start : position + 1]
        low_offset = int(np.nanargmin(window))
        low_position = start + low_offset
        days_since_low.append(position - low_position)
    result["days_since_60d_low"] = days_since_low
    result["late_cycle_extension"] = (
        (result["cycle_return_60d"] > 0.25)
        & (result["days_since_60d_low"] > 45)
    )
    return result
