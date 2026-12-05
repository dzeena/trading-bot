"""
Liquidity-sweep -> market-structure-shift -> fair-value-gap strategy (NY AM session).

This is the commonly taught "TJR / ICT-style" intraday model, written as explicit,
testable rules. All times are US/Eastern.

Rules (long side; short side is the mirror image):
  1. Key liquidity levels for the day: Asia session high/low (18:00-00:00),
     London high/low (02:00-05:00), previous RTH day high/low.
  2. During the trade window (default 09:30-11:30) price SWEEPS a level:
     a bar's low trades below a key LOW level (stops taken out).
  3. Within `mss_lookahead` bars, a bar CLOSES above the most recent confirmed
     swing high (market-structure shift / change of character).
  4. The displacement leg that caused the break left a bullish FAIR VALUE GAP
     (3-candle gap: low[i] > high[i-2]). Place a limit buy at the FVG
     (top or midpoint, configurable).
  5. Stop = lowest low since the sweep minus a buffer. Target = entry + rr * risk.
  6. One trade per day. Unfilled orders cancel at window end. Flat by 15:55.
"""
from dataclasses import dataclass, field
from datetime import time
import pandas as pd
import numpy as np


@dataclass
class Params:
    window_start: time = time(9, 30)
    window_end: time = time(11, 30)
    flat_time: time = time(15, 55)
    levels: tuple = ("asia", "london", "pdh")   # which liquidity pools count
    swing_n: int = 2            # bars each side for a confirmed pivot
    mss_lookahead: int = 12     # bars after sweep to get the structure break
    entry: str = "mid"          # "edge" (shallow FVG edge) or "mid" (50% of gap)
    rr: float = 2.0             # reward:risk
    stop_buffer_ticks: int = 2
    tick: float = 0.25
    min_risk_atr: float = 0.5   # skip setups whose stop is < 0.5x ATR(14) (noise)
    max_risk_atr: float = 4.0   # ...or > 4x ATR (poor R:R / oversized)
    sides: tuple = ("long", "short")


def session_levels(df: pd.DataFrame) -> pd.DataFrame:
    """Per trading date: Asia, London, previous-day RTH high/low."""
    idx = df.index
    d = idx.date
    t = idx.time
    out = {}
    dates = sorted(set(d))
    # Asia session that precedes date D runs 18:00 on D-1 to 00:00 on D
    asia_key = pd.Series(idx + pd.Timedelta(hours=6), index=idx).dt.date.values
    asia_mask = (t >= time(18, 0))
    london_mask = (t >= time(2, 0)) & (t < time(5, 0))
    rth_mask = (t >= time(9, 30)) & (t < time(16, 0))
    asia = df[asia_mask].groupby(asia_key[asia_mask]).agg(asia_hi=("High", "max"), asia_lo=("Low", "min"))
    lon = df[london_mask].groupby(d[london_mask]).agg(london_hi=("High", "max"), london_lo=("Low", "min"))
    rth = df[rth_mask].groupby(d[rth_mask]).agg(rth_hi=("High", "max"), rth_lo=("Low", "min"))
    lv = pd.DataFrame(index=pd.Index(dates, name="date"))
    lv = lv.join(asia).join(lon).join(rth)
    lv["pdh_hi"] = lv["rth_hi"].shift(1)
    lv["pdh_lo"] = lv["rth_lo"].shift(1)
    return lv


def _pivots(h, l, n):
    """Confirmed pivot highs/lows. A pivot at i is known only at bar i+n."""
    N = len(h)
    ph = np.full(N, np.nan); pl = np.full(N, np.nan)
    for i in range(n, N - n):
        if h[i] == h[i - n:i + n + 1].max():
            ph[i + n] = h[i]          # recorded at confirmation bar (no lookahead)
        if l[i] == l[i - n:i + n + 1].min():
            pl[i + n] = l[i]
    return ph, pl


def find_setups(df: pd.DataFrame, p: Params):
    """Yield candidate orders, one per day max: dict(time, side, entry, stop, target)."""
    lv = session_levels(df)
    setups = []
    for date, day in df.groupby(df.index.date):
        if date not in lv.index:
            continue
        L = lv.loc[date]
        lows = [L[f"{k}_lo"] for k in p.levels if pd.notna(L.get(f"{k}_lo"))]
        highs = [L[f"{k}_hi"] for k in p.levels if pd.notna(L.get(f"{k}_hi"))]
        if not lows or not highs:
            continue
        # use the full day (incl. pre-market) for pivots so structure exists at the open
        h, l, c = day["High"].values, day["Low"].values, day["Close"].values
        tr = np.maximum(h - l, np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1)))
        atr = pd.Series(tr).rolling(14, min_periods=5).mean().values
        ph, pl = _pivots(h, l, p.swing_n)
        last_ph = pd.Series(ph).ffill().values
        last_pl = pd.Series(pl).ffill().values
        tt = day.index.time
        in_win = np.array([(x >= p.window_start) and (x < p.window_end) for x in tt])
        found = None
        wi = np.where(in_win)[0]
        if len(wi) == 0:
            continue
        win_start = wi[0]
        for i in wi:
            for side in p.sides:
                # sweep = first time today's window trades through an untouched level
                prior = slice(win_start, i)
                if side == "long":
                    pmin = l[prior].min() if i > win_start else np.inf
                    swept = any(l[i] < x <= pmin for x in lows)
                else:
                    pmax = h[prior].max() if i > win_start else -np.inf
                    swept = any(h[i] > x >= pmax for x in highs)
                if not swept:
                    continue
                # look for structure shift after the sweep
                ext = l[i] if side == "long" else h[i]
                for j in range(i + 1, min(i + 1 + p.mss_lookahead, len(day))):
                    if not in_win[j]:
                        break
                    ext = min(ext, l[j]) if side == "long" else max(ext, h[j])
                    ref = last_ph[i] if side == "long" else last_pl[i]   # structure level at time of sweep
                    if np.isnan(ref):
                        break
                    broke = c[j] > ref if side == "long" else c[j] < ref
                    if not broke:
                        continue
                    # newest FVG in the displacement leg (bars i..j)
                    fvg = None
                    for k in range(j, max(i + 1, 2) - 1, -1):
                        if side == "long" and l[k] > h[k - 2]:
                            fvg = (h[k - 2], l[k]); break
                        if side == "short" and h[k] < l[k - 2]:
                            fvg = (h[k], l[k - 2]); break
                    if fvg is None:
                        break
                    lo, hi = fvg
                    if side == "long":
                        entry = hi if p.entry == "edge" else (lo + hi) / 2
                        stop = ext - p.stop_buffer_ticks * p.tick
                        risk = entry - stop
                        target = entry + p.rr * risk
                    else:
                        entry = lo if p.entry == "edge" else (lo + hi) / 2
                        stop = ext + p.stop_buffer_ticks * p.tick
                        risk = stop - entry
                        target = entry - p.rr * risk
                    if p.min_risk_atr * atr[j] <= risk <= p.max_risk_atr * atr[j]:
                        found = dict(date=date, placed=day.index[j], bar=j, side=side,
                                     entry=round(entry / p.tick) * p.tick, stop=stop,
                                     target=target, risk=risk)
                    break
                if found:
                    break
            if found:
                break
        if found:
            setups.append((found, day))
    return setups
