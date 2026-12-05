"""
TJR "updated strategy (2026)" encoded as explicit rules, from the video transcript.

  Step 1  DRAW ON LIQUIDITY: session highs/lows (Asia 18:00-00:00, London 02:00-05:00,
          previous RTH day), 1-hour and 4-hour swing highs/lows that have not been taken.
          A SWEEP = price trades through one of those untaken levels.
          A sweep on EITHER index (NQ or ES) counts. Pre-market sweeps count, but
          no entries before 09:30 ("I want to wait until market actually opens").
  Step 2  REVERSAL: 5-minute break of structure (close beyond the most recent swing)
          or 5-minute inverse fair value gap, in the direction opposite the sweep.
  Filter  SMT ALIGNMENT: ES and NQ must BOTH be in the same 5-minute trend
          ("if the two indexes are not aligned, I do not want to take a trade").
  Step 3  CONTINUATION / 5m retrace: on the 1-minute, a break of structure AGAINST
          the new trend (the pullback)...
  Step 4  ...then a 1-minute break of structure (or 1m inverse FVG) back WITH the trend.
          ENTER at the close of that 1-minute candle.
  Stop    beyond the pullback's extreme ("stops above the second high").
  Target  the next untaken draws on liquidity. Partial at the first draw >= 1R,
          stop to break-even, rest at the next draw ("took my first profit and then
          moved my stop loss to break even").
  Time    done for the day by `entry_end` (he says 10:20-10:30 if nothing aligns).
          One trade per day.

Everything is computed only from bars that have CLOSED at decision time (no lookahead).
"""
from dataclasses import dataclass
from datetime import time
import numpy as np
import pandas as pd


@dataclass
class TJRParams:
    sweep_start: time = time(8, 0)      # pre-market manipulation allowed from here
    entry_start: time = time(9, 30)
    entry_end: time = time(11, 0)
    flat_time: time = time(15, 55)
    swing_n_5m: int = 2
    swing_n_1m: int = 2
    swing_n_htf: int = 2                # 1h / 4h pivots
    reversal_within_min: int = 60       # 5m reversal must come within N minutes of the sweep
    require_alignment: bool = True      # ES/NQ 5m trend must agree
    require_continuation: bool = True   # steps 3+4; False = enter on the 5m reversal close
    use_ifvg: bool = True
    tp1_min_r: float = 1.0
    partial: float = 0.5
    max_r_target: float = 6.0           # ignore draws further than this
    stop_buffer_ticks: int = 2
    tick: float = 0.25
    slip_ticks: int = 1
    level_lookback_days: int = 3
    trade: str = "swept"                # "swept" (the index that swept), "NQ" or "ES"


COMMISSION_PTS = {"NQ": 1.24 / 2.0, "ES": 1.24 / 5.0}   # micro contracts, round-turn, in points
DOLLARS_PER_PT = {"NQ": 2.0, "ES": 5.0}                 # MNQ / MES


# ---------------------------------------------------------------- structure helpers
def structure(df: pd.DataFrame, n: int, use_ifvg=True):
    """Per bar (evaluated at that bar's close): trend state (+1/-1/0), structure-break
    event (+1/-1/0), last confirmed swing high/low."""
    h, l, c = df["High"].values, df["Low"].values, df["Close"].values
    N = len(df)
    state = np.zeros(N, int); ev = np.zeros(N, int)
    sh = np.full(N, np.nan); sl = np.full(N, np.nan)
    last_h = last_l = np.nan; st = 0
    fvgs = []  # (dir, lo, hi, born)
    for i in range(N):
        # pivot at i-n confirmed now
        p = i - n
        if p >= n:
            if h[p] == h[p - n:i + 1].max():
                last_h = h[p]
            if l[p] == l[p - n:i + 1].min():
                last_l = l[p]
        e = 0
        if not np.isnan(last_h) and c[i] > last_h and st != 1:
            e = 1
        elif not np.isnan(last_l) and c[i] < last_l and st != -1:
            e = -1
        if use_ifvg and e == 0:
            for f in fvgs:
                d, lo, hi, _ = f
                if d == 1 and c[i] < lo and st != -1:
                    e = -1; break
                if d == -1 and c[i] > hi and st != 1:
                    e = 1; break
        if use_ifvg:
            # register new FVGs formed by bars i-2..i, drop inverted/old ones
            if i >= 2:
                if l[i] > h[i - 2]:
                    fvgs.append((1, h[i - 2], l[i], i))
                elif h[i] < l[i - 2]:
                    fvgs.append((-1, h[i], l[i - 2], i))
            fvgs = [f for f in fvgs if i - f[3] <= 36 and not
                    ((f[0] == 1 and c[i] < f[1]) or (f[0] == -1 and c[i] > f[2]))]
        if e:
            st = e
        state[i], ev[i], sh[i], sl[i] = st, e, last_h, last_l
    return pd.DataFrame(dict(state=state, ev=ev, sh=sh, sl=sl), index=df.index)


def resample(df, rule):
    return df.resample(rule, label="left", closed="left").agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna()


def as_of_close(s: pd.DataFrame, minutes: int) -> pd.DataFrame:
    """Re-index higher-timeframe results by bar CLOSE time so they are only used once known."""
    s = s.copy(); s.index = s.index + pd.Timedelta(minutes=minutes); return s


# ---------------------------------------------------------------- liquidity levels
def liquidity_levels(m1: pd.DataFrame, p: TJRParams):
    """List of (price, kind 'hi'/'lo', known_from, label)."""
    lv = []
    idx = m1.index; t = idx.time
    days = sorted(set(idx.date))
    for d in days:
        D = pd.Timestamp(d, tz=idx.tz)
        a = m1[(idx >= D - pd.Timedelta(hours=6)) & (idx < D)]
        if len(a): lv += [(a.High.max(), "hi", D, "asia"), (a.Low.min(), "lo", D, "asia")]
        lo_ = m1[(idx >= D + pd.Timedelta(hours=2)) & (idx < D + pd.Timedelta(hours=5))]
        if len(lo_):
            k = D + pd.Timedelta(hours=5)
            lv += [(lo_.High.max(), "hi", k, "london"), (lo_.Low.min(), "lo", k, "london")]
        r = m1[(idx >= D + pd.Timedelta(hours=9, minutes=30)) & (idx < D + pd.Timedelta(hours=16))]
        if len(r):
            k = D + pd.Timedelta(hours=16)
            lv += [(r.High.max(), "hi", k, "pd_rth"), (r.Low.min(), "lo", k, "pd_rth")]
    for rule, mins, lab in (("1h", 60, "1h"), ("4h", 240, "4h")):
        b = resample(m1, rule); n = p.swing_n_htf
        H, L = b.High.values, b.Low.values
        for i in range(n, len(b) - n):
            known = b.index[i + n] + pd.Timedelta(minutes=mins)
            if H[i] == H[i - n:i + n + 1].max(): lv.append((H[i], "hi", known, lab))
            if L[i] == L[i - n:i + n + 1].min(): lv.append((L[i], "lo", known, lab))
    return lv


def first_taken(m1: pd.DataFrame, levels):
    """For each level, the first 1m bar (after it is known) that trades through it."""
    H, L, I = m1.High.values, m1.Low.values, m1.index
    out = []
    for price, kind, known, lab in levels:
        j0 = I.searchsorted(known)
        if kind == "hi":
            hit = np.nonzero(H[j0:] > price)[0]
        else:
            hit = np.nonzero(L[j0:] < price)[0]
        out.append(dict(price=price, kind=kind, known=known, label=lab,
                        taken=I[j0 + hit[0]] if len(hit) else pd.NaT))
    return pd.DataFrame(out)


# ---------------------------------------------------------------- the strategy
class TJRBacktest:
    def __init__(self, nq1: pd.DataFrame, es1: pd.DataFrame, p: TJRParams = TJRParams()):
        common = nq1.index.intersection(es1.index)
        self.m1 = {"NQ": nq1.loc[common], "ES": es1.loc[common]}
        self.p = p
        self.s1 = {k: structure(v, p.swing_n_1m, p.use_ifvg) for k, v in self.m1.items()}
        self.s5 = {}
        for k, v in self.m1.items():
            s = as_of_close(structure(resample(v, "5min"), p.swing_n_5m, p.use_ifvg), 5)
            # map 5m state onto 1m timeline: value known at the 1m bar whose CLOSE >= 5m close
            s.index = s.index - pd.Timedelta(minutes=1)   # 1m bar labelled 09:34 closes at 09:35
            self.s5[k] = s.reindex(v.index, method="ffill")
            self.s5[k]["ev"] = s["ev"].reindex(v.index).fillna(0).astype(int)
        self.lv = {k: first_taken(v, liquidity_levels(v, p)) for k, v in self.m1.items()}

    def _draws(self, sym, now, direction, entry):
        """Untaken levels known at `now` beyond entry in the trade direction, nearest first."""
        L = self.lv[sym]
        kind = "lo" if direction == -1 else "hi"
        recent = now - pd.Timedelta(days=self.p.level_lookback_days + 2)
        m = (L.kind == kind) & (L.known <= now) & (L.known >= recent) & \
            (L.taken.isna() | (L.taken > now))
        px = L.loc[m, "price"].values
        px = px[px < entry] if direction == -1 else px[px > entry]
        return np.sort(px)[::-1] if direction == -1 else np.sort(px)

    def run(self):
        p = self.p; trades = []; log = []
        idx = self.m1["NQ"].index
        for d in sorted(set(idx.date)):
            day_mask = idx.date == d
            day_idx = np.nonzero(day_mask)[0]
            if len(day_idx) == 0: continue
            stage, bias, swept_sym, t_sweep, retr_i = "wait", 0, None, None, None
            traded = False
            for i in day_idx:
                ts = idx[i]; tt = ts.time()
                if tt < p.sweep_start: continue
                if tt >= p.entry_end or traded: break
                # ---- Step 1: new sweep on either index (bar CLOSE time = ts+1m)
                for sym in ("NQ", "ES"):
                    L = self.lv[sym]
                    hit = L[(L.taken == ts) & (L.known >= ts - pd.Timedelta(days=p.level_lookback_days + 2))]
                    if len(hit) and stage in ("wait", "reversal"):
                        k = hit.kind.iloc[0]
                        stage, bias, swept_sym, t_sweep = "reversal", (-1 if k == "hi" else 1), sym, ts
                        log.append((ts, f"sweep {sym} {k} {hit.label.iloc[0]} {hit.price.iloc[0]:.2f}"))
                        break
                if stage == "wait": continue
                trade_sym = swept_sym if p.trade == "swept" else p.trade
                s5 = self.s5[swept_sym]; s1 = self.s1[trade_sym]; m1 = self.m1[trade_sym]
                # ---- Step 2: 5m reversal (BOS or IFVG) on the swept index
                if stage == "reversal":
                    if ts - t_sweep > pd.Timedelta(minutes=p.reversal_within_min):
                        stage = "wait"; continue
                    if s5["ev"].iloc[i] == bias:
                        stage = "retrace" if p.require_continuation else "trigger_now"
                        log.append((ts, f"5m reversal {'up' if bias > 0 else 'down'}"))
                    if stage != "trigger_now": continue
                # invalidation: traded index 5m trend flips against us
                if self.s5[trade_sym]["state"].iloc[i] == -bias and stage != "trigger_now":
                    stage = "wait"; continue
                if stage == "retrace":
                    # Step 3: 1m break of structure AGAINST the trend = 5m pullback
                    if s1["ev"].iloc[i] == -bias:
                        stage, retr_i = "trigger", i
                    continue
                if stage in ("trigger", "trigger_now"):
                    if stage == "trigger" and s1["ev"].iloc[i] != bias:
                        continue
                    stage = "retrace" if p.require_continuation else "wait"
                    if tt < p.entry_start:
                        continue
                    # Filter: ES & NQ 5m trend alignment
                    if p.require_alignment and not all(self.s5[k]["state"].iloc[i] == bias for k in ("NQ", "ES")):
                        log.append((ts, "skip: ES/NQ not aligned")); continue
                    t = self._enter(trade_sym, i, bias, retr_i, d)
                    if t:
                        trades.append(t); traded = True
                        log.append((ts, f"ENTER {t['side']} {trade_sym} @ {t['entry']:.2f}"))
        self.log = log
        return pd.DataFrame(trades)

    def _enter(self, sym, i, bias, retr_i, d):
        p = self.p; m1 = self.m1[sym]; idx = m1.index
        H, L, C = m1.High.values, m1.Low.values, m1.Close.values
        entry = C[i] + bias * p.slip_ticks * p.tick
        j0 = retr_i if retr_i is not None else max(i - 15, 0)
        if bias == -1:
            stop = H[j0:i + 1].max() + p.stop_buffer_ticks * p.tick
        else:
            stop = L[j0:i + 1].min() - p.stop_buffer_ticks * p.tick
        risk = abs(entry - stop)
        if risk < 4 * p.tick: return None
        draws = self._draws(sym, idx[i], bias, entry)
        dist = np.abs(draws - entry) / risk
        draws, dist = draws[dist <= p.max_r_target], dist[dist <= p.max_r_target]
        ok = np.nonzero(dist >= p.tp1_min_r)[0]
        if len(ok) == 0: return None          # no draw on liquidity worth targeting
        tp1 = draws[ok[0]]
        tp2 = draws[ok[1]] if len(ok) > 1 else tp1
        # ---- manage trade bar by bar
        cur_stop, filled_part, pnl, exits = stop, 0.0, 0.0, []
        for k in range(i + 1, len(m1)):
            if idx[k].date() != d or idx[k].time() >= p.flat_time:
                px = C[k - 1]; pnl += (1 - filled_part) * bias * (px - entry); exits.append("time"); break
            hit_stop = (H[k] >= cur_stop) if bias == -1 else (L[k] <= cur_stop)
            if hit_stop:
                px = cur_stop - bias * p.slip_ticks * p.tick
                pnl += (1 - filled_part) * bias * (px - entry); exits.append("stop" if filled_part == 0 else "BE"); break
            tgt = tp1 if filled_part == 0 else tp2
            hit_t = (L[k] <= tgt) if bias == -1 else (H[k] >= tgt)
            if hit_t:
                if filled_part == 0 and tp2 != tp1:
                    pnl += p.partial * bias * (tp1 - entry); filled_part = p.partial
                    cur_stop = entry; exits.append("tp1")
                    if ((L[k] <= tp2) if bias == -1 else (H[k] >= tp2)):
                        pnl += (1 - filled_part) * bias * (tp2 - entry); exits.append("tp2"); break
                else:
                    pnl += (1 - filled_part) * bias * (tgt - entry); exits.append("tp2" if filled_part else "tp"); break
        pnl -= COMMISSION_PTS[sym]
        return dict(date=d, time=idx[i].strftime("%H:%M"), sym=sym, side="long" if bias == 1 else "short",
                    entry=round(entry, 2), stop=round(stop, 2), tp1=tp1, tp2=tp2,
                    risk_pts=round(risk, 2), tp1_R=round(abs(tp1 - entry) / risk, 2),
                    exits="+".join(exits), pts=round(pnl, 2), R=round(pnl / risk, 3),
                    usd_1_micro=round(pnl * DOLLARS_PER_PT[sym], 2))


def summarize(tr: pd.DataFrame, ndays: int):
    if tr.empty:
        return dict(trades=0)
    r = tr.R; eq = r.cumsum()
    w, ls = r[r > 0], r[r <= 0]
    return dict(trades=len(r), days=ndays, win_rate=round((r > 0).mean(), 2),
                avg_win_R=round(w.mean(), 2) if len(w) else 0,
                avg_loss_R=round(ls.mean(), 2) if len(ls) else 0,
                avg_R=round(r.mean(), 3), total_R=round(r.sum(), 2),
                max_dd_R=round((eq - eq.cummax()).min(), 2),
                profit_factor=round(w.sum() / -ls.sum(), 2) if ls.sum() < 0 else float("inf"))
