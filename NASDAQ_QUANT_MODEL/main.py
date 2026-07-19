from pathlib import Path
from datetime import datetime
import json

from NASDAQ_QUANT_MODEL.backtest.engine import run_position_backtest
from NASDAQ_QUANT_MODEL.backtest.metrics import summarize_performance
from NASDAQ_QUANT_MODEL.backtest.strategies import buy_and_hold_positions, fixed_position
from NASDAQ_QUANT_MODEL.backtest.stress_test import STRESS_PERIODS, summarize_stress_period
from NASDAQ_QUANT_MODEL.config.settings import DATA_DIR, DEFAULT_INITIAL_CAPITAL, DEFAULT_START_DATE, DEFAULT_TICKER, OUTPUT_DIR
from NASDAQ_QUANT_MODEL.data.downloader import download_daily_prices
from NASDAQ_QUANT_MODEL.data.resample import resample_ohlcv
from NASDAQ_QUANT_MODEL.data.storage import save_frame
from NASDAQ_QUANT_MODEL.indicators.cycle import add_cycle_indicators
from NASDAQ_QUANT_MODEL.indicators.momentum import add_momentum_indicators
from NASDAQ_QUANT_MODEL.indicators.risk import add_risk_indicators
from NASDAQ_QUANT_MODEL.indicators.trend import add_trend_indicators
from NASDAQ_QUANT_MODEL.model.position_sizing import score_to_position
from NASDAQ_QUANT_MODEL.model.score_model import add_market_score
from NASDAQ_QUANT_MODEL.model.signal import add_rebalance_signals
from NASDAQ_QUANT_MODEL.visualization.charts import plot_equity_curves, plot_score
from NASDAQ_QUANT_MODEL.visualization.report import render_markdown_report


def create_run_output_dir() -> Path:
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_output_dir = OUTPUT_DIR / "runs" / run_id
    run_output_dir.mkdir(parents=True, exist_ok=False)
    (OUTPUT_DIR / "latest_run.txt").write_text(str(run_output_dir), encoding="utf-8")
    return run_output_dir


def build_indicator_frame(prices):
    frame = add_trend_indicators(prices)
    frame = add_momentum_indicators(frame)
    frame = add_risk_indicators(frame)
    frame = add_cycle_indicators(frame)
    frame = add_market_score(frame)
    frame["target_position"] = score_to_position(frame["total_score"], mode="linear")
    frame = add_rebalance_signals(frame, frequency="W-FRI")
    frame["strategy_position"] = frame["target_position"].where(frame["rebalance_signal"]).ffill().fillna(0)
    return frame


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    run_output_dir = create_run_output_dir()

    daily = download_daily_prices(DEFAULT_TICKER, DEFAULT_START_DATE)
    weekly = resample_ohlcv(daily, "W-FRI")
    monthly = resample_ohlcv(daily, "ME")

    database_path = DATA_DIR / "nasdaq_quant_model.sqlite"
    save_frame(daily, database_path, "price_daily")
    save_frame(weekly, database_path, "price_weekly")
    save_frame(monthly, database_path, "price_monthly")

    model_frame = build_indicator_frame(daily).dropna(subset=["total_score"])
    save_frame(model_frame, database_path, "market_score")

    price = model_frame["adj_close"]
    dynamic = run_position_backtest(price, model_frame["strategy_position"], initial_capital=DEFAULT_INITIAL_CAPITAL)
    buy_hold = run_position_backtest(price, buy_and_hold_positions(price.index), initial_capital=DEFAULT_INITIAL_CAPITAL)
    fixed_70 = run_position_backtest(price, fixed_position(price.index, 0.7), initial_capital=DEFAULT_INITIAL_CAPITAL)

    strategy_metrics = {
        "buy_and_hold": summarize_performance(buy_hold["equity"], buy_hold["daily_return"]),
        "fixed_70_30": summarize_performance(fixed_70["equity"], fixed_70["daily_return"]),
        "dynamic_score": summarize_performance(dynamic["equity"], dynamic["daily_return"]),
    }
    stress_summaries = {
        name: summarize_stress_period(dynamic, start, end)
        for name, (start, end) in STRESS_PERIODS.items()
    }

    plot_score(model_frame, run_output_dir / "market_score.png")
    plot_equity_curves(
        {
            "buy_and_hold": buy_hold["equity"],
            "fixed_70_30": fixed_70["equity"],
            "dynamic_score": dynamic["equity"],
        },
        run_output_dir / "equity_curves.png",
    )

    report = render_markdown_report(strategy_metrics, stress_summaries)
    Path(run_output_dir / "backtest_report.md").write_text(report, encoding="utf-8")
    run_manifest = {
        "run_id": run_output_dir.name,
        "ticker": DEFAULT_TICKER,
        "start_date": DEFAULT_START_DATE,
        "output_dir": str(run_output_dir),
        "strategy_metrics": strategy_metrics,
        "stress_summaries": stress_summaries,
    }
    Path(run_output_dir / "run_manifest.json").write_text(
        json.dumps(run_manifest, indent=2),
        encoding="utf-8",
    )
    print(f"Report written to {run_output_dir / 'backtest_report.md'}")


if __name__ == "__main__":
    main()
