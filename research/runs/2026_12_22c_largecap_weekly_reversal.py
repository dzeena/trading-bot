"""Research run 2026-12-22 (c) -- H31: large-cap short-term (weekly) reversal on the reconstructed S&P 100 (OEX)
universe as of 2005-01-01.

Evidence: Jegadeesh (1990) "Evidence of predictable behavior of security returns"; Lehmann (1990) "Fads,
martingales, and market efficiency"; de Groot, Huij & Zhou (2012) "Another look at trading costs and short-term
reversal profits" (reversal survives costs mainly in the largest, most liquid stocks).

UNIVERSE / DATA: reused verbatim from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) by importing its
module: OEX2005 list, ticker MAP, NODATA (missing names incl. BANKRUPT GM/LEH/EK/RSH), spin-off-jump REPAIRS,
delisting rule (sold at last close, never ranked again) and its load() function. See that file's docstring for
the reconstruction caveats.

RULES: at the last trading day of each week (normally Friday) at the close, rank available names by their past-week
return; buy the K worst equal-weight at the next trading day's open (normally Monday); hold until the next week's
first open, where the book is rebalanced into the new K worst (names that stay are not traded; weights drift within
the week, i.e. true buy-and-hold for the week, rebalanced to equal weight at each Monday open).
  lookback "1w"      : close(this week's last day) / close(previous week's last day) - 1
  lookback "1w-skip1": close(day before this week's last day) / close(previous week's last day) - 1
  filter on          : only hold stocks if SPY close > its 200-day SMA at the decision close, else 100% SHY.
Grid K {5,10} x lookback {1w, 1w-skip1} x filter {off,on} = 8. Costs 5 bps/side on turnover (also 10 bps).
Choose on TRAIN Sharpe; validation needs ret > 0 and Sharpe > 0.5; test reported once.
Segments 60/20/20 of 2005-01-03..today; TRAIN (2005..~2018, incl. 2008) doubles as the older-data check (IN-SAMPLE).
Usage: python research/runs/2026_12_22c_largecap_weekly_reversal.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
perf, segments = h26.perf, h26.segments
START = h26.START
COST = 0.0005
BANKRUPT = {"LEH": "2008-09-15", "GM": "2009-06-01", "EK": "2012-01-19", "RSH": "2015-02-05"}


def simulate(O, C, names, dead, K, look, filt, cost):
    """Returns daily net returns (index = C.index), entries per day, holdings dict {entry_day: list}."""
    idx = C.index; n = len(idx)
    Cn = C[names + ["SHY"]].ffill().values; On = O[names + ["SHY"]].values
    On = np.where(np.isnan(On), Cn, On)
    cols = names + ["SHY"]; shy = len(cols) - 1
    wk = pd.Series(np.arange(n), index=idx).groupby(idx.to_period("W-FRI"))
    last = wk.max().values  # positions of week-end days
    spy = C["SPY"]; ok = (spy > spy.rolling(200).mean()).values
    alive = C[names].notna().values.copy()
    for t, dl in dead.items():
        alive[idx >= dl, names.index(t)] = False
    ret = np.zeros(n); ent = np.zeros(n); hold = {}
    prev_set = set(); prev_w = np.zeros(len(cols))  # drifted weights at the coming open
    for j in range(1, len(last)):
        d, pd_ = last[j], last[j - 1]
        e = d + 1
        if e >= n or d < 200:
            continue
        x = last[j + 1] + 1 if j + 1 < len(last) else n  # exit open day (next week's first day)
        if filt and not ok[d]:
            sel = [shy]
        else:
            ref = Cn[d - 1] if look == "1w-skip1" else Cn[d]
            r = ref / Cn[pd_] - 1
            m = alive[d] & ~np.isnan(r[:shy])
            cand = np.where(m)[0]
            sel = list(cand[np.argsort(r[:shy][cand])[:K]])
        w = np.zeros(len(cols)); w[sel] = 1.0 / len(sel)
        turn = np.abs(w - prev_w).sum()
        ent[e] += len(set(sel) - prev_set)
        hold[idx[e]] = [cols[i] for i in sel]
        # value path of the new book from open e
        v_prev = 1.0; wv = w.copy()
        for t in range(e, min(x, n - 1) + 1):
            if t == e:
                g = Cn[e] / On[e]
            elif t < x:
                g = Cn[t] / Cn[t - 1]
            else:  # t == x: overnight piece into the exit open
                g = On[x] / Cn[x - 1]
            g = np.where(np.isnan(g), 1.0, g)
            wv = wv * g; v = wv.sum()
            part = v / v_prev
            if t == e:
                ret[t] = (1 + ret[t]) * part * (1 - turn * cost) - 1  # ret[e] holds the old book's overnight part
            else:
                ret[t] = part - 1 if t < x else part - 1  # at t==x this is the overnight part
            v_prev = v
        prev_w = wv / wv.sum() if x < n else np.zeros(len(cols)); prev_set = set(sel)
    return pd.Series(ret, index=idx), pd.Series(ent, index=idx), hold


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    print("# H31 Large-cap weekly short-term reversal (S&P 100 as of 2005, reconstructed; H26 universe)\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs {h26.REPAIRS}. Missing {len(h26.NODATA)} names "
          f"(see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    print(f"Delisted during sample (sold at last close): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side (2x = {2*COST:.2%}).\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| K | lookback | SPY>200d filter | train | val |\n|---|---|---|---|---|")
    rows = []
    for K in [5, 10]:
        for look in ["1w", "1w-skip1"]:
            for filt in [False, True]:
                r, tr, hold = simulate(O, C, names, dead, K, look, filt, COST)
                r, tr = r.loc[ix], tr.loc[ix]
                p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                rows.append(((K, look, filt), p, r, tr, hold))
                print(f"| {K} | {look} | {'on' if filt else 'off'} | {f(p['train'])} | {f(p['val'])} |")
    (K, look, filt), p, r1, tr1, hold = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _ = simulate(O, C, names, dead, K, look, filt, 2 * COST)
    r2, tr2 = r2.loc[ix], tr2.loc[ix]
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: K={K}, lookback={look}, filter={'on' if filt else 'off'}; "
          f"validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |\n|---|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(bs[k])} | {f(be[k])} |")
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f})")
    ntr = int(tr1.sum())
    print(f"Total trades (new name entries, all segments): {ntr}")
    hk = [d for d in hold if d >= tt[0]]
    print(f"Test weeks in SHY: {sum(hold[d] == ['SHY'] for d in hk)} of {len(hk)}")
    lastd = max(hold); print(f"Latest book (entered {lastd:%Y-%m-%d}): {hold[lastd]}")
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
    print("6 fills: decide at week's last close, trade next open -> True")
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
    # Bankruptcy stress (crude): assume the strategy held each missing bankrupt name at weight 1/K when it went to 0.
    rs = r1.copy()
    for t, d in BANKRUPT.items():
        d = rs.index[rs.index.searchsorted(pd.Timestamp(d))]
        rs.loc[d] = (1 + rs.loc[d]) * (1 - 1.0 / K) - 1
    print(f"\n## Bankruptcy stress (not used for selection)\n\nCrude adjustment: one extra -1/K (= {-1/K:.0%}) "
          f"portfolio hit on each missing bankruptcy date {BANKRUPT} (assumes the loser-buyer held each name into "
          "its wipe-out; plausible for LEH/GM, which were repeatedly among the weekly worst before failing).\n")
    print("| segment | strategy (5 bps) | stressed | SPY |\n|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {f(p[k])} | {f(perf(rs.loc[s], tr1.loc[s]))} | {f(bs[k])} |")
    # Universe sensitivity: H26's uncertain extra names
    O2, C2, names2, _, dead2 = h26.load(h26.UNCERTAIN_EXTRA)
    rr, tt2, _ = simulate(O2, C2, names2, dead2, K, look, filt, COST)
    print(f"\n## Sensitivity (not used for selection): chosen rule + uncertain extra names {h26.UNCERTAIN_EXTRA}\n")
    print("| segment | strategy | SPY |\n|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {f(perf(rr.loc[s], tt2.loc[s]))} | {f(bs[k])} |")
