import numpy as np
import pandas as pd


def calculate_rsi(close: pd.Series, window: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    avg_loss = loss.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.where(avg_loss != 0, 100)
    return rsi.where(avg_gain.notna())


def add_momentum_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    close = result["adj_close"]
    result["rsi14"] = calculate_rsi(close, 14)
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    result["macd"] = ema12 - ema26
    result["macd_signal"] = result["macd"].ewm(span=9, adjust=False).mean()
    result["macd_hist"] = result["macd"] - result["macd_signal"]
    result["roc20"] = close.pct_change(20)
    result["roc60"] = close.pct_change(60)
    up_day = close.diff() > 0
    result["up_day_ratio_20"] = up_day.rolling(20).mean()
    result["up_day_ratio_60"] = up_day.rolling(60).mean()
    valid_up_days = up_day[close.diff().notna()]
    result["long_term_up_day_ratio"] = valid_up_days.expanding().mean().reindex(result.index).ffill()
    return result
