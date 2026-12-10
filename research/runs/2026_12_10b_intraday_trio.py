"""
Three low-frequency intraday ideas, long only, SPY and QQQ, 1-minute Alpaca SIP bars, 2018 ->.

H14 Intraday momentum (Gao, Han, Li & Zhou 2018, JFE "Market intraday momentum"):
    the return from the previous close to 10:00 predicts the last half hour. If it is > theta, buy at the 15:30 bar's
    open and sell at the 15:59 bar's close. Optional filter: the 15:00-15:30 return is also positive (known at the
    15:29 close). Grid: theta {0, 0.25%, 0.5%} x filter {off, on} = 6.
H15 Gap-down fade: if the 09:30 open is at least g below the previous close, buy at the 09:31 bar's open (the gap is
    known at the 09:30 bar's close). Exit at the gap fill (previous close) or at the close; optional stop one gap-size
    below entry. Grid: g {0.5, 1.0, 1.5}% x exit {close, fill} x stop {off, on} = 12.
H16 VWAP reversion: from 10:00 to 15:00, the first 1-minute close at least k below the session VWAP is the signal;
    buy at the next bar's open. Exit at the next bar's open after a close at or above VWAP, or at the 15:59 close.
    Optional stop 2k below entry. Grid: k {0.3, 0.5, 0.8}% x stop {off, on} = 6.

Common: one trade per day, full account, PDT cap (3 day trades per rolling 5 trading days), 3 bps per side
(stress 6 bps); parameters chosen on the first 60% of days by Sharpe; validation on the next 20% (positive return
and Sharpe > 0.5); test = last 20%, reported once. If a bar's low touches a stop, exit at the stop (or the bar's
open if it gapped through); stop checked before target in the same bar.

Usage: python3 research/runs/2026_12_10b_intraday_trio.py   (needs data/ from fetch_data.py)
Research only: this script never places orders.
"""
import os, sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import fetch_data  # noqa: E402

# Symbols to test: env RESEARCH_SYMBOLS (comma-separated, set by the GitHub workflow), default SPY,QQQ.
# SPY is always loaded as well, for the correlation column.
SYMS = [x for x in os.getenv("RESEARCH_SYMBOLS", "SPY,QQQ").split(",") if x]
COST = 0.0003


def sessions(df):
    m = df.index.hour * 60 + df.index.minute
    rth = df[(m >= 570) & (m < 960)]
    out = {}
    for d, g in rth.groupby(rth.index.date):
        if len(g) < 300:
            continue
        out[pd.Timestamp(d)] = dict(
            m=(g.index.hour * 60 + g.index.minute).to_numpy(),
            o=g["Open"].to_numpy(float), h=g["High"].to_numpy(float), l=g["Low"].to_numpy(float),
            c=g["Close"].to_numpy(float), v=g["Volume"].to_numpy(float))
    return out


def hold(d, j, stop=None, target=None, exit_vwap=None):
    """Enter at bar j's open; walk forward; return gross return."""
    o, h, l, c = d["o"], d["h"], d["l"], d["c"]
    entry = o[j]
    for b in range(j, len(c)):
        if stop is not None and l[b] <= stop:
            return (min(o[b], stop) if b > j else stop) / entry - 1
        if target is not None and h[b] >= target:
            return (max(o[b], target) if b > j else target) / entry - 1
        if exit_vwap is not None and b + 1 < len(c) and c[b] >= exit_vwap[b]:
            return o[b + 1] / entry - 1
    return c[-1] / entry - 1


def h14(d, prev_close, theta, filt):
    m, o, c = d["m"], d["o"], d["c"]
    i10 = np.where(m == 599)[0]          # 09:59 bar close = 10:00 price
    i1530 = np.where(m == 930)[0]        # 15:30 bar
    i1500 = np.where(m == 900)[0]
    if not len(i10) or not len(i1530) or not len(i1500) or prev_close is None:
        return None
    if c[i10[0]] / prev_close - 1 <= theta:
        return None
    j = i1530[0]
    if filt and c[j - 1] / o[i1500[0]] - 1 <= 0:
        return None
    return c[-1] / o[j] - 1


def h15(d, prev_close, g, exit_kind, use_stop):
    o = d["o"]
    if prev_close is None or len(o) < 3 or d["m"][0] != 570:
        return None
    gap = o[0] / prev_close - 1
    if gap > -g:
        return None
    entry = o[1]
    stop = entry * (1 + gap) if use_stop else None   # gap is negative
    target = prev_close if exit_kind == "fill" else None
    if target is not None and entry >= target:
        return None
    return hold(d, 1, stop, target)


def h16(d, prev_close, k, use_stop):
    m, h, l, c, v = d["m"], d["h"], d["l"], d["c"], d["v"]
    tp = (h + l + c) / 3
    vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1)
    for i in range(len(c) - 1):
        if m[i] < 600:
            continue
        if m[i] >= 900:
            return None
        if c[i] <= vw[i] * (1 - k):
            j = i + 1
            stop = d["o"][j] * (1 - 2 * k) if use_stop else None
            return hold(d, j, stop, None, exit_vwap=vw)
    return None


HYP = {
    "H14 intraday momentum": (h14, [(t, f) for t in (0.0, 0.0025, 0.005) for f in (False, True)]),
    "H15 gap-down fade": (h15, [(g, e, s) for g in (0.005, 0.01, 0.015) for e in ("close", "fill") for s in (False, True)]),
    "H16 VWAP reversion": (h16, [(k, s) for k in (0.003, 0.005, 0.008) for s in (False, True)]),
}


def simulate(days, prev, dates, fn, p, cost):
    rets, trade_days = [], []
    for i, d in enumerate(dates):
        r = 0.0
        if sum(1 for x in trade_days if x > i - 5) < 3:
            g = fn(days[d], prev.get(d), *p)
            if g is not None:
                r = (1 + g) * (1 - cost) ** 2 - 1
                trade_days.append(i)
        rets.append(r)
    return pd.Series(rets, index=dates), len(trade_days)


def stats(r):
    eq = (1 + r).cumprod()
    sh = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0.0
    return eq.iloc[-1] - 1, sh, (eq / eq.cummax() - 1).min()


def fmt(x):
    return f"{x[0]*100:+.1f}% / {x[1]:.2f} / {x[2]*100:.1f}%"


def main():
    if "SPY" not in SYMS:
        SYMS.insert(0, "SPY")
    print("# H14-H16 low-frequency intraday ideas (long only, PDT-capped), 1-minute SIP bars\n")
    data, spy_daily = {}, None
    for sym in SYMS:
        days = sessions(fetch_data.load(sym, 2018))
        dates = sorted(days)
        prev = {d: days[dates[i - 1]]["c"][-1] for i, d in enumerate(dates) if i > 0}
        close = pd.Series({d: days[d]["c"][-1] for d in dates})
        if sym == "SPY":
            spy_daily = close.pct_change()
        data[sym] = (days, dates, prev, close)
        a, b = int(len(dates) * 0.6), int(len(dates) * 0.8)
        print(f"{sym}: {len(dates)} sessions; validation from {dates[a].date()}, test from {dates[b].date()}")

    rows = []
    for name, (fn, grid) in HYP.items():
        print(f"\n## {name}: train grid (return / Sharpe / max DD | trades)\n")
        for sym in SYMS:
            days, dates, prev, close = data[sym]
            a, b = int(len(dates) * 0.6), int(len(dates) * 0.8)
            tr, va, te = dates[:a], dates[a:b], dates[b:]
            best, best_sh, best_k = None, -9, 0
            for p in grid:
                r, k = simulate(days, prev, tr, fn, p, COST)
                st = stats(r)
                print(f"- {sym} {p}: {fmt(st)} | {k}")
                if st[1] > best_sh:
                    best, best_sh, best_k = p, st[1], k
            rv, kv = simulate(days, prev, va, fn, best, COST)
            sv = stats(rv)
            ok = sv[0] > 0 and sv[1] > 0.5
            rt, kt = simulate(days, prev, te, fn, best, COST)
            rt2, _ = simulate(days, prev, te, fn, best, COST * 2)
            bh = close.loc[te].pct_change().fillna(0)
            corr = rt.corr(spy_daily.reindex(rt.index).fillna(0))
            rows.append((name, sym, best, sv, ok, stats(rt), kt, stats(rt2), stats(bh), corr, best_k + kv + kt))

    print("\n## Results (return / Sharpe / max DD)\n")
    print("| Idea | Symbol | Chosen params | Validation | Test | Test trades | Test 2x costs | B&H test | Corr SPY | Total trades |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for name, sym, p, sv, ok, st, kt, st2, sb, corr, tot in rows:
        print(f"| {name} | {sym} | {p} | {fmt(sv)} ({'pass' if ok else 'fail'}) | {fmt(st)} | {kt} | {fmt(st2)} "
              f"| {fmt(sb)} | {corr:.2f} | {tot} |")


if __name__ == "__main__":
    main()
