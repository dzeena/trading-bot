"""
Alpaca connection: paper trading + historical 1-minute data (years of SPY/QQQ, free).
Keys are injected by the cloud environment's network secrets, so the code sends placeholders;
locally, set APCA_API_KEY_ID / APCA_API_SECRET_KEY instead.
"""
import os, requests, pandas as pd

DATA = "https://data.alpaca.markets/v2"
PAPER = "https://paper-api.alpaca.markets/v2"   # paper only; live URL deliberately not included
H = {"APCA-API-KEY-ID": os.getenv("APCA_API_KEY_ID", "placeholder"),
     "APCA-API-SECRET-KEY": os.getenv("APCA_API_SECRET_KEY", "placeholder")}


def account():
    r = requests.get(f"{PAPER}/account", headers=H, timeout=20); r.raise_for_status(); return r.json()


def bars_1m(symbol, start, end, feed="sip"):
    """1-minute bars incl. extended hours, America/New_York index (OHLC columns like Yahoo)."""
    out, token = [], None
    while True:
        q = dict(timeframe="1Min", start=start, end=end, limit=10000, adjustment="split", feed=feed)
        if token: q["page_token"] = token
        r = requests.get(f"{DATA}/stocks/{symbol}/bars", headers=H, params=q, timeout=60)
        r.raise_for_status(); j = r.json()
        out += j.get("bars") or []
        token = j.get("next_page_token")
        if not token: break
    cols = ["Open", "High", "Low", "Close", "Volume"]
    if not out:
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], tz="America/New_York"))
    df = pd.DataFrame(out).rename(columns=dict(t="ts", o="Open", h="High", l="Low", c="Close", v="Volume"))
    df.index = pd.DatetimeIndex(pd.to_datetime(df.pop("ts"), utc=True)).tz_convert("America/New_York")
    return df[cols]


if __name__ == "__main__":
    a = account()
    print("Connected to PAPER account", a["account_number"], "equity", a["equity"], "status", a["status"])
    print(bars_1m("QQQ", "2024-01-02", "2024-01-03").tail(3))
