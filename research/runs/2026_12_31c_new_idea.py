"""Research run 2026-12-31 (c) -- H: SHORT-TERM MOMENTUM in high-turnover large caps (long-only), on the
reconstructed S&P 100 (OEX) universe as of 2005-01-01.

Effect: sorting stocks on last month's return AND last month's share turnover, LOW-turnover stocks show the familiar
one-month reversal but HIGH-turnover stocks show one-month CONTINUATION ("short-term momentum"). The authors report
it is as profitable as 12-1 momentum, survives costs, and is strongest among the largest, most liquid stocks.
Sources (verified to exist):
  - Medhat, M. & Schmeling, M. (2022), "Short-term Momentum", Review of Financial Studies 35(3), 1480-1526,
    doi 10.1093/rfs/hhab055 (CEPR DP15857; US 1963-2018 plus 22 developed markets as out-of-sample evidence).
  - Related: Conrad, Hameed & Niden (1994), "Volume and autocovariances in short-horizon individual security
    returns", J. Finance 49(4) (high-volume stocks' returns continue, low-volume stocks reverse, weekly).
  - Practitioner summary: Alpha Architect, "Short-Term Momentum" (June 2022).
Our val + test segments (2018-03 .. 2026-12) are almost entirely AFTER the paper's sample end (Dec 2018), so they
are a genuine post-sample check of the published effect.

DATA LIMIT (proxy, stated plainly): turnover = volume / shares outstanding, but Yahoo gives no shares-outstanding
history. We use ABNORMAL turnover: mean daily volume over the last 21 trading days divided by the mean daily volume
over the B trading days before that (B = 126 or 252). Shares outstanding move slowly, so this is the stock's own
turnover relative to its normal level -- it captures "unusually heavy trading / disagreement" but NOT the paper's
cross-sectional level of turnover. A failure here is a failure of this proxy version.

UNIVERSE / DATA: reused from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) by importing its module
(OEX2005 list, ticker MAP, NODATA incl. BANKRUPT GM/LEH/EK/RSH, spin-off REPAIRS, delisting rule, load()). Volume is
downloaded separately for the same names (Yahoo, split-adjusted).

RULES: at each month-end close, for every available name compute R1 = this month-end close / previous month-end
close - 1 and abnormal turnover ATO (above). Keep the names in the top fraction Q of ATO ("high turnover"), and hold
the N of them with the highest R1, equal weight, from the next trading day's open for one month. Always invested.
Grid N {5, 10} x Q {1/3, 1/2} x B {126, 252} = 8. Costs 5 bps/side on turnover (also 10 bps).
Choose on TRAIN Sharpe; validation needs ret > 0 and Sharpe > 0.5; test reported once.
Segments 60/20/20 of 2005-01-03..today; TRAIN (2005..~2018, incl. 2008) doubles as the older-data check (IN-SAMPLE,
no unseen older data: the universe starts 2005).
Diagnostics (information only, gross, monthly): within high-ATO names, top-N minus bottom-N by R1 (short-term
momentum spread, should be > 0) and the same within low-ATO names (should be < 0, reversal); plain top-N by R1 with no
turnover filter.
Usage: python research/runs/2026_12_31c_new_idea.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


base = _load("base", "2026_12_05_etf_effects.py")
h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
run, perf, segments = base.run, base.perf, base.segments
COST = 0.0005
GRID = [dict(N=n, Q=q, B=b) for n in [5, 10] for q in [1 / 3, 1 / 2] for b in [126, 252]]


def load_volume(names, idx):
    d = yf.download(names, start=h26.LOAD_START, auto_adjust=True, progress=False, threads=True)
    return d["Volume"][names].reindex(idx)


def signals(C, V, names, dead, B):
    idx = C.index
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    v = V[names].where(V[names] > 0)
    ato = v.rolling(21, min_periods=15).mean() / v.shift(21).rolling(B, min_periods=int(B * .8)).mean()
    mc = C[names].loc[me]
    r1 = mc / mc.shift(1) - 1
    alive = C[names].loc[me].notna()
    for t, dl in dead.items():
        alive.loc[alive.index >= dl, t] = False
    return me, r1, ato.loc[me], alive


def pick(r1, ato, alive, d, N, Q, side="high"):
    ok = alive.loc[d] & r1.loc[d].notna() & ato.loc[d].notna()
    a = ato.loc[d][ok]; r = r1.loc[d][ok]
    if len(a) < 2 * N:
        return [], []
    k = max(int(round(len(a) * Q)), N)
    grp = a.sort_values(ascending=(side == "low")).index[:k]
    rs = r[grp].sort_values(ascending=False)
    return list(rs.index[:N]), list(rs.index[-N:])


def build(C, V, names, dead, N, Q, B, mode="high"):
    idx = C.index
    me, r1, ato, alive = signals(C, V, names, dead, B)
    tgt = pd.DataFrame(np.nan, index=idx, columns=names)
    for d in me[13:]:
        w = pd.Series(0.0, index=names)
        if mode == "plain":
            ok = alive.loc[d] & r1.loc[d].notna()
            top = r1.loc[d][ok].sort_values(ascending=False).index[:N]
        else:
            top, _ = pick(r1, ato, alive, d, N, Q, mode)
        if len(top):
            w[top] = 1.0 / len(top)
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)
    return iw.shift(1).fillna(0), iw


def backtest(O, C, V, names, dead, ix, cost, mode="high", **kw):
    on, iw = build(C, V, names, dead, mode=mode, **kw)
    on, iw = on.loc[ix], iw.loc[ix]
    Ci = C[names].loc[ix]
    r, tr = run(O[names].loc[ix].fillna(Ci), Ci.ffill(), on, iw, cost)
    return r, tr, iw


def spreads(C, V, names, dead, N, Q, B, seg):
    """Monthly gross next-month return (close to close) of top-N minus bottom-N by R1, within high / low ATO."""
    me, r1, ato, alive = signals(C, V, names, dead, B)
    mc = C[names].loc[me]
    nxt = mc.shift(-1) / mc - 1
    out = {"high": [], "low": []}
    for i, d in enumerate(me[13:-1]):
        for side in out:
            top, bot = pick(r1, ato, alive, d, N, Q, side)
            if top:
                out[side].append((d, nxt.loc[d, top].mean() - nxt.loc[d, bot].mean()))
    res = {}
    for side, v in out.items():
        s = pd.Series(dict(v))
        for k, ix in seg.items():
            x = s[(s.index >= ix[0]) & (s.index <= ix[-1])]
            res[(side, k)] = (x.mean() * 12, x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 2 else np.nan, len(x))
    return res


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    V = load_volume(names, C.index)
    ix = C.loc[h26.START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    print("# Short-term momentum in high-turnover large caps (Medhat & Schmeling 2022, RFS), long-only, "
          "S&P 100 as of 2005 (reconstructed; H26 universe)\n")
    print("Proxy: abnormal turnover = 21-day mean volume / mean volume over the B days before (no shares-outstanding "
          "history on Yahoo).\n")
    print(f"Held universe: {len(names)} names with Yahoo data (H26 list, {len(h26.NODATA)} missing incl. BANKRUPT "
          f"GM/LEH/EK/RSH). Delisted during sample: {dead or 'none'}. Dropped at load: {bad or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side (2x = {2 * COST:.2%}). Decide at month-end close, trade next open.\n")
    print("## Full grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| N | Q (top ATO share) | B | train | val |\n|---|---|---|---|---|")
    rows = []
    for g in GRID:
        r, tr, iw = backtest(O, C, V, names, dead, ix, COST, **g)
        p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
        rows.append((g, p, r, tr, iw))
        print(f"| {g['N']} | {g['Q']:.2f} | {g['B']} | {f(p['train'])} | {f(p['val'])} |")
    g, p, r1, tr1, iw = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _ = backtest(O, C, V, names, dead, ix, 2 * COST, **g)
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    rp, trp, _ = backtest(O, C, V, names, dead, ix, COST, mode="plain", **g)
    pp = {k: perf(rp.loc[s], trp.loc[s]) for k, s in seg.items()}
    rl, trl, _ = backtest(O, C, V, names, dead, ix, COST, mode="low", **g)
    pl = {k: perf(rl.loc[s], trl.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: N={g['N']}, Q={g['Q']:.2f}, B={g['B']}; validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |\n|---|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(bs[k])} | {f(be[k])} |")
    print("\nControls with the same N/Q/B (information only, 5 bps): top-N by last-month return with NO turnover "
          "filter, and top-N winners among LOW-turnover names (paper: should reverse)\n")
    print("| segment | plain 1-month winners | low-turnover winners |\n|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(pp[k])} | {f(pl[k])} |")
    sp = spreads(C, V, names, dead, g["N"], g["Q"], g["B"], seg)
    print("\n## Long-short diagnostic (gross, next-month close-to-close): top-N minus bottom-N by last-month return\n")
    print("| segment | high-ATO spread %/yr | t | low-ATO spread %/yr | t | months |\n|---|---|---|---|---|---|")
    for k in seg:
        h, l = sp[("high", k)], sp[("low", k)]
        print(f"| {k} | {h[0]:+.1%} | {h[1]:.2f} | {l[0]:+.1%} | {l[1]:.2f} | {h[2]} |")
    tt = seg["test"]
    corr = r1.loc[tt].corr(spy.loc[tt])
    beta = r1.loc[tt].cov(spy.loc[tt]) / spy.loc[tt].var()
    print(f"\nTest corr of daily returns with SPY: {corr:.2f} (train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f});"
          f" test beta {beta:.2f}")
    ntr = int(tr1.sum())
    print(f"Total trades (new name entries, all segments): {ntr}; test entries {int(tr1.loc[tt].sum())}")
    last = iw.iloc[-1]; print(f"Current holdings (from last month-end): {sorted(last[last > 0].index)}")
    print("\n## Calendar-year returns (chosen rule, 5 bps)\n\n| year | strategy | SPY | EW-all |\n|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye = y(r1), y(spy), y(ew)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} |")
    T, B_, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    print("\n## Strict bar (test)\n")
    print(f"1 val passed & >=30 trades: {passed and ntr >= 30}")
    print(f"2 Sharpe beats SPY by >=0.10: {T['sharpe']:.2f} vs {B_['sharpe']:.2f} ({T['sharpe'] - B_['sharpe']:+.2f}) "
          f"-> {T['sharpe'] - B_['sharpe'] >= 0.10}")
    print(f"3 2x-cost Sharpe beats SPY: {T2['sharpe']:.2f} vs {B_['sharpe']:.2f} -> {T2['sharpe'] > B_['sharpe']}")
    c4 = T["ret"] >= 0.8 * B_["ret"] or (T["maxdd"] >= B_["maxdd"] / 2 and T["sharpe"] - B_["sharpe"] >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {T['ret']:+.1%} vs {B_['ret']:+.1%} -> {c4}")
    print(f"5 test maxDD within 20%: {T['maxdd']:.1%} -> {T['maxdd'] >= -0.20}")
    print("6 fills: decide at month-end close, trade next open -> True")
    print(f"7 older-data (train 2005.., IN-SAMPLE, no unseen older data) Sharpe>0 & DD within 20%: Sharpe "
          f"{Tr['sharpe']:.2f}, DD {Tr['maxdd']:.1%} -> {Tr['sharpe'] > 0 and Tr['maxdd'] >= -0.20}")
    print("\n## Higher-risk tier\n")
    print(f"1 val passed & >=30 trades: {passed and ntr >= 30}")
    print(f"2 test CAGR beats SPY: {T['cagr']:+.1%} vs {B_['cagr']:+.1%} -> {T['cagr'] > B_['cagr']}; "
          f"2x cost {T2['cagr']:+.1%} -> {T2['cagr'] > B_['cagr']}")
    print(f"3 maxDD <=50% test ({T['maxdd']:.1%}) and train/older ({Tr['maxdd']:.1%}): "
          f"{T['maxdd'] >= -0.5 and Tr['maxdd'] >= -0.5}; train CAGR beats SPY: {Tr['cagr']:+.1%} vs "
          f"{Br['cagr']:+.1%} -> {Tr['cagr'] > Br['cagr']} (in-sample, not unseen)")
    print("4 fills realistic -> True")
