import pandas as pd

from NASDAQ_QUANT_MODEL.backtest.metrics import calculate_drawdown


def run_position_backtest(
    adj_close: pd.Series,
    target_position: pd.Series,
    initial_capital: float = 100_000.0,
    transaction_cost: float = 0.0003,
    slippage: float = 0.0002,
) -> pd.DataFrame:
    prices = adj_close.astype(float)
    target_position = target_position.reindex(prices.index).ffill().fillna(0).clip(0, 1)
    executed_position = target_position.shift(1).fillna(0)
    asset_return = prices.pct_change().fillna(0)
    turnover = executed_position.diff().abs().fillna(executed_position.abs())
    trading_cost = turnover * (transaction_cost + slippage)
    strategy_return = executed_position * asset_return - trading_cost
    equity = initial_capital * (1 + strategy_return).cumprod()

    return pd.DataFrame(
        {
            "adj_close": prices,
            "target_position": target_position,
            "position": executed_position,
            "asset_return": asset_return,
            "daily_return": strategy_return,
            "turnover": turnover,
            "equity": equity,
            "drawdown": calculate_drawdown(equity),
        },
        index=prices.index,
    )
