"""Research run 2026-12-16 (d): H23 cross-sectional momentum rotation across ~20 ETFs.
Evidence: Faber (relative strength sector/asset rotation), Moskowitz & Grinblatt (industry momentum),
Antonacci (dual momentum = relative + absolute).

Universe (rank set): XLB XLE XLF XLI XLK XLP XLU XLV XLY (sectors), EFA EEM EWJ EWG EWU EWC EWA (countries),
IEF TLT GLD VNQ. SHY = cash / absolute-momentum hurdle. SPY = benchmark only.
Data: Yahoo daily OHLC, auto-adjusted, from the latest common start of all tickers (GLD, 2004-11).
Rules: at each month-end CLOSE, compute every ETF's lookback return from month-end closes:
   6m  = C[m]/C[m-6]-1 ;  12m = C[m]/C[m-12]-1 ;  12-1 = C[m-1]/C[m-12]-1 (skip most recent month).
 Rank, take the top N, equal weight 1/N, held from the NEXT OPEN until the next month-end decision (then traded
 at the following open). Absolute filter "on": a selected ETF is held only if its lookback return beats SHY's over
 the same window; otherwise its 1/N slot sits in SHY.
Grid (12): lookback {6, 12, 12-1} x N {2, 3} x abs filter {off, on}.
Evaluation window starts at the first month-end with 12 months of history (same for all combos).
Costs: 2 bps per side on every weight change (engine from 2026_12_05_etf_effects.py). 60/20/20 split by date;
params chosen on TRAIN Sharpe only; validation must have return > 0 and Sharpe > 0.5; test reported once.
Trades = new entries (asset weight going from 0 to >0).
Usage: python research/runs/2026_12_16d_etf_momentum_rotation.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments, zeros, fmt = base.run, base.perf, base.segments, base.zeros, base.fmt

COST = 0.0002
UNIV = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY",
        "EFA", "EEM", "EWJ", "EWG", "EWU", "EWC", "EWA", "IEF", "TLT", "GLD", "VNQ"]
ALL = UNIV + ["SHY", "SPY"]


def load():
    d = yf.download(ALL, start="2000-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def lb_returns(mc, lb):
    if lb == "6m":
        return mc / mc.shift(6) - 1
    if lb == "12m":
        return mc / mc.shift(12) - 1
    return mc.shift(1) / mc.shift(12) - 1   # 12-1


def rotation(P, idx, assets, lb, N, absf, me):
    C = P["Close"].reindex(idx)
    mc = C.loc[me]
    R = lb_returns(mc, lb)
    tgt = pd.DataFrame(np.nan, index=idx, columns=assets)
    for d in me:
        r = R.loc[d, UNIV].dropna()
        if len(r) < len(UNIV) or pd.isna(R.loc[d, "SHY"]):
            continue
        w = pd.Series(0.0, index=assets)
        for a in r.sort_values(ascending=False).index[:N]:
            if absf and not (r[a] > R.loc[d, "SHY"]):
                w["SHY"] += 1.0 / N
            else:
                w[a] += 1.0 / N
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)       # decided at month-end close, held from next open
    return iw.shift(1).fillna(0), iw


if __name__ == "__main__":
    P = load()
    assets = UNIV + ["SHY"]
    starts = {a: P["Close"][a].first_valid_index() for a in ALL}
    common = max(starts[a] for a in assets)
    late = [a for a in assets if starts[a] > pd.Timestamp("2006-12-31")]
    O0 = P["Open"][assets].loc[common:].dropna(); C0 = P["Close"][assets].loc[O0.index]
    me_all = pd.Series(O0.index, index=O0.index).groupby(O0.index.to_period("M")).max().values
    # drop the partial current month (its "month-end" is just the latest bar)
    if pd.Timestamp(me_all[-1]).to_period("M") == pd.Timestamp.today().to_period("M"):
        me_all = me_all[:-1]
    first_dec = me_all[12]                     # first month-end with 12 months of history (skip version too)
    idx = O0.index[O0.index > first_dec]
    O, C = O0.loc[idx], C0.loc[idx]
    seg = segments(idx)
    spy = P["Close"]["SPY"].reindex(O0.index).pct_change().loc[idx].fillna(0)
    one = pd.Series([1])

    grid = [dict(lb=l, N=n, absf=f) for l in ["6m", "12m", "12-1"] for n in [2, 3] for f in [False, True]]
    rows = []
    for kw in grid:
        on, iw = rotation(P, O0.index, assets, me=me_all, **kw)
        on, iw = on.loc[idx], iw.loc[idx]
        r, tr = run(O, C, on, iw, COST)
        rows.append((kw, r, tr, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    kw, r, tr, res = max(rows, key=lambda x: x[3]["train"]["sharpe"])
    passed = res["val"]["ret"] > 0 and res["val"]["sharpe"] > 0.5
    on, iw = rotation(P, O0.index, assets, me=me_all, **kw)
    r2, tr2 = run(O, C, on.loc[idx], iw.loc[idx], 2 * COST)
    bh = {k: perf(spy.loc[s], one) for k, s in seg.items()}

    print("# H23 cross-sectional ETF momentum rotation (2026-12-16d)\n")
    print(f"Universe ({len(UNIV)}): {' '.join(UNIV)}; cash/hurdle SHY; benchmark SPY. Cost {COST:.2%} per side.")
    print(f"Ticker first dates: " + ", ".join(f"{a} {starts[a]:%Y-%m}" for a in ALL))
    print(f"Common data start {common:%Y-%m-%d}; dropped tickers (start after 2006): {late or 'none'}")
    print(f"Evaluation from {idx[0]:%Y-%m-%d} (first decision {pd.Timestamp(first_dec):%Y-%m-%d}) to {idx[-1]:%Y-%m-%d}")
    print(f"Segments: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, "
          f"val {seg['val'][0]:%Y-%m-%d}..{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("## Train grid (all 12 combos)\n")
    print("| lookback | N | abs filter | train ret | CAGR | Sharpe | maxDD | trades |")
    print("|---|---|---|---|---|---|---|---|")
    for k, _, _, rs in rows:
        p = rs["train"]
        print(f"| {k['lb']} | {k['N']} | {'on' if k['absf'] else 'off'} | {p['ret']:+.1%} | {p['cagr']:+.1%} | "
              f"{p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']} |")
    print(f"\n## Chosen (best train Sharpe): {kw}  -> validation {'PASS' if passed else 'FAIL'}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | SPY ret | SPY CAGR | SPY Sharpe | SPY maxDD |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for k in seg:
        p, b = res[k], bh[k]
        print(f"| {k} | {p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']} | "
              f"{b['ret']:+.1%} | {b['cagr']:+.1%} | {b['sharpe']:.2f} | {b['maxdd']:.1%} |")
    t2 = perf(r2.loc[seg["test"]], tr2.loc[seg["test"]])
    print(f"\nTest at doubled costs (4 bps/side): ret {t2['ret']:+.1%}, CAGR {t2['cagr']:+.1%}, Sharpe {t2['sharpe']:.2f}, "
          f"maxDD {t2['maxdd']:.1%}")
    print(f"Total trades (new entries), all segments: {int(tr.sum())}")
    print(f"Test correlation of daily returns with SPY: {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}")
    print(f"Full-period correlation with SPY: {r.corr(spy):.2f}")
    p = res["train"]
    print(f"\n## Older-data check (train period {seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m}, incl. 2008)\n")
    print(f"Strategy: Sharpe {p['sharpe']:.2f}, maxDD {p['maxdd']:.1%}, CAGR {p['cagr']:+.1%}  | "
          f"SPY: Sharpe {bh['train']['sharpe']:.2f}, maxDD {bh['train']['maxdd']:.1%}, CAGR {bh['train']['cagr']:+.1%}")
    print("(Note: params were chosen on this period, so it is in-sample, not unseen.)")
    print("\n## Calendar-year returns (chosen version, 2 bps) vs SPY\n")
    print("| year | strategy | SPY |"); print("|---|---|---|")
    ys = (1 + r).groupby(r.index.year).prod() - 1; yb = (1 + spy).groupby(spy.index.year).prod() - 1
    for y in ys.index:
        print(f"| {y} | {ys[y]:+.1%} | {yb[y]:+.1%} |")
    # current holdings (latest decision), info only
    last = iw.loc[idx].iloc[-1]
    print(f"\nCurrent holdings (from latest completed month-end decision): "
          + ", ".join(f"{a} {w:.0%}" for a, w in last[last > 0].items()))
