"""Market data via Yahoo Finance (free; 5m bars limited to the last ~60 days)."""
import yfinance as yf, pandas as pd

def load(symbol, interval="5m", period="60d"):
    df = yf.download(symbol, period=period, interval=interval, progress=False,
                     auto_adjust=False, prepost=True)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    df.index = df.index.tz_convert("America/New_York")
    return df


def load_1m(symbol, days=29, csv=None):
    """1-minute bars. Yahoo only serves the last ~30 days (7 days per request).
    For real testing pass csv= a file with columns ts,Open,High,Low,Close[,Volume]
    (e.g. a Databento / FirstRate / broker export of continuous ES or NQ futures)."""
    import datetime as dt
    if csv:
        df = pd.read_csv(csv, parse_dates=[0], index_col=0)
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        df.index = df.index.tz_convert("America/New_York")
        return df[["Open", "High", "Low", "Close"]].sort_index()
    end = dt.datetime.now(dt.timezone.utc); parts = []
    start_limit = end - dt.timedelta(days=days)
    e = end
    while e > start_limit:
        s = max(e - dt.timedelta(days=7), start_limit)
        d = yf.download(symbol, start=s, end=e, interval="1m", progress=False, prepost=True)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        if len(d): parts.append(d)
        e = s
    df = pd.concat(parts).sort_index()
    df = df[~df.index.duplicated()][["Open", "High", "Low", "Close"]].dropna()
    df.index = df.index.tz_convert("America/New_York")
    return df
