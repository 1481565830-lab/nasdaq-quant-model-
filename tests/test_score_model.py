from pathlib import Path

import pandas as pd
import yaml

from NASDAQ_QUANT_MODEL.model.score_model import add_market_score


def test_scoring_config_weights_sum_to_100():
    config_path = Path("NASDAQ_QUANT_MODEL/config/scoring.yaml")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))

    total = sum(config["weights"].values())

    assert total == 100
    assert config["weights"] == {
        "trend": 40,
        "momentum": 20,
        "risk": 20,
        "cycle": 20,
    }


def test_add_market_score_caps_total_between_zero_and_100():
    df = pd.DataFrame(
        {
            "adj_close": [100.0],
            "ma120": [90.0],
            "ma200": [85.0],
            "ma20": [105.0],
            "ma60": [95.0],
            "ma_bullish_alignment": [True],
            "above_ma120": [True],
            "above_ma200": [True],
            "rsi14": [65.0],
            "macd": [2.0],
            "macd_signal": [1.0],
            "macd_hist": [1.0],
            "roc20": [0.05],
            "roc60": [0.12],
            "up_day_ratio_20": [0.60],
            "long_term_up_day_ratio": [0.53],
            "drawdown": [-0.03],
            "distance_ma200": [0.15],
            "atr20": [2.0],
            "volatility20": [0.01],
            "cycle_return_60d": [0.10],
            "cycle_drawdown_60d": [-0.02],
            "new_60d_high": [True],
            "late_cycle_extension": [False],
        },
        index=pd.to_datetime(["2020-01-02"]),
    )

    result = add_market_score(df)

    assert 0 <= result.loc[pd.Timestamp("2020-01-02"), "total_score"] <= 100
    assert result.loc[pd.Timestamp("2020-01-02"), "regime"] == "bull_market"


def test_add_market_score_penalizes_deep_drawdown_and_broken_trend():
    df = pd.DataFrame(
        {
            "adj_close": [70.0],
            "ma120": [100.0],
            "ma200": [110.0],
            "ma20": [80.0],
            "ma60": [90.0],
            "ma_bullish_alignment": [False],
            "above_ma120": [False],
            "above_ma200": [False],
            "rsi14": [35.0],
            "macd": [-2.0],
            "macd_signal": [-1.0],
            "macd_hist": [-1.0],
            "roc20": [-0.10],
            "roc60": [-0.25],
            "up_day_ratio_20": [0.35],
            "long_term_up_day_ratio": [0.53],
            "drawdown": [-0.45],
            "distance_ma200": [-0.36],
            "atr20": [8.0],
            "volatility20": [0.05],
            "cycle_return_60d": [-0.20],
            "cycle_drawdown_60d": [-0.30],
            "new_60d_high": [False],
            "late_cycle_extension": [False],
        },
        index=pd.to_datetime(["2020-01-02"]),
    )

    result = add_market_score(df)

    assert result.loc[pd.Timestamp("2020-01-02"), "total_score"] < 40
    assert result.loc[pd.Timestamp("2020-01-02"), "regime"] == "bear_or_extreme_risk"
