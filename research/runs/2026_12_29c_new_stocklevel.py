"""Research run 2026-12-29 (c) -- H: low-volatility / low-beta anomaly, LONG-ONLY, on the reconstructed S&P 100 (OEX)
universe as of 2005-01-01.

Effect: stocks with low past volatility (or low beta) have earned about the same or higher returns than high-risk
stocks, so a long-only portfolio of the least volatile large caps has historically had a higher Sharpe ratio and
smaller drawdowns than the market ("low-risk anomaly").
Sources (verified to exist):
  - Blitz & van Vliet (2007) "The Volatility Effect: Lower Risk Without Lower Return", J. Portfolio Management 34(1);
    SSRN 980865 (large-cap global universes, long-only top/bottom deciles, 1986-2006).
  - Baker, Bradley & Wurgler (2011) "Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly",
    Financial Analysts Journal 67(1) (top-1,000 US stocks, low-vol / low-beta quintiles, 1968-2008).
  - Frazzini & Pedersen (2014) "Betting Against Beta", J. Financial Economics 111(1) (BAB in US + 20 markets).
  - Baltussen, Blitz & van Vliet (2020) "The Volatility Effect Revisited", J. Portfolio Management 46(2)
    (out-of-sample after 2007 and back to 1929; effect still present, favours long-only low-vol).
  Industry form: S&P 500 Low Volatility index (100 least-volatile of the S&P 500 by 252-day vol, quarterly).

UNIVERSE / DATA: reused verbatim from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) by importing its
module: OEX2005 list, ticker MAP, NODATA (missing names incl. BANKRUPT GM/LEH/EK/RSH), spin-off-jump REPAIRS,
delisting rule (sold at last close, never ranked again) and its load() function. Prices only.

RULES: at each month-end close, compute for every available name a risk measure from daily close-to-close returns
up to and including that close:
  vol63   : std of the last 63 daily returns
  vol252  : std of the last 252 daily returns
  beta252 : OLS beta of the last 252 daily returns on SPY's
Hold the N names with the LOWEST measure, equal weight, from the next trading day's open for one month (weights
drift within the month; rebalanced to equal weight at each month's first open). Always fully invested in stocks.
Grid measure {vol63, vol252, beta252} x N {5, 10, 20} = 9. Costs 5 bps/side on turnover (also 10 bps).
Choose on TRAIN Sharpe; validation needs ret > 0 and Sharpe > 0.5; test reported once.
Segments 60/20/20 of 2005-01-03..today; TRAIN (2005..~2018, incl. 2008) doubles as the older-data check (IN-SAMPLE,
not unseen). Long-short diagnostic (lowest N minus highest N, gross) is information only.
Usage: python research/runs/2026_12_29c_new_stocklevel.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
perf, segments, run = h26.perf, h26.segments, h26.run
START = h26.START
COST = 0.0005


def risk(C, names, dead, measure):
    """Risk measure per month-end (rows) x name; NaN where not alive / not enough data."""
    idx = C.index
    R = C[names].pct_change()
    for t, dl in dead.items():  # ffilled zero returns after delisting must not look 'low vol'
        R.loc[idx > dl, t] = np.nan
    R = R.where(C[names].notna())
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    if measure == "vol63":
        m = R.rolling(63, min_periods=55).std()
    elif measure == "vol252":
        m = R.rolling(252, min_periods=220).std()
    else:
        s = C["SPY"].pct_change()
        cov = R.rolling(252, min_periods=220).cov(s)
        m = cov.div(s.rolling(252, min_periods=220).var(), axis=0)
    m = m.loc[me]
    alive = C[names].loc[me].notna()
    for t, dl in dead.items():
        alive.loc[alive.index >= dl, t] = False
    return m.where(alive), me


def build(C, names, dead, measure, N, side="low"):
    idx = C.index
    m, me = risk(C, names, dead, measure)
    cols = names + ["SHY"]
    tgt = pd.DataFrame(np.nan, index=idx, columns=cols)
    for d in me:
        if pd.Timestamp(d) < pd.Timestamp(START) - pd.Timedelta(days=40):
            continue
        x = m.loc[d].dropna()
        if len(x) < 2 * N:
            continue
        pick = (x.sort_values() if side == "low" else x.sort_values(ascending=False)).index[:N]
        w = pd.Series(0.0, index=cols); w[pick] = 1.0 / N
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)   # decided at close d, held from open d+1
    return iw.shift(1).fillna(0), iw


def backtest(O, C, names, dead, measure, N, ix, cost, side="low"):
    cols = names + ["SHY"]
    on, iw = build(C, names, dead, measure, N, side)
    on, iw = on.loc[ix], iw.loc[ix]
    Ci = C[cols].loc[ix]
    r, tr = run(O[cols].loc[ix].fillna(Ci), Ci.ffill(), on, iw, cost)
    return r, tr, iw


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    print("# Low-volatility / low-beta anomaly, long-only (S&P 100 as of 2005, reconstructed; H26 universe)\n")
    print("Sources: Blitz & van Vliet 2007 (JPM, SSRN 980865); Baker, Bradley & Wurgler 2011 (FAJ); Frazzini & "
          "Pedersen 2014 (JFE); Baltussen, Blitz & van Vliet 2020 (JPM, 'The Volatility Effect Revisited').\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs {h26.REPAIRS}. Missing {len(h26.NODATA)} names "
          f"(see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    print(f"Delisted during sample (sold at last close): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side (2x = {2*COST:.2%}). Rebalance monthly: decide at month-end close, trade next open.\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| measure | N | train | val |\n|---|---|---|---|")
    rows = []
    for meas in ["vol63", "vol252", "beta252"]:
        for N in [5, 10, 20]:
            r, tr, iw = backtest(O, C, names, dead, meas, N, ix, COST)
            p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
            rows.append(((meas, N), p, r, tr, iw))
            print(f"| {meas} | {N} | {f(p['train'])} | {f(p['val'])} |")
    (meas, N), p, r1, tr1, iw = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _ = backtest(O, C, names, dead, meas, N, ix, 2 * COST)
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: measure={meas}, N={N}; validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |\n|---|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(bs[k])} | {f(be[k])} |")
    tt = seg["test"]
    beta = lambda a, b: a.cov(b) / b.var()
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f}); test beta to SPY "
          f"{beta(r1.loc[tt], spy.loc[tt]):.2f} (train {beta(r1.loc[seg['train']], spy.loc[seg['train']]):.2f})")
    ntr = int(tr1.sum())
    print(f"Total trades (new name entries, all segments): {ntr}; test entries {int(tr1.loc[tt].sum())}")
    last = iw.iloc[-1]; print(f"Current holdings (from last month-end): {sorted(last[last > 0].index)}")
    # long-short diagnostic (gross of costs, information only)
    rh, _, _ = backtest(O, C, names, dead, meas, N, ix, 0.0, side="high")
    rl, _, _ = backtest(O, C, names, dead, meas, N, ix, 0.0, side="low")
    ls = rl - rh
    print(f"\n## Long-short diagnostic (information only, gross): lowest-{N} minus highest-{N} by {meas}\n")
    print("| segment | low-N CAGR | high-N CAGR | L-S mean %/yr | t-stat | L-S Sharpe |\n|---|---|---|---|---|---|")
    for k, s in seg.items():
        x = ls.loc[s]
        print(f"| {k} | {perf(rl.loc[s], one)['cagr']:+.1%} | {perf(rh.loc[s], one)['cagr']:+.1%} | "
              f"{x.mean()*252:+.1%} | {x.mean()/x.std()*np.sqrt(len(x)):.2f} | {x.mean()/x.std()*np.sqrt(252):.2f} |")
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
    print("\n## Bias caveats\n\n- Universe reconstructed from memory (H26); ~30 names lack Yahoo data, incl. bankrupt GM, "
          "LEH, EK, RSH. Low-vol selection rarely holds names before they fail (their vol rises first), so the missing "
          "bankruptcies flatter this rule less than loser-buying rules, but survivorship still flatters the universe.\n"
          "- Train is in-sample and doubles as the older-data check; there is no unseen pre-2005 period here.\n"
          "- Low-vol is partly a sector bet (utilities, staples, health care) and is rate-sensitive (e.g. 2022).")
    O2, C2, names2, _, dead2 = h26.load(h26.UNCERTAIN_EXTRA)
    rr, tt2, _ = backtest(O2, C2, names2, dead2, meas, N, ix, COST)
    print(f"\n## Sensitivity (not used for selection): chosen rule + uncertain extra names {h26.UNCERTAIN_EXTRA}\n")
    print("| segment | strategy | SPY |\n|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {f(perf(rr.loc[s], tt2.loc[s]))} | {f(bs[k])} |")
