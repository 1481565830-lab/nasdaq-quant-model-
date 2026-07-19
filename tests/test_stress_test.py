import pandas as pd

from NASDAQ_QUANT_MODEL.backtest.stress_test import summarize_stress_period


def test_summarize_stress_period_reports_min_position_and_max_drawdown():
    dates = pd.date_range("2020-01-01", periods=5, freq="B")
    result = pd.DataFrame(
        {
            "equity": [100, 90, 95, 80, 110],
            "position": [1.0, 0.8, 0.5, 0.2, 0.6],
            "drawdown": [0, -0.1, -0.05, -0.2, 0],
        },
        index=dates,
    )

    summary = summarize_stress_period(result, "2020-01-01", "2020-01-07")

    assert summary["min_position"] == 0.2
    assert summary["max_drawdown"] == -0.2
