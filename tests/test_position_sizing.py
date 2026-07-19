import pandas as pd

from NASDAQ_QUANT_MODEL.model.position_sizing import score_to_position
from NASDAQ_QUANT_MODEL.model.signal import add_rebalance_signals


def test_score_to_position_linear_maps_score_to_fraction():
    scores = pd.Series([0, 40, 75, 100], dtype="float64")

    result = score_to_position(scores, mode="linear")

    assert list(result) == [0.0, 0.4, 0.75, 1.0]


def test_score_to_position_bucket_uses_midpoint_allocations():
    scores = pd.Series([20, 50, 70, 90], dtype="float64")

    result = score_to_position(scores, mode="bucket")

    assert list(result) == [0.10, 0.35, 0.65, 0.90]


def test_add_rebalance_signals_marks_weekly_rows():
    dates = pd.date_range("2020-01-01", periods=10, freq="B")
    df = pd.DataFrame({"target_position": [0.5] * 10}, index=dates)

    result = add_rebalance_signals(df, frequency="W-FRI")

    assert result["rebalance_signal"].sum() >= 1
