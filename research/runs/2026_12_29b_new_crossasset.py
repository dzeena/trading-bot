"""Research run 2026-12-29 (b). Month-end FX hedge-rebalancing flows (currency ETFs), long-only.

Effect: foreign investors who own US equities hedge the dollar exposure with forwards and reset the hedge at the
month-end London 4pm (WM/Reuters) fix. If US equities rose relative to foreign equities during the month, the
needed hedge grows, so they SELL dollars into the month-end fix (and US holders of foreign equities buy fewer back):
the dollar tends to weaken in the last days of the month, and vice versa.
Sources:
  - Melvin, M. & Prins, J. (2015), "Equity hedging and exchange rates at the London 4 p.m. fix",
    Journal of Financial Markets 22, 50-72 (equity appreciation over the month predicts currency depreciation
    before the end-of-month fix; direction of hedging trades identified by past equity returns).
  - Context: Krohn, I., Mueller, P. & Whelan, P. (2024), "Foreign exchange fixings and returns around the clock",
    Journal of Finance 79(1), 541-578 (dealer inventory pressure around FX fixes; intraday, not tested here).
Rule (decided at the close K trading days before the month's last trading day L, i.e. at close L-K):
  D = US equity month-to-date return (^GSPC) - foreign equity MTD return in LOCAL currency (average of ^GDAXI,
      ^FTSE, ^N225), both from the previous month's last close.
  D > +thr -> dollar expected to FALL -> hold FXE (euro);  D < -thr -> dollar expected to RISE -> hold UUP;
  otherwise cash (T-bills, ^IRX). Buy at the open of L-K+1; exit at the open of L ("open", before the 11am ET fix)
  or at the close of L ("close"; the exit date is known in advance, so a market-on-close order is realistic).
Grid (12 combos, chosen on TRAIN Sharpe, >= 30 train trades): K {2,3,5} x thr {0, 1%} x exit {open, close}.
Data: Yahoo daily adjusted, from UUP's start 2007-03-01. Costs 5 bps per side (FXE ~$14M/day and UUP ~$60M/day
traded: thinner than SPY); argv[1] overrides. 60/20/20 date split; validation needs ret > 0 and Sharpe > 0.5.
Older-data check (rule 7), UNSEEN 1990-01-02..2007-02-28: PROXY = ICE US Dollar Index DX-Y.NYB (close only):
long UUP ~ +DXY daily return, long FXE ~ -DXY daily return (no interest carry), entry at the close of L-K+1
(one day late), exit at the close of L in both exit variants (no opens in the proxy); approximate.
Usage: python research/runs/2026_12_29b_new_crossasset.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0005
GRID = [dict(K=k, thr=t, ex=e) for k in [2, 3, 5] for t in [0.0, 0.01] for e in ["open", "close"]]
A = ["FXE", "UUP"]
FOR = ["^GDAXI", "^FTSE", "^N225"]


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def load():
    d = yf.download(A + ["SPY", "^GSPC", "^IRX", "DX-Y.NYB"] + FOR, start="1989-06-01",
                    auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def mtd_diff(P, idx):
    """D[t] = US MTD - mean foreign local MTD, measured at close t (foreign closes forward-filled)."""
    full = P["Close"][["^GSPC"] + FOR].ffill().reindex(idx).ffill()
    month = pd.Series(idx.to_period("M"), index=idx)
    # previous month's last close
    me = full.groupby(month.values).tail(1)
    me.index = me.index.to_period("M") + 1
    ref = pd.DataFrame(me.reindex(month.values).values, index=idx, columns=full.columns)
    m = full / ref - 1
    return m["^GSPC"] - m[FOR].mean(axis=1)


def month_pos(idx):
    """k[t] = number of trading days until the month's last trading day (0 on the last day)."""
    month = pd.Series(idx.to_period("M"), index=idx)
    k = month.groupby(month.values).cumcount(ascending=False).values.copy()
    if (idx[-1] + pd.offsets.BDay(1)).month == idx[-1].month:   # data ends mid-month: month end unknown yet
        k[month.values == month.values[-1]] = -1
    return k


def weights(P, idx, K, thr, ex, D=None):
    D = mtd_diff(P, idx) if D is None else D
    k = month_pos(idx); n = len(idx)
    on = pd.DataFrame(0.0, index=idx, columns=A); iw = on.copy(); sig = pd.Series(0, index=idx)
    for t in range(n):
        if k[t] != K or t + K >= n:
            continue
        d = D.iloc[t]
        if np.isnan(d) or abs(d) <= thr:
            continue
        a = "FXE" if d > 0 else "UUP"; sig.iloc[t] = 1 if d > 0 else -1
        L = t + K
        last_id = L if ex == "close" else L - 1
        iw.iloc[t + 1:last_id + 1, A.index(a)] = 1.0
        on.iloc[t + 2:L + 1, A.index(a)] = 1.0
    return on, iw, sig


def rf_daily(P, idx):
    return (P["Close"]["^IRX"].reindex(idx).ffill() / 100 / 252).fillna(0)


def strat(P, idx, K, thr, ex, cost, D=None):
    on, iw, sig = weights(P, idx, K, thr, ex, D)
    O = P["Open"][A].loc[idx]; C = P["Close"][A].loc[idx]
    r, tr = run(O, C, on, iw, cost)
    expo = (on.sum(1) + iw.sum(1)) / 2
    return r + (1 - expo) * rf_daily(P, idx), tr, expo, sig


def older(P, K, thr, ex, cost):
    g = P["Close"]["DX-Y.NYB"].loc["1990-01-02":"2007-02-28"].dropna()
    idx = g.index; D = mtd_diff(P, idx); k = month_pos(idx); n = len(idx)
    gr = g.pct_change().fillna(0); w = pd.Series(0.0, index=idx); sig = pd.Series(0, index=idx)
    for t in range(n):
        if k[t] != K or t + K >= n or np.isnan(D.iloc[t]) or abs(D.iloc[t]) <= thr:
            continue
        s = -1.0 if D.iloc[t] > 0 else 1.0; sig.iloc[t] = int(-s)
        L = t + K
        w.iloc[t + 2:L + 1] = s          # exit at close L in both variants (a close-only proxy has no open)       # bought at close t+1 -> earns from t+2 through the exit close
    expo = w.abs(); rf = rf_daily(P, idx)
    r = w * gr + (1 - expo) * rf - w.diff().abs().fillna(w.abs()) * cost
    tr = ((expo > 0) & (expo.shift(1).fillna(0) == 0)).astype(int)
    spx = P["Close"]["^GSPC"].reindex(idx).ffill().pct_change().fillna(0)
    return r, tr, spx, expo, sig, gr


def window_ret(P, idx, K, ex, sym):
    """Return of `sym` from open L-K+1 to the exit, indexed by the signal date (close L-K)."""
    k = month_pos(idx); o = P["Open"][sym].reindex(idx); c = P["Close"][sym].reindex(idx); out = {}
    for t in range(len(idx)):
        if k[t] == K and t + K < len(idx):
            L = t + K
            out[idx[t]] = (c.iloc[L] if ex == "close" else o.iloc[L]) / o.iloc[t + 1] - 1
    return pd.Series(out)


def main():
    P = load()
    idx = P["Open"][A].dropna().index
    idx = idx[idx >= "2007-03-01"]; seg = segments(idx)
    D = mtd_diff(P, idx); one = pd.Series([1])
    rows = []
    for kw in GRID:
        r, tr, _, _ = strat(P, idx, kw["K"], kw["thr"], kw["ex"], COST, D)
        rows.append((kw, {s: perf(r.loc[ix], tr.loc[ix]) for s, ix in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    kw, res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    K, thr, ex = kw["K"], kw["thr"], kw["ex"]
    r, tr, expo, sig = strat(P, idx, K, thr, ex, COST, D)
    r2, tr2, _, _ = strat(P, idx, K, thr, ex, 2 * COST, D)
    bh = {s: P["Close"][s].loc[idx].pct_change().fillna(0) for s in ["SPY", "UUP", "FXE"]}
    rf = rf_daily(P, idx)
    xs = lambda x, f: x.sub(f).mean() / x.std() * np.sqrt(252)

    print("# H-29b Month-end FX hedge-rebalancing flows (Melvin & Prins 2015, J. Financial Markets 22)\n")
    print(f"cost per side {COST:.4%} (thinner ETFs: 5 bps). Signal at close L-K: D = S&P 500 MTD - avg(DAX, FTSE, "
          "Nikkei) local MTD; D > thr -> FXE, D < -thr -> UUP; buy at open L-K+1; exit at open of the last day L "
          "(\"open\") or its close (\"close\"); cash earns T-bills (^IRX).\n")
    print(f"Chosen on TRAIN Sharpe (>= 30 train trades): K = {K}, thr = {thr:.0%}, exit = {ex}\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure | Sharpe above T-bills | SPY above T-bills |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s, ix in seg.items():
        print(f"| {s} | {fmt(perf(r.loc[ix], tr.loc[ix]))} | {expo.loc[ix].mean():.0%} | {xs(r.loc[ix], rf.loc[ix]):.2f} "
              f"| {xs(bh['SPY'].loc[ix], rf.loc[ix]):.2f} |")
    print("\nBuy & hold per segment (ret / CAGR / Sharpe / maxDD):\n")
    print("| segment | SPY | UUP | FXE |"); print("|---|---|---|---|")
    for s, ix in seg.items():
        cells = []
        for sym in ["SPY", "UUP", "FXE"]:
            q = perf(bh[sym].loc[ix], one)
            cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}")
        print(f"| {s} | " + " | ".join(cells) + " |")
    t = seg["test"]
    print(f"\nTest at 2x costs: {fmt(perf(r2.loc[t], tr2.loc[t]))}  (ret | CAGR | Sharpe | maxDD | trades); "
          f"above T-bills {xs(r2.loc[t], rf.loc[t]):.2f}")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh['SPY'].loc[t]):.2f}")
    vv = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {vv['ret'] > 0 and vv['sharpe'] > 0.5}")
    print(f"Total trades (all segments): {int(tr.sum())}; FXE signals {int((sig > 0).sum())}, UUP signals {int((sig < 0).sum())}\n")

    print("## Event study: dollar move in the window vs the signal (chosen K / exit)\n")
    print("Window return of UUP (open L-K+1 -> exit). Prediction: negative after D > 0, positive after D < 0. "
          "'signed' = UUP window return x (-sign D), i.e. the trade's gross return proxy. One window per month, "
          "so t-stats are honest (no overlap).\n")
    print("| segment | months | mean UUP if D>0 | mean UUP if D<0 | signed mean | hit rate | t (signed) | corr(D, UUP win) |")
    print("|---|---|---|---|---|---|---|---|")
    wu = window_ret(P, idx, K, ex, "UUP"); dd = D.reindex(wu.index)
    def ev(w, d):
        sg = (-np.sign(d) * w).dropna(); n = len(sg)
        return (n, w[d > 0].mean(), w[d < 0].mean(), sg.mean(), (sg > 0).mean(),
                sg.mean() / sg.std() * np.sqrt(n), w.corr(d))
    for s, ix in seg.items():
        m = wu.index.isin(ix); e = ev(wu[m], dd[m])
        print(f"| {s} | {e[0]} | {e[1]:+.2%} | {e[2]:+.2%} | {e[3]:+.3%} | {e[4]:.0%} | {e[5]:.2f} | {e[6]:.2f} |")
    g = P["Close"]["DX-Y.NYB"].loc["1990-01-02":"2007-02-28"].dropna(); gi = g.index; kk = month_pos(gi)
    Do = mtd_diff(P, gi); wo = {}
    for i in range(len(gi)):
        if kk[i] == K and i + K < len(gi):
            L = i + K; wo[gi[i]] = g.iloc[L] / g.iloc[i + 1] - 1
    wo = pd.Series(wo); e = ev(wo, Do.reindex(wo.index))
    print(f"| older 1990-2007 (DXY close L-K+1 -> close L) | {e[0]} | {e[1]:+.2%} | {e[2]:+.2%} | {e[3]:+.3%} | "
          f"{e[4]:.0%} | {e[5]:.2f} | {e[6]:.2f} |")

    print("\n## Older-data check (rule 7), UNSEEN 1990-01-02..2007-02-28, PROXY DX-Y.NYB, entry one day late\n")
    print("| | ret | CAGR | Sharpe | maxDD | trades | exposure | Sharpe above T-bills |"); print("|---|---|---|---|---|---|---|---|")
    ro, tro, so, eo, sgo, go = older(P, K, thr, ex, COST)
    ro2, tro2, *_ = older(P, K, thr, ex, 2 * COST)
    rfo = rf_daily(P, ro.index)
    print(f"| strategy (chosen) | {fmt(perf(ro, tro))} | {eo.mean():.0%} | {xs(ro, rfo):.2f} |")
    print(f"| strategy at 2x costs | {fmt(perf(ro2, tro2))} | | {xs(ro2, rfo):.2f} |")
    print(f"| S&P 500 price B&H | {fmt(perf(so, one))} | | {xs(so, rfo):.2f} |")
    print(f"| DXY B&H | {fmt(perf(go, one))} | | |")
    print(f"\nOlder corr with S&P 500 daily returns: {ro.corr(so):.2f}")

    print("\n## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val ret / Sharpe; test Sharpe for record only)\n")
    print("| K | thr | exit | train ret | train CAGR | train Sharpe | train maxDD | train trades | val ret | val Sharpe | test Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for gk, rr in rows:
        print(f"| {gk['K']} | {gk['thr']:.0%} | {gk['ex']} | {fmt(rr['train'])} | {rr['val']['ret']:+.1%} | "
              f"{rr['val']['sharpe']:.2f} | {rr['test']['sharpe']:.2f} |")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    cy, cs, cu = yr(r), yr(bh["SPY"]), yr(bh["UUP"])
    print("\n## Calendar-year returns\n"); print("| year | strat | SPY | UUP |"); print("|---|---|---|---|")
    for y in cy.index:
        print(f"| {y} | {cy[y]:+.1%} | {cs[y]:+.1%} | {cu[y]:+.1%} |")
    print("\nNotes: cash earns T-bills, so raw Sharpe of this mostly-cash rule is inflated; the 'above T-bills' "
          "column is the honest one. The 1990-2007 check is unseen but uses the dollar index (close only, no "
          "interest carry, one-day-late entry), so it is approximate. The train segment is in-sample.")


if __name__ == "__main__":
    main()
