import pandas as pd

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
    import yfinance as yf

    raw = yf.download(ticker, start=start, auto_adjust=False, progress=False)
    if raw.empty:
        raise ValueError(f"no data downloaded for ticker {ticker}")
    normalized = normalize_yfinance_columns(raw)
    return validate_price_frame(normalized)
