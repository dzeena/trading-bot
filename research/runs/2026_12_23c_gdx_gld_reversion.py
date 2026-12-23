"""Research run 2026-12-23 (c). H34: gold miners vs gold ratio mean reversion, long the laggard.
Pair (GDX, GLD), data from GDX inception (2006-05). Reuses H30's rules (2026_12_22b_etf_pairs_reversion.py):
z = (log(GDX/GLD) - N-day mean) / N-day std at the close; z < -k -> hold GDX; z > +k -> hold GLD;
exit when z crosses back to the exit level (0 or -/+0.5 toward 0) or after 10 trading days; cash otherwise;
switch legs on an opposite extreme; after a time stop a fresh signal is needed. Decide at close, trade next open.
Costs 3 bps per side (argv[1] overrides). Grid (chosen on TRAIN Sharpe): N {10,20,60} x k {1.5,2.0} x exit {0,0.5} = 12.
Train (2006-05..2018-09, incl. 2008 and the 2011-15 gold-miner crash) doubles as the older-data check; it is IN-SAMPLE.
Usage: python research/runs/2026_12_23c_gdx_gld_reversion.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
h30 = _load("h30", "2026_12_22b_etf_pairs_reversion.py")
perf, segments, pair_run, fmt = h30.perf, h30.segments, h30.pair_run, h30.fmt
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0003
A, B = "GDX", "GLD"
GRID = [dict(N=n, k=k, ex=e) for n in [10, 20, 60] for k in [1.5, 2.0] for e in [0.0, 0.5]]


def load():
    d = yf.download(["SPY", "GDX", "GLD"], start="2006-05-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def main():
    P = load()
    O = P["Open"][[A, B]].dropna(); ix = O.index; seg = segments(ix)
    rows = []
    for kw in GRID:
        r, tr, ex = pair_run(P, A, B, kw, COST)
        rows.append((kw, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    kw, res = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    r, tr, ex = pair_run(P, A, B, kw, COST)
    r2, tr2, _ = pair_run(P, A, B, kw, 2 * COST)
    bh = {s: P["Close"][s].loc[ix].pct_change().fillna(0) for s in ["SPY", "GLD", "GDX"]}
    print(f"# H34 GDX/GLD ratio mean reversion (long-only laggard)\n\ncost per side {COST:.4%}; decide at close, "
          f"trade next open; max hold {h30.MAXH} days.\n")
    print(f"Chosen on TRAIN Sharpe: {kw}\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure |"); print("|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {fmt(perf(r.loc[s], tr.loc[s]))} | {ex.loc[s].mean():.0%} |")
    print("\nBuy & hold per segment (ret | CAGR | Sharpe | maxDD):\n")
    print("| segment | SPY | GLD | GDX |"); print("|---|---|---|---|")
    for k, s in seg.items():
        cells = []
        for sym in ["SPY", "GLD", "GDX"]:
            q = perf(bh[sym].loc[s], pd.Series([1]))
            cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    t = seg["test"]; p2 = perf(r2.loc[t], tr2.loc[t])
    print(f"\nTest at 2x costs: {fmt(p2)}  (ret | CAGR | Sharpe | maxDD | trades)")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh['SPY'].loc[t]):.2f}")
    print(f"Test corr with GLD daily returns: {r.loc[t].corr(bh['GLD'].loc[t]):.2f}")
    v = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {v['ret'] > 0 and v['sharpe'] > 0.5}")
    print(f"Total trades (all segments): {int(tr.sum())}\n")
    print("Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe shown for record only):\n")
    print("| N | k | exit | train ret | train CAGR | train Sharpe | train maxDD | train trades | val Sharpe | test Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for g, rr in rows:
        print(f"| {g['N']} | {g['k']} | {g['ex']} | {fmt(rr['train'])} | {rr['val']['sharpe']:.2f} | {rr['test']['sharpe']:.2f} |")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    cy, cs, cg, cd = yr(r), yr(bh["SPY"]), yr(bh["GLD"]), yr(bh["GDX"])
    print("\nCalendar-year returns:\n"); print("| year | strat | SPY | GLD | GDX |"); print("|---|---|---|---|---|")
    for y in cy.index:
        print(f"| {y} | {cy[y]:+.1%} | {cs[y]:+.1%} | {cg[y]:+.1%} | {cd[y]:+.1%} |")
    print("\nNote: the train segment (2006-05..2018-09, incl. 2008 and the 2011-15 miners bear market) is the older-data "
          "check, but it is IN-SAMPLE (parameters were chosen on it), so it is weaker evidence than a true unseen "
          "period. No Yahoo data exists for GDX before 2006-05.")


if __name__ == "__main__":
    main()
