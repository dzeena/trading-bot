"""Research run 2027-01-01 (c) -- H54: distance-method pairs trading on large-cap stocks, LONG LEG ONLY, on the
reconstructed S&P 100 (OEX) universe as of 2005-01-01 (H26 universe).

Evidence: Gatev, Goetzmann & Rouwenhorst (2006), "Pairs Trading: Performance of a Relative-Value Arbitrage Rule",
Review of Financial Studies 19(3); Do & Faff (2010), "Does Simple Pairs Trading Still Work?", Financial Analysts
Journal 66(4) (weaker after 2002, strong in turbulent periods such as 2000-02 and 2007-09).
Differs from H30 (2026-12-22b, ETF-ratio z-score reversion, REJECTED): single stocks, formation by minimum sum of
squared differences of normalized prices, spread scaled by its formation-period std.

UNIVERSE / PRICES: reused verbatim from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) via importlib
(OEX2005 list, MAP, NODATA incl. BANKRUPT GM/LEH/EK/RSH, spin-off REPAIRS, load()). Survivorship caveats as H26.
SECTORS (same-sector variant): GICS sectors as of ~2005 (pre-2016 Real Estate, pre-2018 Communication Services),
assigned from memory for the 68 held names; these large caps have unambiguous sectors, so the assignment is reliable
(WY = Materials in 2005, CMCSA/DIS = Consumer Discretionary, T/VZ = Telecom Services). Fixed over time.

RULES: periods start on the first trading day of each January and July, 2005-01 .. today.
  Formation = the prior 12 calendar months. Eligible: names with no missing close in formation. Normalize each close
  to 1 at the formation start; SSD over formation for every pair (same sector only, if that variant is on); greedily
  take the smallest SSD pair, remove both names, repeat until P pairs. sigma = std of the formation spread.
  Trading = the next 6 months. Prices renormalized to 1 at the last formation close (GGR). At each close t:
  s = Na - Nb; if the pair is not open and |s| > k*sigma (and, after a time-stop exit, |s| has first come back
  inside k*sigma), it signals; buy the LOWER normalized stock (laggard) at the next open with one slot = 1/M of
  equity (M = 5, shared across all pairs). More signals than free slots -> largest |s|/sigma first.
  Exit at the next open after the close where the normalized prices cross (sign of s flips or is 0), or at the open
  20 trading days after entry, or at the first open of the next period (all positions closed at period end).
  Cash in T-bills (^IRX / 252). Costs 5 bps/side on stock trades (and 10 bps).
Grid P {10, 20} x k {2.0, 2.5} x same-sector {off, on} = 8; chosen on TRAIN Sharpe above T-bills. Validation:
ret > 0 and Sharpe above T-bills > 0.5 (mostly-cash rule, PROTOCOL). Test reported once. 60/20/20 of
2005-01-03..today; TRAIN (2005..~2018, incl. 2008) doubles as the older-data check -- IN-SAMPLE, not unseen.
Usage: python research/runs/2027_01_01c_stock_pairs.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
segments = h26.segments
START = h26.START
COST = 0.0005
M = 5
MAXH = 20
SECTOR = {
    **dict.fromkeys("AA ATI DD IP WY".split(), "Materials"),
    **dict.fromkeys("AEP ETR EXC SO".split(), "Utilities"),
    **dict.fromkeys("AIG ALL AXP BAC C HIG JPM MS USB WFC".split(), "Financials"),
    **dict.fromkeys("AMGN BAX BMY CI JNJ MDT MRK PFE ABT".split(), "Health Care"),
    **dict.fromkeys("BA FDX GD GE HON MMM NSC ROK RTX".split(), "Industrials"),
    **dict.fromkeys("BKR CVX HAL SLB WMB XOM".split(), "Energy"),
    **dict.fromkeys("CL CPB KO MO PEP PG WMT".split(), "Consumer Staples"),
    **dict.fromkeys("CMCSA DIS F HD BBWI MCD".split(), "Consumer Discretionary"),
    **dict.fromkeys("DXC CSCO HPQ IBM INTC ORCL TXN UIS XRX MSFT".split(), "Information Technology"),
    **dict.fromkeys("T VZ".split(), "Telecom Services"),
}


def perf(r, rf, n_trades=0):
    eq = (1 + r).cumprod(); yrs = len(r) / 252; e = r - rf
    return dict(ret=eq.iloc[-1] - 1, cagr=eq.iloc[-1] ** (1 / yrs) - 1,
                sh=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
                xs=e.mean() / e.std() * np.sqrt(252) if e.std() > 0 else 0,
                dd=(eq / eq.cummax() - 1).min(), trades=int(n_trades))


def periods(idx, first):
    """List of (formation_start_i, trading_start_i, trading_end_i) index positions (end exclusive)."""
    starts = []
    y, m = first.year, first.month
    while True:
        d = pd.Timestamp(y, m, 1)
        if d > idx[-1]:
            break
        starts.append(d)
        m += 6
        if m > 12:
            m -= 12; y += 1
    out = []
    for i, d in enumerate(starts):
        ts = idx.searchsorted(d)
        te = idx.searchsorted(starts[i + 1]) if i + 1 < len(starts) else len(idx)
        fs = idx.searchsorted(d - pd.DateOffset(months=12))
        if ts < len(idx) and te > ts:
            out.append((fs, ts, te))
    return out


def form_pairs(C, names, fs, ts, P, sector):
    W = C[names].iloc[fs:ts]
    el = [t for t in names if W[t].notna().all()]
    N = (W[el] / W[el].iloc[0]).values
    n = len(el)
    d = []
    for i in range(n):
        diff = N[:, i + 1:] - N[:, [i]]
        ssd = (diff ** 2).sum(0)
        for jj, v in enumerate(ssd):
            j = i + 1 + jj
            if sector and SECTOR[el[i]] != SECTOR[el[j]]:
                continue
            d.append((v, i, j))
    d.sort()
    used, pairs = set(), []
    for v, i, j in d:
        if i in used or j in used:
            continue
        used |= {i, j}
        sig = np.std(N[:, i] - N[:, j], ddof=1)
        pairs.append((names.index(el[i]), names.index(el[j]), sig, v))
        if len(pairs) == P:
            break
    return pairs, [names.index(t) for t in el]


def simulate(O, C, names, rf, pers, P, k, sector, cost):
    idx = C.index; n = len(idx)
    Cn = C[names].ffill().values; On = O[names].values
    On = np.where(np.isnan(On), np.roll(Cn, 1, axis=0), On)
    rfv = rf.values
    pos = {}   # pair key -> dict(j=stock col, partner, dollars, entry_t, sign)
    cash = 1.0; eq_prev = 1.0
    ret = np.zeros(n); ent = np.zeros(n); expo = np.zeros(n); trades = []
    pending = []; exits = set()
    pinfo = {}  # t -> (pairs, eligible, base prices, period end)
    t_of_period = np.full(n, -1)
    for pi, (fs, ts, te) in enumerate(pers):
        pairs, el = form_pairs(C, names, fs, ts, P, sector)
        pinfo[pi] = (pairs, el, Cn[ts - 1].copy(), te)
        t_of_period[ts:te] = pi
    reset = {}  # pair key -> needs |s| back inside band before new entry
    for t in range(1, n):
        cash *= 1 + rfv[t]
        for key, p in pos.items():
            p["d"] *= On[t, p["j"]] / Cn[t - 1, p["j"]]
        # exits at open
        for key in list(pos):
            if key in exits:
                p = pos.pop(key)
                cash += p["d"] * (1 - cost)
                trades[p["tid"]]["exit_t"] = t
        exits = set()
        # entries at open
        if pending:
            eq_open = cash + sum(p["d"] for p in pos.values())
            for key, j, partner, pi in pending:
                amt = min(eq_open / M, cash)
                if amt <= 0:
                    break
                cash -= amt
                trades.append(dict(entry_t=t, exit_t=None, j=j, partner=partner, pi=pi, date=idx[t]))
                pos[key] = dict(j=j, partner=partner, d=amt * (1 - cost), entry_t=t, tid=len(trades) - 1, pi=pi)
                ent[t] += 1
            pending = []
        for key, p in pos.items():
            p["d"] *= Cn[t, p["j"]] / On[t, p["j"]]
        eq = cash + sum(p["d"] for p in pos.values())
        ret[t] = eq / eq_prev - 1; eq_prev = eq
        expo[t] = 1 - cash / eq
        if t + 1 >= n:
            continue
        pi = t_of_period[t]
        if pi < 0:
            continue
        pairs, el, base, te = pinfo[pi]
        last_day = (t == te - 1)
        cands = []
        for (a, b, sig, _) in pairs:
            key = (pi, a, b)
            s = Cn[t, a] / base[a] - Cn[t, b] / base[b]
            if key in pos:
                p = pos[key]
                lag_is_a = p["j"] == a
                crossed = (s >= 0) if lag_is_a else (s <= 0)
                timeout = (t + 1 - p["entry_t"]) >= MAXH
                if crossed or timeout or last_day:
                    exits.add(key)
                    if timeout and not crossed:
                        reset[key] = True
                continue
            if abs(s) <= k * sig:
                reset.pop(key, None)
                continue
            if reset.get(key) or last_day:
                continue
            j, partner = (b, a) if s > 0 else (a, b)
            cands.append((abs(s) / sig, key, j, partner, pi))
        staying = len(pos) - len(exits)
        free = M - staying
        if free > 0 and cands:
            cands.sort(key=lambda x: -x[0])
            pending = [(key, j, partner, pi) for _, key, j, partner, pi in cands[:free]]
    return (pd.Series(ret, index=idx), pd.Series(ent, index=idx), pd.Series(expo, index=idx), trades, pinfo)


def trade_diag(trades, On, pinfo, n):
    rows = []
    for tr in trades:
        e, x = tr["entry_t"], tr["exit_t"]
        if x is None:
            continue
        el = pinfo[tr["pi"]][1]
        lr = On[x, tr["j"]] / On[e, tr["j"]] - 1
        pr = On[x, tr["partner"]] / On[e, tr["partner"]] - 1
        ew = np.nanmean(On[x, el] / On[e, el] - 1)
        rows.append(dict(date=tr["date"], lag=lr, ls=lr - pr, lo=lr - ew, days=x - e))
    return pd.DataFrame(rows)


def tstat(x):
    x = np.asarray(x); return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else np.nan


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sh']:.2f} | {p['xs']:.2f} | {p['dd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    assert not dead, dead
    miss = [t for t in names if t not in SECTOR]
    assert not miss, miss
    irx = yf.download("^IRX", start=h26.LOAD_START, auto_adjust=True, progress=False)["Close"].squeeze()
    rf = (irx.reindex(C.index).ffill().bfill() / 100 / 252).fillna(0)
    ix = C.loc[START:].index
    seg = segments(ix)
    pers = periods(C.index, ix[0])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    rfi = rf.loc[ix]
    On = O[names].values; Cn = C[names].ffill().values
    On = np.where(np.isnan(On), np.roll(Cn, 1, axis=0), On)
    print("# H54 Distance-method stock pairs, long laggard only (S&P 100 as of 2005, reconstructed; H26 universe)\n")
    print(f"Universe: {len(names)} held names with Yahoo data (H26; {len(h26.NODATA)} of {len(h26.OEX2005)} listed "
          f"names missing, incl. BANKRUPT GM, LEH, EK, RSH). Mapped {h26.MAP}; spin-day repairs {h26.REPAIRS}.\n")
    print(f"Sectors (GICS ~2005, assigned from memory): " +
          "; ".join(f"{s}: {sum(1 for t in names if SECTOR[t] == s)}" for s in sorted(set(SECTOR.values()))) + "\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"{len(pers)} six-month trading periods. M={M} slots, time stop {MAXH} days, cost {COST:.2%}/side "
          f"(2x = {2*COST:.2%}). Cash earns T-bills (^IRX).\n")
    print("## Grid -- ret | CAGR | Sharpe | Sharpe above T-bills | maxDD | trades\n")
    print("| P | k | same sector | train | train expo | val |\n|---|---|---|---|---|---|")
    rows = []
    for P in [10, 20]:
        for k in [2.0, 2.5]:
            for sec in [False, True]:
                r, tr, ex, trades, pinfo = simulate(O, C, names, rf, pers, P, k, sec, COST)
                r, tr, ex = r.loc[ix], tr.loc[ix], ex.loc[ix]
                p = {kk: perf(r.loc[s], rfi.loc[s], tr.loc[s].sum()) for kk, s in seg.items()}
                rows.append(((P, k, sec), p, r, tr, ex, trades, pinfo))
                print(f"| {P} | {k} | {'on' if sec else 'off'} | {f(p['train'])} | {ex.loc[seg['train']].mean():.0%} "
                      f"| {f(p['val'])} |")
    (P, k, sec), p, r1, tr1, ex1, trades1, pinfo1 = max(rows, key=lambda x: x[1]["train"]["xs"])
    passed = p["val"]["ret"] > 0 and p["val"]["xs"] > 0.5
    r2, tr2, _, _, _ = simulate(O, C, names, rf, pers, P, k, sec, 2 * COST)
    r2, tr2 = r2.loc[ix], tr2.loc[ix]
    p2 = {kk: perf(r2.loc[s], rfi.loc[s], tr2.loc[s].sum()) for kk, s in seg.items()}
    bs = {kk: perf(spy.loc[s], rfi.loc[s], 1) for kk, s in seg.items()}
    be = {kk: perf(ew.loc[s], rfi.loc[s], 1) for kk, s in seg.items()}
    print(f"\n## Chosen on train Sharpe above T-bills: P={P}, k={k}, same-sector={'on' if sec else 'off'}; "
          f"validation (ret>0 & Sharpe above T-bills>0.5) passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | exposure | SPY B&H | EW hold-all |\n|---|---|---|---|---|---|")
    for kk, s in seg.items():
        print(f"| {kk} | {f(p[kk])} | {f(p2[kk])} | {ex1.loc[s].mean():.0%} | {f(bs[kk])} | {f(be[kk])} |")
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f}, val "
          f"{r1.loc[seg['val']].corr(spy.loc[seg['val']]):.2f})")
    ntr = int(tr1.sum())
    print(f"Total trades (entries, all segments): {ntr}")
    lastp = pinfo1[max(pinfo1)]
    print(f"Current period pairs: {[(names[a], names[b]) for a, b, _, _ in lastp[0]]}")

    D = trade_diag(trades1, On, pinfo1, len(C.index))
    print("\n## Per-trade decomposition (chosen rule, executed trades, open-to-open, before costs)\n")
    print("Laggard minus its pair partner = what the paper's long-short pair captures; laggard minus the equal-weight "
          "eligible universe = what a long-only laggard captures beyond the market. Naive t-stats (trades treated as "
          "independent; same-period trades are correlated).\n")
    print("| segment | trades | avg days | laggard raw | t | laggard - partner (L/S) | t | laggard - EW (long-only "
          "excess) | t | win rate raw |\n|---|---|---|---|---|---|---|---|---|---|")
    for kk, s in list(seg.items()) + [("all", ix)]:
        d = D[(D.date >= s[0]) & (D.date <= s[-1])]
        if len(d) < 2:
            print(f"| {kk} | {len(d)} | | | | | | | | |"); continue
        print(f"| {kk} | {len(d)} | {d.days.mean():.1f} | {d.lag.mean():+.2%} | {tstat(d.lag):.2f} | "
              f"{d.ls.mean():+.2%} | {tstat(d.ls):.2f} | {d.lo.mean():+.2%} | {tstat(d.lo):.2f} | "
              f"{(d.lag > 0).mean():.0%} |")
    print("\nSame decomposition, TRAIN, every grid variant (robustness, not used for selection):\n")
    print("| P | k | sector | trades | L/S | t | long-only excess | t |\n|---|---|---|---|---|---|---|---|")
    for (PP, kk2, ss), _p, _r, _tr, _ex, trs, pinf in rows:
        d = trade_diag(trs, On, pinf, len(C.index)); d = d[d.date <= seg["train"][-1]]
        print(f"| {PP} | {kk2} | {'on' if ss else 'off'} | {len(d)} | {d.ls.mean():+.2%} | {tstat(d.ls):.2f} | "
              f"{d.lo.mean():+.2%} | {tstat(d.lo):.2f} |")

    print("\n## Calendar-year returns (chosen rule, 5 bps)\n\n| year | strategy | SPY | EW-all | T-bills |\n|---|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye, yr_ = y(r1), y(spy), y(ew), y(rfi)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} | {yr_[yr]:+.1%} |")
    T, B, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    print("\n## Strict bar (test; Sharpe judged above T-bills because the rule is mostly in cash)\n")
    print(f"1 val passed & >=30 trades: val ret {p['val']['ret']:+.1%}, Sharpe above T-bills {p['val']['xs']:.2f}, "
          f"trades {ntr} -> {passed and ntr >= 30}")
    print(f"2 Sharpe (above T-bills) beats SPY by >=0.10: {T['xs']:.2f} vs {B['xs']:.2f} ({T['xs'] - B['xs']:+.2f}) "
          f"-> {T['xs'] - B['xs'] >= 0.10}   [raw {T['sh']:.2f} vs {B['sh']:.2f}]")
    print(f"3 2x-cost Sharpe above T-bills beats SPY: {T2['xs']:.2f} vs {B['xs']:.2f} -> {T2['xs'] > B['xs']}")
    c4 = T["ret"] >= 0.8 * B["ret"] or (T["dd"] >= B["dd"] / 2 and T["xs"] - B["xs"] >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {T['ret']:+.1%} vs {B['ret']:+.1%}, DD {T['dd']:.1%} "
          f"vs {B['dd']:.1%} -> {c4}")
    print(f"5 test maxDD within 20%: {T['dd']:.1%} -> {T['dd'] >= -0.20}")
    print("6 fills: decide at close, trade next open, exit at an open -> True")
    print(f"7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe above T-bills>0 & DD within 20%: "
          f"{Tr['xs']:.2f}, DD {Tr['dd']:.1%} -> {Tr['xs'] > 0 and Tr['dd'] >= -0.20}")
    print("\n## Higher-risk tier\n")
    print(f"1 val passed & >=30 trades: {passed and ntr >= 30}")
    print(f"2 test CAGR beats SPY: {T['cagr']:+.1%} vs {B['cagr']:+.1%} -> {T['cagr'] > B['cagr']}; "
          f"2x cost {T2['cagr']:+.1%} -> {T2['cagr'] > B['cagr']}")
    print(f"3 maxDD <=50% test ({T['dd']:.1%}) and train ({Tr['dd']:.1%}): "
          f"{T['dd'] >= -0.5 and Tr['dd'] >= -0.5}; train CAGR beats SPY: {Tr['cagr']:+.1%} vs "
          f"{Br['cagr']:+.1%} -> {Tr['cagr'] > Br['cagr']}")
    print("4 fills realistic -> True")
    print("\n## Bias caveats\n")
    print("- Universe reconstructed from memory (H26): 33 of 101 names missing, incl. bankrupt GM/LEH/EK/RSH. A "
          "laggard-buying rule is exactly the rule that would have bought collapsing names (e.g. LEH vs MS, GM vs F in "
          "2008), so missing bankruptcies flatter a long-only pairs rule more than most. Missing acquired names lose "
          "their takeover jumps (some would have been laggards that then jumped). Net: results are likely flattered.")
    print("- Fixed 2005 universe: no additions after 2005, so later large caps (AAPL, GOOGL, AMZN, NVDA...) never "
          "enter; the universe ages.")
    print("- Train doubles as the older-data check, so rule 7 is in-sample, not unseen.")
    print("- Sectors assigned from memory (2005 GICS), fixed; a few names changed sectors later (e.g. WY to Real "
          "Estate 2016, CMCSA/DIS/T/VZ to Communication Services 2018) -- only matters for the same-sector variant.")
    print("- Yahoo adjusted prices; unrepaired spin-offs (beyond H26's list) could create false divergences.")
    print("- Per-trade decomposition uses open-to-open returns before costs; the L/S column is what the paper's "
          "short leg would add, but shorting is not available/intended here (and borrow costs are ignored).")
