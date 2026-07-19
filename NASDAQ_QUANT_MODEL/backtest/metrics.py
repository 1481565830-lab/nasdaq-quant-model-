import numpy as np
import pandas as pd


TRADING_DAYS_PER_YEAR = 252


def calculate_drawdown(equity: pd.Series) -> pd.Series:
    return equity / equity.cummax() - 1


def summarize_performance(equity: pd.Series, daily_returns: pd.Series) -> dict[str, float]:
    equity = equity.dropna()
    daily_returns = daily_returns.reindex(equity.index).fillna(0)
    years = max(len(equity) / TRADING_DAYS_PER_YEAR, 1 / TRADING_DAYS_PER_YEAR)
    cumulative_return = equity.iloc[-1] / equity.iloc[0] - 1
    cagr = (equity.iloc[-1] / equity.iloc[0]) ** (1 / years) - 1
    max_drawdown = calculate_drawdown(equity).min()
    volatility = daily_returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)
    sharpe_ratio = 0.0 if volatility == 0 or np.isnan(volatility) else daily_returns.mean() * TRADING_DAYS_PER_YEAR / volatility
    win_rate = (daily_returns > 0).mean()
    calmar_ratio = 0.0 if max_drawdown == 0 else cagr / abs(max_drawdown)
    return {
        "cumulative_return": float(cumulative_return),
        "cagr": float(cagr),
        "max_drawdown": float(max_drawdown),
        "sharpe_ratio": float(sharpe_ratio),
        "win_rate": float(win_rate),
        "calmar_ratio": float(calmar_ratio),
    }
