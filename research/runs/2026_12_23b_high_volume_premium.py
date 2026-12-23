"""Research run 2026-12-23 (b) -- H33: high-volume return premium in large caps, on the reconstructed S&P 100 (OEX)
universe as of 2005-01-01 (H26 universe).

Evidence: Gervais, Kaniel & Mingelgrin (2001) "The High-Volume Return Premium", J. Finance 56(3): stocks whose
trading volume is unusually high (vs their own recent history) tend to outperform over the following days-weeks
(visibility hypothesis). Related: Kaniel, Ozoguz & Starks (2012) international evidence.

UNIVERSE / PRICES: reused verbatim from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) via importlib:
OEX2005 list, ticker MAP, NODATA (missing names incl. BANKRUPT GM/LEH/EK/RSH), spin-off REPAIRS, delisting rule
and load(). Survivorship caveats as in H26 (bankrupt names missing -> results flattered).
VOLUME: downloaded separately with yfinance for the same mapped tickers. Only each stock's OWN volume relative to its
OWN trailing 50-day window is used (robust to scale/split-adjustment differences; Yahoo volumes appear
split-adjusted, e.g. WMT 2024-02-26). Signals on the spin-off repair days are dropped.

RULES: at each close t, stock i signals if V_i,t > the (1-q) quantile of V_i over the previous 50 trading days
(t-50..t-1, >= 40 valid days) AND (variant "up") its close-to-close return on t is > 0. Buy signaled names at the
next open, each at 1/M of portfolio equity (M = 5 slots), at most M positions at once; if more signal than free
slots, take the highest volume ratio (V_t / mean of previous 50 days); names already held are skipped. Hold H
trading days, sell at the open of day entry+H. Uninvested cash sits in SHY. Costs 5 bps/side on every stock and SHY
leg (also 10 bps).
Grid q {0.10, 0.05} x cond {up, any} x H {5, 10} = 8; choose on TRAIN Sharpe; validation needs ret > 0 and
Sharpe > 0.5; test reported once. Segments 60/20/20 of 2005-01-03..today. TRAIN (2005..~2018, incl. 2008) doubles
as the older-data check -- it is IN-SAMPLE (params were chosen on it), not unseen.
Usage: python research/runs/2026_12_23b_high_volume_premium.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
perf, segments = h26.perf, h26.segments
START = h26.START
COST = 0.0005
M = 5
LB = 50


def load_volume(names, index):
    d = yf.download(names, start=h26.LOAD_START, auto_adjust=True, progress=False, threads=True)
    V = d["Volume"].reindex(index)[names].astype(float)
    V = V.where(V > 0)
    return V


def signals(C, V, names, dead, q, cond):
    """Boolean signal matrix and volume ratio at each close (index = C.index, columns = names)."""
    Cn = C[names]
    thr = V.rolling(LB, min_periods=40).quantile(1 - q).shift(1)
    avg = V.rolling(LB, min_periods=40).mean().shift(1)
    ratio = V / avg
    sig = (V > thr) & V.notna() & thr.notna()
    r1 = Cn / Cn.shift(1) - 1
    if cond == "up":
        sig &= r1 > 0
    sig &= Cn.notna()
    for t, day in h26.REPAIRS:
        if t in sig:
            sig.loc[pd.Timestamp(day), t] = False
    for t, dl in dead.items():
        sig.loc[sig.index >= dl, t] = False
    return sig, ratio


def simulate(O, C, names, sig, ratio, H, cost):
    idx = C.index; n = len(idx)
    Cn = C[names].ffill().values; On = O[names].values
    On = np.where(np.isnan(On), np.roll(Cn, 1, axis=0), On)  # missing open -> previous close
    sc, so = C["SHY"].ffill().values, O["SHY"].values
    so = np.where(np.isnan(so), np.roll(sc, 1), so)
    S, R = sig.values, ratio.values
    pos = {}  # col -> [dollars, exit_day, entry_day]
    shy = 1.0; eq_prev = 1.0
    ret = np.zeros(n); ent = np.zeros(n); expo = np.zeros(n); trades = []
    pending = []
    for t in range(1, n):
        # overnight
        for j, p in pos.items():
            g = On[t, j] / Cn[t - 1, j]; p[0] *= g if np.isfinite(g) else 1.0
        g = so[t] / sc[t - 1]; shy *= g if np.isfinite(g) else 1.0
        # exits at open
        for j in [j for j, p in pos.items() if p[1] == t]:
            d, _, e = pos.pop(j)
            shy += d * (1 - cost) * (1 - cost)  # stock sell + SHY buy
        # entries at open
        if pending:
            eq_open = shy + sum(p[0] for p in pos.values())
            for j in pending:
                amt = min(eq_open / M, shy)
                if amt <= 0:
                    break
                shy -= amt
                pos[j] = [amt * (1 - cost) * (1 - cost), t + H, t]  # SHY sell + stock buy
                ent[t] += 1
                trades.append((idx[t], names[j], t))
            pending = []
        # intraday
        for j, p in pos.items():
            g = Cn[t, j] / On[t, j]; p[0] *= g if np.isfinite(g) else 1.0
        g = sc[t] / so[t]; shy *= g if np.isfinite(g) else 1.0
        eq = shy + sum(p[0] for p in pos.values())
        ret[t] = eq / eq_prev - 1; eq_prev = eq
        expo[t] = 1 - shy / eq
        # decide at close t for open t+1
        if t + 1 < n:
            staying = [j for j, p in pos.items() if p[1] != t + 1]
            free = M - len(staying)
            if free > 0:
                cand = np.where(S[t])[0]
                cand = [j for j in cand if j not in staying and np.isfinite(R[t, j])]
                cand.sort(key=lambda j: -R[t, j])
                pending = cand[:free]
    return pd.Series(ret, index=idx), pd.Series(ent, index=idx), pd.Series(expo, index=idx), trades


def event_study(O, C, names, sig, H, ix):
    """Average H-day open-to-open return after each signal (entry open t+1, exit open t+1+H) minus the equal-weight
    universe over the same window. Returns per-event DataFrame."""
    Cn = C[names].ffill(); On = O[names].where(O[names].notna(), Cn.shift(1))
    fwd = On.shift(-(1 + H)) / On.shift(-1) - 1
    alive = C[names].notna()
    ewf = fwd.where(alive).mean(axis=1)
    ex = fwd.sub(ewf, axis=0)
    s = sig.loc[ix]
    st = s.stack(); st = st[st]
    e = ex.loc[ix].stack().reindex(st.index).dropna()
    return e


def nw_t(x, lags):
    x = x - x.mean(); n = len(x); g0 = (x * x).sum() / n; v = g0
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (x[k:] * x[:-k]).sum() / n
    return v


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    V = load_volume(names, C.index)
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    nov = [t for t in names if V[t].loc[START:].notna().sum() < 1000]
    print("# H33 High-volume return premium (S&P 100 as of 2005, reconstructed; H26 universe)\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs (signals dropped that day) {h26.REPAIRS}. Missing "
          f"{len(h26.NODATA)} names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    if nov:
        print(f"Names with < 1000 days of volume data: {nov}\n")
    print(f"Delisted during sample (sold at last close): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"M={M} slots, volume lookback {LB} days. Cost {COST:.2%}/side on stock and SHY legs (2x = {2*COST:.2%}).\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades ; exposure = avg fraction in stocks\n")
    print("| q | cond | H | train | train expo | val |\n|---|---|---|---|---|---|")
    rows = []
    for q in [0.10, 0.05]:
        for cond in ["up", "any"]:
            sig, ratio = signals(C, V, names, dead, q, cond)
            for H in [5, 10]:
                r, tr, ex, trades = simulate(O, C, names, sig, ratio, H, COST)
                r, tr, ex = r.loc[ix], tr.loc[ix], ex.loc[ix]
                p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                rows.append(((q, cond, H), p, r, tr, ex, trades, sig, ratio))
                print(f"| top {q:.0%} | {cond} | {H} | {f(p['train'])} | {ex.loc[seg['train']].mean():.0%} | "
                      f"{f(p['val'])} |")
    (q, cond, H), p, r1, tr1, ex1, trades1, sig1, ratio1 = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _, _ = simulate(O, C, names, sig1, ratio1, H, 2 * COST)
    r2, tr2 = r2.loc[ix], tr2.loc[ix]
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: q=top {q:.0%}, cond={cond}, H={H}, M={M}; validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | exposure | SPY B&H | EW hold-all |\n|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {ex1.loc[s].mean():.0%} | {f(bs[k])} | {f(be[k])} |")
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f}, val "
          f"{r1.loc[seg['val']].corr(spy.loc[seg['val']]):.2f})")
    ntr = int(tr1.sum())
    print(f"Total trades (entries, all segments from {START}): {ntr}")
    nsig = int(sig1.loc[ix].values.sum())
    print(f"Signals (all names, all segments): {nsig}; per day avg {nsig / len(ix):.2f}")
    lt = [x for x in trades1 if x[0] >= ix[-1] - pd.Timedelta(days=20)]
    print(f"Latest entries: {[(f'{d:%Y-%m-%d}', nm) for d, nm, _ in lt[-8:]]}")

    print(f"\n## Event study: {H}-day open-to-open excess return vs equal-weight universe after each signal "
          f"(chosen q/cond)\n")
    print("Entry next open, exit open H days later. Naive t-stat treats events as independent (they are not: same-day "
          "events cluster and windows overlap). Clustered: average excess per signal date, Newey-West t-stat with "
          f"{H} lags over dates.\n")
    print("| segment | events | mean excess | naive t | dates | date-mean excess | NW t (dates) |\n|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        e = event_study(O, C, names, sig1, H, s)
        dm = e.groupby(level=0).mean()
        x = dm.values
        tn = e.mean() / (e.std() / np.sqrt(len(e)))
        tnw = x.mean() / np.sqrt(nw_t(x, H) / len(x))
        print(f"| {k} | {len(e)} | {e.mean():+.2%} | {tn:.2f} | {len(dm)} | {dm.mean():+.2%} | {tnw:.2f} |")
    # also for all 4 q/cond variants on train (to show robustness, not for selection)
    print("\nAll signal variants, TRAIN only, H-day excess (date-clustered mean, NW t):\n")
    print("| q | cond | H | events | date-mean excess | NW t |\n|---|---|---|---|---|---|")
    for (qq, cc, hh), *_rest in rows:
        sg = _rest[5]
        e = event_study(O, C, names, sg, hh, seg["train"]); dm = e.groupby(level=0).mean().values
        print(f"| top {qq:.0%} | {cc} | {hh} | {len(e)} | {dm.mean():+.2%} | "
              f"{dm.mean() / np.sqrt(nw_t(dm, hh) / len(dm)):.2f} |")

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
    print("6 fills: decide at close, trade next open, exit at an open -> True")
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
    print("\n## Bias caveats\n")
    print("- Universe reconstructed from memory (H26); 33 of 101 names missing, incl. bankrupt GM/LEH/EK/RSH whose "
          "collapses came with very high volume (often on down days; an 'any'-day rule could have bought them). "
          "Missing acquired names lose their (high-volume, positive) takeover days. Net direction unclear, but "
          "survivorship flatters a long-only stock rule.")
    print("- Train doubles as the older-data check, so rule 7 is in-sample, not an unseen-period test.")
    print("- Costs are charged on the SHY legs too (as H31), so each 10-day round trip costs 20 bps on its 20% slot "
          "(about 4-5%/yr of drag at 5 bps). Charging only the stock legs would halve that; it would not change the "
          "verdict (validation fails, and the event study shows no excess return after signals).")
    print("- Volume from Yahoo (consolidated, split-adjusted as far as checked); not point-in-time vendor data.")
    print("- Opens from Yahoo adjusted data; real open auction fills may differ. 5 bps/side is optimistic for "
          "$500 accounts only in that fractional-share fills may be worse; large caps are liquid.")
