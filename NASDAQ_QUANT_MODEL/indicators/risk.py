import pandas as pd


def add_risk_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    close = result["adj_close"]
    rolling_high = close.cummax()
    result["drawdown"] = close / rolling_high - 1
    ma200 = close.rolling(200).mean()
    result["distance_ma200"] = close / ma200 - 1

    previous_close = result["close"].shift(1)
    true_range = pd.concat(
        [
            result["high"] - result["low"],
            (result["high"] - previous_close).abs(),
            (result["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    result["atr20"] = true_range.rolling(20).mean()
    result["volatility20"] = close.pct_change().rolling(20).std()
    return result
