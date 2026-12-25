"""Research run 2026-12-25 (b).
H39  Industries lead the stock market (Hong, Torous & Valkanov 2007, JFE 83(2), "Do industries lead stock markets?").
     Sign used (as reported in the paper): high returns of metals and petroleum industries predict LOWER market
     returns (inflation / input-cost signals); high retail returns predict HIGHER market returns.
Rule (monthly): at each month-end close compute last month's excess return of the indicator ETF over SPY.
     XLB / XLE / avg(XLB,XLE): risk-off if excess > threshold (materials/energy strongly outperformed).
     XLY (retail/discretionary, reversed sign): risk-off if excess < threshold (discretionary underperformed).
     Risk-off -> hold IEF, else hold SPY. Decide at the month-end close, trade at the next open.
Grid: indicator {XLB, XLE, AVG, XLY} x threshold {0, +2%} ({0, -2%} for XLY) = 8. Chosen on TRAIN Sharpe.
Costs 2 bps/side. Data from 1999-01 (sector SPDRs start Dec 1998), 60/20/20 split by date.
NOTE: no older data than the sector SPDRs exists on Yahoo, so the "older-data check" can only be read off the
TRAIN segment (1999-~2015, incl. 2000-02 and 2008), which is IN-SAMPLE (parameters were chosen on it).
Usage: python research/runs/2026_12_25b_industries_lead.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments, zeros, fmt = base.run, base.perf, base.segments, base.zeros, base.fmt
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
START = "1999-01-01"
TICKS = ["SPY", "IEF", "XLB", "XLE", "XLY"]
ASSETS = ["SPY", "IEF"]


def load():
    d = yf.download(TICKS, start=START, auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def indicators(C, me):
    mc = C.loc[me]; mr = mc.pct_change()
    ex = pd.DataFrame({k: mr[k] - mr["SPY"] for k in ["XLB", "XLE", "XLY"]})
    ex["AVG"] = (ex["XLB"] + ex["XLE"]) / 2
    return ex, mr["SPY"]


def strat(P, idx, ind, thr):
    C = P["Close"].reindex(idx)
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    ex, _ = indicators(C, me)
    x = ex[ind]
    off = (x < thr) if ind == "XLY" else (x > thr)
    tgt = pd.DataFrame(np.nan, index=idx, columns=ASSETS)
    for d in me:
        if np.isnan(x.loc[d]):
            continue
        tgt.loc[d] = [0.0, 1.0] if off.loc[d] else [1.0, 0.0]
    iw = tgt.ffill().shift(1).fillna(0)       # decided at month-end close, traded at next open
    return iw.shift(1).fillna(0), iw, off[~x.isna()]


def months_off(off, ix):
    o = off[(off.index >= ix[0]) & (off.index <= ix[-1])]
    return int(o.sum()), len(o)


def ols(x, y):
    m = ~(np.isnan(x) | np.isnan(y)); x, y = x[m], y[m]; n = len(x)
    if n < 5:
        return np.nan, np.nan, n
    X = np.column_stack([np.ones(n), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b; s2 = e @ e / (n - 2); se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    return b[1], b[1] / se, n


if __name__ == "__main__":
    P = load()
    O = P["Open"][TICKS].loc[START:].dropna(); C = P["Close"][TICKS].loc[O.index]
    idx = O.index; seg = segments(idx)
    Oa, Ca = O[ASSETS], C[ASSETS]
    grid = [dict(ind=i, thr=t) for i in ["XLB", "XLE", "AVG"] for t in [0.0, 0.02]] + \
           [dict(ind="XLY", thr=t) for t in [0.0, -0.02]]
    print(f"# H39 Industries lead the market (Hong-Torous-Valkanov 2007) — data {idx[0]:%Y-%m-%d}..{idx[-1]:%Y-%m-%d}")
    print(f"cost per side {COST:.4%}; segments: " + ", ".join(f"{k} {v[0]:%Y-%m}..{v[-1]:%Y-%m}" for k, v in seg.items()))
    print("\nSign implemented: XLB/XLE excess return ABOVE threshold -> risk-off (IEF); XLY excess BELOW threshold -> risk-off.\n")
    print("## Train grid (choose on train Sharpe)\n\n| params | train ret | Sharpe | maxDD | trades | months off |\n|---|---|---|---|---|---|")
    rows = []
    for kw in grid:
        on, iw, off = strat(P, idx, **kw); r, tr = run(Oa, Ca, on, iw, COST)
        p = perf(r.loc[seg["train"]], tr.loc[seg["train"]]); mo = months_off(off, seg["train"])
        rows.append((kw, p, r, tr, off))
        print(f"| {kw} | {p['ret']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']} | {mo[0]}/{mo[1]} |")
    kw, _, r, tr, off = max(rows, key=lambda x: x[1]["sharpe"])
    on2, iw2, _ = strat(P, idx, **kw); r2, tr2 = run(Oa, Ca, on2, iw2, 2 * COST)
    bh = C["SPY"].pct_change().fillna(0)
    sf = C[["SPY", "IEF"]].pct_change().fillna(0); b64 = 0.6 * sf["SPY"] + 0.4 * sf["IEF"]  # daily-rebalanced, no cost
    one = pd.Series([1])
    print(f"\n## Chosen: {kw}\n\n| seg | strategy ret / Sharpe / maxDD / trades | CAGR | months risk-off | SPY B&H ret / Sharpe / maxDD | SPY CAGR | 60/40 ret / Sharpe / maxDD | 60/40 CAGR |\n|---|---|---|---|---|---|---|---|")
    out = {}
    for k, s in seg.items():
        p = perf(r.loc[s], tr.loc[s]); b = perf(bh.loc[s], one); q = perf(b64.loc[s], one); mo = months_off(off, s)
        out[k] = (p, b, q)
        print(f"| {k} | {fmt(p)} | {p['cagr']:+.1%} | {mo[0]}/{mo[1]} | {b['ret']:+.1%} / {b['sharpe']:.2f} / {b['maxdd']:.1%} | {b['cagr']:+.1%} | "
              f"{q['ret']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%} | {q['cagr']:+.1%} |")
    pv = out["val"][0]
    print(f"\nValidation gate (ret > 0 and Sharpe > 0.5): {'PASS' if pv['ret'] > 0 and pv['sharpe'] > 0.5 else 'FAIL'}")
    p2 = perf(r2.loc[seg["test"]], tr2.loc[seg["test"]])
    print(f"Test with 2x costs ({2*COST:.4%}/side): {fmt(p2)} | CAGR {p2['cagr']:+.1%}")
    ts = seg["test"]; print(f"Test corr of daily returns with SPY: {np.corrcoef(r.loc[ts], bh.loc[ts])[0,1]:.2f}")
    print(f"Total trades (all segments): {int(tr.sum())}")
    print("\n## Calendar-year returns\n\n| year | strategy | SPY | 60/40 |\n|---|---|---|---|")
    for y in sorted(set(idx.year)):
        m = idx.year == y
        print(f"| {y} | {(1+r[m]).prod()-1:+.1%} | {(1+bh[m]).prod()-1:+.1%} | {(1+b64[m]).prod()-1:+.1%} |")
    # predictive regression: next-month SPY return on indicator (month-end close to month-end close)
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    ex, spym = indicators(C, me); nxt = spym.shift(-1)
    print("\n## Predictive regression: next-month SPY return on this month's indicator (OLS, plain t-stat)\n")
    print("Paper's sign: XLB/XLE slope NEGATIVE, XLY slope POSITIVE.\n\n| indicator | seg | slope | t-stat | n months |\n|---|---|---|---|---|")
    for ind in ["XLB", "XLE", "AVG", "XLY"]:
        for k, s in seg.items():
            mm = (ex.index >= s[0]) & (ex.index <= s[-1])
            b_, t_, n_ = ols(ex[ind][mm].values, nxt[mm].values)
            print(f"| {ind} | {k} | {b_:+.3f} | {t_:+.2f} | {n_} |")
    # Supplementary: IEF only starts 2002-07, so the main sample starts there. Pre-IEF check 1999-01..2002-07 with the
    # chosen params, risk-off = CASH (0%), SPY otherwise. Unseen by the parameter choice (it lies before train).
    E = P["Open"][["SPY", "XLB", "XLE", "XLY"]].loc[START:].dropna(); idx0 = E.index[E.index < idx[0]]
    if len(idx0) > 60:
        C0 = P["Close"][["SPY", "XLB", "XLE", "XLY"]].reindex(E.index)
        me0 = pd.Series(E.index, index=E.index).groupby(E.index.to_period("M")).max().values
        ex0, _ = indicators(C0, me0); x0 = ex0[kw["ind"]]
        off0 = (x0 < kw["thr"]) if kw["ind"] == "XLY" else (x0 > kw["thr"])
        t0 = pd.Series(np.nan, index=E.index)
        for d in me0:
            if not np.isnan(x0.loc[d]): t0.loc[d] = 0.0 if off0.loc[d] else 1.0
        iw0 = pd.DataFrame({"SPY": t0.ffill().shift(1).fillna(0)}); on0 = iw0.shift(1).fillna(0)
        r0, tr0 = run(E[["SPY"]], C0[["SPY"]], on0, iw0, COST)
        p0 = perf(r0.loc[idx0], tr0.loc[idx0]); b0 = perf(C0["SPY"].pct_change().fillna(0).loc[idx0], one)
        print(f"\n## Supplementary pre-IEF period {idx0[0]:%Y-%m}..{idx0[-1]:%Y-%m} (risk-off = cash, chosen params)\n")
        print(f"strategy {fmt(p0)} | CAGR {p0['cagr']:+.1%}  ||  SPY B&H {b0['ret']:+.1%} / {b0['sharpe']:.2f} / {b0['maxdd']:.1%} | CAGR {b0['cagr']:+.1%}")
