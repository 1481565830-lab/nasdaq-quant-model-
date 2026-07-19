import pandas as pd

from NASDAQ_QUANT_MODEL.backtest.engine import run_position_backtest
from NASDAQ_QUANT_MODEL.backtest.strategies import buy_and_hold_positions, fixed_position


def test_run_position_backtest_uses_next_bar_position_execution():
    dates = pd.date_range("2020-01-01", periods=4, freq="B")
    prices = pd.Series([100, 110, 121, 133.1], index=dates, dtype="float64")
    target_position = pd.Series([0, 1, 1, 1], index=dates, dtype="float64")

    result = run_position_backtest(prices, target_position, initial_capital=100.0, transaction_cost=0.0, slippage=0.0)

    assert round(result.loc[dates[1], "equity"], 2) == 100.00
    assert round(result.loc[dates[2], "equity"], 2) == 110.00


def test_strategy_helpers_return_expected_positions():
    dates = pd.date_range("2020-01-01", periods=3, freq="B")
    index = pd.Index(dates)

    assert list(buy_and_hold_positions(index)) == [1.0, 1.0, 1.0]
    assert list(fixed_position(index, 0.7)) == [0.7, 0.7, 0.7]
