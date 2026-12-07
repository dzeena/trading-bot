"""Research run 2026-12-07 (daily run).
H7  Multi-asset trend (Faber 2007 GTAA style): SPY, EFA, IEF, GLD, VNQ, 1/5 each. At each month-end close an asset
    is held only if its close > its L-month SMA (of month-end closes), else that fifth sits in cash (0% or SHY).
    Grid: L in {6, 8, 10, 12} x cash in {none, SHY} = 8 combos. Trade at the next open.
H8  3-sleeve equal-weight portfolio: RSI(2) SPY + dual momentum (GEM) + vol-target SPY, each 1/3, monthly rebalance.
    All sleeve parameters FIXED from the 2026-12-07 run (chosen there on the same train window). No new tuning.
Same engine, costs, next-open fills and 60/20/20 date split as earlier runs.
Usage: python research/runs/2026_12_07b_gtaa_3sleeve.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(__file__)
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
run, perf, segments, zeros, fmt = base.run, base.perf, base.segments, base.zeros, base.fmt
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002


def load_all():
    P = base.load()
    d = yf.download(["GLD", "VNQ"], start=base.START, auto_adjust=True, progress=False, threads=False)
    for f in P:
        P[f] = P[f].join(d[f], how="left")
    return P


def gtaa(P, idx, assets, L, cash):
    risky = ["SPY", "EFA", "IEF", "GLD", "VNQ"]
    C = P["Close"].reindex(idx)
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    mc = C.loc[me]
    sma = mc[risky].rolling(L).mean()
    tgt = pd.DataFrame(np.nan, index=idx, columns=assets)
    for d in me[L:]:
        w = {a: 0.0 for a in assets}
        for a in risky:
            if mc.loc[d, a] > sma.loc[d, a]:
                w[a] += 0.2
            elif cash == "SHY":
                w["SHY"] += 0.2
        tgt.loc[d] = pd.Series(w)
    iw = tgt.ffill().shift(1).fillna(0)        # decided at month-end close, traded at next open
    return iw.shift(1).fillna(0), iw


def combine_n(rs, cost):
    idx = rs[0].index; n = len(rs)
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).transform("max") == idx
    s = np.full(n, 1.0 / n); A = np.column_stack([r.values for r in rs]); out = np.zeros(len(idx))
    for i in range(len(idx)):
        t0 = s.sum(); s = s * (1 + A[i]); t = s.sum()
        if me.iloc[i]:
            t -= np.abs(s - t / n).sum() * cost; s = np.full(n, t / n)
        out[i] = t / t0 - 1
    return pd.Series(out, idx)


if __name__ == "__main__":
    P = load_all()
    one = pd.Series([1]); res = {}
    # H7 on its own window (GLD from 2004-11, VNQ 2004-09; first SMA needs L months)
    assets = ["SPY", "EFA", "IEF", "GLD", "VNQ", "SHY"]
    O = P["Open"][assets].loc["2005-01-01":].dropna(); C = P["Close"][assets].loc[O.index]; seg7 = segments(O.index)
    best = None
    for kw in [dict(L=l, cash=c) for l in [6, 8, 10, 12] for c in ["none", "SHY"]]:
        on, iw = gtaa(P, O.index, assets, **kw); r, tr = run(O, C, on, iw, COST)
        p = perf(r.loc[seg7["train"]], tr.loc[seg7["train"]])
        print(f"   train {kw}: sharpe {p['sharpe']:.2f}")
        if best is None or p["sharpe"] > best[1]: best = (kw, p["sharpe"], r, tr)
    res[f"H7 GTAA {best[0]}"] = (best[2], best[3], seg7, O.index)
    # H8 on the 2004 window, fixed params
    a8 = ["SPY", "EFA", "SHY", "AGG", "IEF", "TLT"]
    O8 = P["Open"][a8].loc[pv.START:].dropna(); C8 = P["Close"][a8].loc[O8.index]; seg8 = segments(O8.index)
    sl = [pv.sleeve_returns(P, O8, C8, a8, pv.rsi2, dict(lo=20), COST),
          pv.sleeve_returns(P, O8, C8, a8, base.gem, dict(L=3, bond="IEF"), COST),
          pv.sleeve_returns(P, O8, C8, a8, pv.voltgt, dict(target=0.15, lb=20, trend=True), COST)]
    r8 = combine_n([x[0] for x in sl], COST); t8 = sum(x[1] for x in sl)
    res["H8 3-sleeve RSI2+GEM+voltarget"] = (r8, t8, seg8, O8.index)
    print(f"cost per side {COST:.4%}")
    for name, (r, t, seg, ix) in res.items():
        bh = P["Close"]["SPY"].loc[ix].pct_change().fillna(0)
        print(f"\n## {name}  test {seg['test'][0]:%Y-%m}..{seg['test'][-1]:%Y-%m}")
        for k, s in seg.items():
            p = perf(r.loc[s], t.loc[s]); b = perf(bh.loc[s], one)
            ok = "  PASS" if k == "val" and p["ret"] > 0 and p["sharpe"] > 0.5 else ""
            print(f"   {k:5s} {fmt(p)}{ok}   | SPY B&H {fmt(b)}")
