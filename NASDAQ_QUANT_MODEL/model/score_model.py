import numpy as np
import pandas as pd


def _clip(series: pd.Series, lower: float, upper: float) -> pd.Series:
    return series.clip(lower=lower, upper=upper)


def add_market_score(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    trend_score = (
        result["above_ma120"].fillna(False).astype(float) * 5
        + result["above_ma200"].fillna(False).astype(float) * 5
        + result["ma_bullish_alignment"].fillna(False).astype(float) * 10
        + (result["adj_close"] > result["ma200"]).fillna(False).astype(float) * 10
        + (result["adj_close"] > result["ma120"]).fillna(False).astype(float) * 10
    )
    result["trend_score"] = _clip(trend_score, 0, 40)

    rsi_score = np.select(
        [
            result["rsi14"].between(50, 70, inclusive="both"),
            result["rsi14"].between(40, 80, inclusive="both"),
        ],
        [5, 3],
        default=1,
    )
    macd_score = ((result["macd"] > result["macd_signal"]) & (result["macd_hist"] > 0)).astype(float) * 5
    roc_score = np.select(
        [result["roc60"].between(0, 0.35, inclusive="both"), result["roc20"] > 0],
        [5, 3],
        default=0,
    )
    up_ratio_score = np.select(
        [
            result["up_day_ratio_20"] >= result["long_term_up_day_ratio"] + 0.03,
            result["up_day_ratio_20"] >= result["long_term_up_day_ratio"] - 0.05,
        ],
        [5, 3],
        default=0,
    )
    result["momentum_score"] = _clip(
        pd.Series(rsi_score + macd_score + roc_score + up_ratio_score, index=result.index),
        0,
        20,
    )

    drawdown_score = np.select(
        [
            result["drawdown"] >= -0.10,
            result["drawdown"] >= -0.20,
            result["drawdown"] >= -0.35,
        ],
        [8, 5, 2],
        default=0,
    )
    distance_score = np.select(
        [
            result["distance_ma200"].between(-0.10, 0.30, inclusive="both"),
            result["distance_ma200"].between(-0.25, 0.45, inclusive="both"),
        ],
        [5, 3],
        default=1,
    )
    atr_rank = result["atr20"].rolling(120, min_periods=20).rank(pct=True)
    vol_rank = result["volatility20"].rolling(120, min_periods=20).rank(pct=True)
    atr_score = np.select([atr_rank <= 0.6, atr_rank <= 0.85], [4, 2], default=1)
    vol_score = np.select([vol_rank <= 0.6, vol_rank <= 0.85], [3, 2], default=1)
    result["risk_score"] = _clip(
        pd.Series(drawdown_score + distance_score + atr_score + vol_score, index=result.index),
        0,
        20,
    )

    cycle_score = np.select(
        [
            (result["new_60d_high"] == True) & (result["late_cycle_extension"] == False),
            (result["cycle_return_60d"] > 0) & (result["cycle_drawdown_60d"] > -0.10),
            result["cycle_drawdown_60d"] > -0.20,
            result["late_cycle_extension"] == True,
        ],
        [18, 14, 9, 5],
        default=3,
    )
    result["cycle_score"] = _clip(pd.Series(cycle_score, index=result.index), 0, 20)

    result["total_score"] = _clip(
        result["trend_score"] + result["momentum_score"] + result["risk_score"] + result["cycle_score"],
        0,
        100,
    )
    result["regime"] = pd.cut(
        result["total_score"],
        bins=[-0.01, 40, 60, 80, 100],
        labels=["bear_or_extreme_risk", "rising_risk", "normal_trend", "bull_market"],
    ).astype(str)
    return result
