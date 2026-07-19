import pandas as pd


STRESS_PERIODS = {
    "dot_com_bubble": ("2000-03-01", "2002-10-31"),
    "global_financial_crisis": ("2007-10-01", "2009-03-31"),
    "rate_hike_2018": ("2018-09-01", "2018-12-31"),
    "covid_crash": ("2020-02-01", "2020-04-30"),
    "fed_tightening_2022": ("2021-11-01", "2022-12-31"),
    "ai_bull_market": ("2023-01-01", "2026-07-31"),
}


def summarize_stress_period(backtest_result: pd.DataFrame, start: str, end: str) -> dict[str, float]:
    period = backtest_result.loc[pd.Timestamp(start) : pd.Timestamp(end)]
    if period.empty:
        return {"min_position": float("nan"), "max_drawdown": float("nan"), "period_return": float("nan")}
    return {
        "min_position": float(period["position"].min()),
        "max_drawdown": float(period["drawdown"].min()),
        "period_return": float(period["equity"].iloc[-1] / period["equity"].iloc[0] - 1),
    }
