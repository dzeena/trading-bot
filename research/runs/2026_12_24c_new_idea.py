"""Research run 2026-12-24 (c). H-new: gold as a short-term SAFE HAVEN after an extreme US stock-market drop.

Effect: gold tends to hold or gain value in the days right after an extreme negative stock-market shock, and the
effect is short-lived (about 15 trading days in the US data).
Sources:
  - Baur, D.G. & Lucey, B.M. (2010), "Is Gold a Hedge or a Safe Haven? An Analysis of Stocks, Bonds and Gold",
    The Financial Review 45(2), 217-229 (safe haven for stocks only ~15 trading days after an extreme shock).
  - Baur, D.G. & McDermott, T.K. (2010), "Is gold a safe haven? International evidence",
    Journal of Banking & Finance 34(8), 1886-1898 (gold a safe haven for the US and major European markets,
    strongest after severe short-window shocks).
Rule (long-only, cash otherwise): at the close of day t, if SPY's close-to-close return <= -thr, buy GLD at the
open of t+1 and hold H trading days (a new signal while in the trade restarts the H-day clock). Exit at the open.
Grid (chosen on TRAIN Sharpe, >= 30 train trades): thr in {1.5, 2.0, 2.5, 3.0}% x H in {5, 10, 15} = 12 combos.
Main data: GLD (from 2004-11-18) and SPY, Yahoo daily adjusted. Costs 2 bps per side (GLD is a big, liquid ETF);
argv[1] overrides. 60/20/20 date split; validation must have return > 0 and Sharpe > 0.5; test reported once.
Older-data check (rule 7): truly UNSEEN 2000-08-30..2004-11-17 using COMEX gold futures (GC=F, continuous front
month) because GLD did not exist yet. GC=F's open is the overnight futures session open, not the US equity open, so
there the entry is delayed: decide at SPY close t, enter at the gold close of t+1, exit at the close H days later
(close-to-close returns), costs 2 bps per side. Futures returns exclude the T-bill yield on collateral and include
roll gaps, so this check is approximate.
Usage: python research/runs/2026_12_24c_new_idea.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
run, perf, segments, next_open = base.run, base.perf, base.segments, pv.next_open
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
GRID = [dict(thr=t, H=h) for t in [0.015, 0.02, 0.025, 0.03] for h in [5, 10, 15]]
ASSETS = ["GLD"]


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def load():
    d = yf.download(["SPY", "GLD", "GC=F"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def position(spy_close, thr, H):
    """pos[t] = 1 if, after the close of day t, we want to hold gold during day t+1."""
    sig = (spy_close.pct_change() <= -thr).values
    pos = np.zeros(len(sig)); left = 0
    for t in range(len(sig)):
        if sig[t]:
            left = H
        pos[t] = 1.0 if left > 0 else 0.0      # pos[t..t+H-1] = 1 -> held open(t+1)..open(t+H+1)
        left = max(left - 1, 0)
    return pos


def strat(P, idx, thr, H, cost):
    pos = position(P["Close"]["SPY"].reindex(idx), thr, H)
    on, iw = next_open(pos, idx, ASSETS, "GLD")
    O = P["Open"][ASSETS].loc[idx]; C = P["Close"][ASSETS].loc[idx]
    r, tr = run(O, C, on, iw, cost)
    return r, tr, iw["GLD"]


def older(P, thr, H, cost):
    """Unseen 2000-08-30..2004-11-17 on GC=F, close-to-close, entry one day later (at the gold close of t+1)."""
    g = P["Close"]["GC=F"].loc["2000-08-30":"2004-11-17"].ffill()
    s = P["Close"]["SPY"].reindex(g.index)
    pos = pd.Series(position(s, thr, H), index=g.index)
    w = pos.shift(2).fillna(0)          # decided at close t, bought at close t+1 -> earns return of day t+2 onward
    r = w * g.pct_change().fillna(0) - w.diff().abs().fillna(0) * cost
    tr = ((w > 0) & (w.shift(1).fillna(0) == 0)).astype(int)
    return r, tr, s.pct_change().fillna(0), g.pct_change().fillna(0)


def event_study(P, idx, thr, H, seg):
    """Mean GLD open(t+1)->open(t+1+H) return after each signal day vs all days, per segment (non-overlap not enforced)."""
    o = P["Open"]["GLD"].reindex(idx); c = P["Close"]["SPY"].reindex(idx)
    fwd = (o.shift(-1 - H) / o.shift(-1) - 1)
    sig = c.pct_change() <= -thr
    out = []
    for k, s in seg.items():
        f = fwd.loc[s].dropna(); e = f[sig.loc[f.index]]
        t = (e.mean() - f.mean()) / (e.std() / np.sqrt(len(e))) if len(e) > 1 else np.nan
        out.append((k, len(e), e.mean(), f.mean(), (e > 0).mean(), t))
    return out


def main():
    P = load()
    idx = P["Open"]["GLD"].dropna().index; seg = segments(idx)
    rows = []
    for kw in GRID:
        r, tr, _ = strat(P, idx, kw["thr"], kw["H"], COST)
        rows.append((kw, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    kw, res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    r, tr, ex = strat(P, idx, kw["thr"], kw["H"], COST)
    r2, tr2, _ = strat(P, idx, kw["thr"], kw["H"], 2 * COST)
    bh = {s: P["Close"][s].loc[idx].pct_change().fillna(0) for s in ["SPY", "GLD"]}
    one = pd.Series([1])
    print("# Gold safe-haven after extreme SPY drops (Baur & Lucey 2010; Baur & McDermott 2010)\n")
    print(f"cost per side {COST:.4%} (GLD = big liquid ETF -> 2 bps); decide at SPY close, buy GLD at next open, hold H "
          "days (signal during a trade restarts the clock); cash otherwise.\n")
    print(f"Chosen on TRAIN Sharpe (>= 30 train trades): thr = SPY day <= -{kw['thr']:.1%}, H = {kw['H']} days\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure |"); print("|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {fmt(perf(r.loc[s], tr.loc[s]))} | {ex.loc[s].mean():.0%} |")
    print("\nBuy & hold per segment (ret / CAGR / Sharpe / maxDD):\n")
    print("| segment | SPY | GLD |"); print("|---|---|---|")
    for k, s in seg.items():
        cells = []
        for sym in ["SPY", "GLD"]:
            q = perf(bh[sym].loc[s], one)
            cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    t = seg["test"]
    print(f"\nTest at 2x costs: {fmt(perf(r2.loc[t], tr2.loc[t]))}  (ret | CAGR | Sharpe | maxDD | trades)")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh['SPY'].loc[t]):.2f}")
    print(f"Test corr with GLD daily returns: {r.loc[t].corr(bh['GLD'].loc[t]):.2f}")
    v = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {v['ret'] > 0 and v['sharpe'] > 0.5}")
    print(f"Total trades (all segments): {int(tr.sum())}\n")

    ro, tro, so, go = older(P, kw["thr"], kw["H"], COST)
    po, ps, pg = perf(ro, tro), perf(so, one), perf(go, one)
    print("## Older-data check (rule 7), UNSEEN 2000-08-30..2004-11-17, GC=F gold futures, entry at next gold close\n")
    print("| | ret | CAGR | Sharpe | maxDD | trades |"); print("|---|---|---|---|---|---|")
    print(f"| strategy | {fmt(po)} |"); print(f"| SPY B&H | {fmt(ps)} |"); print(f"| gold B&H | {fmt(pg)} |")

    print("\n## Event study for the chosen settings: GLD open(t+1) -> open(t+1+H) after signal days vs all days\n")
    print("| segment | signals | mean after signal | mean all days | hit rate | t (diff) |"); print("|---|---|---|---|---|---|")
    for k, n, m, a, h, tt in event_study(P, idx, kw["thr"], kw["H"], seg):
        print(f"| {k} | {n} | {m:+.2%} | {a:+.2%} | {h:.0%} | {tt:.2f} |")

    print("\n## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe for record only)\n")
    print("| thr | H | train ret | train CAGR | train Sharpe | train maxDD | train trades | val Sharpe | test Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|")
    for g, rr in rows:
        print(f"| {g['thr']:.1%} | {g['H']} | {fmt(rr['train'])} | {rr['val']['sharpe']:.2f} | {rr['test']['sharpe']:.2f} |")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    cy, cs, cg = yr(r), yr(bh["SPY"]), yr(bh["GLD"])
    print("\n## Calendar-year returns\n"); print("| year | strat | SPY | GLD |"); print("|---|---|---|---|")
    for y in cy.index:
        print(f"| {y} | {cy[y]:+.1%} | {cs[y]:+.1%} | {cg[y]:+.1%} |")
    print("\nNotes: the 2000-08..2004-11 check is truly unseen (not used to choose parameters) but uses futures with a "
          "delayed close entry, so it is approximate. The train segment is in-sample.")


if __name__ == "__main__":
    main()
