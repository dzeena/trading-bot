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
    commission_pts: dict = None         # per-unit cost override, e.g. {"NQ": 0, "ES": 0} for ETFs
    names: dict = None                  # display names, e.g. {"NQ": "QQQ", "ES": "SPY"}


COMMISSION_PTS = {"NQ": 1.24 / 2.0, "ES": 1.24 / 5.0}   # micro contracts, round-turn, in points
DOLLARS_PER_PT = {"NQ": 2.0, "ES": 5.0}                 # MNQ / MES


# ---------------------------------------------------------------- structure helpers
def structure(df: pd.DataFrame, n: int, use_ifvg=True):
    """Per bar (evaluated at that bar's close): trend state (+1/-1/0), structure-break
    event (+1/-1/0), last confirmed swing high/low.
    (Plain-list implementation of the original loop: same rules, ~20x faster on years of 1m data.)"""
    h, l, c = df["High"].tolist(), df["Low"].tolist(), df["Close"].tolist()
    N = len(df)
    state = np.zeros(N, int); ev = np.zeros(N, int)
    sh = np.full(N, np.nan); sl = np.full(N, np.nan)
    nan = float("nan")
    last_h = last_l = nan; have_h = have_l = False; st = 0
    fvgs = []  # (dir, lo, hi, born)
    for i in range(N):
        # pivot at i-n confirmed now
        p = i - n
        if p >= n:
            if h[p] == max(h[p - n:i + 1]):
                last_h = h[p]; have_h = True
            if l[p] == min(l[p - n:i + 1]):
                last_l = l[p]; have_l = True
        ci = c[i]
        e = 0
        if have_h and ci > last_h and st != 1:
            e = 1
        elif have_l and ci < last_l and st != -1:
            e = -1
        if use_ifvg:
            if e == 0:
                for d, lo, hi, _ in fvgs:
                    if d == 1 and ci < lo and st != -1:
                        e = -1; break
                    if d == -1 and ci > hi and st != 1:
                        e = 1; break
            # register new FVGs formed by bars i-2..i, drop inverted/old ones
            if i >= 2:
                if l[i] > h[i - 2]:
                    fvgs.append((1, h[i - 2], l[i], i))
                elif h[i] < l[i - 2]:
                    fvgs.append((-1, h[i], l[i - 2], i))
            if fvgs:
                fvgs = [f for f in fvgs if i - f[3] <= 36 and not
                        ((f[0] == 1 and ci < f[1]) or (f[0] == -1 and ci > f[2]))]
        if e:
            st = e
        state[i] = st; ev[i] = e
        if have_h: sh[i] = last_h
        if have_l: sl[i] = last_l
    return pd.DataFrame(dict(state=state, ev=ev, sh=sh, sl=sl), index=df.index)


def resample(df, rule):
    return df.resample(rule, label="left", closed="left").agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna()


def as_of_close(s: pd.DataFrame, minutes: int) -> pd.DataFrame:
    """Re-index higher-timeframe results by bar CLOSE time so they are only used once known."""
    s = s.copy(); s.index = s.index + pd.Timedelta(minutes=minutes); return s


# ---------------------------------------------------------------- liquidity levels
def liquidity_levels(m1: pd.DataFrame, p: TJRParams):
    """List of (price, kind 'hi'/'lo', known_from, label).
    Session windows are located with binary search on the sorted index (no full rescans)."""
    lv = []
    idx = m1.index
    H, L = m1.High.values, m1.Low.values
    days = sorted(set(pd.unique(idx.normalize().date)))

    def win(a, b):
        i, j = idx.searchsorted(a, "left"), idx.searchsorted(b, "left")
        return (H[i:j].max(), L[i:j].min()) if j > i else None

    for d in days:
        D = pd.Timestamp(d, tz=idx.tz)
        w = win(D - pd.Timedelta(hours=6), D)
        if w: lv += [(w[0], "hi", D, "asia"), (w[1], "lo", D, "asia")]
        k = D + pd.Timedelta(hours=5)
        w = win(D + pd.Timedelta(hours=2), k)
        if w: lv += [(w[0], "hi", k, "london"), (w[1], "lo", k, "london")]
        k = D + pd.Timedelta(hours=16)
        w = win(D + pd.Timedelta(hours=9, minutes=30), k)
        if w: lv += [(w[0], "hi", k, "pd_rth"), (w[1], "lo", k, "pd_rth")]
    for rule, mins, lab in (("1h", 60, "1h"), ("4h", 240, "4h")):
        b = resample(m1, rule); n = p.swing_n_htf
        Hb, Lb = b.High.values, b.Low.values
        for i in range(n, len(b) - n):
            known = b.index[i + n] + pd.Timedelta(minutes=mins)
            if Hb[i] == Hb[i - n:i + n + 1].max(): lv.append((Hb[i], "hi", known, lab))
            if Lb[i] == Lb[i - n:i + n + 1].min(): lv.append((Lb[i], "lo", known, lab))
    return lv


def first_taken(m1: pd.DataFrame, levels, block=512):
    """For each level, the first 1m bar (after it is known) that trades through it.
    Uses per-block highs/lows to skip ahead, so each level costs O(blocks) not O(bars)."""
    H, L, I = m1.High.values, m1.Low.values, m1.index
    N = len(H); nb = (N + block - 1) // block
    pad = nb * block - N
    BH = np.concatenate([H, np.full(pad, -np.inf)]).reshape(nb, block).max(1)
    BL = np.concatenate([L, np.full(pad, np.inf)]).reshape(nb, block).min(1)
    knowns = I.searchsorted(pd.DatetimeIndex([lv[2] for lv in levels]).tz_convert(I.tz)) if levels else []
    out = []
    for (price, kind, known, lab), j0 in zip(levels, knowns):
        hit = -1
        if j0 < N:
            b0 = j0 // block; e0 = min((b0 + 1) * block, N)
            seg = (H[j0:e0] > price) if kind == "hi" else (L[j0:e0] < price)
            nz = np.flatnonzero(seg)
            if len(nz):
                hit = j0 + nz[0]
            else:
                bz = np.flatnonzero((BH[b0 + 1:] > price) if kind == "hi" else (BL[b0 + 1:] < price))
                if len(bz):
                    b = b0 + 1 + bz[0]; s = b * block
                    seg = (H[s:s + block] > price) if kind == "hi" else (L[s:s + block] < price)
                    hit = s + np.flatnonzero(seg)[0]
        out.append(dict(price=price, kind=kind, known=known, label=lab,
                        taken=I[hit] if hit >= 0 else pd.NaT, taken_i=hit))
    return pd.DataFrame(out)


# ---------------------------------------------------------------- the strategy
_STRUCT_CACHE = {}


def _cached(key, fn):
    if key not in _STRUCT_CACHE:
        _STRUCT_CACHE[key] = fn()
    return _STRUCT_CACHE[key]


class TJRBacktest:
    """Symbols are referred to as "NQ" and "ES" internally; pass QQQ/SPY (or any pair) in those slots.
    Structure / level computations are cached across instances on the same data (for ablations)."""

    def __init__(self, nq1: pd.DataFrame, es1: pd.DataFrame, p: TJRParams = TJRParams(), cache_key=None):
        common = nq1.index.intersection(es1.index)
        self.m1 = {"NQ": nq1.loc[common], "ES": es1.loc[common]}
        self.p = p
        ck = cache_key if cache_key is not None else (id(nq1), id(es1), len(common))
        self.s1, self.s5, self.lv = {}, {}, {}
        for k, v in self.m1.items():
            self.s1[k] = _cached((ck, k, "s1", p.swing_n_1m, p.use_ifvg),
                                 lambda v=v: structure(v, p.swing_n_1m, p.use_ifvg))
            self.s5[k] = _cached((ck, k, "s5", p.swing_n_5m, p.use_ifvg), lambda v=v: self._s5(v))
            self.lv[k] = _cached((ck, k, "lv", p.swing_n_htf),
                                 lambda v=v: first_taken(v, liquidity_levels(v, p)))

    def _s5(self, v):
        p = self.p
        s = as_of_close(structure(resample(v, "5min"), p.swing_n_5m, p.use_ifvg), 5)
        # map 5m state onto 1m timeline: value known at the 1m bar whose CLOSE >= 5m close
        s.index = s.index - pd.Timedelta(minutes=1)   # 1m bar labelled 09:34 closes at 09:35
        out = s.reindex(v.index, method="ffill")
        out["ev"] = s["ev"].reindex(v.index).fillna(0).astype(int)
        return out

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

    def _sweep_index(self):
        """bar position -> [(level row, kind, label, price, known_ns)] in level-table order."""
        out = {}
        for sym in ("NQ", "ES"):
            L = self.lv[sym]; d = {}
            known_ns = pd.DatetimeIndex(L.known).as_unit("ns").asi8 if len(L) else []
            for r, (ti, kind, lab, px, kn) in enumerate(zip(L.taken_i.values, L.kind.values, L.label.values,
                                                           L.price.values, known_ns)):
                if ti >= 0:
                    d.setdefault(int(ti), []).append((kind, lab, px, kn))
            out[sym] = d
        return out

    def run(self):
        p = self.p; trades = []; log = []
        idx = self.m1["NQ"].index
        ns = idx.as_unit("ns").asi8
        mins = (idx.hour * 60 + idx.minute).values
        tmin = lambda t: t.hour * 60 + t.minute
        sw_start, en_start, en_end = tmin(p.sweep_start), tmin(p.entry_start), tmin(p.entry_end)
        lookback_ns = pd.Timedelta(days=p.level_lookback_days + 2).value
        rev_ns = pd.Timedelta(minutes=p.reversal_within_min).value
        sweeps = self._sweep_index()
        ev5 = {k: self.s5[k]["ev"].values for k in self.s5}
        st5 = {k: self.s5[k]["state"].values for k in self.s5}
        ev1 = {k: self.s1[k]["ev"].values for k in self.s1}
        dates = idx.date
        day_codes = idx.normalize().as_unit("ns").asi8
        bounds = np.flatnonzero(np.diff(day_codes)) + 1
        starts = np.concatenate([[0], bounds]); ends = np.concatenate([bounds, [len(idx)]])
        for a, b in zip(starts, ends):
            d = dates[a]
            stage, bias, swept_sym, t_sweep, retr_i = "wait", 0, None, None, None
            traded = False
            for i in range(a, b):
                tt = mins[i]
                if tt < sw_start: continue
                if tt >= en_end or traded: break
                # ---- Step 1: new sweep on either index (bar CLOSE time = ts+1m)
                for sym in ("NQ", "ES"):
                    hits = [h for h in sweeps[sym].get(i, ()) if h[3] >= ns[i] - lookback_ns]
                    if hits and stage in ("wait", "reversal"):
                        k, lab, px, _ = hits[0]
                        stage, bias, swept_sym, t_sweep = "reversal", (-1 if k == "hi" else 1), sym, ns[i]
                        log.append((idx[i], f"sweep {sym} {k} {lab} {px:.2f}"))
                        break
                if stage == "wait": continue
                trade_sym = swept_sym if p.trade == "swept" else p.trade
                # ---- Step 2: 5m reversal (BOS or IFVG) on the swept index
                if stage == "reversal":
                    if ns[i] - t_sweep > rev_ns:
                        stage = "wait"; continue
                    if ev5[swept_sym][i] == bias:
                        stage = "retrace" if p.require_continuation else "trigger_now"
                        log.append((idx[i], f"5m reversal {'up' if bias > 0 else 'down'}"))
                    if stage != "trigger_now": continue
                # invalidation: traded index 5m trend flips against us
                if st5[trade_sym][i] == -bias and stage != "trigger_now":
                    stage = "wait"; continue
                if stage == "retrace":
                    # Step 3: 1m break of structure AGAINST the trend = 5m pullback
                    if ev1[trade_sym][i] == -bias:
                        stage, retr_i = "trigger", i
                    continue
                if stage in ("trigger", "trigger_now"):
                    if stage == "trigger" and ev1[trade_sym][i] != bias:
                        continue
                    stage = "retrace" if p.require_continuation else "wait"
                    if tt < en_start:
                        continue
                    # Filter: ES & NQ 5m trend alignment
                    if p.require_alignment and not all(st5[k][i] == bias for k in ("NQ", "ES")):
                        log.append((idx[i], "skip: ES/NQ not aligned")); continue
                    t = self._enter(trade_sym, i, bias, retr_i, d, b)
                    if t:
                        trades.append(t); traded = True
                        log.append((idx[i], f"ENTER {t['side']} {trade_sym} @ {t['entry']:.2f}"))
        self.log = log
        return pd.DataFrame(trades)

    def _enter(self, sym, i, bias, retr_i, d, day_end=None):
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
        flat = p.flat_time.hour * 60 + p.flat_time.minute
        mins = (idx.hour * 60 + idx.minute)
        stop_k = day_end if day_end is not None else len(m1)
        # ---- manage trade bar by bar
        cur_stop, filled_part, pnl, exits = stop, 0.0, 0.0, []
        for k in range(i + 1, len(m1) + 1):
            if k >= stop_k or k == len(m1) or mins[k] >= flat:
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
        comm = p.commission_pts.get(sym, 0.0) if p.commission_pts is not None else COMMISSION_PTS[sym]
        pnl -= comm
        return dict(date=d, time=idx[i].strftime("%H:%M"), sym=p.names.get(sym, sym) if p.names else sym,
                    side="long" if bias == 1 else "short",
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
