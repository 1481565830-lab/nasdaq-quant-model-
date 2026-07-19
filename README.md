# Nasdaq 100 Quantitative Investment Model

This project builds a long-term trend-following and risk-control model for QQQ.

The model produces a 0-100 NASDAQ Market Score, maps the score to target exposure, and compares the dynamic strategy against buy-and-hold QQQ and a fixed 70/30 QQQ/cash portfolio.

## First Version

- Data: QQQ adjusted daily price from yfinance.
- Indicators: trend, momentum, risk, and cycle.
- Backtest: custom pandas engine with next-bar execution.
- Output: charts and Markdown report.

## Run

```bash
python -m NASDAQ_QUANT_MODEL.main
```

## Local Development

Create and use a project-local virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\python.exe -m NASDAQ_QUANT_MODEL.main
```
