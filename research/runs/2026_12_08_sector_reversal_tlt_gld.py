"""Research run 2026-12-08 (short-term focus, PROTOCOL 2026-12-08).
H9  Sector short-term reversal: 9 SPDR sector ETFs (XLB XLE XLF XLI XLK XLP XLU XLV XLY). Every H trading days, at the
    close, rank by N-day return; buy the k worst (equal weight) at the next open, hold H days. Grid N {3,5,10} x
    k {1,2} x H {3,5} = 12. (Documented short-term reversal effect; industry-level reversal: Moskowitz-Grinblatt find
    1-month industry MOMENTUM, so this is a genuine test, not a sure thing.)
H10 Bond/gold RSI(2) mean reversion: TLT and GLD separately. Enter at the next open after RSI(2) < lo (optional
    200d trend filter); exit at the next open after RSI(2) > 55 or after 10 trading days. Grid lo {5,10,20} x trend {off,on}.
    Plus a fixed 50/50 TLT+GLD sleeve portfolio using each sleeve's train-chosen params.
Same engine, costs (2 bps/side), next-open fills and 60/20/20 split as earlier runs. Benchmark: SPY buy & hold.
Usage: python research/runs/2026_12_08_sector_reversal_tlt_gld.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(__file__)
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
b7 = _load("b7", "2026_12_07b_gtaa_3sleeve.py")
run, perf, segments, fmt = base.run, base.perf, base.segments, base.fmt
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
SECT = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def load():
    d = yf.download(SECT + ["SPY", "TLT", "GLD"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def sector_rev(P, idx, assets, N, k, H):
    C = P["Close"][SECT].reindex(idx); ret = C / C.shift(N) - 1
    tgt = pd.DataFrame(np.nan, index=idx, columns=assets)
    for i in range(N, len(idx), H):
        w = pd.Series(0.0, index=assets); w[ret.iloc[i].nsmallest(k).index] = 1.0 / k
        tgt.iloc[i] = w
    iw = tgt.ffill().shift(1).fillna(0)
    return iw.shift(1).fillna(0), iw


def rsi_mr(P, idx, assets, a, lo, trend, max_hold=10, exit_lvl=55):
    c = P["Close"][a].reindex(idx); r = pv.rsi(c, 2); ok = c > c.rolling(200).mean()
    pos = np.zeros(len(idx)); p = 0; held = 0
    for i in range(len(idx)):
        if p == 1:
            held += 1
            if r.iloc[i] > exit_lvl or held >= max_hold: p = 0
        elif r.iloc[i] < lo and (ok.iloc[i] or not trend):
            p = 1; held = 0
        pos[i] = p
    return pv.next_open(pos, idx, assets, a)


def pick(P, O, C, assets, build, grid, seg, min_tr):
    best = None
    for kw in grid:
        on, iw = build(P, O.index, assets, **kw); r, tr = run(O, C, on, iw, COST)
        p = perf(r.loc[seg["train"]], tr.loc[seg["train"]])
        if p["trades"] >= min_tr and (best is None or p["sharpe"] > best[1]): best = (kw, p["sharpe"], r, tr)
    return best


def report(name, r, t, seg, spy):
    print(f"\n## {name}  test {seg['test'][0]:%Y-%m}..{seg['test'][-1]:%Y-%m}")
    for k, s in seg.items():
        p = perf(r.loc[s], t.loc[s]); b = perf(spy.loc[s], pd.Series([1]))
        ok = "  PASS" if k == "val" and p["ret"] > 0 and p["sharpe"] > 0.5 else ""
        print(f"   {k:5s} {fmt(p)}{ok}   | SPY B&H {fmt(b)}")
    print(f"   test corr with SPY: {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}")


if __name__ == "__main__":
    P = load(); print(f"cost per side {COST:.4%}")
    # H9
    O = P["Open"][SECT].dropna(); C = P["Close"][SECT].loc[O.index]; seg = segments(O.index)
    spy = P["Close"]["SPY"].loc[O.index].pct_change().fillna(0)
    kw, _, r, t = pick(P, O, C, SECT, sector_rev, [dict(N=n, k=k, H=h) for n in [3, 5, 10] for k in [1, 2] for h in [3, 5]], seg, 30)
    report(f"H9 sector reversal {kw}", r, t, seg, spy)
    # H10
    A = ["TLT", "GLD"]; O = P["Open"][A].dropna(); C = P["Close"][A].loc[O.index]; seg = segments(O.index)
    spy = P["Close"]["SPY"].loc[O.index].pct_change().fillna(0); sl = []
    for a in A:
        build = lambda P_, idx, assets, a=a, **kw: rsi_mr(P_, idx, assets, a, **kw)
        kw, _, r, t = pick(P, O, C, A, build, [dict(lo=l, trend=tr) for l in [5, 10, 20] for tr in [False, True]], seg, 30)
        report(f"H10 RSI(2) MR {a} {kw}", r, t, seg, spy); sl.append((r, t))
    rp = b7.combine_n([x[0] for x in sl], COST)
    report("H10 50/50 TLT+GLD sleeves", rp, sl[0][1] + sl[1][1], seg, spy)
