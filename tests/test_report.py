from NASDAQ_QUANT_MODEL.visualization.report import render_markdown_report


def test_render_markdown_report_includes_strategy_metrics():
    metrics = {
        "buy_and_hold": {"cagr": 0.10, "max_drawdown": -0.50},
        "dynamic_score": {"cagr": 0.12, "max_drawdown": -0.25},
    }

    report = render_markdown_report(metrics, {})

    assert "# NASDAQ Quant Model Backtest Report" in report
    assert "buy_and_hold" in report
    assert "dynamic_score" in report
