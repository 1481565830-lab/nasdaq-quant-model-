import pandas as pd

from NASDAQ_QUANT_MODEL.backtest.metrics import calculate_drawdown, summarize_performance


def test_calculate_drawdown_uses_running_peak():
    equity = pd.Series([100, 120, 90, 150], dtype="float64")

    result = calculate_drawdown(equity)

    assert list(result.round(4)) == [0.0, 0.0, -0.25, 0.0]


def test_summarize_performance_returns_core_metrics():
    dates = pd.date_range("2020-01-01", periods=252, freq="B")
    equity = pd.Series([100 + i for i in range(252)], index=dates, dtype="float64")
    daily_returns = equity.pct_change().fillna(0)

    result = summarize_performance(equity, daily_returns)

    assert result["cumulative_return"] > 0
    assert "cagr" in result
    assert "max_drawdown" in result
    assert "sharpe_ratio" in result
    assert "win_rate" in result
