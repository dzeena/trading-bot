"""Research run 2026-12-23 (a). H32 large-to-small lead-lag (Lo & MacKinlay 1990; Hou 2007).
Rule: at close t, if SPY daily return - IWM daily return > d, buy IWM at open t+1 and hold H trading days
(sell at the open H days later); a new trigger while holding extends the hold. Grid d {0.5,1.0,1.5}% x H {1,3,5}
chosen on TRAIN Sharpe. Mirror (IWM beats SPY by > d -> buy SPY) reported for information only, same grid/choice.
Engine/perf/segments from 2026_12_05_etf_effects.py (decide at close, trade at next open), costs 2 bps/side.
The train segment (~2000-2016, incl. 2008) doubles as the in-sample older-data check (no separate unseen older data:
IWM starts 2000-05).
Usage: python research/runs/2026_12_23a_large_small_leadlag.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
run, perf, segments, zeros, next_open = base.run, base.perf, base.segments, base.zeros, pv.next_open
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
ASSETS = ["SPY", "IWM"]
GRID = [dict(d=d, H=h) for d in [0.005, 0.010, 0.015] for h in [1, 3, 5]]


def signal(C, d, mirror=False):
    r = C.pct_change()
    diff = r["SPY"] - r["IWM"]
    return (-diff > d) if mirror else (diff > d)


def build(C, idx, d, H, mirror=False):
    sig = signal(C, d, mirror).reindex(idx).fillna(False).values
    p = np.zeros(len(idx))
    for t in np.where(sig)[0]:
        p[t:t + H] = 1.0                      # target decided at close t..t+H-1 -> held open t+1 .. open t+1+H
    return next_open(p, idx, ASSETS, "SPY" if mirror else "IWM"), sig


def bt(O, C, d, H, cost, mirror=False):
    (on, iw), sig = build(C, O.index, d, H, mirror)
    r, tr = run(O, C, on, iw, cost)
    expo = ((on.sum(1) > 0) | (iw.sum(1) > 0)).astype(float)
    return r, tr, expo, sig


def f(p): return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def main():
    P = base.load()
    O = P["Open"][ASSETS].loc["2000-05-26":].dropna(); C = P["Close"][ASSETS].loc[O.index]
    seg = segments(O.index)
    out = [f"# H32 large-to-small lead-lag (SPY beats IWM by > d -> buy IWM next open, hold H days)\n",
           f"Run 2026-12-23. Yahoo daily adjusted OHLC {O.index[0]:%Y-%m-%d}..{O.index[-1]:%Y-%m-%d}. "
           f"Cost {COST:.2%}/side. Decide at close, trade at next open.\n",
           f"Segments: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, "
           f"val {seg['val'][0]:%Y-%m-%d}..{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
           "Train (incl. 2008) doubles as the in-sample older-data check; there is no unseen pre-2000 IWM data.\n"]
    bh = {a: C[a].pct_change().fillna(0) for a in ASSETS}
    bhp = {a: {k: perf(bh[a].loc[ix], pd.Series([1])) for k, ix in seg.items()} for a in ASSETS}
    results = {}
    for mirror in [False, True]:
        name = "MIRROR (IWM beats SPY -> buy SPY), info only" if mirror else "MAIN (SPY beats IWM -> buy IWM)"
        rows = []
        for kw in GRID:
            r, tr, ex, sig = bt(O, C, kw["d"], kw["H"], COST, mirror)
            rows.append((kw, {k: perf(r.loc[ix], tr.loc[ix]) for k, ix in seg.items()}, r, tr, ex))
        cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
        kw, res, r, tr, ex = max(cand, key=lambda x: x[1]["train"]["sharpe"])
        results[mirror] = (kw, res, r, tr, ex)
        out.append(f"\n## {name}\n\n### Train grid (ret | CAGR | Sharpe | maxDD | trades), chosen by train Sharpe (>=30 trades)\n")
        out.append("| d | H | train | val | test |\n|---|---|---|---|---|")
        for k2, rr, *_ in rows:
            mark = " **(chosen)**" if k2 == kw else ""
            out.append(f"| {k2['d']:.1%} | {k2['H']}{mark} | {f(rr['train'])} | {f(rr['val'])} | {f(rr['test'])} |")
        out.append(f"\nChosen: d={kw['d']:.1%}, H={kw['H']}\n")
        out.append("| segment | strategy ret / CAGR / Sharpe / maxDD / trades | exposure | SPY B&H | IWM B&H |\n|---|---|---|---|---|")
        for k, ix in seg.items():
            out.append(f"| {k} | {f(res[k])} | {ex.loc[ix].mean():.1%} | {f(bhp['SPY'][k])} | {f(bhp['IWM'][k])} |")
        r2, tr2, _, _ = bt(O, C, kw["d"], kw["H"], 2 * COST, mirror)
        p2 = perf(r2.loc[seg["test"]], tr2.loc[seg["test"]])
        out.append(f"\nTest at 2x costs ({2*COST:.2%}/side): {f(p2)}")
        ti = seg["test"]
        corr = r.loc[ti].corr(bh["SPY"].loc[ti])
        out.append(f"Test corr of daily returns with SPY: {corr:.2f}")
        passed = res["val"]["ret"] > 0 and res["val"]["sharpe"] > 0.5
        out.append(f"Validation pass (ret>0 and Sharpe>0.5): {passed}")
        tot = sum(int(tr.loc[ix].sum()) for ix in seg.values())
        out.append(f"Total trades all segments: {tot}\n")
        out.append("### Calendar-year returns (strategy vs SPY vs IWM)\n\n| year | strat | SPY | IWM |\n|---|---|---|---|")
        for y in sorted(set(O.index.year)):
            m = O.index.year == y
            g = lambda s: (1 + s[m]).prod() - 1
            out.append(f"| {y} | {g(r):+.1%} | {g(bh['SPY']):+.1%} | {g(bh['IWM']):+.1%} |")
        results[mirror] = (kw, res, r, tr, ex, p2, corr, passed, tot)

    # event study: next-H-day (open t+1 -> open t+1+H) IWM-minus-SPY after signals vs unconditional
    out.append("\n## Event study (whole sample): mean next-H-day IWM minus SPY return, open t+1 -> open t+1+H\n")
    out.append("Main signal (SPY-IWM > d). t-stat = Welch test of signal-day mean vs all-days mean; windows overlap "
               "for H>1 so t-stats are optimistic.\n")
    out.append("| d | H | n signals | mean after signal | unconditional mean | diff | t-stat |\n|---|---|---|---|---|---|---|")
    for kw in GRID:
        d, H = kw["d"], kw["H"]
        fwd = (O.shift(-(1 + H)) / O.shift(-1) - 1)
        rel = (fwd["IWM"] - fwd["SPY"]).dropna()
        s = signal(C, d).reindex(rel.index).fillna(False)
        a, u = rel[s], rel
        diff = a.mean() - u.mean()
        t = diff / np.sqrt(a.var() / len(a) + u.var() / len(u))
        out.append(f"| {d:.1%} | {H} | {len(a)} | {a.mean():+.3%} | {u.mean():+.3%} | {diff:+.3%} | {t:.2f} |")

    # bar check for MAIN
    kw, res, r, tr, ex, p2, corr, passed, tot = results[False]
    t, b = res["test"], bhp["SPY"]["test"]; tr_, btr = res["train"], bhp["SPY"]["train"]
    out.append("\n## Bar check (MAIN, vs SPY buy & hold)\n")
    chk = [
        ("Strict 1: passed val and >=30 trades", passed and tot >= 30),
        (f"Strict 2: test Sharpe {t['sharpe']:.2f} >= SPY {b['sharpe']:.2f} + 0.10", t['sharpe'] >= b['sharpe'] + 0.10),
        (f"Strict 3: 2x-cost Sharpe {p2['sharpe']:.2f} > SPY {b['sharpe']:.2f}", p2['sharpe'] > b['sharpe']),
        (f"Strict 4: ret {t['ret']:.1%} >= 80% of SPY {b['ret']:.1%}, or DD {t['maxdd']:.1%} <= half SPY {b['maxdd']:.1%} and Sharpe +0.20",
         t['ret'] >= 0.8 * b['ret'] or (t['maxdd'] >= b['maxdd'] / 2 and t['sharpe'] >= b['sharpe'] + 0.2)),
        (f"Strict 5: test maxDD {t['maxdd']:.1%} within 20%", t['maxdd'] >= -0.20),
        ("Strict 6: next-open fills", True),
        (f"Strict 7 (in-sample older data = train): Sharpe {tr_['sharpe']:.2f} > 0 and DD {tr_['maxdd']:.1%} within 20%",
         tr_['sharpe'] > 0 and tr_['maxdd'] >= -0.20),
        ("HR 1: passed val and >=30 trades", passed and tot >= 30),
        (f"HR 2: test CAGR {t['cagr']:.1%} > SPY {b['cagr']:.1%} and at 2x costs {p2['cagr']:.1%}",
         t['cagr'] > b['cagr'] and p2['cagr'] > b['cagr']),
        (f"HR 3: DD test {t['maxdd']:.1%} / train {tr_['maxdd']:.1%} within 50%, train CAGR {tr_['cagr']:.1%} > SPY {btr['cagr']:.1%}",
         t['maxdd'] >= -0.5 and tr_['maxdd'] >= -0.5 and tr_['cagr'] > btr['cagr']),
        ("HR 4: next-open fills", True),
    ]
    for k, v in chk:
        out.append(f"- {'PASS' if v else 'FAIL'} - {k}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
