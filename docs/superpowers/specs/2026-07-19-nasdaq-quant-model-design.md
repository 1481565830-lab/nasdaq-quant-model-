# Nasdaq 100 Quantitative Investment Model Design

Date: 2026-07-19

## 1. Objective

Build a long-term Nasdaq 100 quantitative investment model using QQQ ETF as the tradable proxy. The model does not forecast short-term daily direction. Its purpose is to identify long-term trend regimes, reduce large drawdowns, and dynamically manage exposure through a transparent 0-100 point market score.

The core success criteria are:

- Reduce maximum drawdown versus buy-and-hold QQQ.
- Preserve long-term participation in major Nasdaq bull markets.
- Achieve either higher CAGR than QQQ buy-and-hold, or similar CAGR with materially lower drawdown.
- Keep the rules interpretable and avoid overfitting.

## 2. Research Asset and Data

Primary asset:

- Ticker: QQQ
- Instrument: Invesco Nasdaq 100 ETF
- Price field: Adjusted Close
- Frequency: Daily raw data
- Historical range: From QQQ inception in 1999 to present

Derived bars:

- Daily K-line from raw adjusted daily data.
- Weekly K-line ending on the final trading day of each week.
- Monthly K-line ending on the final trading day of each month.

Adjusted Close is the main price series for return, indicator, and backtest calculations to avoid distortions from dividends and splits. Raw OHLCV can still be stored for charting and ATR-style calculations.

Data sources:

- Primary: yfinance.
- Cross-check candidates: Invesco QQQ official performance data, FRED Nasdaq-100 / Nasdaq-100 Total Return series.

## 3. Project Structure

```text
NASDAQ_QUANT_MODEL/
  config/
    settings.py
    scoring.yaml
  data/
    downloader.py
    storage.py
    resample.py
    validation.py
  indicators/
    trend.py
    momentum.py
    risk.py
    cycle.py
  model/
    score_model.py
    position_sizing.py
    signal.py
  backtest/
    engine.py
    strategies.py
    metrics.py
    stress_test.py
  visualization/
    charts.py
    report.py
  tests/
  main.py
```

This structure separates data, indicators, scoring, portfolio simulation, and reporting. Each module should expose small, testable functions and avoid hidden global state.

## 4. Database Design

Initial storage should use SQLite plus optional CSV or Parquet exports. SQLite is enough for a single-asset research system and keeps the first implementation simple.

### asset

- asset_id
- ticker
- name
- asset_type
- start_date
- source

### price_daily

- date
- ticker
- open
- high
- low
- close
- adj_close
- volume
- dividend
- split

### price_weekly

- week_end
- ticker
- open
- high
- low
- close
- adj_close
- volume

### price_monthly

- month_end
- ticker
- open
- high
- low
- close
- adj_close
- volume

### indicator_daily

- date
- ticker
- ma20
- ma60
- ma120
- ma200
- rsi14
- macd
- macd_signal
- macd_hist
- roc20
- roc60
- atr20
- volatility20
- drawdown
- distance_ma200
- up_day_ratio_20
- up_day_ratio_60
- long_term_up_day_ratio

### indicator_weekly

- week_end
- ticker
- ma30w
- weekly_trend_state

### indicator_monthly

- month_end
- ticker
- ma12m
- monthly_trend_state

### market_score

- date
- ticker
- trend_score
- momentum_score
- risk_score
- cycle_score
- total_score
- target_position
- regime

### backtest_result

- date
- strategy_name
- equity
- position
- cash
- daily_return
- drawdown
- turnover

## 5. Scoring Model

The final score is named NASDAQ Market Score and ranges from 0 to 100.

```text
NASDAQ Market Score =
  Trend Score      40
+ Momentum Score   20
+ Risk Score       20
+ Cycle Score      20
```

The first version should use fixed, explainable rules. Parameter optimization comes only after the baseline model is complete and verified.

## 6. Trend Score: 40 Points

Trend is the highest-weighted component because the model is a long-term trend-following system.

| Component | Points | Rule |
| --- | ---: | --- |
| Daily long-term trend | 10 | Adjusted Close above MA120 or MA200 receives higher score. |
| Moving average alignment | 10 | MA20 > MA60 > MA120 receives full score; partial alignment receives partial score. |
| Weekly trend | 10 | Weekly close above 30-week moving average receives higher score. |
| Monthly trend | 10 | Monthly close above 12-month moving average receives higher score. |

Trend interpretation:

- 30-40: Strong bull trend.
- 20-30: Normal upward or recovering trend.
- 10-20: Unstable or weakening trend.
- 0-10: Bearish trend.

## 7. Momentum Score: 20 Points

Momentum checks whether the trend is healthy rather than exhausted.

| Component | Points | Rule |
| --- | ---: | --- |
| RSI14 | 5 | 50-70 is healthy; above 80 is overheated; below 40 is weak. |
| MACD | 5 | MACD above signal and improving histogram receives higher score. |
| ROC20 / ROC60 | 5 | Positive medium-term return receives higher score; excessive acceleration receives partial penalty. |
| Up-day ratio | 5 | Rolling positive-day ratio is compared with the asset's own long-term baseline. |

The up-day ratio must be calculated from the local QQQ history instead of hard-coded as 55:45.

```text
up_day = adj_close_today > adj_close_yesterday
up_day_ratio_20 = rolling 20-day positive days / 20
up_day_ratio_60 = rolling 60-day positive days / 60
long_term_up_day_ratio = all historical positive days / all valid trading days
```

The scoring rule:

- Rolling ratio above long-term baseline by at least 3 percentage points: strong.
- Rolling ratio near baseline: normal.
- Rolling ratio below long-term baseline by at least 5 percentage points: weak.

## 8. Risk Score: 20 Points

Risk score is defensive. Higher risk means lower score.

| Component | Points | Rule |
| --- | ---: | --- |
| Current drawdown | 8 | Larger drawdown receives lower risk score. |
| Distance from MA200 | 5 | More than 30% above MA200 triggers overextension penalty. |
| ATR20 | 4 | Rising ATR relative to recent history reduces score. |
| 20-day volatility | 3 | Abnormal standard deviation reduces score. |

Important correction: drawdown becoming larger means market risk is higher, not lower. If the model later adds an oversold opportunity module, that should be separate from the risk score.

## 9. Cycle Score: 20 Points

The cycle module quantifies wave-like market structure without manual wave drawing.

The first implementation should use a ZigZag-style swing detector or local high/low detector to segment the market into upward and corrective legs.

Tracked features:

- Up-leg duration.
- Correction duration.
- Up-leg percentage gain.
- Correction percentage drawdown.
- New high confirmation.
- Break of previous swing low.
- Acceleration versus prior up-leg.
- Distance from long-term moving average during the current leg.

Interpretation:

| Cycle State | Points |
| --- | ---: |
| Early trend restart or breakout after correction | 15-20 |
| Healthy middle-stage uptrend | 12-16 |
| Controlled correction in a larger bull trend | 8-12 |
| Possible fifth-wave acceleration or overextension | 3-8 |
| Structural breakdown below key swing low | 0-5 |

This module should not claim to perfectly label Elliott waves. Its job is to estimate whether the market is in an early trend, middle trend, late acceleration, or breakdown phase.

## 10. Position Management

The target position is derived from NASDAQ Market Score.

| Score Range | Regime | Target Position |
| --- | --- | --- |
| 80-100 | Bull market | 80%-100% |
| 60-80 | Normal trend | 50%-80% |
| 40-60 | Rising risk | 20%-50% |
| 0-40 | Bear market or extreme risk | 0%-20% |

The initial implementation should support two mapping modes:

- Bucket mode: use the four explicit score bands.
- Linear mode: target_position = score / 100.

Recommended default:

- Use linear mode with min/max clipping.
- Rebalance weekly.
- Use daily data to calculate score.
- Execute trades on the next available trading day to avoid look-ahead bias.
- Limit one rebalance change to a maximum of 20 percentage points unless score falls below 40.
- Require 3 consecutive trading days of score confirmation before major risk-on increases.

## 11. Backtest Design

Backtest strategies:

1. Buy and Hold
   - 100% QQQ exposure.

2. Fixed 70/30
   - 70% QQQ and 30% cash.
   - Monthly rebalance.

3. Dynamic Score Strategy
   - Target exposure determined by NASDAQ Market Score.
   - Weekly rebalance by default.
   - Next-bar execution.

Backtest assumptions:

- Initial capital: 100,000.
- Transaction cost: configurable, default 0.02%-0.05%.
- Slippage: configurable, default 0.02%.
- Cash return: default 0 for baseline; later versions can add Treasury bill yield.
- No leverage in v1.
- No short selling in v1.
- All signals use only information available at or before signal date.

Metrics:

- Cumulative return.
- CAGR.
- Maximum drawdown.
- Sharpe ratio.
- Win rate.
- Annual returns.
- Equity curve.
- Drawdown curve.
- Turnover.
- Calmar ratio.

## 12. Stress Tests

The model must evaluate these periods separately:

- 2000-03 to 2002-10: dot-com bubble collapse.
- 2007-10 to 2009-03: global financial crisis.
- 2018-09 to 2018-12: rate-hike and tech-stock correction.
- 2020-02 to 2020-04: COVID crash.
- 2021-11 to 2022-12: Fed tightening cycle.
- 2023-01 to 2026-07: AI-driven bull market.

For each period, the report should answer:

- When did the model reduce exposure?
- What was the minimum exposure?
- Did drawdown improve versus buy-and-hold?
- Did the model exit too early or re-enter too late?
- How long did it take to recover risk exposure?

## 13. Reporting and Visualization

Final output should include:

- NASDAQ Market Score chart.
- QQQ adjusted price chart with moving averages.
- Buy/sell or rebalance signal chart.
- Position exposure chart.
- Equity curve comparison across all three strategies.
- Drawdown comparison chart.
- Annual return table.
- Stress-test report.
- Model optimization suggestions.

The first version can generate static Matplotlib charts and a Markdown or HTML report. Interactive dashboards can be added after the baseline model is validated.

## 14. Development Principles

- Prefer explainable rules over fitted black-box models.
- Avoid optimizing parameters before the baseline works.
- Keep all thresholds in configuration files.
- Write tests for return calculation, resampling, indicator calculation, scoring, position mapping, and backtest metrics.
- Use adjusted prices for return and indicator calculations.
- Check for missing data and duplicated dates before every backtest.
- Treat lower drawdown as the primary goal, not maximum annual return.

## 15. Implementation Phases

Phase 1: Data foundation

- Download QQQ daily data.
- Validate adjusted price fields.
- Store daily data.
- Generate weekly and monthly bars.

Phase 2: Indicator engine

- Implement trend, momentum, risk, and cycle indicators.
- Validate indicators on known dates.

Phase 3: Scoring engine

- Implement 100-point NASDAQ Market Score.
- Implement regime labeling and position mapping.

Phase 4: Backtest engine

- Implement Buy and Hold, Fixed 70/30, and Dynamic Score Strategy.
- Add transaction cost, slippage, and next-bar execution.

Phase 5: Reporting

- Generate charts, yearly tables, stress-test summaries, and final report.

Phase 6: Robustness analysis

- Compare weekly versus monthly rebalancing.
- Test MA120 versus MA200.
- Test score bucket versus linear position mapping.
- Test parameter sensitivity without selecting only the best historical result.

## 16. Open Decisions Before Implementation

The default design choices are:

- Python stack: pandas, numpy, yfinance, matplotlib, SQLite.
- Backtest style: custom vectorized engine for v1, with optional later comparison to vectorbt.
- Rebalance frequency: weekly.
- Execution: next trading day.
- Position mapping: linear score-to-position with defensive constraints.

These choices can be changed before implementation, but they are specific enough to start building a clean first version.
