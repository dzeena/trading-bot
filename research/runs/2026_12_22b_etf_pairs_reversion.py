"""Research run 2026-12-22 (b). H30: relative-value mean reversion between closely related ETFs, long-only side
(Gatev, Goetzmann & Rouwenhorst 2006, "Pairs Trading: Performance of a Relative-Value Arbitrage Rule").
Pairs (A, B): (IWM, SPY) and (XLK, QQQ).
Signal at close t: z = (log(A/B) - rolling N-day mean) / rolling N-day std.
  z < -k -> hold A (the laggard); z > +k -> hold B (the laggard); else stay as is / cash.
  Exit when z crosses back through the exit level (0, or -0.5 / +0.5 toward 0) or after 10 trading days held.
  If z jumps to the opposite extreme while in a trade, switch to the other leg (new trade).
  After a 10-day time stop, a new entry needs a fresh signal (z must first come back inside +-k).
Decide at the close, trade at the next open (next_open). Costs 2 bps per side (argv[1] overrides).
Grid per pair (chosen on TRAIN Sharpe): N {20, 60} x k {1.5, 2.0} x exit {0, 0.5} = 8.
Combined: two independent sleeves, 50/50 capital, rebalanced monthly (combine_n), on the common date range.
Train (~first 60%, incl. 2008) doubles as the older-data check; it is IN-SAMPLE (params were chosen on it).
Usage: python research/runs/2026_12_22b_etf_pairs_reversion.py [cost_per_side]
"""
import sys, os, importlib.util, itertools, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
g3 = _load("g3", "2026_12_07b_gtaa_3sleeve.py")
run, perf, segments, zeros, next_open, combine_n = base.run, base.perf, base.segments, base.zeros, pv.next_open, g3.combine_n
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
PAIRS = [("IWM", "SPY"), ("XLK", "QQQ")]
GRID = [dict(N=n, k=k, ex=e) for n in [20, 60] for k in [1.5, 2.0] for e in [0.0, 0.5]]
MAXH = 10


def load():
    d = yf.download(["SPY", "QQQ", "IWM", "XLK"], start="1999-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def positions(C, a, b, N, k, ex):
    """Returns array of state after close t: 0 cash, +1 hold a, -1 hold b."""
    lr = np.log(C[a] / C[b])
    z = ((lr - lr.rolling(N).mean()) / lr.rolling(N).std()).values
    st = np.zeros(len(z)); s = 0; held = 0; need_reset = False
    for t in range(len(z)):
        zt = z[t]
        if np.isnan(zt):
            st[t] = 0; continue
        if need_reset and abs(zt) <= k:
            need_reset = False
        if s != 0:
            held += 1
            if s == 1 and zt > k:  s, held = -1, 0          # opposite extreme -> switch
            elif s == -1 and zt < -k: s, held = 1, 0
            elif (s == 1 and zt >= -ex) or (s == -1 and zt <= ex): s = 0
            elif held >= MAXH: s = 0; need_reset = True
        if s == 0 and not need_reset:
            if zt < -k: s, held = 1, 0
            elif zt > k: s, held = -1, 0
        st[t] = s
    return st


def pair_run(P, a, b, kw, cost, idx=None):
    O = P["Open"][[a, b]].dropna(); C = P["Close"][[a, b]].loc[O.index]
    if idx is not None:
        O, C = O.loc[idx], C.loc[idx]
    st = positions(C, a, b, **kw)
    ix = O.index
    on_a, id_a = next_open((st == 1).astype(float), ix, [a, b], a)
    on_b, id_b = next_open((st == -1).astype(float), ix, [a, b], b)
    on_w, id_w = on_a + on_b, id_a + id_b
    # A switch a->b at the same open: overnight leg held old asset, intraday leg new asset -> run() costs both sides.
    r, tr = run(O, C, on_w, id_w, cost)
    expo = (id_w.sum(axis=1) > 0)
    return r, tr, expo


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def main():
    P = load()
    spy = P["Close"]["SPY"]
    out = {}
    print(f"# H30 ETF pairs relative-value reversion (long-only laggard)\n\ncost per side {COST:.4%}; decide at close, "
          f"trade next open; max hold {MAXH} days.\n")
    for a, b in PAIRS:
        O = P["Open"][[a, b]].dropna(); ix = O.index; seg = segments(ix)
        rows = []
        for kw in GRID:
            r, tr, ex = pair_run(P, a, b, kw, COST)
            rows.append((kw, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
        kw, res = max(rows, key=lambda x: x[1]["train"]["sharpe"])
        r, tr, ex = pair_run(P, a, b, kw, COST)
        r2, tr2, _ = pair_run(P, a, b, kw, 2 * COST)
        bh = spy.loc[ix].pct_change().fillna(0)
        out[(a, b)] = dict(kw=kw, r=r, tr=tr, r2=r2)
        print(f"## Pair {a}/{b}  chosen (train Sharpe) {kw}")
        print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val ..{seg['val'][-1]:%Y-%m-%d}, "
              f"test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
        print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure | SPY ret | SPY CAGR | SPY Sharpe | SPY maxDD |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for k, s in seg.items():
            p = perf(r.loc[s], tr.loc[s]); q = perf(bh.loc[s], pd.Series([1]))
            print(f"| {k} | {fmt(p).replace(' | ', ' | ')} | {ex.loc[s].mean():.0%} | {q['ret']:+.1%} | {q['cagr']:+.1%} | "
                  f"{q['sharpe']:.2f} | {q['maxdd']:.1%} |")
        t = seg["test"]; p2 = perf(r2.loc[t], tr2.loc[t])
        print(f"\nTest at 2x costs: {fmt(p2)}  (ret | CAGR | Sharpe | maxDD | trades)")
        print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh.loc[t]):.2f}")
        v = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {v['ret'] > 0 and v['sharpe'] > 0.5}\n")
        print("Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe shown for record only):\n")
        print("| N | k | exit | train ret | train CAGR | train Sharpe | train maxDD | train trades | val Sharpe | test Sharpe |"); print("|---|---|---|---|---|---|---|---|---|---|")
        for g, rr in rows:
            print(f"| {g['N']} | {g['k']} | {g['ex']} | {fmt(rr['train'])} | {rr['val']['sharpe']:.2f} | {rr['test']['sharpe']:.2f} |")
        cy = (1 + r).groupby(r.index.year).prod() - 1; cb = (1 + bh).groupby(bh.index.year).prod() - 1
        print("\nCalendar-year returns (strategy vs SPY):\n")
        print("| year | strat | SPY |"); print("|---|---|---|")
        for y in cy.index:
            print(f"| {y} | {cy[y]:+.1%} | {cb[y]:+.1%} |")
        print()
    # combined 50/50
    common = out[PAIRS[0]]["r"].index.intersection(out[PAIRS[1]]["r"].index)
    seg = segments(common)
    rs = [out[p]["r"].loc[common] for p in PAIRS]; rs2 = [out[p]["r2"].loc[common] for p in PAIRS]
    rc = combine_n(rs, COST); rc2 = combine_n(rs2, 2 * COST)
    trc = sum(out[p]["tr"].loc[common] for p in PAIRS)
    bh = spy.loc[common].pct_change().fillna(0)
    print("## Combined: 50/50 two sleeves (monthly rebalance), common dates")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val ..{seg['val'][-1]:%Y-%m-%d}, "
          f"test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | SPY ret | SPY CAGR | SPY Sharpe | SPY maxDD |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        p = perf(rc.loc[s], trc.loc[s]); q = perf(bh.loc[s], pd.Series([1]))
        print(f"| {k} | {fmt(p)} | {q['ret']:+.1%} | {q['cagr']:+.1%} | {q['sharpe']:.2f} | {q['maxdd']:.1%} |")
    t = seg["test"]
    print(f"\nTest at 2x costs: {fmt(perf(rc2.loc[t], trc.loc[t]))}")
    print(f"Test corr with SPY: {rc.loc[t].corr(bh.loc[t]):.2f}")
    v = perf(rc.loc[seg['val']], trc.loc[seg['val']]); print(f"Validation pass: {v['ret'] > 0 and v['sharpe'] > 0.5}\n")
    cy = (1 + rc).groupby(rc.index.year).prod() - 1; cb = (1 + bh).groupby(bh.index.year).prod() - 1
    print("| year | combined | SPY |"); print("|---|---|---|")
    for y in cy.index:
        print(f"| {y} | {cy[y]:+.1%} | {cb[y]:+.1%} |")
    print("\nNote: the train segment (incl. 2000-02 and 2008) is the older-data check, but it is IN-SAMPLE "
          "(parameters were chosen on it), so it is weaker evidence than a true unseen period.")


if __name__ == "__main__":
    main()
