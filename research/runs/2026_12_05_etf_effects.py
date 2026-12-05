"""Research run 2026-12-05: overnight drift, turn-of-month, dual momentum (re-tests) + IBS mean reversion (new).
Follows research/PROTOCOL.md: 60/20/20 train/val/test split by date, params chosen on train only,
validation must have return > 0 and Sharpe > 0.5, test reported once. Costs on every weight change.

Engine: each day t has two holding legs, decided with information available before they start:
  on_w[t]  weights held from close(t-1) to open(t)   (overnight leg)
  id_w[t]  weights held from open(t) to close(t)     (intraday leg)
Signals computed at close(t) are only acted on at open(t+1), except calendar-only rules
(known in advance) and the unconditional overnight trade, which may act at the close.
Prices: Yahoo daily OHLC, auto-adjusted for splits and dividends.
Usage: python research/runs/2026_12_05_etf_effects.py [cost_per_side]
"""
import sys, itertools, numpy as np, pandas as pd, yfinance as yf

COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002   # 2 bps per side (spread + slippage), $0 commission
START = "2000-01-01"
TICKS = ["SPY", "QQQ", "IWM", "EFA", "SHY", "IEF", "TLT", "AGG"]


def load():
    d = yf.download(TICKS, start=START, auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def run(O, C, on_w, id_w, cost):
    """O, C: DataFrames (dates x assets). on_w / id_w: same shape weights. Returns daily net returns, trades."""
    on_r = (O / C.shift(1) - 1).fillna(0)
    id_r = (C / O - 1).fillna(0)
    r = (1 + (on_w * on_r).sum(1)) * (1 + (id_w * id_r).sum(1)) - 1
    turn_open = (id_w - on_w).abs().sum(1)
    turn_close = (on_w.shift(-1).fillna(0) - id_w).abs().sum(1)
    r = r - (turn_open + turn_close) * cost
    # trade = a new position opened in some asset (entry from 0)
    held = ((on_w > 0) | (id_w > 0))
    entries = (id_w.gt(0) & on_w.eq(0)) | (on_w.gt(0) & id_w.shift(1).fillna(0).eq(0))
    return r, entries.sum(1)


def perf(r, n_trades):
    if len(r) == 0:
        return dict(ret=np.nan, cagr=np.nan, sharpe=np.nan, maxdd=np.nan, trades=0)
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    return dict(ret=eq.iloc[-1] - 1, cagr=eq.iloc[-1] ** (1 / yrs) - 1,
                sharpe=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
                maxdd=(eq / eq.cummax() - 1).min(), trades=int(n_trades.sum()))


def segments(idx):
    n = len(idx); a, b = int(n * .6), int(n * .8)
    return {"train": idx[:a], "val": idx[a:b], "test": idx[b:]}


def evaluate(name, P, assets, start, grid, build, cost, min_train_trades=30, bh="SPY"):
    O = P["Open"][assets].loc[start:].dropna(); C = P["Close"][assets].loc[O.index]
    seg = segments(O.index)
    rows = []
    for kw in grid:
        on_w, id_w = build(P, O.index, assets, **kw)
        r, tr = run(O, C, on_w, id_w, cost)
        rows.append((kw, {k: perf(r.loc[ix], tr.loc[ix]) for k, ix in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= min_train_trades] or rows
    kw, res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    # buy & hold benchmark (close-to-close, one entry)
    bhr = P["Close"][bh].loc[O.index].pct_change().fillna(0)
    bhp = {k: perf(bhr.loc[ix], pd.Series([1])) for k, ix in seg.items()}
    passed = res["val"]["ret"] > 0 and res["val"]["sharpe"] > 0.5
    return dict(name=name, params=kw, res=res, bh=bhp, passed=passed, seg=seg, all=rows)


# ---------- strategy builders ----------
def zeros(P, idx, assets):
    return pd.DataFrame(0.0, index=idx, columns=assets)


def overnight(P, idx, assets, filt):
    a = assets[0]; on, iw = zeros(P, idx, assets), zeros(P, idx, assets)
    c = P["Close"][a].reindex(idx)
    if filt == "none":
        sig = pd.Series(True, index=idx)
    elif filt == "sma200":   # info through close(t-2) decides the hold that starts at close(t-1)
        sig = (c > c.rolling(200).mean()).shift(2).fillna(False).astype(bool)
    elif filt == "down_day":  # yesterday-but-one closed down -> hold tonight
        sig = (c.pct_change() < 0).shift(2).fillna(False).astype(bool)
    on[a] = sig.astype(float)
    return on, iw


def tom(P, idx, assets, N, M):
    """Hold from close of the N-th last trading day of a month to close of the M-th trading day of next month."""
    a = assets[0]; s = pd.Series(idx, index=idx)
    ym = idx.to_period("M")
    pos_from_end = s.groupby(ym).cumcount(ascending=False)   # 0 = last day
    pos_from_start = s.groupby(ym).cumcount()                # 0 = first day
    held = (pos_from_end < N - 1) | (pos_from_start < M)     # return days held (close-to-close)
    on, iw = zeros(P, idx, assets), zeros(P, idx, assets)
    on[a] = held.astype(float).values; iw[a] = held.astype(float).values
    return on, iw


def gem(P, idx, assets, L, bond):
    """Dual momentum: at month-end close, if SPY L-month return > SHY's, hold the better of SPY/EFA, else bond.
    Trade at the next open."""
    C = P["Close"].reindex(idx)
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    target = pd.Series(np.nan, index=idx, dtype=object)
    for i, d in enumerate(me):
        if i < L:
            continue
        p = me[i - L]
        m = C.loc[d] / C.loc[p] - 1
        if m["SPY"] > m["SHY"]:
            target.loc[d] = "SPY" if m["SPY"] >= m["EFA"] else "EFA"
        else:
            target.loc[d] = bond
    hold = target.ffill().shift(1)          # decided at close(t-1), traded at open(t)
    on, iw = zeros(P, idx, assets), zeros(P, idx, assets)
    for a in assets:
        iw[a] = (hold == a).astype(float)
    on = iw.shift(1).fillna(0)
    return on, iw


def ibs(P, idx, assets, thr, exit_rule, trend):
    """Internal bar strength (C-L)/(H-L). Enter next open after close with IBS < thr; exit next open after exit signal."""
    a = assets[0]
    H, L, C = (P[f][a].reindex(idx) for f in ["High", "Low", "Close"])
    v = ((C - L) / (H - L)).fillna(0.5)
    entry = v < thr
    if trend:
        entry &= C > C.rolling(200).mean()
    if exit_rule == "close>prev_high":
        ex = C > H.shift(1)
    elif exit_rule == "ibs>0.7":
        ex = v > 0.7
    else:  # one day
        ex = pd.Series(True, index=idx)
    pos = np.zeros(len(idx)); inpos = False; e, x = entry.values, ex.values
    for t in range(len(idx) - 1):           # state after close t -> held during day t+1 (from open)
        if inpos and x[t]:
            inpos = False
        if not inpos and e[t]:
            inpos = True
        pos[t + 1] = 1.0 if inpos else 0.0
    iw = zeros(P, idx, assets); iw[a] = pos
    on = iw.shift(1).fillna(0) * iw          # overnight leg held only if still in position today
    # position from open(t) to open(t+1): overnight leg of day t+1 equals intraday weight of day t if not exiting at open t+1
    on = pd.DataFrame(0.0, index=idx, columns=assets); on[a] = (iw[a].shift(1).fillna(0) * iw[a]).values
    # exit at open: overnight leg still held (bought before), intraday leg 0
    exiting = (iw[a].shift(1).fillna(0) == 1) & (iw[a] == 0)
    on.loc[exiting, a] = 1.0
    return on, iw


# ---------- run ----------
def fmt(p):
    return f"{p['ret']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    P = load()
    out = []
    for t in ["SPY", "QQQ", "IWM"]:
        out.append(evaluate(f"Overnight-only {t}", P, [t], START,
                            [dict(filt=f) for f in ["none", "sma200", "down_day"]], overnight, COST, bh=t))
    for t in ["SPY", "QQQ", "IWM"]:
        out.append(evaluate(f"Turn-of-month {t}", P, [t], START,
                            [dict(N=n, M=m) for n in range(1, 6) for m in range(1, 5)], tom, COST, bh=t))
    out.append(evaluate("Dual momentum GEM", P, ["SPY", "EFA", "SHY", "AGG", "IEF", "TLT"], "2004-01-01",
                        [dict(L=l, bond=b) for l in [3, 6, 9, 12] for b in ["AGG", "IEF", "TLT"]], gem, COST,
                        min_train_trades=5))
    for t in ["SPY", "QQQ", "IWM"]:
        out.append(evaluate(f"IBS mean reversion {t}", P, [t], START,
                            [dict(thr=th, exit_rule=x, trend=tr) for th in [0.1, 0.2, 0.3]
                             for x in ["close>prev_high", "ibs>0.7", "one_day"] for tr in [False, True]],
                            ibs, COST, bh=t))
    print(f"cost per side {COST:.4%}")
    for o in out:
        s = o["seg"]
        print(f"\n## {o['name']}  params={o['params']}  passed_val={o['passed']}")
        print(f"   dates: train {s['train'][0]:%Y-%m}..{s['train'][-1]:%Y-%m}, val ..{s['val'][-1]:%Y-%m}, "
              f"test {s['test'][0]:%Y-%m}..{s['test'][-1]:%Y-%m}")
        for k in ["train", "val", "test"]:
            print(f"   {k:5s} strat {fmt(o['res'][k])}   | B&H {fmt(o['bh'][k])}")
