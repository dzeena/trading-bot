"""Research run 2026-12-26 (a). Month-end rebalancing flows (stock/bond), long-only ETF version.

Source: Harvey, C., Mazzoleni, M. & Melone, A. (2025), "The Unintended Consequences of Rebalancing",
NBER w33554 (60/40 funds that are overweight stocks sell stocks and buy bonds near month end: equities
underperform by ~17 bp over the next day, bonds gain a little; strongest at month end; 1997-2023).
Rule (decided at the close K trading days before the month's last trading day):
  D = SPY month-to-date return - TLT month-to-date return (from last month's final close).
  D > +thr -> funds are overweight stocks -> they buy bonds: hold TLT;
  D < -thr -> funds are underweight stocks -> they buy stocks: hold SPY;
  otherwise cash. Buy at the next open; exit at the close of the month's last day (X=0) or of the next month's
  first trading day (X=1).
Grid: K in {1,2,3,5} x thr in {0, 2%, 4%} x X in {0,1} = 24 combos, chosen on TRAIN Sharpe (>= 30 train trades).
Costs 2 bps per side (SPY/TLT are very liquid); argv[1] overrides. 60/20/20 split; validation needs ret > 0 and
Sharpe > 0.5; test reported once. Older-data check (rule 7): unseen 1993-02 .. 2002-07 with SPY and Vanguard
Long-Term Treasury fund VUSTX (closes only), entry at the next CLOSE, so approximate.
Usage: python research/runs/2026_12_26a_rebalancing_flows.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
GRID = [dict(K=k, thr=t, X=x) for k in [1, 2, 3, 5] for t in [0.0, 0.02, 0.04] for x in [0, 1]]
A = ["SPY", "TLT"]


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def targets(close, K, thr, X):
    """Daily target (decided at close t, held during t+1): 'SPY', 'TLT' or None, plus signal log."""
    idx = close.index
    month = pd.Series(idx.to_period("M"), index=idx)
    last_of_month = month != month.shift(-1)
    pos_in_month_from_end = month.groupby(month.values).cumcount(ascending=False)  # 0 = last day of month
    prev_close = close.groupby(month.values).transform("first").copy()
    # month-to-date from the previous month's final close
    prev_final = close[last_of_month].shift(1)
    base_px = prev_final.reindex(idx).bfill()
    base_px = close.where(last_of_month).shift(1).ffill()
    mtd = close / base_px - 1
    D = mtd["SPY"] - mtd["TLT"]
    tgt = pd.Series([None] * len(idx), index=idx, dtype=object)
    sigs = []
    i = 0
    n = len(idx)
    while i < n:
        if pos_in_month_from_end.iloc[i] == K and not np.isnan(D.iloc[i]):
            d = D.iloc[i]
            a = "TLT" if d > thr else ("SPY" if d < -thr else None)
            if a:
                # hold from open i+1 through close of (last day + X); decided-at index runs i .. end-1
                end = i + K + X
                for j in range(i, min(end, n - 1) + 0):
                    tgt.iloc[j] = a
                sigs.append((idx[i], a, d))
            i += K + X + 1 if a else 1
            continue
        i += 1
    return tgt, sigs


def weights(tgt, idx):
    iw = pd.DataFrame(0.0, index=idx, columns=A)
    for a in A:
        iw[a] = (tgt == a).astype(float).shift(1).fillna(0).values
    on = iw.shift(1).fillna(0)
    return on, iw


def strat(P, idx, K, thr, X, cost):
    C = P["Close"][A].loc[idx]; O = P["Open"][A].loc[idx]
    tgt, sigs = targets(C, K, thr, X)
    on, iw = weights(tgt, idx)
    r, tr = run(O, C, on, iw, cost)
    return r, tr, iw.sum(1), sigs


def side_stats(P, idx, K, thr, X, seg):
    """Mean per-trade return of each side vs the same asset's average return over equal-length windows."""
    C = P["Close"][A].loc[idx]; O = P["Open"][A].loc[idx]
    tgt, sigs = targets(C, K, thr, X)
    out = []
    pos = {d: i for i, d in enumerate(idx)}
    for k, s in seg.items():
        for a in A:
            rets = []
            for d, side, _ in sigs:
                if side != a or d not in s:
                    continue
                i = pos[d]; j = min(i + K + X, len(idx) - 1)
                if i + 1 >= len(idx):
                    continue
                rets.append(C[a].iloc[j] / O[a].iloc[i + 1] - 1)
            H = K + X
            allw = (C[a].shift(-H + 1) / O[a] - 1).loc[s].dropna()   # open(t) -> close(t+H-1), all days
            if len(rets) > 1:
                e = np.array(rets); t = (e.mean() - allw.mean()) / (e.std(ddof=1) / np.sqrt(len(e)))
                out.append((k, a, len(e), e.mean(), allw.mean(), (e > 0).mean(), t))
    return out


def older(K, thr, X, cost):
    d = yf.download(["SPY", "VUSTX"], start="1993-02-01", end="2002-07-31", auto_adjust=True, progress=False,
                    threads=False)["Close"].dropna()
    d.columns = ["SPY" if c == "SPY" else "TLT" for c in d.columns]
    d = d[A]
    tgt, sigs = targets(d, K, thr, X)
    # decided at close t, bought at close t+1 (fund trades at NAV) -> earns returns from day t+2
    w = pd.DataFrame({a: (tgt == a).astype(float).shift(2).fillna(0) for a in A})
    r = (w * d.pct_change().fillna(0)).sum(1) - w.diff().abs().sum(1).fillna(0) * cost
    tr = ((w.sum(1) > 0) & (w.sum(1).shift(1).fillna(0) == 0)).astype(int)
    return r, tr, d["SPY"].pct_change().fillna(0), d["TLT"].pct_change().fillna(0), len(sigs)


def main():
    raw = yf.download(A, start="2002-07-01", auto_adjust=True, progress=False, threads=False)
    P = {f: raw[f] for f in ["Open", "Close"]}
    idx = P["Close"][A].dropna().index
    today = pd.Timestamp.now().normalize()
    idx = idx[idx < today]
    seg = segments(idx)
    rows = []
    for kw in GRID:
        r, tr, _, _ = strat(P, idx, **kw, cost=COST)
        rows.append((kw, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    kw, res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    r, tr, ex, sigs = strat(P, idx, **kw, cost=COST)
    r2, tr2, _, _ = strat(P, idx, **kw, cost=2 * COST)
    bh = {s: P["Close"][s].loc[idx].pct_change().fillna(0) for s in A}
    one = pd.Series([1])
    print("# Month-end stock/bond rebalancing flows (Harvey, Mazzoleni & Melone 2025, NBER w33554)\n")
    print(f"cost per side {COST:.4%}. Chosen on TRAIN Sharpe: K={kw['K']} days before month end, "
          f"thr={kw['thr']:.0%}, exit X={kw['X']} (0 = month's last close, 1 = next month's first close)\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | ret | CAGR | Sharpe | maxDD | trades | exposure |"); print("|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {fmt(perf(r.loc[s], tr.loc[s]))} | {ex.loc[s].mean():.0%} |")
    print("\nBuy & hold (ret / CAGR / Sharpe / maxDD):\n"); print("| segment | SPY | TLT |"); print("|---|---|---|")
    for k, s in seg.items():
        cells = []
        for sym in A:
            q = perf(bh[sym].loc[s], one); cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    t = seg["test"]
    print(f"\nTest at 2x costs: {fmt(perf(r2.loc[t], tr2.loc[t]))}")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh['SPY'].loc[t]):.2f}")
    v = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {v['ret'] > 0 and v['sharpe'] > 0.5}")
    print(f"Signals: {len(sigs)} (TLT {sum(1 for s in sigs if s[1]=='TLT')}, SPY {sum(1 for s in sigs if s[1]=='SPY')})\n")

    print("## Per-side event check (trade return vs same-length windows on all days)\n")
    print("| segment | side | n | mean trade | mean all windows | hit | t |"); print("|---|---|---|---|---|---|---|")
    for k, a, n, m, al, h, tt in side_stats(P, idx, kw["K"], kw["thr"], kw["X"], seg):
        print(f"| {k} | {a} | {n} | {m:+.2%} | {al:+.2%} | {h:.0%} | {tt:.2f} |")

    ro, tro, so, bo, ns = older(kw["K"], kw["thr"], kw["X"], COST)
    print("\n## Older-data check (unseen 1993-02..2002-07; SPY + VUSTX as TLT stand-in; entry at next close)\n")
    print("| | ret | CAGR | Sharpe | maxDD | trades |"); print("|---|---|---|---|---|---|")
    print(f"| strategy | {fmt(perf(ro, tro))} |"); print(f"| SPY B&H | {fmt(perf(so, one))} |")
    print(f"| VUSTX B&H | {fmt(perf(bo, one))} |"); print(f"signals: {ns}")

    print("\n## Full grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe, record only)\n")
    print("| K | thr | X | train ret | CAGR | Sharpe | maxDD | trades | val Sharpe | test Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for g, rr in rows:
        print(f"| {g['K']} | {g['thr']:.0%} | {g['X']} | {fmt(rr['train'])} | {rr['val']['sharpe']:.2f} | {rr['test']['sharpe']:.2f} |")


if __name__ == "__main__":
    main()
