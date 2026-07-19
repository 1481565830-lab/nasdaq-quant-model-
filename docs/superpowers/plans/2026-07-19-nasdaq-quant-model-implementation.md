# Nasdaq Quant Model Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python research system that downloads QQQ data, computes trend/momentum/risk/cycle indicators, generates NASDAQ Market Score, backtests three strategies, and produces charts plus a Markdown report.

**Architecture:** The project is a small package named `NASDAQ_QUANT_MODEL` with separate modules for data, indicators, scoring, backtesting, and reporting. The first implementation uses deterministic pandas calculations and a custom vectorized backtest engine so every rule remains transparent and testable.

**Tech Stack:** Python 3.10+, pandas, numpy, yfinance, matplotlib, PyYAML, pytest, SQLite via the standard `sqlite3` module.

---

## File Structure

Create this structure from the approved design:

```text
NASDAQ_QUANT_MODEL/
  __init__.py
  config/
    __init__.py
    settings.py
    scoring.yaml
  data/
    __init__.py
    downloader.py
    resample.py
    storage.py
    validation.py
  indicators/
    __init__.py
    trend.py
    momentum.py
    risk.py
    cycle.py
  model/
    __init__.py
    score_model.py
    position_sizing.py
    signal.py
  backtest/
    __init__.py
    engine.py
    metrics.py
    strategies.py
    stress_test.py
  visualization/
    __init__.py
    charts.py
    report.py
  main.py
tests/
  conftest.py
  test_resample.py
  test_validation.py
  test_trend_indicators.py
  test_momentum_indicators.py
  test_risk_indicators.py
  test_cycle_indicators.py
  test_score_model.py
  test_position_sizing.py
  test_backtest_metrics.py
  test_backtest_engine.py
  test_stress_test.py
  test_report.py
requirements.txt
README.md
```

Responsibilities:

- `config/`: default model constants and scoring thresholds.
- `data/`: data download, validation, SQLite storage, daily-to-weekly/monthly resampling.
- `indicators/`: pure indicator functions that accept and return pandas objects.
- `model/`: scoring, regime labels, target position mapping, and rebalance signal preparation.
- `backtest/`: strategy simulations and performance statistics.
- `visualization/`: static charts and Markdown report generation.
- `tests/`: behavior-focused tests with small deterministic input data.

## Task 1: Project Skeleton and Dependencies

**Files:**

- Create: `requirements.txt`
- Create: `README.md`
- Create package directories and `__init__.py` files listed above.

- [ ] **Step 1: Create dependency file**

Add these lines to `requirements.txt`:

```text
pandas>=2.0
numpy>=1.24
yfinance>=0.2.40
matplotlib>=3.8
PyYAML>=6.0
pytest>=8.0
```

- [ ] **Step 2: Create README**

Add this content to `README.md`:

```markdown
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
```

- [ ] **Step 3: Create package files**

Create empty `__init__.py` files in every package folder:

```text
NASDAQ_QUANT_MODEL/__init__.py
NASDAQ_QUANT_MODEL/config/__init__.py
NASDAQ_QUANT_MODEL/data/__init__.py
NASDAQ_QUANT_MODEL/indicators/__init__.py
NASDAQ_QUANT_MODEL/model/__init__.py
NASDAQ_QUANT_MODEL/backtest/__init__.py
NASDAQ_QUANT_MODEL/visualization/__init__.py
```

- [ ] **Step 4: Verify imports**

Run:

```bash
python -c "import NASDAQ_QUANT_MODEL; print('import ok')"
```

Expected:

```text
import ok
```

## Task 2: Configuration Defaults

**Files:**

- Create: `NASDAQ_QUANT_MODEL/config/settings.py`
- Create: `NASDAQ_QUANT_MODEL/config/scoring.yaml`
- Test: `tests/test_score_model.py`

- [ ] **Step 1: Write test for loading scoring config**

Add this test to `tests/test_score_model.py`:

```python
from pathlib import Path
import yaml


def test_scoring_config_weights_sum_to_100():
    config_path = Path("NASDAQ_QUANT_MODEL/config/scoring.yaml")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))

    total = sum(config["weights"].values())

    assert total == 100
    assert config["weights"] == {
        "trend": 40,
        "momentum": 20,
        "risk": 20,
        "cycle": 20,
    }
```

- [ ] **Step 2: Run test to verify it fails before config exists**

Run:

```bash
pytest tests/test_score_model.py::test_scoring_config_weights_sum_to_100 -v
```

Expected: FAIL because `NASDAQ_QUANT_MODEL/config/scoring.yaml` does not exist.

- [ ] **Step 3: Add scoring config**

Add this content to `NASDAQ_QUANT_MODEL/config/scoring.yaml`:

```yaml
weights:
  trend: 40
  momentum: 20
  risk: 20
  cycle: 20

position:
  mode: linear
  min_position: 0.0
  max_position: 1.0
  max_weekly_increase: 0.20
  confirmation_days: 3
  defensive_score_threshold: 40

costs:
  transaction_cost: 0.0003
  slippage: 0.0002

backtest:
  initial_capital: 100000
  rebalance_frequency: W-FRI
```

- [ ] **Step 4: Add settings constants**

Add this content to `NASDAQ_QUANT_MODEL/config/settings.py`:

```python
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
DATABASE_PATH = DATA_DIR / "nasdaq_quant_model.sqlite"
DEFAULT_TICKER = "QQQ"
DEFAULT_START_DATE = "1999-03-10"
DEFAULT_INITIAL_CAPITAL = 100_000.0
```

- [ ] **Step 5: Run config test**

Run:

```bash
pytest tests/test_score_model.py::test_scoring_config_weights_sum_to_100 -v
```

Expected: PASS.

## Task 3: Data Validation

**Files:**

- Create: `NASDAQ_QUANT_MODEL/data/validation.py`
- Test: `tests/test_validation.py`

- [ ] **Step 1: Write tests for valid and invalid price data**

Add this content to `tests/test_validation.py`:

```python
import pandas as pd
import pytest

from NASDAQ_QUANT_MODEL.data.validation import validate_price_frame


def test_validate_price_frame_accepts_clean_daily_data():
    df = pd.DataFrame(
        {
            "open": [10.0, 11.0],
            "high": [11.0, 12.0],
            "low": [9.5, 10.5],
            "close": [10.5, 11.5],
            "adj_close": [10.4, 11.4],
            "volume": [1000, 1200],
        },
        index=pd.to_datetime(["2020-01-02", "2020-01-03"]),
    )

    result = validate_price_frame(df)

    assert result.index.is_monotonic_increasing
    assert list(result.columns) == ["open", "high", "low", "close", "adj_close", "volume"]


def test_validate_price_frame_rejects_missing_adjusted_close():
    df = pd.DataFrame(
        {"close": [10.0]},
        index=pd.to_datetime(["2020-01-02"]),
    )

    with pytest.raises(ValueError, match="missing required columns"):
        validate_price_frame(df)


def test_validate_price_frame_rejects_duplicate_dates():
    df = pd.DataFrame(
        {
            "open": [10.0, 11.0],
            "high": [11.0, 12.0],
            "low": [9.5, 10.5],
            "close": [10.5, 11.5],
            "adj_close": [10.4, 11.4],
            "volume": [1000, 1200],
        },
        index=pd.to_datetime(["2020-01-02", "2020-01-02"]),
    )

    with pytest.raises(ValueError, match="duplicate dates"):
        validate_price_frame(df)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_validation.py -v
```

Expected: FAIL because `NASDAQ_QUANT_MODEL.data.validation` does not exist.

- [ ] **Step 3: Implement validation**

Add this content to `NASDAQ_QUANT_MODEL/data/validation.py`:

```python
import pandas as pd


REQUIRED_PRICE_COLUMNS = ["open", "high", "low", "close", "adj_close", "volume"]


def validate_price_frame(df: pd.DataFrame) -> pd.DataFrame:
    missing = [column for column in REQUIRED_PRICE_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"missing required columns: {missing}")

    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("price data index must be a DatetimeIndex")

    if df.index.has_duplicates:
        raise ValueError("price data contains duplicate dates")

    result = df.loc[:, REQUIRED_PRICE_COLUMNS].copy()
    result = result.sort_index()

    if result[["open", "high", "low", "close", "adj_close"]].isna().any().any():
        raise ValueError("price columns contain missing values")

    if (result["adj_close"] <= 0).any():
        raise ValueError("adjusted close must be positive")

    return result
```

- [ ] **Step 4: Run validation tests**

Run:

```bash
pytest tests/test_validation.py -v
```

Expected: PASS.

## Task 4: Resample Daily Data to Weekly and Monthly Bars

**Files:**

- Create: `NASDAQ_QUANT_MODEL/data/resample.py`
- Test: `tests/test_resample.py`

- [ ] **Step 1: Write resampling tests**

Add this content to `tests/test_resample.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.data.resample import resample_ohlcv


def make_daily_prices():
    dates = pd.to_datetime(
        ["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07", "2020-01-31"]
    )
    return pd.DataFrame(
        {
            "open": [10, 11, 12, 13, 14],
            "high": [11, 12, 13, 14, 15],
            "low": [9, 10, 11, 12, 13],
            "close": [10.5, 11.5, 12.5, 13.5, 14.5],
            "adj_close": [10.4, 11.4, 12.4, 13.4, 14.4],
            "volume": [100, 200, 300, 400, 500],
        },
        index=dates,
    )


def test_resample_ohlcv_weekly_uses_first_high_low_last_and_sum_volume():
    weekly = resample_ohlcv(make_daily_prices(), "W-FRI")

    first_week = weekly.iloc[0]

    assert first_week["open"] == 10
    assert first_week["high"] == 12
    assert first_week["low"] == 9
    assert first_week["close"] == 11.5
    assert first_week["adj_close"] == 11.4
    assert first_week["volume"] == 300


def test_resample_ohlcv_monthly_returns_month_end_bar():
    monthly = resample_ohlcv(make_daily_prices(), "M")

    row = monthly.iloc[0]

    assert row["open"] == 10
    assert row["high"] == 15
    assert row["low"] == 9
    assert row["close"] == 14.5
    assert row["adj_close"] == 14.4
    assert row["volume"] == 1500
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_resample.py -v
```

Expected: FAIL because `NASDAQ_QUANT_MODEL.data.resample` does not exist.

- [ ] **Step 3: Implement resampling**

Add this content to `NASDAQ_QUANT_MODEL/data/resample.py`:

```python
import pandas as pd


def resample_ohlcv(df: pd.DataFrame, frequency: str) -> pd.DataFrame:
    aggregations = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "adj_close": "last",
        "volume": "sum",
    }
    result = df.resample(frequency).agg(aggregations)
    return result.dropna(subset=["open", "high", "low", "close", "adj_close"])
```

- [ ] **Step 4: Run resampling tests**

Run:

```bash
pytest tests/test_resample.py -v
```

Expected: PASS.

## Task 5: Data Downloader and SQLite Storage

**Files:**

- Create: `NASDAQ_QUANT_MODEL/data/downloader.py`
- Create: `NASDAQ_QUANT_MODEL/data/storage.py`
- Test: `tests/test_validation.py`

- [ ] **Step 1: Extend validation test for downloader column normalization**

Add this test to `tests/test_validation.py`:

```python
from NASDAQ_QUANT_MODEL.data.downloader import normalize_yfinance_columns


def test_normalize_yfinance_columns_standardizes_expected_names():
    df = pd.DataFrame(
        {
            "Open": [10.0],
            "High": [11.0],
            "Low": [9.0],
            "Close": [10.5],
            "Adj Close": [10.4],
            "Volume": [1000],
        },
        index=pd.to_datetime(["2020-01-02"]),
    )

    result = normalize_yfinance_columns(df)

    assert list(result.columns) == ["open", "high", "low", "close", "adj_close", "volume"]
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
pytest tests/test_validation.py::test_normalize_yfinance_columns_standardizes_expected_names -v
```

Expected: FAIL because downloader is missing.

- [ ] **Step 3: Implement downloader**

Add this content to `NASDAQ_QUANT_MODEL/data/downloader.py`:

```python
import pandas as pd
import yfinance as yf

from NASDAQ_QUANT_MODEL.data.validation import validate_price_frame


YFINANCE_COLUMN_MAP = {
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Adj Close": "adj_close",
    "Volume": "volume",
}


def normalize_yfinance_columns(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df = df.droplevel(-1, axis=1)
    renamed = df.rename(columns=YFINANCE_COLUMN_MAP)
    return renamed.loc[:, list(YFINANCE_COLUMN_MAP.values())]


def download_daily_prices(ticker: str, start: str) -> pd.DataFrame:
    raw = yf.download(ticker, start=start, auto_adjust=False, progress=False)
    if raw.empty:
        raise ValueError(f"no data downloaded for ticker {ticker}")
    normalized = normalize_yfinance_columns(raw)
    return validate_price_frame(normalized)
```

- [ ] **Step 4: Implement SQLite storage**

Add this content to `NASDAQ_QUANT_MODEL/data/storage.py`:

```python
import sqlite3
from pathlib import Path

import pandas as pd


def save_frame(df: pd.DataFrame, database_path: Path, table_name: str) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        df.reset_index(names="date").to_sql(table_name, connection, if_exists="replace", index=False)


def load_frame(database_path: Path, table_name: str, date_column: str = "date") -> pd.DataFrame:
    with sqlite3.connect(database_path) as connection:
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", connection, parse_dates=[date_column])
    return df.set_index(date_column).sort_index()
```

- [ ] **Step 5: Run validation tests**

Run:

```bash
pytest tests/test_validation.py -v
```

Expected: PASS.

## Task 6: Trend Indicators

**Files:**

- Create: `NASDAQ_QUANT_MODEL/indicators/trend.py`
- Test: `tests/test_trend_indicators.py`

- [ ] **Step 1: Write trend indicator tests**

Add this content to `tests/test_trend_indicators.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.trend import add_trend_indicators


def test_add_trend_indicators_calculates_moving_averages_and_alignment():
    dates = pd.date_range("2020-01-01", periods=220, freq="B")
    prices = pd.DataFrame(
        {
            "adj_close": range(1, 221),
            "open": range(1, 221),
            "high": range(2, 222),
            "low": range(0, 220),
            "close": range(1, 221),
            "volume": 1000,
        },
        index=dates,
    )

    result = add_trend_indicators(prices)

    assert result.loc[dates[-1], "ma20"] == 210.5
    assert result.loc[dates[-1], "ma60"] == 190.5
    assert result.loc[dates[-1], "ma120"] == 160.5
    assert result.loc[dates[-1], "ma200"] == 120.5
    assert bool(result.loc[dates[-1], "ma_bullish_alignment"]) is True
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_trend_indicators.py -v
```

Expected: FAIL because trend indicators are missing.

- [ ] **Step 3: Implement trend indicators**

Add this content to `NASDAQ_QUANT_MODEL/indicators/trend.py`:

```python
import pandas as pd


def add_trend_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["ma20"] = result["adj_close"].rolling(20).mean()
    result["ma60"] = result["adj_close"].rolling(60).mean()
    result["ma120"] = result["adj_close"].rolling(120).mean()
    result["ma200"] = result["adj_close"].rolling(200).mean()
    result["ma_bullish_alignment"] = (
        (result["ma20"] > result["ma60"])
        & (result["ma60"] > result["ma120"])
    )
    result["above_ma120"] = result["adj_close"] > result["ma120"]
    result["above_ma200"] = result["adj_close"] > result["ma200"]
    return result
```

- [ ] **Step 4: Run trend tests**

Run:

```bash
pytest tests/test_trend_indicators.py -v
```

Expected: PASS.

## Task 7: Momentum Indicators

**Files:**

- Create: `NASDAQ_QUANT_MODEL/indicators/momentum.py`
- Test: `tests/test_momentum_indicators.py`

- [ ] **Step 1: Write momentum indicator tests**

Add this content to `tests/test_momentum_indicators.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.momentum import add_momentum_indicators


def test_add_momentum_indicators_calculates_roc_and_up_day_ratios():
    dates = pd.date_range("2020-01-01", periods=80, freq="B")
    close = pd.Series(range(100, 180), index=dates, dtype="float64")
    prices = pd.DataFrame({"adj_close": close}, index=dates)

    result = add_momentum_indicators(prices)

    assert round(result.loc[dates[-1], "roc20"], 6) == round((179 / 159) - 1, 6)
    assert round(result.loc[dates[-1], "roc60"], 6) == round((179 / 119) - 1, 6)
    assert result.loc[dates[-1], "up_day_ratio_20"] == 1.0
    assert result.loc[dates[-1], "up_day_ratio_60"] == 1.0
    assert 0.9 < result.loc[dates[-1], "long_term_up_day_ratio"] <= 1.0


def test_add_momentum_indicators_rsi_stays_between_zero_and_100_after_warmup():
    dates = pd.date_range("2020-01-01", periods=80, freq="B")
    close = pd.Series([100, 101, 100, 102, 101, 103, 104, 103] * 10, index=dates, dtype="float64")
    prices = pd.DataFrame({"adj_close": close}, index=dates)

    result = add_momentum_indicators(prices)

    warm = result["rsi14"].dropna()
    assert ((warm >= 0) & (warm <= 100)).all()
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_momentum_indicators.py -v
```

Expected: FAIL because momentum indicators are missing.

- [ ] **Step 3: Implement momentum indicators**

Add this content to `NASDAQ_QUANT_MODEL/indicators/momentum.py`:

```python
import numpy as np
import pandas as pd


def calculate_rsi(close: pd.Series, window: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    avg_loss = loss.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(100).where(avg_gain.notna())


def add_momentum_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    close = result["adj_close"]
    result["rsi14"] = calculate_rsi(close, 14)
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    result["macd"] = ema12 - ema26
    result["macd_signal"] = result["macd"].ewm(span=9, adjust=False).mean()
    result["macd_hist"] = result["macd"] - result["macd_signal"]
    result["roc20"] = close.pct_change(20)
    result["roc60"] = close.pct_change(60)
    up_day = close.diff() > 0
    result["up_day_ratio_20"] = up_day.rolling(20).mean()
    result["up_day_ratio_60"] = up_day.rolling(60).mean()
    valid_up_days = up_day[close.diff().notna()]
    result["long_term_up_day_ratio"] = valid_up_days.expanding().mean()
    return result
```

- [ ] **Step 4: Run momentum tests**

Run:

```bash
pytest tests/test_momentum_indicators.py -v
```

Expected: PASS.

## Task 8: Risk Indicators

**Files:**

- Create: `NASDAQ_QUANT_MODEL/indicators/risk.py`
- Test: `tests/test_risk_indicators.py`

- [ ] **Step 1: Write risk indicator tests**

Add this content to `tests/test_risk_indicators.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.risk import add_risk_indicators


def test_add_risk_indicators_calculates_drawdown_distance_and_volatility():
    dates = pd.date_range("2020-01-01", periods=220, freq="B")
    close = pd.Series(list(range(100, 319)) + [250], index=dates, dtype="float64")
    prices = pd.DataFrame(
        {
            "adj_close": close,
            "high": close + 1,
            "low": close - 1,
            "close": close,
        },
        index=dates,
    )

    result = add_risk_indicators(prices)

    assert round(result.loc[dates[-1], "drawdown"], 6) == round((250 / 318) - 1, 6)
    assert "atr20" in result.columns
    assert "volatility20" in result.columns
    assert "distance_ma200" in result.columns
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_risk_indicators.py -v
```

Expected: FAIL because risk indicators are missing.

- [ ] **Step 3: Implement risk indicators**

Add this content to `NASDAQ_QUANT_MODEL/indicators/risk.py`:

```python
import pandas as pd


def add_risk_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    close = result["adj_close"]
    rolling_high = close.cummax()
    result["drawdown"] = close / rolling_high - 1
    ma200 = close.rolling(200).mean()
    result["distance_ma200"] = close / ma200 - 1

    previous_close = result["close"].shift(1)
    true_range = pd.concat(
        [
            result["high"] - result["low"],
            (result["high"] - previous_close).abs(),
            (result["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    result["atr20"] = true_range.rolling(20).mean()
    result["volatility20"] = close.pct_change().rolling(20).std()
    return result
```

- [ ] **Step 4: Run risk tests**

Run:

```bash
pytest tests/test_risk_indicators.py -v
```

Expected: PASS.

## Task 9: Cycle Indicators

**Files:**

- Create: `NASDAQ_QUANT_MODEL/indicators/cycle.py`
- Test: `tests/test_cycle_indicators.py`

- [ ] **Step 1: Write cycle indicator tests**

Add this content to `tests/test_cycle_indicators.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.indicators.cycle import add_cycle_indicators


def test_add_cycle_indicators_labels_breakout_and_overextension_features():
    dates = pd.date_range("2020-01-01", periods=260, freq="B")
    close = pd.Series(range(100, 360), index=dates, dtype="float64")
    prices = pd.DataFrame({"adj_close": close}, index=dates)

    result = add_cycle_indicators(prices)

    last = result.iloc[-1]
    assert last["days_since_60d_low"] == 59
    assert last["new_60d_high"] is True or bool(last["new_60d_high"]) is True
    assert last["cycle_return_60d"] > 0
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_cycle_indicators.py -v
```

Expected: FAIL because cycle indicators are missing.

- [ ] **Step 3: Implement cycle indicators**

Add this content to `NASDAQ_QUANT_MODEL/indicators/cycle.py`:

```python
import numpy as np
import pandas as pd


def add_cycle_indicators(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    close = result["adj_close"]
    rolling_high = close.rolling(60).max()
    rolling_low = close.rolling(60).min()
    result["new_60d_high"] = close >= rolling_high
    result["cycle_return_60d"] = close / close.shift(60) - 1
    result["cycle_drawdown_60d"] = close / rolling_high - 1

    days_since_low = []
    values = close.to_numpy()
    for position in range(len(values)):
        start = max(0, position - 59)
        window = values[start : position + 1]
        low_offset = int(np.argmin(window))
        low_position = start + low_offset
        days_since_low.append(position - low_position)
    result["days_since_60d_low"] = days_since_low
    result["late_cycle_extension"] = (
        (result["cycle_return_60d"] > 0.25)
        & (result["days_since_60d_low"] > 45)
    )
    return result
```

- [ ] **Step 4: Run cycle tests**

Run:

```bash
pytest tests/test_cycle_indicators.py -v
```

Expected: PASS.

## Task 10: Score Model

**Files:**

- Create: `NASDAQ_QUANT_MODEL/model/score_model.py`
- Test: `tests/test_score_model.py`

- [ ] **Step 1: Add scoring behavior tests**

Append this content to `tests/test_score_model.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.model.score_model import add_market_score


def test_add_market_score_caps_total_between_zero_and_100():
    df = pd.DataFrame(
        {
            "adj_close": [100.0],
            "ma120": [90.0],
            "ma200": [85.0],
            "ma20": [105.0],
            "ma60": [95.0],
            "ma_bullish_alignment": [True],
            "above_ma120": [True],
            "above_ma200": [True],
            "rsi14": [65.0],
            "macd": [2.0],
            "macd_signal": [1.0],
            "macd_hist": [1.0],
            "roc20": [0.05],
            "roc60": [0.12],
            "up_day_ratio_20": [0.60],
            "long_term_up_day_ratio": [0.53],
            "drawdown": [-0.03],
            "distance_ma200": [0.15],
            "atr20": [2.0],
            "volatility20": [0.01],
            "cycle_return_60d": [0.10],
            "cycle_drawdown_60d": [-0.02],
            "new_60d_high": [True],
            "late_cycle_extension": [False],
        },
        index=pd.to_datetime(["2020-01-02"]),
    )

    result = add_market_score(df)

    assert 0 <= result.loc[pd.Timestamp("2020-01-02"), "total_score"] <= 100
    assert result.loc[pd.Timestamp("2020-01-02"), "regime"] == "bull_market"


def test_add_market_score_penalizes_deep_drawdown_and_broken_trend():
    df = pd.DataFrame(
        {
            "adj_close": [70.0],
            "ma120": [100.0],
            "ma200": [110.0],
            "ma20": [80.0],
            "ma60": [90.0],
            "ma_bullish_alignment": [False],
            "above_ma120": [False],
            "above_ma200": [False],
            "rsi14": [35.0],
            "macd": [-2.0],
            "macd_signal": [-1.0],
            "macd_hist": [-1.0],
            "roc20": [-0.10],
            "roc60": [-0.25],
            "up_day_ratio_20": [0.35],
            "long_term_up_day_ratio": [0.53],
            "drawdown": [-0.45],
            "distance_ma200": [-0.36],
            "atr20": [8.0],
            "volatility20": [0.05],
            "cycle_return_60d": [-0.20],
            "cycle_drawdown_60d": [-0.30],
            "new_60d_high": [False],
            "late_cycle_extension": [False],
        },
        index=pd.to_datetime(["2020-01-02"]),
    )

    result = add_market_score(df)

    assert result.loc[pd.Timestamp("2020-01-02"), "total_score"] < 40
    assert result.loc[pd.Timestamp("2020-01-02"), "regime"] == "bear_or_extreme_risk"
```

- [ ] **Step 2: Run scoring tests to verify they fail**

Run:

```bash
pytest tests/test_score_model.py -v
```

Expected: FAIL because `add_market_score` does not exist.

- [ ] **Step 3: Implement score model**

Add this content to `NASDAQ_QUANT_MODEL/model/score_model.py`:

```python
import numpy as np
import pandas as pd


def _clip(series: pd.Series, lower: float, upper: float) -> pd.Series:
    return series.clip(lower=lower, upper=upper)


def add_market_score(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    trend_score = (
        result["above_ma120"].fillna(False).astype(float) * 5
        + result["above_ma200"].fillna(False).astype(float) * 5
        + result["ma_bullish_alignment"].fillna(False).astype(float) * 10
        + (result["adj_close"] > result["ma200"]).fillna(False).astype(float) * 10
        + (result["adj_close"] > result["ma120"]).fillna(False).astype(float) * 10
    )
    result["trend_score"] = _clip(trend_score, 0, 40)

    rsi_score = np.select(
        [
            result["rsi14"].between(50, 70, inclusive="both"),
            result["rsi14"].between(40, 80, inclusive="both"),
        ],
        [5, 3],
        default=1,
    )
    macd_score = ((result["macd"] > result["macd_signal"]) & (result["macd_hist"] > 0)).astype(float) * 5
    roc_score = np.select(
        [result["roc60"].between(0, 0.35, inclusive="both"), result["roc20"] > 0],
        [5, 3],
        default=0,
    )
    up_ratio_score = np.select(
        [
            result["up_day_ratio_20"] >= result["long_term_up_day_ratio"] + 0.03,
            result["up_day_ratio_20"] >= result["long_term_up_day_ratio"] - 0.05,
        ],
        [5, 3],
        default=0,
    )
    result["momentum_score"] = _clip(pd.Series(rsi_score + macd_score + roc_score + up_ratio_score, index=result.index), 0, 20)

    drawdown_score = np.select(
        [
            result["drawdown"] >= -0.10,
            result["drawdown"] >= -0.20,
            result["drawdown"] >= -0.35,
        ],
        [8, 5, 2],
        default=0,
    )
    distance_score = np.select(
        [
            result["distance_ma200"].between(-0.10, 0.30, inclusive="both"),
            result["distance_ma200"].between(-0.25, 0.45, inclusive="both"),
        ],
        [5, 3],
        default=1,
    )
    atr_rank = result["atr20"].rolling(120, min_periods=20).rank(pct=True)
    vol_rank = result["volatility20"].rolling(120, min_periods=20).rank(pct=True)
    atr_score = np.select([atr_rank <= 0.6, atr_rank <= 0.85], [4, 2], default=1)
    vol_score = np.select([vol_rank <= 0.6, vol_rank <= 0.85], [3, 2], default=1)
    result["risk_score"] = _clip(pd.Series(drawdown_score + distance_score + atr_score + vol_score, index=result.index), 0, 20)

    cycle_score = np.select(
        [
            (result["new_60d_high"] == True) & (result["late_cycle_extension"] == False),
            (result["cycle_return_60d"] > 0) & (result["cycle_drawdown_60d"] > -0.10),
            result["cycle_drawdown_60d"] > -0.20,
            result["late_cycle_extension"] == True,
        ],
        [18, 14, 9, 5],
        default=3,
    )
    result["cycle_score"] = _clip(pd.Series(cycle_score, index=result.index), 0, 20)

    result["total_score"] = _clip(
        result["trend_score"] + result["momentum_score"] + result["risk_score"] + result["cycle_score"],
        0,
        100,
    )
    result["regime"] = pd.cut(
        result["total_score"],
        bins=[-0.01, 40, 60, 80, 100],
        labels=["bear_or_extreme_risk", "rising_risk", "normal_trend", "bull_market"],
    ).astype(str)
    return result
```

- [ ] **Step 4: Run scoring tests**

Run:

```bash
pytest tests/test_score_model.py -v
```

Expected: PASS.

## Task 11: Position Sizing and Signals

**Files:**

- Create: `NASDAQ_QUANT_MODEL/model/position_sizing.py`
- Create: `NASDAQ_QUANT_MODEL/model/signal.py`
- Test: `tests/test_position_sizing.py`

- [ ] **Step 1: Write position sizing tests**

Add this content to `tests/test_position_sizing.py`:

```python
import pandas as pd

from NASDAQ_QUANT_MODEL.model.position_sizing import score_to_position
from NASDAQ_QUANT_MODEL.model.signal import add_rebalance_signals


def test_score_to_position_linear_maps_score_to_fraction():
    scores = pd.Series([0, 40, 75, 100], dtype="float64")

    result = score_to_position(scores, mode="linear")

    assert list(result) == [0.0, 0.4, 0.75, 1.0]


def test_score_to_position_bucket_uses_midpoint_allocations():
    scores = pd.Series([20, 50, 70, 90], dtype="float64")

    result = score_to_position(scores, mode="bucket")

    assert list(result) == [0.10, 0.35, 0.65, 0.90]


def test_add_rebalance_signals_marks_weekly_rows():
    dates = pd.date_range("2020-01-01", periods=10, freq="B")
    df = pd.DataFrame({"target_position": [0.5] * 10}, index=dates)

    result = add_rebalance_signals(df, frequency="W-FRI")

    assert result["rebalance_signal"].sum() >= 1
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_position_sizing.py -v
```

Expected: FAIL because position sizing modules are missing.

- [ ] **Step 3: Implement position sizing**

Add this content to `NASDAQ_QUANT_MODEL/model/position_sizing.py`:

```python
import numpy as np
import pandas as pd


def score_to_position(scores: pd.Series, mode: str = "linear") -> pd.Series:
    scores = scores.astype(float).clip(0, 100)
    if mode == "linear":
        return scores / 100
    if mode == "bucket":
        return pd.Series(
            np.select(
                [scores < 40, scores < 60, scores < 80, scores <= 100],
                [0.10, 0.35, 0.65, 0.90],
                default=0.0,
            ),
            index=scores.index,
            dtype="float64",
        )
    raise ValueError(f"unsupported position mode: {mode}")
```

- [ ] **Step 4: Implement signal helper**

Add this content to `NASDAQ_QUANT_MODEL/model/signal.py`:

```python
import pandas as pd


def add_rebalance_signals(df: pd.DataFrame, frequency: str = "W-FRI") -> pd.DataFrame:
    result = df.copy()
    marker = pd.Series(1, index=result.index)
    rebalance_dates = marker.resample(frequency).last().dropna().index
    result["rebalance_signal"] = result.index.isin(rebalance_dates)
    return result
```

- [ ] **Step 5: Run position sizing tests**

Run:

```bash
pytest tests/test_position_sizing.py -v
```

Expected: PASS.

## Task 12: Backtest Metrics

**Files:**

- Create: `NASDAQ_QUANT_MODEL/backtest/metrics.py`
- Test: `tests/test_backtest_metrics.py`

- [ ] **Step 1: Write metric tests**

Add this content to `tests/test_backtest_metrics.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_backtest_metrics.py -v
```

Expected: FAIL because metrics are missing.

- [ ] **Step 3: Implement metrics**

Add this content to `NASDAQ_QUANT_MODEL/backtest/metrics.py`:

```python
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
```

- [ ] **Step 4: Run metric tests**

Run:

```bash
pytest tests/test_backtest_metrics.py -v
```

Expected: PASS.

## Task 13: Backtest Engine and Strategies

**Files:**

- Create: `NASDAQ_QUANT_MODEL/backtest/engine.py`
- Create: `NASDAQ_QUANT_MODEL/backtest/strategies.py`
- Test: `tests/test_backtest_engine.py`

- [ ] **Step 1: Write backtest engine tests**

Add this content to `tests/test_backtest_engine.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_backtest_engine.py -v
```

Expected: FAIL because engine and strategies are missing.

- [ ] **Step 3: Implement strategies**

Add this content to `NASDAQ_QUANT_MODEL/backtest/strategies.py`:

```python
import pandas as pd


def buy_and_hold_positions(index: pd.Index) -> pd.Series:
    return pd.Series(1.0, index=index, dtype="float64")


def fixed_position(index: pd.Index, position: float = 0.7) -> pd.Series:
    return pd.Series(float(position), index=index, dtype="float64")
```

- [ ] **Step 4: Implement backtest engine**

Add this content to `NASDAQ_QUANT_MODEL/backtest/engine.py`:

```python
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
```

- [ ] **Step 5: Run backtest engine tests**

Run:

```bash
pytest tests/test_backtest_engine.py -v
```

Expected: PASS.

## Task 14: Stress Test Summary

**Files:**

- Create: `NASDAQ_QUANT_MODEL/backtest/stress_test.py`
- Test: `tests/test_stress_test.py`

- [ ] **Step 1: Write stress test tests**

Add this content to `tests/test_stress_test.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_stress_test.py -v
```

Expected: FAIL because stress test module is missing.

- [ ] **Step 3: Implement stress test helper**

Add this content to `NASDAQ_QUANT_MODEL/backtest/stress_test.py`:

```python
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
```

- [ ] **Step 4: Run stress test tests**

Run:

```bash
pytest tests/test_stress_test.py -v
```

Expected: PASS.

## Task 15: Charts and Report

**Files:**

- Create: `NASDAQ_QUANT_MODEL/visualization/charts.py`
- Create: `NASDAQ_QUANT_MODEL/visualization/report.py`
- Test: `tests/test_report.py`

- [ ] **Step 1: Write report tests**

Add this content to `tests/test_report.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_report.py -v
```

Expected: FAIL because report module is missing.

- [ ] **Step 3: Implement report renderer**

Add this content to `NASDAQ_QUANT_MODEL/visualization/report.py`:

```python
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
```

- [ ] **Step 4: Implement chart helpers**

Add this content to `NASDAQ_QUANT_MODEL/visualization/charts.py`:

```python
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_score(df: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 5))
    df["total_score"].plot(ax=ax, title="NASDAQ Market Score")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Score")
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def plot_equity_curves(curves: dict[str, pd.Series], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 5))
    for name, series in curves.items():
        series.plot(ax=ax, label=name)
    ax.set_title("Strategy Equity Curves")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
```

- [ ] **Step 5: Run report tests**

Run:

```bash
pytest tests/test_report.py -v
```

Expected: PASS.

## Task 16: Main Pipeline

**Files:**

- Create: `NASDAQ_QUANT_MODEL/main.py`
- Modify: `README.md`

- [ ] **Step 1: Implement main pipeline**

Add this content to `NASDAQ_QUANT_MODEL/main.py`:

```python
from pathlib import Path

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
from NASDAQ_QUANT_MODEL.visualization.charts import plot_equity_curves, plot_score
from NASDAQ_QUANT_MODEL.visualization.report import render_markdown_report


def build_indicator_frame(prices):
    frame = add_trend_indicators(prices)
    frame = add_momentum_indicators(frame)
    frame = add_risk_indicators(frame)
    frame = add_cycle_indicators(frame)
    frame = add_market_score(frame)
    frame["target_position"] = score_to_position(frame["total_score"], mode="linear")
    return frame


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    daily = download_daily_prices(DEFAULT_TICKER, DEFAULT_START_DATE)
    weekly = resample_ohlcv(daily, "W-FRI")
    monthly = resample_ohlcv(daily, "M")

    save_frame(daily, DATA_DIR / "nasdaq_quant_model.sqlite", "price_daily")
    save_frame(weekly, DATA_DIR / "nasdaq_quant_model.sqlite", "price_weekly")
    save_frame(monthly, DATA_DIR / "nasdaq_quant_model.sqlite", "price_monthly")

    model_frame = build_indicator_frame(daily).dropna(subset=["total_score"])
    save_frame(model_frame, DATA_DIR / "nasdaq_quant_model.sqlite", "market_score")

    price = model_frame["adj_close"]
    dynamic = run_position_backtest(price, model_frame["target_position"], initial_capital=DEFAULT_INITIAL_CAPITAL)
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

    plot_score(model_frame, OUTPUT_DIR / "market_score.png")
    plot_equity_curves(
        {
            "buy_and_hold": buy_hold["equity"],
            "fixed_70_30": fixed_70["equity"],
            "dynamic_score": dynamic["equity"],
        },
        OUTPUT_DIR / "equity_curves.png",
    )

    report = render_markdown_report(strategy_metrics, stress_summaries)
    Path(OUTPUT_DIR / "backtest_report.md").write_text(report, encoding="utf-8")
    print(f"Report written to {OUTPUT_DIR / 'backtest_report.md'}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run full test suite before live data**

Run:

```bash
pytest -v
```

Expected: PASS.

- [ ] **Step 3: Run pipeline**

Run:

```bash
python -m NASDAQ_QUANT_MODEL.main
```

Expected:

```text
Report written to .../output/backtest_report.md
```

This command requires network access because it downloads QQQ data through yfinance.

## Task 17: Final Verification Checklist

**Files:**

- Read: `docs/superpowers/specs/2026-07-19-nasdaq-quant-model-design.md`
- Read: `output/backtest_report.md`
- Read: `output/market_score.png`
- Read: `output/equity_curves.png`

- [ ] **Step 1: Run unit tests**

Run:

```bash
pytest -v
```

Expected: all tests pass.

- [ ] **Step 2: Run full pipeline**

Run:

```bash
python -m NASDAQ_QUANT_MODEL.main
```

Expected: report and chart files are created under `output/`.

- [ ] **Step 3: Inspect generated report**

Open `output/backtest_report.md` and verify it includes:

```text
# NASDAQ Quant Model Backtest Report
## Strategy Metrics
### buy_and_hold
### fixed_70_30
### dynamic_score
## Stress Tests
```

- [ ] **Step 4: Verify spec coverage**

Confirm these design requirements are implemented:

- QQQ adjusted daily data.
- Weekly and monthly bars.
- Trend, momentum, risk, and cycle indicators.
- NASDAQ Market Score from 0 to 100.
- Target position mapping.
- Buy-and-hold, fixed 70/30, and dynamic score strategies.
- CAGR, maximum drawdown, Sharpe ratio, win rate, Calmar ratio.
- Stress test summaries.
- Score and equity curve charts.

## Execution Notes

- The current workspace is not a git repository, so commit steps are intentionally omitted.
- Network-dependent commands should be run only after unit tests pass.
- If yfinance is unavailable, create a small cached CSV fixture later, but do not change the core indicator and backtest tests.
- Keep thresholds in `scoring.yaml` or clearly named constants; do not bury tuning values inside unrelated code.
