"""Research run 2026-12-17 (c): H28 52-week-high effect across ~20 ETFs (George & Hwang 2004).
Evidence: George & Hwang (2004, J. Finance) find nearness to the 52-week high predicts returns better than past
return; later work reports the effect in industries/country indices. Yesterday's return-ranked rotation on the same
universe (H23, 2026_12_16d) was REJECTED; this ranks by nearness to the high instead.

Universe (rank set): XLB XLE XLF XLI XLK XLP XLU XLV XLY (sectors), EFA EEM EWJ EWG EWU EWC EWA (countries),
IEF TLT GLD VNQ. SHY = cash slot. SPY = benchmark only.
Data: Yahoo daily OHLC, auto-adjusted, from the latest common start of all tickers (GLD, 2004-11).
Rules: at each decision CLOSE (month-end, or last trading day of each week = Friday close), compute
   nearness = Close / max(Close over the past 252 trading days, incl. today).
 Rank descending, take the top N, equal weight 1/N, held from the NEXT OPEN until the next decision (traded at the
 following open). Threshold "on": a selected ETF is held only if its nearness >= 0.95; otherwise its slot sits in SHY.
Grid (8): rebalance {monthly, weekly} x N {2, 3} x threshold {off, on}.
Evaluation starts the day after the first month-end with >= 252 days of history (same for all combos).
Costs: 2 bps per side on every weight change (engine from 2026_12_05_etf_effects.py). 60/20/20 split by date;
params chosen on TRAIN Sharpe only; validation must have return > 0 and Sharpe > 0.5; test reported once.
Trades = new entries (asset weight going from 0 to >0).
Benchmarks: SPY buy & hold; equal weight all 20 ETFs, rebalanced monthly (same engine and costs).
Usage: python research/runs/2026_12_17c_52wk_high_etfs.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments

COST = 0.0002
THR = 0.95
UNIV = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY",
        "EFA", "EEM", "EWJ", "EWG", "EWU", "EWC", "EWA", "IEF", "TLT", "GLD", "VNQ"]
ALL = UNIV + ["SHY", "SPY"]


def load():
    d = yf.download(ALL, start="2000-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def decision_days(idx, freq):
    s = pd.Series(idx, index=idx)
    key = idx.to_period("M") if freq == "monthly" else idx.to_period("W-FRI")
    d = s.groupby(key).max().values
    # drop the partial current period (its last bar is not a real period end)
    last = pd.Timestamp(d[-1])
    if freq == "monthly" and last.to_period("M") == pd.Timestamp.today().to_period("M"):
        d = d[:-1]
    if freq == "weekly" and last.to_period("W-FRI") == pd.Timestamp.today().to_period("W-FRI") \
            and pd.Timestamp.today().weekday() < 4:
        d = d[:-1]
    return pd.DatetimeIndex(d)


def high52(P, idx, assets, freq, N, thr):
    C = P["Close"][UNIV].reindex(idx)
    near = C / C.rolling(252, min_periods=252).max()
    tgt = pd.DataFrame(np.nan, index=idx, columns=assets)
    for d in decision_days(idx, freq):
        r = near.loc[d].dropna()
        if len(r) < len(UNIV):
            continue
        w = pd.Series(0.0, index=assets)
        for a in r.sort_values(ascending=False).index[:N]:
            if thr and not (r[a] >= THR):
                w["SHY"] += 1.0 / N
            else:
                w[a] += 1.0 / N
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)       # decided at close, held from next open
    return iw.shift(1).fillna(0), iw


def eqw(idx, assets):
    tgt = pd.DataFrame(np.nan, index=idx, columns=assets)
    for d in decision_days(idx, "monthly"):
        tgt.loc[d, UNIV] = 1.0 / len(UNIV); tgt.loc[d, "SHY"] = 0.0
    iw = tgt.ffill().shift(1).fillna(0)
    return iw.shift(1).fillna(0), iw


if __name__ == "__main__":
    P = load()
    assets = UNIV + ["SHY"]
    starts = {a: P["Close"][a].first_valid_index() for a in ALL}
    common = max(starts[a] for a in assets)
    O0 = P["Open"][assets].loc[common:].dropna(); C0 = P["Close"][assets].loc[O0.index]
    full = O0.index
    me = decision_days(full, "monthly")
    first_dec = me[me >= full[251]][0]          # first month-end with 252 days of history
    idx = full[full > first_dec]
    O, C = O0.loc[idx], C0.loc[idx]
    seg = segments(idx)
    spy = P["Close"]["SPY"].reindex(full).pct_change().loc[idx].fillna(0)
    one = pd.Series([1])

    grid = [dict(freq=f, N=n, thr=t) for f in ["monthly", "weekly"] for n in [2, 3] for t in [False, True]]
    rows = []
    for kw in grid:
        on, iw = high52(P, full, assets, **kw)
        r, tr = run(O, C, on.loc[idx], iw.loc[idx], COST)
        rows.append((kw, r, tr, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    kw, r, tr, res = max(rows, key=lambda x: x[3]["train"]["sharpe"])
    passed = res["val"]["ret"] > 0 and res["val"]["sharpe"] > 0.5
    on, iw = high52(P, full, assets, **kw)
    r2, tr2 = run(O, C, on.loc[idx], iw.loc[idx], 2 * COST)
    bh = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    eon, eiw = eqw(full, assets)
    re, tre = run(O, C, eon.loc[idx], eiw.loc[idx], COST)
    ew = {k: perf(re.loc[s], tre.loc[s]) for k, s in seg.items()}

    print("# H28 52-week-high effect across 20 ETFs (2026-12-17c)\n")
    print(f"Universe ({len(UNIV)}): {' '.join(UNIV)}; cash slot SHY; benchmark SPY. Cost {COST:.2%} per side. "
          f"Nearness = close / 252-day max close; threshold {THR}.")
    print(f"Ticker first dates: " + ", ".join(f"{a} {starts[a]:%Y-%m}" for a in ALL))
    print(f"Common data start {common:%Y-%m-%d}")
    print(f"Evaluation from {idx[0]:%Y-%m-%d} (first decision {first_dec:%Y-%m-%d}) to {idx[-1]:%Y-%m-%d}")
    print(f"Segments: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, "
          f"val {seg['val'][0]:%Y-%m-%d}..{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("## Train grid (all 8 combos)\n")
    print("| rebalance | N | >=0.95 filter | train ret | CAGR | Sharpe | maxDD | trades |")
    print("|---|---|---|---|---|---|---|---|")
    for k, _, _, rs in rows:
        p = rs["train"]
        print(f"| {k['freq']} | {k['N']} | {'on' if k['thr'] else 'off'} | {p['ret']:+.1%} | {p['cagr']:+.1%} | "
              f"{p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']} |")
    print(f"\n## Chosen (best train Sharpe): {kw}  -> validation {'PASS' if passed else 'FAIL'}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | SPY ret | SPY CAGR | SPY Sharpe | SPY maxDD |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for k in seg:
        p, b = res[k], bh[k]
        print(f"| {k} | {p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']} | "
              f"{b['ret']:+.1%} | {b['cagr']:+.1%} | {b['sharpe']:.2f} | {b['maxdd']:.1%} |")
    print("\n### Equal-weight all 20 (monthly rebalance, same costs)\n")
    print("| segment | ret | CAGR | Sharpe | maxDD |"); print("|---|---|---|---|---|")
    for k in seg:
        p = ew[k]
        print(f"| {k} | {p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} |")
    t2 = perf(r2.loc[seg["test"]], tr2.loc[seg["test"]])
    print(f"\nTest at doubled costs (4 bps/side): ret {t2['ret']:+.1%}, CAGR {t2['cagr']:+.1%}, Sharpe {t2['sharpe']:.2f}, "
          f"maxDD {t2['maxdd']:.1%}")
    print(f"Total trades (new entries), all segments: {int(tr.sum())}")
    print(f"Test correlation of daily returns with SPY: {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}")
    print(f"Full-period correlation with SPY: {r.corr(spy):.2f}")
    print("\n## Test segment, all 8 combos (info only; choice was made on train)\n")
    print("| rebalance | N | filter | test ret | CAGR | Sharpe | maxDD |"); print("|---|---|---|---|---|---|---|")
    for k, _, _, rs in rows:
        p = rs["test"]
        print(f"| {k['freq']} | {k['N']} | {'on' if k['thr'] else 'off'} | {p['ret']:+.1%} | {p['cagr']:+.1%} | "
              f"{p['sharpe']:.2f} | {p['maxdd']:.1%} |")
    p = res["train"]
    print(f"\n## Older-data check (train period {seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m}, incl. 2008)\n")
    print(f"Strategy: Sharpe {p['sharpe']:.2f}, maxDD {p['maxdd']:.1%}, CAGR {p['cagr']:+.1%}  | "
          f"SPY: Sharpe {bh['train']['sharpe']:.2f}, maxDD {bh['train']['maxdd']:.1%}, CAGR {bh['train']['cagr']:+.1%}")
    print("(Note: params were chosen on this period, so it is in-sample, not unseen. ETF data before 2004-11 is not "
          "available for the full universe.)")
    print("\n## Calendar-year returns (chosen version, 2 bps) vs SPY and equal-weight\n")
    print("| year | strategy | SPY | EW20 |"); print("|---|---|---|---|")
    ys = (1 + r).groupby(r.index.year).prod() - 1; yb = (1 + spy).groupby(spy.index.year).prod() - 1
    ye = (1 + re).groupby(re.index.year).prod() - 1
    for y in ys.index:
        print(f"| {y} | {ys[y]:+.1%} | {yb[y]:+.1%} | {ye[y]:+.1%} |")
    last = iw.loc[idx].iloc[-1]
    print(f"\nCurrent holdings (from latest completed decision): "
          + ", ".join(f"{a} {w:.0%}" for a, w in last[last > 0].items()))
