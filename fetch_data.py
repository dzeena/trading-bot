"""
Download 1-minute SPY & QQQ bars (incl. extended hours) from Alpaca and cache them as CSV
in data/ (git-ignored). Resumable: one file per symbol-year; finished years are skipped.
    python3 fetch_data.py [start_year] [SYM1,SYM2,...]   (default SPY,QQQ)
"""
import os, sys, datetime as dt
import pandas as pd
import alpaca

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def fetch(sym, year, today):
    path = os.path.join(OUT, f"{sym}_{year}.csv")
    if os.path.exists(path) and year < today.year:
        return path
    start, end = f"{year}-01-01", min(dt.date(year, 12, 31), today - dt.timedelta(days=1)).isoformat()
    for feed in ("sip", "iex"):
        try:
            df = alpaca.bars_1m(sym, start, end, feed=feed)
        except Exception as e:
            print(f"  {sym} {year} feed={feed} failed: {e}"); continue
        if len(df):
            df.index.name = "ts"
            df.to_csv(path); print(f"  {sym} {year}: {len(df)} bars ({feed})", flush=True)
            return path
    raise RuntimeError(f"no data for {sym} {year}")


def load(sym, start_year=2018):
    files = sorted(f for f in os.listdir(OUT) if f.startswith(sym + "_"))
    parts = [pd.read_csv(os.path.join(OUT, f), index_col=0) for f in files
             if int(f[len(sym) + 1:len(sym) + 5]) >= start_year]
    df = pd.concat(parts)
    df.index = pd.DatetimeIndex(pd.to_datetime(df.index, utc=True)).tz_convert("America/New_York")
    return df[~df.index.duplicated()].sort_index()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 2018
    today = dt.date.today()
    syms = sys.argv[2].split(",") if len(sys.argv) > 2 else ["SPY", "QQQ"]
    for sym in syms:
        for y in range(y0, today.year + 1):
            fetch(sym, y, today)
