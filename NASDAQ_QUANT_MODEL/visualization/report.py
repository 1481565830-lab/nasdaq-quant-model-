def render_markdown_report(strategy_metrics: dict, stress_summaries: dict) -> str:
    lines = ["# NASDAQ Quant Model Backtest Report", ""]
    lines.append("## Strategy Metrics")
    lines.append("")
    for name, metrics in strategy_metrics.items():
        lines.append(f"### {name}")
        for key, value in metrics.items():
            lines.append(f"- {key}: {value:.4f}")
        lines.append("")

    lines.append("## Stress Tests")
    lines.append("")
    for name, summary in stress_summaries.items():
        lines.append(f"### {name}")
        for key, value in summary.items():
            lines.append(f"- {key}: {value:.4f}")
        lines.append("")
    return "\n".join(lines)
