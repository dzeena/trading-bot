"""Research run 2026-12-07 (weekly-recap recommendation 2).
H5  50/50 portfolio: RSI(2) pullback on SPY + dual momentum (GEM), sleeves rebalanced monthly.
    Weights fixed at 50/50 in advance (not tuned). Each sleeve's params chosen on the TRAIN segment only.
H6  Volatility-targeted SPY: weight = min(1, target_vol / realized_vol(lookback)), optional 200d trend filter,
    rebalance only when the weight moves > 0.10. No leverage (cash account).
Same engine, costs and 60/20/20 date split as research/runs/2026_12_05_etf_effects.py.
All signals decided at the close and executed at the next open (stricter than lab.py's same-close fills).
Usage: python research/runs/2026_12_07_portfolio_voltarget.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd
_s = importlib.util.spec_from_file_location("base", os.path.join(os.path.dirname(__file__), "2026_12_05_etf_effects.py"))
base = importlib.util.module_from_spec(_s); _argv = sys.argv; sys.argv = sys.argv[:1]; _s.loader.exec_module(base); sys.argv = _argv
run, perf, segments, zeros, gem, fmt = base.run, base.perf, base.segments, base.zeros, base.gem, base.fmt

COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
START = "2004-01-01"          # common window (GEM needs EFA/SHY/IEF history)


def next_open(p, idx, assets, a):
    """Target weight p (decided at close t) -> held from open t+1."""
    iw = zeros(None, idx, assets); iw[a] = pd.Series(p, index=idx).shift(1).fillna(0).values
    on = iw.shift(1).fillna(0)
    return on, iw


def rsi(c, n):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / n).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n).mean()
    return 100 - 100 / (1 + up / dn)


def rsi2(P, idx, assets, lo, trend=200, n=2, exit_lvl=55):
    """lab.py's RSI pullback: enter when RSI(n) < lo and close > SMA(trend); exit when RSI > 55."""
    c = P["Close"]["SPY"].reindex(idx); r = rsi(c, n); ok = c > c.rolling(trend).mean()
    pos = np.zeros(len(idx)); p = 0
    for i in range(len(idx)):
        if p == 0 and r.iloc[i] < lo and ok.iloc[i]: p = 1
        elif p == 1 and r.iloc[i] > exit_lvl: p = 0
        pos[i] = p
    return next_open(pos, idx, assets, "SPY")


def voltgt(P, idx, assets, target, lb, trend, band=0.10):
    c = P["Close"]["SPY"].reindex(idx)
    vol = c.pct_change().rolling(lb).std() * np.sqrt(252)
    w = (target / vol).clip(upper=1.0).fillna(0)
    if trend:
        w = w.where(c > c.rolling(200).mean(), 0.0)
    pos = np.zeros(len(idx)); cur = 0.0
    for i, x in enumerate(w.values):
        if x == 0 or abs(x - cur) > band: cur = x
        pos[i] = cur
    return next_open(pos, idx, assets, "SPY")


def sleeve_returns(P, O, C, assets, build, kw, cost):
    on, iw = build(P, O.index, assets, **kw)
    return run(O, C, on, iw, cost)


def pick(P, O, C, assets, build, grid, seg, cost, min_tr):
    best = None
    for kw in grid:
        r, tr = sleeve_returns(P, O, C, assets, build, kw, cost)
        p = perf(r.loc[seg["train"]], tr.loc[seg["train"]])
        if p["trades"] >= min_tr and (best is None or p["sharpe"] > best[1]):
            best = (kw, p["sharpe"], r, tr)
    return best[0], best[2], best[3]


def combine(r1, r2, cost):
    """Two sleeves, 50/50, rebalanced at each month end (rebalance traded at cost)."""
    idx = r1.index; month_end = pd.Series(idx, index=idx).groupby(idx.to_period("M")).transform("max") == idx
    s1 = s2 = 0.5; out = np.zeros(len(idx)); a1, a2 = r1.values, r2.values
    for i in range(len(idx)):
        tot0 = s1 + s2; s1 *= 1 + a1[i]; s2 *= 1 + a2[i]; tot = s1 + s2
        if month_end.iloc[i]:
            tot -= abs(s1 - tot / 2) * 2 * cost; s1 = s2 = tot / 2
        out[i] = tot / tot0 - 1
    return pd.Series(out, idx)


if __name__ == "__main__":
    P = base.load()
    assets = ["SPY", "EFA", "SHY", "AGG", "IEF", "TLT"]
    O = P["Open"][assets].loc[START:].dropna(); C = P["Close"][assets].loc[O.index]
    seg = segments(O.index)
    bh = P["Close"]["SPY"].loc[O.index].pct_change().fillna(0); one = pd.Series([1])
    rows = {}

    kw1, r1, t1 = pick(P, O, C, assets, rsi2, [dict(lo=l) for l in [5, 10, 20, 30]], seg, COST, 20)
    kw2, r2, t2 = pick(P, O, C, assets, gem, [dict(L=l, bond=b) for l in [3, 6, 9, 12] for b in ["AGG", "IEF", "TLT"]],
                       seg, COST, 5)
    rp = combine(r1, r2, COST)
    rows[f"RSI(2) SPY {kw1}"] = (r1, t1)
    rows[f"GEM {kw2}"] = (r2, t2)
    rows["H5 50/50 RSI(2)+GEM"] = (rp, t1 + t2)
    print("sleeve correlation (train daily):", round(r1.loc[seg['train']].corr(r2.loc[seg['train']]), 2))

    grid = [dict(target=t, lb=l, trend=tr) for t in [0.10, 0.12, 0.15] for l in [20, 60] for tr in [False, True]]
    kw3, r3, t3 = pick(P, O, C, assets, voltgt, grid, seg, COST, 10)
    rows[f"H6 vol-target SPY {kw3}"] = (r3, t3)

    print(f"cost per side {COST:.4%}; train {seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m}, "
          f"val ..{seg['val'][-1]:%Y-%m}, test {seg['test'][0]:%Y-%m}..{seg['test'][-1]:%Y-%m}")
    for name, (r, t) in list(rows.items()) + [("SPY buy & hold", (bh, None))]:
        print(f"\n## {name}")
        for k, ix in seg.items():
            p = perf(r.loc[ix], t.loc[ix] if t is not None else one)
            flag = "  PASS" if k == "val" and p["ret"] > 0 and p["sharpe"] > 0.5 else ""
            print(f"   {k:5s} {fmt(p)}  cagr {p['cagr']:+.1%}{flag}")
