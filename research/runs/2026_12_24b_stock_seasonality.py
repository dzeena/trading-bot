"""Research run 2026-12-24 (b) -- H36: return seasonality in the cross-section of stocks, on the reconstructed
S&P 100 (OEX) universe as of 2005-01-01.

Evidence: Heston & Sadka (2008) "Seasonality in the cross-section of stock returns", J. Financial Economics 87(2);
Keloharju, Linnainmaa & Nyberg (2016) "Return Seasonalities", J. Finance 71(4). Stocks that did well in the same
calendar month in past years tend to do well in that month again. This is a STOCK-LEVEL cross-sectional effect, not
an index-level calendar effect (that family is exhausted).

UNIVERSE / DATA: reused from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) via importlib: OEX2005 list,
ticker MAP, NODATA (missing names incl. BANKRUPT GM/LEH/EK/RSH), spin-off REPAIRS, delisting rule (sold at last
close, never ranked again) and load(). Only change: H26's LOAD_START is set to 2000-01-01 so scores can use
2000-2004 history (scores only ever use PRIOR years).

RULES: at each month-end close, for the coming calendar month m, score each alive stock by its average month-m
return (month-end close to month-end close) over the previous Y years; require >= Y-1 non-missing years, else skip
the stock. Buy the top N equal-weight at the next open, hold the month (rebalance at the next month's first open).
100% SHY if no stock qualifies, or (filter on) if SPY's month-end close <= its 10-month SMA.
Grid Y {5,10} x N {5,10} x filter {off,on} = 8. Costs 5 bps/side (also 10). Choose on TRAIN Sharpe; validation
needs ret > 0 and Sharpe > 0.5; test reported once. Segments 60/20/20 of 2005-01-03..today. TRAIN (2005..~2018,
incl. 2008) doubles as the older-data check -- it is IN-SAMPLE (parameters chosen on it), not unseen.
NOTE: with data from 2000, Y=10 (needs >= 9 prior years) can only trade a given month from ~2009/2010; until then it
sits in SHY.
Usage: python research/runs/2026_12_24b_stock_seasonality.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
h26.LOAD_START = "2000-01-01"
perf, segments, run = h26.perf, h26.segments, h26.run
START = h26.START
COST = 0.0005


def month_ends(C):
    idx = C.index
    return pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values


def scores(C, names, Y):
    """Score at month-end d (row) = mean return of the NEXT calendar month over the previous Y years."""
    me = month_ends(C)
    mc = C[names].loc[me]
    R = mc / mc.shift(1) - 1                      # R at month-end i = return of month i
    lags = [R.shift(12 * k - 1) for k in range(1, Y + 1)]   # month m of years y-1..y-Y, seen from end of m-1 in y
    st = np.stack([l.values for l in lags])
    cnt = (~np.isnan(st)).sum(0)
    with np.errstate(all="ignore"):
        sc = np.nanmean(st, 0)
    sc[cnt < Y - 1] = np.nan
    return pd.DataFrame(sc, index=mc.index, columns=names), R


def alive_at(C, names, dead, me):
    alive = C[names].loc[me].notna()
    for t, dl in dead.items():
        alive.loc[alive.index >= dl, t] = False
    return alive


def build(C, names, dead, Y, N, filt):
    idx = C.index; me = month_ends(C)
    sc, _ = scores(C, names, Y)
    alive = alive_at(C, names, dead, me)
    mc = C.loc[me]; spy_ok = mc["SPY"] > mc["SPY"].rolling(10).mean()
    cols = names + ["SHY"]
    tgt = pd.DataFrame(np.nan, index=idx, columns=cols)
    for d in me:
        if d < pd.Timestamp(START) - pd.Timedelta(days=10):
            continue
        w = pd.Series(0.0, index=cols)
        s = sc.loc[d][alive.loc[d]].dropna()
        if (filt and not spy_ok.loc[d]) or len(s) == 0:
            w["SHY"] = 1.0
        else:
            top = s.sort_values(ascending=False).index[:N]
            w[top] = 1.0 / len(top)
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)
    return iw.shift(1).fillna(0), iw


def backtest(O, C, names, dead, Y, N, filt, ix, cost):
    cols = names + ["SHY"]
    on, iw = build(C, names, dead, Y, N, filt)
    on, iw = on.loc[ix], iw.loc[ix]
    Ci = C[cols].loc[ix]
    r, tr = run(O[cols].loc[ix].fillna(Ci), Ci.ffill(), on, iw, cost)
    return r, tr, iw


def long_short(C, names, dead, Y, N):
    """Monthly top-N minus bottom-N (month-end close to month-end close, no costs). Index = month being predicted."""
    me = month_ends(C)
    sc, R = scores(C, names, Y)
    alive = alive_at(C, names, dead, me)
    out = {}
    for i in range(len(me) - 1):
        d = me[i]
        if d < pd.Timestamp(START) - pd.Timedelta(days=10):
            continue
        s = sc.loc[d][alive.loc[d]].dropna()
        if len(s) < 2 * N:
            continue
        nxt = R.iloc[i + 1]
        o = s.sort_values(ascending=False)
        top, bot = nxt[o.index[:N]].mean(), nxt[o.index[-N:]].mean()
        out[me[i + 1]] = (top, bot, top - bot)
    return pd.DataFrame(out, index=["top", "bottom", "ls"]).T


def tstat(x):
    x = x.dropna()
    return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 1 else np.nan


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    print("# H36 Cross-sectional return seasonality (Heston-Sadka) on S&P 100 as of 2005 (reconstructed; H26 universe)\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs {h26.REPAIRS}. Missing {len(h26.NODATA)} names "
          f"(see H26 report), incl. BANKRUPT GM, LEH, EK, RSH. Price data loaded from {h26.LOAD_START} "
          f"(first close {C.index[0]:%Y-%m-%d}).\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    print(f"Delisted during sample (sold at last close): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side (2x = {2*COST:.2%}).\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| Y | N | SPY>10m SMA filter | train | val | train months in SHY |\n|---|---|---|---|---|---|")
    rows = []
    for Y in [5, 10]:
        for N in [5, 10]:
            for filt in [False, True]:
                r, tr, iw = backtest(O, C, names, dead, Y, N, filt, ix, COST)
                p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                rows.append(((Y, N, filt), p, r, tr, iw))
                trn = iw.loc[seg["train"]]
                shy = (trn["SHY"].groupby(trn.index.to_period("M")).first() > 0).sum()
                print(f"| {Y} | {N} | {'on' if filt else 'off'} | {f(p['train'])} | {f(p['val'])} | "
                      f"train SHY months {shy}/{trn.index.to_period('M').nunique()} |")
    (Y, N, filt), p, r1, tr1, iw = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _ = backtest(O, C, names, dead, Y, N, filt, ix, 2 * COST)
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: Y={Y}, N={N}, filter={'on' if filt else 'off'}; validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |\n|---|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(bs[k])} | {f(be[k])} |")
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f})")
    ntr = int(tr1.sum())
    print(f"Total trades (new name entries, all segments): {ntr}")
    held = iw.loc[tt]
    print(f"Test months in SHY: {(held['SHY'].groupby(held.index.to_period('M')).first() > 0).sum()} of "
          f"{held.index.to_period('M').nunique()}")
    last = iw.iloc[-1]; print(f"Current holdings (from last month-end): {sorted(last[last > 0].index)}")
    print("\n## Calendar-year returns (chosen rule, 5 bps)\n\n| year | strategy | SPY | EW-all |\n|---|---|---|---|")
    yy = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye = yy(r1), yy(spy), yy(ew)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} |")
    # long-short diagnostic
    print("\n## Long-short diagnostic (information only; top-N minus bottom-N by seasonal score, month-end close to "
          "close, no costs, no filter)\n")
    print("| Y | N | segment | months | top avg/mo | bottom avg/mo | L-S avg/mo | t-stat |\n|---|---|---|---|---|---|---|---|")
    for Yd in [5, 10]:
        for Nd in [5, 10]:
            ls = long_short(C, names, dead, Yd, Nd)
            parts = {"all": ls}
            for k, s in seg.items():
                parts[k] = ls.loc[(ls.index >= s[0]) & (ls.index <= s[-1])]
            for k, x in parts.items():
                mark = " (chosen)" if (Yd, Nd) == (Y, N) and k == "all" else ""
                print(f"| {Yd} | {Nd}{mark} | {k} | {len(x)} | {x['top'].mean():+.2%} | {x['bottom'].mean():+.2%} | "
                      f"{x['ls'].mean():+.2%} | {tstat(x['ls']):.2f} |")
    T, B, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    print("\n## Strict bar (test)\n")
    print(f"1 val passed & >=30 trades: val ret {p['val']['ret']:+.1%}, Sharpe {p['val']['sharpe']:.2f}, trades {ntr} "
          f"-> {passed and ntr >= 30}")
    print(f"2 Sharpe beats SPY by >=0.10: {T['sharpe']:.2f} vs {B['sharpe']:.2f} ({T['sharpe'] - B['sharpe']:+.2f}) "
          f"-> {T['sharpe'] - B['sharpe'] >= 0.10}")
    print(f"3 2x-cost Sharpe beats SPY: {T2['sharpe']:.2f} vs {B['sharpe']:.2f} -> {T2['sharpe'] > B['sharpe']}")
    c4 = T["ret"] >= 0.8 * B["ret"] or (T["maxdd"] >= B["maxdd"] / 2 and T["sharpe"] - B["sharpe"] >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {T['ret']:+.1%} vs {B['ret']:+.1%}, DD {T['maxdd']:.1%} "
          f"vs {B['maxdd']:.1%} -> {c4}")
    print(f"5 test maxDD within 20%: {T['maxdd']:.1%} -> {T['maxdd'] >= -0.20}")
    print("6 fills: decide at month-end close, trade next open -> True")
    print(f"7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe {Tr['sharpe']:.2f}, "
          f"DD {Tr['maxdd']:.1%} -> {Tr['sharpe'] > 0 and Tr['maxdd'] >= -0.20}")
    print("\n## Higher-risk tier\n")
    print(f"1 val passed & >=30 trades: {passed and ntr >= 30}")
    print(f"2 test CAGR beats SPY: {T['cagr']:+.1%} vs {B['cagr']:+.1%} -> {T['cagr'] > B['cagr']}; "
          f"2x cost {T2['cagr']:+.1%} -> {T2['cagr'] > B['cagr']}")
    print(f"3 maxDD <=50% test ({T['maxdd']:.1%}) and train ({Tr['maxdd']:.1%}): "
          f"{T['maxdd'] >= -0.5 and Tr['maxdd'] >= -0.5}; train CAGR beats SPY: {Tr['cagr']:+.1%} vs "
          f"{Br['cagr']:+.1%} -> {Tr['cagr'] > Br['cagr']}")
    print("4 fills realistic -> True")
    O2, C2, names2, _, dead2 = h26.load(h26.UNCERTAIN_EXTRA)
    print(f"\n## Sensitivity (not used for selection): chosen rule + uncertain extra names {h26.UNCERTAIN_EXTRA}\n")
    print("| segment | strategy | SPY |\n|---|---|---|")
    rs, trs, _ = backtest(O2, C2, names2, dead2, Y, N, filt, ix, COST)
    for k, s in seg.items():
        print(f"| {k} | {f(perf(rs.loc[s], trs.loc[s]))} | {f(bs[k])} |")
    print("\n## Bias caveats\n")
    print(f"- Survivorship: universe is a from-memory reconstruction of the 2005 OEX; {len(h26.NODATA)} names lack usable "
          "data, incl. 4 bankruptcies (GM, LEH, EK, RSH) whose wipe-outs are missing -> results flattered. Large caps only, "
          "fixed 2005 membership (no additions), so the universe shrinks over time.")
    print("- Train doubles as the older-data check but is IN-SAMPLE (parameters chosen on it); there is no unseen "
          "pre-2005 trading period (2000-2004 is used only for scores).")
    print("- Y=10 has too little history before ~2009 and sits largely in SHY early in train (incl. most of 2008), "
          "which flatters its train drawdown/Sharpe; its train result is dominated by 2009 (see calendar years). "
          "The long-short diagnostic (top minus bottom by seasonal score) is NEGATIVE for every Y/N over all months, "
          "so the long-only gains are market/beta exposure, not the seasonality effect.")
    print("- Monthly returns use Yahoo adjusted closes (dividends included); entries at next open, so the month's "
          "first overnight gap is not captured (the papers use close-to-close).")
