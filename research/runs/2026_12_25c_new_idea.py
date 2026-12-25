"""Research run 2026-12-25 (c). H-new: CURRENCY TIME-SERIES MOMENTUM with currency ETFs (long-only).

Effect: a currency's own past return (1-12 months) predicts its next-period return (time-series momentum / trend),
and past-winner currencies beat past losers. Documented in FX futures and forwards, little related to carry.
Sources:
  - Moskowitz, T.J., Ooi, Y.H. & Pedersen, L.H. (2012), "Time series momentum", Journal of Financial Economics
    104(2), 228-250 (58 futures incl. currencies; 1-12 month returns persist).
  - Menkhoff, L., Sarno, L., Schmeling, M. & Schrimpf, A. (2012), "Currency momentum strategies", Journal of
    Financial Economics 106(3), 660-684 (winner-minus-loser currencies up to ~10% p.a.; partly eaten by costs).
Rule (long-only, cash otherwise): every H trading days, at the close, compute each ETF's L-day return
(close t / close t-L - 1) for FXE, FXY, FXA, FXB, FXC, FXF (EUR, JPY, AUD, GBP, CAD, CHF vs USD) and UUP (USD vs
basket, so the dollar side can be held long-only). Hold equal weights in the ETFs with a positive L-day return
(1/k each, fully invested; cash if none), traded at the next open, held until the next rebalance.
Grid (choose on TRAIN Sharpe, >= 30 train trades): L in {21, 63, 126, 252} x H in {5, 10, 21} = 12 combos.
Data: Yahoo daily adjusted, common start 2007-03-01 (UUP). Costs 5 bps per side (currency ETFs are thin: FXA/FXC/
FXB trade ~$1-3M a day); argv[1] overrides. 60/20/20 date split; validation must have return > 0 and Sharpe > 0.5;
test reported once.
Older-data check (rule 7): truly UNSEEN 2004-01-02..2007-02-28 using Yahoo SPOT FX (EURUSD=X, JPY=X inverted,
GBPUSD=X, CAD=X inverted, CHF=X inverted, AUDUSD=X from 2006-05) and the ICE dollar index DX-Y.NYB for UUP. Spot has
no interest carry and no usable open, so there: decide at close t, enter at close t+1 (close-to-close), 5 bps/side.
Approximate.
Usage: python research/runs/2026_12_25c_new_idea.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
run, perf, segments, next_open = base.run, base.perf, base.segments, pv.next_open   # next_open: single-asset helper
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0005
GRID = [dict(L=l, H=h) for l in [21, 63, 126, 252] for h in [5, 10, 21]]
ASSETS = ["FXE", "FXY", "FXA", "FXB", "FXC", "FXF", "UUP"]
SPOT = {"FXE": ("EURUSD=X", 1), "FXY": ("JPY=X", -1), "FXA": ("AUDUSD=X", 1), "FXB": ("GBPUSD=X", 1),
        "FXC": ("CAD=X", -1), "FXF": ("CHF=X", -1), "UUP": ("DX-Y.NYB", 1)}


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def load():
    tick = ASSETS + ["SPY"] + [v[0] for v in SPOT.values()]
    d = yf.download(tick, start="2002-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def target(C, L, H):
    """W[t] = weights wanted after the close of day t (changed only on rebalance days, every H days)."""
    mom = C / C.shift(L) - 1
    W = pd.DataFrame(np.nan, index=C.index, columns=C.columns)
    for i in range(L, len(C), H):
        pos = (mom.iloc[i] > 0).astype(float)
        k = pos.sum()
        W.iloc[i] = pos / k if k > 0 else 0.0
    return W.ffill().fillna(0.0)


def strat(P, idx, L, H, cost):
    O = P["Open"][ASSETS].loc[idx]; C = P["Close"][ASSETS].loc[idx]
    W = target(C, L, H)
    iw = W.shift(1).fillna(0.0)      # decided at close t -> held from open t+1 (same as next_open, multi-asset)
    on = iw.shift(1).fillna(0.0)
    r, tr = run(O, C, on, iw, cost)
    return r, tr, (iw.sum(1) > 0).astype(float), iw


def older(P, L, H, cost):
    C = pd.DataFrame({a: P["Close"][s].loc["2003-01-01":"2007-02-28"] ** sgn for a, (s, sgn) in SPOT.items()})
    C = C.dropna(how="all").ffill()
    W = target(C, L, H)
    w = W.shift(2).fillna(0.0)       # decided close t, bought close t+1 -> earns from day t+2
    rr = C.pct_change().fillna(0.0)
    r = (w * rr).sum(1) - w.diff().abs().sum(1).fillna(0) * cost
    tr = ((w > 0) & (w.shift(1).fillna(0) == 0)).sum(1)
    k = slice("2004-01-02", "2007-02-28")
    spy = P["Close"]["SPY"].reindex(C.index).ffill().pct_change().fillna(0)
    return r.loc[k], tr.loc[k], spy.loc[k]


def main():
    P = load()
    idx = P["Open"][ASSETS].dropna().index; seg = segments(idx)
    rows = []
    for kw in GRID:
        r, tr, _, _ = strat(P, idx, kw["L"], kw["H"], COST)
        rows.append((kw, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    kw, res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    r, tr, ex, iw = strat(P, idx, kw["L"], kw["H"], COST)
    r2, tr2, _, _ = strat(P, idx, kw["L"], kw["H"], 2 * COST)
    spy = P["Close"]["SPY"].loc[idx].pct_change().fillna(0)
    basket = P["Close"][ASSETS].loc[idx].pct_change().fillna(0)[ASSETS[:6]].mean(1)   # equal-wt foreign FX, daily rebal
    one = pd.Series([1])
    print("# Currency time-series momentum, long-only currency ETFs (Moskowitz, Ooi & Pedersen 2012; "
          "Menkhoff, Sarno, Schmeling & Schrimpf 2012)\n")
    print(f"Universe {', '.join(ASSETS)}; cost per side {COST:.4%} (thin currency ETFs -> 5 bps). Every H days at the "
          "close, hold equal weights in ETFs whose L-day return > 0 (cash if none), traded at the next open.\n")
    print(f"Chosen on TRAIN Sharpe (>= 30 train trades): L = {kw['L']} days, H = {kw['H']} days\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | invested |"); print("|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {fmt(perf(r.loc[s], tr.loc[s]))} | {ex.loc[s].mean():.0%} |")
    print("\nBuy & hold per segment (ret / CAGR / Sharpe / maxDD):\n")
    print("| segment | SPY | equal-wt 6 foreign-currency ETFs | UUP |"); print("|---|---|---|---|")
    uup = P["Close"]["UUP"].loc[idx].pct_change().fillna(0)
    for k, s in seg.items():
        cells = []
        for x in [spy, basket, uup]:
            q = perf(x.loc[s], one)
            cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    t = seg["test"]
    print(f"\nTest at 2x costs: {fmt(perf(r2.loc[t], tr2.loc[t]))}  (ret | CAGR | Sharpe | maxDD | trades)")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(spy.loc[t]):.2f}")
    print(f"Test average weight per ETF: " + ", ".join(f"{a} {iw[a].loc[t].mean():.0%}" for a in ASSETS))
    v = res["val"]; print(f"\nValidation pass (ret>0 & Sharpe>0.5): {v['ret'] > 0 and v['sharpe'] > 0.5}")
    print(f"Total trades (all segments): {int(tr.sum())}\n")

    ro, tro, so = older(P, kw["L"], kw["H"], COST)
    po, ps = perf(ro, tro), perf(so, one)
    print("## Older-data check (rule 7), UNSEEN 2004-01-02..2007-02-28, spot FX + DXY, close-to-close, entry at "
          "close t+1, no interest carry\n")
    print("| | ret | CAGR | Sharpe | maxDD | trades |"); print("|---|---|---|---|---|---|")
    print(f"| strategy | {fmt(po)} |"); print(f"| SPY B&H | {fmt(ps)} |")

    print("\n## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe for record only)\n")
    print("| L | H | train ret | train CAGR | train Sharpe | train maxDD | train trades | val ret | val Sharpe | test Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for g, rr in rows:
        print(f"| {g['L']} | {g['H']} | {fmt(rr['train'])} | {rr['val']['ret']:+.1%} | {rr['val']['sharpe']:.2f} | "
              f"{rr['test']['sharpe']:.2f} |")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    cy, cs, cb = yr(r), yr(spy), yr(basket)
    print("\n## Calendar-year returns\n"); print("| year | strat | SPY | FX basket |"); print("|---|---|---|---|")
    for y in cy.index:
        print(f"| {y} | {cy[y]:+.1%} | {cs[y]:+.1%} | {cb[y]:+.1%} |")
    print("\nNotes: the train segment is in-sample. The 2004-01..2007-02 check is unseen (not used to choose "
          "parameters) but uses spot rates without interest and a delayed close entry, so it is approximate.")


if __name__ == "__main__":
    main()
