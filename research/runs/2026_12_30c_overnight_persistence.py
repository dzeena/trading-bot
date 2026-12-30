"""Research run 2026-12-30 (c) -- H49: overnight-return persistence (cross-sectional), long-only top-N monthly, on the
reconstructed S&P 100 (OEX) universe as of 2005-01-01 (H26 universe).

Source (verified to exist): Lou, Polk & Skouras (2019) "A tug of war: Overnight versus intraday expected returns",
J. Financial Economics 134(1), 192-213. Stocks' overnight (close-to-open) returns and intraday (open-to-close)
returns each persist in the cross-section for years; many factor premia accrue in one component and reverse in the
other. Not the exhausted 12-1 momentum family: the signal ranks only the OVERNIGHT component of past returns
(the overlap with 12-1 momentum is measured and reported below).

UNIVERSE / DATA: reused from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) via importlib: OEX2005 list,
ticker MAP, NODATA (missing names incl. BANKRUPT GM/LEH/EK/RSH), spin-off REPAIRS, delisting rule and load().
Yahoo daily OPEN and CLOSE, both auto-adjusted (yfinance auto_adjust=True scales O/H/L/C by the same daily factor,
so the adjusted overnight return on an ex-dividend day = raw overnight + dividend yield, i.e. a total return).
Data check (printed): adjusted vs raw (split-adjusted only) overnight returns on all days; ex-dividend-day difference
must be about the dividend yield (small), and |overnight| > 20% days are listed and EXCLUDED from scores
(score-only repair; the backtest P&L uses the actual prices).

RULES: daily overnight log return on_t = log(O_t / C_{t-1}); intraday id_t = log(C_t / O_t). At each month-end
close, score each available name by the sum of on_t over the past L calendar months (needs >= 80% of days).
Hold the top N equal-weight from the next trading day's open for one month (weights drift in-month). Optional
market filter: hold stocks only if SPY's month-end close > its 10-month SMA, else 100% SHY. SHY also when fewer
than 2N names have scores. Grid L {6, 12} x N {5, 10} x filter {off, on} = 8. Costs 5 bps/side (also 10).
Choose on TRAIN Sharpe; validation needs ret > 0 and Sharpe > 0.5; test reported once. TRAIN (2005..~2018 incl.
2008) doubles as the older-data check (IN-SAMPLE, not unseen). Intraday mirror (rank by summed id_t) and a
long-short diagnostic (top-N minus bottom-N by overnight score, gross, no filter) are information only.
Usage: python research/runs/2026_12_30c_overnight_persistence.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
perf, segments, run = h26.perf, h26.segments, h26.run
START = h26.START
COST = 0.0005
OUTLIER = 0.20


def components(O, C, names, dead):
    """Daily overnight / intraday log returns per name, NaN after delisting and on |overnight|>20% days."""
    idx = C.index
    on = np.log(O[names] / C[names].shift(1))
    idr = np.log(C[names] / O[names])
    for t, dl in dead.items():
        on.loc[idx > dl, t] = np.nan; idr.loc[idx > dl, t] = np.nan
    bad = on.abs() > np.log(1 + OUTLIER)
    bad |= (O[names] <= 0)
    for t, day in h26.REPAIRS:  # spin-off days: drop from scores (both components)
        if t in names:
            bad.loc[pd.Timestamp(day), t] = True
    out = [(t, d) for d, t in bad.stack()[lambda s: s].index]
    on = on.mask(bad); idr = idr.mask(bad)
    return on, idr, out


def scores(comp, C, names, dead, L):
    idx = C.index
    per = idx.to_period("M")
    me = pd.Series(idx, index=idx).groupby(per).max().values
    msum = comp.groupby(per).sum(min_count=1)
    mcnt = comp.notna().groupby(per).sum()
    days = pd.Series(1, index=idx).groupby(per).sum()
    s = msum.rolling(L, min_periods=L).sum()
    cov = mcnt.rolling(L).sum().div(days.rolling(L).sum(), axis=0)
    s = s.where(cov >= 0.8)
    s.index = me
    alive = C[names].loc[me].notna()
    for t, dl in dead.items():
        alive.loc[alive.index >= dl, t] = False
    return s.where(alive), me


def build(C, names, sc, me, N, filt, side="top"):
    idx = C.index
    mc = C["SPY"].loc[me]
    spy_ok = mc > mc.rolling(10).mean()
    cols = names + ["SHY"]
    tgt = pd.DataFrame(np.nan, index=idx, columns=cols)
    for d in me:
        if pd.Timestamp(d) < pd.Timestamp(START) - pd.Timedelta(days=40):
            continue
        w = pd.Series(0.0, index=cols)
        x = sc.loc[d].dropna()
        if (filt and not spy_ok.loc[d]) or len(x) < 2 * N:
            w["SHY"] = 1.0
        else:
            pick = (x.sort_values(ascending=False) if side == "top" else x.sort_values()).index[:N]
            w[pick] = 1.0 / N
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)   # decided at close d, held from open d+1
    return iw.shift(1).fillna(0), iw


def backtest(O, C, names, sc, me, N, filt, ix, cost, side="top"):
    cols = names + ["SHY"]
    on, iw = build(C, names, sc, me, N, filt, side)
    on, iw = on.loc[ix], iw.loc[ix]
    Ci = C[cols].loc[ix]
    r, tr = run(O[cols].loc[ix].fillna(Ci), Ci.ffill(), on, iw, cost)
    return r, tr, iw


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def data_check(names):
    """Compare auto-adjusted vs raw (split-adjusted, no dividends) overnight returns."""
    raw = yf.download(names, start=h26.LOAD_START, auto_adjust=False, progress=False, threads=True)
    adj = yf.download(names, start=h26.LOAD_START, auto_adjust=True, progress=False, threads=True)
    ro = raw["Open"] / raw["Close"].shift(1) - 1
    ao = adj["Open"] / adj["Close"].shift(1) - 1
    diff = (ao - ro).stack()
    # ex-dividend days: where the Adj Close / Close factor changes
    fct = raw["Adj Close"] / raw["Close"]
    ch = (fct / fct.shift(1) - 1).abs().stack()
    exd = ch[ch > 1e-4].index
    dx = diff.reindex(exd).dropna()
    nonex = diff.drop(exd, errors="ignore").dropna()
    impl = (fct.shift(-1) / fct - 1).stack()  # dividend yield implied by factor jump (at t-1 for ex-day t)
    return dict(n_exd=len(dx), exd_med=dx.median(), exd_p99=dx.abs().quantile(.99), exd_max=dx.abs().max(),
                nonex_p99=nonex.abs().quantile(.99), nonex_max=nonex.abs().max(),
                zero_on_share=(ro.abs() < 1e-9).stack().groupby(level=0).mean().groupby(lambda d: d.year).mean())


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    onc, idc, outl = components(O, C, names, dead)
    print("# H49 Overnight-return persistence, long-only top-N monthly (S&P 100 as of 2005, reconstructed; H26 universe)\n")
    print("Source: Lou, Polk & Skouras (2019), 'A tug of war: Overnight versus intraday expected returns', "
          "J. Financial Economics 134(1), 192-213.\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs {h26.REPAIRS}. Missing {len(h26.NODATA)} names "
          f"(see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    print(f"Delisted during sample (sold at last close): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side (2x = {2*COST:.2%}). Decide at month-end close, trade next open.\n")
    # ---- data check
    dc = data_check(names)
    print("## Data check: adjusted vs raw open\n")
    print(f"- Ex-dividend days found: {dc['n_exd']}. Adjusted-minus-raw overnight return on those days: median "
          f"{dc['exd_med']:+.3%}, |99th pct| {dc['exd_p99']:.3%}, max {dc['exd_max']:.3%} (should be about the "
          f"dividend yield -> adjusted opens are consistent with adjusted closes, no spurious gaps).")
    print(f"- Non-ex-dividend days: |adj - raw| 99th pct {dc['nonex_p99']:.4%}, max {dc['nonex_max']:.3%}.")
    print(f"- Days with |adjusted overnight| > {OUTLIER:.0%} (or open <= 0) excluded from scores, plus spin-off "
          f"repair days: {len(outl)}: " + ", ".join(f"{t} {d:%Y-%m-%d}" for t, d in outl[:40])
          + (" ..." if len(outl) > 40 else ""))
    z = dc["zero_on_share"]
    print("- Share of name-days with raw overnight exactly 0 (open == previous close; a sign of stale/filled opens), "
          "by year: " + ", ".join(f"{y}: {v:.1%}" for y, v in z.items() if y >= 2003) + "\n")
    # ---- grid
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| L | N | SPY filter | train | val |\n|---|---|---|---|---|")
    rows = []; S = {}
    for L in [6, 12]:
        S[L] = scores(onc, C, names, dead, L)
        for N in [5, 10]:
            for filt in [False, True]:
                r, tr, iw = backtest(O, C, names, *S[L], N, filt, ix, COST)
                p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                rows.append(((L, N, filt), p, r, tr, iw))
                print(f"| {L} | {N} | {'on' if filt else 'off'} | {f(p['train'])} | {f(p['val'])} |")
    (L, N, filt), p, r1, tr1, iw = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    sc, me = S[L]
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _ = backtest(O, C, names, sc, me, N, filt, ix, 2 * COST)
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: L={L} months, N={N}, SPY filter={'on' if filt else 'off'}; "
          f"validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |\n|---|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(bs[k])} | {f(be[k])} |")
    tt = seg["test"]
    beta = lambda a, b: a.cov(b) / b.var()
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f}); test beta {beta(r1.loc[tt], spy.loc[tt]):.2f}")
    ntr = int(tr1.sum())
    print(f"Total trades (new name entries, all segments): {ntr}; test entries {int(tr1.loc[tt].sum())}")
    held = iw.loc[tt]
    print(f"Test months in SHY: {(held['SHY'].groupby(held.index.to_period('M')).first() > 0).sum()} of "
          f"{held.index.to_period('M').nunique()}")
    last = iw.iloc[-1]; print(f"Current holdings (from last month-end): {sorted(last[last > 0].index)}")
    # ---- intraday mirror (info)
    print("\n## Intraday mirror (information only): rank by summed intraday (open-to-close) log return\n")
    print("| L | N | SPY filter | train | val | test |\n|---|---|---|---|---|---|")
    SI = {}
    for Li in [6, 12]:
        SI[Li] = scores(idc, C, names, dead, Li)
        for Ni in [5, 10]:
            for fi in [False, True]:
                r, tr, _ = backtest(O, C, names, *SI[Li], Ni, fi, ix, COST)
                q = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                print(f"| {Li} | {Ni} | {'on' if fi else 'off'} | {f(q['train'])} | {f(q['val'])} | {f(q['test'])} |")
    # ---- long-short diagnostic
    rt, _, _ = backtest(O, C, names, sc, me, N, False, ix, 0.0, side="top")
    rb, _, _ = backtest(O, C, names, sc, me, N, False, ix, 0.0, side="bot")
    print(f"\n## Long-short diagnostic (information only, gross, no filter): top-{N} minus bottom-{N} by {L}-month "
          f"overnight score, monthly\n")
    print("| segment | top-N CAGR | bottom-N CAGR | L-S mean %/month | months | t-stat |\n|---|---|---|---|---|---|")
    mo = lambda s: (1 + s).groupby(s.index.to_period("M")).prod() - 1
    for k, s in list(seg.items()) + [("all", ix)]:
        x = mo(rt.loc[s]) - mo(rb.loc[s])
        print(f"| {k} | {perf(rt.loc[s], one)['cagr']:+.1%} | {perf(rb.loc[s], one)['cagr']:+.1%} | "
              f"{x.mean():+.2%} | {len(x)} | {x.mean()/x.std()*np.sqrt(len(x)):.2f} |")
    # ---- overlap with 12-1 momentum
    mc = C[names].loc[me]
    mom = (mc.shift(1) / mc.shift(12) - 1).where(sc.notna())
    rc, ov = [], []
    for d in me:
        if pd.Timestamp(d) < pd.Timestamp(START):
            continue
        a, b = sc.loc[d].dropna(), mom.loc[d].dropna()
        k2 = a.index.intersection(b.index)
        if len(k2) < 2 * N:
            continue
        rc.append(a[k2].rank().corr(b[k2].rank()))
        ov.append(len(set(a[k2].nlargest(N).index) & set(b[k2].nlargest(N).index)) / N)
    rc, ov = pd.Series(rc), pd.Series(ov)
    print(f"\n## Overlap with plain 12-1 momentum (month-ends {START[:4]}..)\n")
    print(f"- Mean Spearman rank correlation of the {L}-month overnight score with 12-1 momentum: {rc.mean():.2f} "
          f"(median {rc.median():.2f}, 10th-90th pct {rc.quantile(.1):.2f}..{rc.quantile(.9):.2f}, {len(rc)} months)")
    print(f"- Mean share of the top-{N} names that are also in the 12-1 momentum top-{N}: {ov.mean():.0%} "
          f"(random would be about {N/len(names):.0%})")
    rm, _, _ = h26.backtest(O, C, names, dead, N, filt, ix, COST)
    print(f"- Daily-return correlation of the chosen rule with H26 12-1 momentum (same N, filter): all "
          f"{r1.corr(rm):.2f}, test {r1.loc[tt].corr(rm.loc[tt]):.2f}")
    # ---- calendar years
    print("\n## Calendar-year returns (chosen rule, 5 bps)\n\n| year | strategy | SPY | EW-all |\n|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye = y(r1), y(spy), y(ew)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} |")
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
    print("\n## Bias caveats\n\n- Universe reconstructed from memory (H26, 101 names for 100 slots); ~30 names lack "
          "Yahoo data, incl. bankrupt GM, LEH, EK, RSH (survivorship flatters the universe and the EW benchmark).\n"
          "- Train is in-sample and doubles as the older-data check; there is no unseen pre-2005 period here.\n"
          "- Yahoo daily opens are consolidated opening prints, not primary-auction prices; older opens can be stale "
          "(see the zero-overnight share above). Lou-Polk-Skouras use CRSP opens from 1993 for all US stocks; "
          "the effect is strongest in small/illiquid names, and this is a ~70-name mega-cap universe.\n"
          "- The overnight score shares the past-return component with momentum (see overlap section); any edge "
          "may be momentum in disguise, and cross-sectional momentum is an exhausted family here.")
    O2, C2, names2, _, dead2 = h26.load(h26.UNCERTAIN_EXTRA)
    on2, _, _ = components(O2, C2, names2, dead2)
    sc2, me2 = scores(on2, C2, names2, dead2, L)
    rr, tt2, _ = backtest(O2, C2, names2, sc2, me2, N, filt, ix, COST)
    print(f"\n## Sensitivity (not used for selection): chosen rule + uncertain extra names {h26.UNCERTAIN_EXTRA}\n")
    print("| segment | strategy | SPY |\n|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {f(perf(rr.loc[s], tt2.loc[s]))} | {f(bs[k])} |")
