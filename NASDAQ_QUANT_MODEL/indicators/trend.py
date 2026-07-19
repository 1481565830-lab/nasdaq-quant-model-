import pandas as pd


def add_trend_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["ma20"] = result["adj_close"].rolling(20).mean()
    result["ma60"] = result["adj_close"].rolling(60).mean()
    result["ma120"] = result["adj_close"].rolling(120).mean()
    result["ma200"] = result["adj_close"].rolling(200).mean()
    result["ma_bullish_alignment"] = (
        (result["ma20"] > result["ma60"])
        & (result["ma60"] > result["ma120"])
    )
    result["above_ma120"] = result["adj_close"] > result["ma120"]
    result["above_ma200"] = result["adj_close"] > result["ma200"]
    return result
