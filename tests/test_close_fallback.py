"""Offline tests for completed_closes(): Yahoo's empty newest close is filled from Alpaca.
No network, no orders. Run: python3 tests/test_close_fallback.py"""
import importlib.util, os
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load():
    os.environ["BOT_MODE"] = "paper"
    spec = importlib.util.spec_from_file_location("bot_fallback", ROOT / "bot" / "run_bot.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def yahoo_frame(days, blank_last):
    """Fake yf.download result: 300 sessions, the last completed one optionally empty, plus today's partial bar."""
    idx = days
    px = pd.DataFrame({"SPY": np.linspace(100, 130, len(idx)), "SSO": np.linspace(40, 60, len(idx))}, index=idx)
    if blank_last:
        px.iloc[-2] = np.nan      # newest completed session: empty close (the Yahoo glitch)
    return pd.concat({"Close": px}, axis=1)


class FakeResp:
    def __init__(self, payload): self.payload = payload
    def raise_for_status(self): pass
    def json(self): return self.payload


def run(blank_last, alpaca_ok=True):
    m = load()
    today = pd.Timestamp.now(tz=m.ET).normalize().tz_localize(None)
    days = pd.bdate_range(end=today, periods=300)
    if days[-1] != today:                # make the last row "today" (partial bar)
        days = days[1:].append(pd.DatetimeIndex([today]))
    last_done = days[-2]
    m.yf.download = lambda *a, **k: yahoo_frame(days, blank_last)
    m.yf.set_tz_cache_location = lambda *a: None
    calls = []

    def fake_get(url, **kw):
        calls.append(url)
        if not alpaca_ok:
            raise RuntimeError("alpaca down")
        t = (last_done + pd.Timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        return FakeResp({"bars": {"SPY": [{"t": t, "c": 131.5}], "SSO": [{"t": t, "c": 61.25}]}})
    m.requests.get = fake_get
    return m.completed_closes(["SPY", "SSO"]), last_done, today, calls


def test_no_gap_no_alpaca_call():
    d, last_done, today, calls = run(blank_last=False)
    assert d.index[-1] == last_done and today not in d.index and not calls


def test_gap_filled_from_alpaca():
    d, last_done, _, calls = run(blank_last=True)
    assert len(calls) == 1
    assert d.index[-1] == last_done, d.tail()
    assert d.at[last_done, "SPY"] == 131.5 and d.at[last_done, "SSO"] == 61.25


def test_gap_dropped_when_alpaca_fails():
    d, last_done, _, _ = run(blank_last=True, alpaca_ok=False)
    assert d.index[-1] < last_done and not d.isna().any().any()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
    print("all close-fallback tests passed")
