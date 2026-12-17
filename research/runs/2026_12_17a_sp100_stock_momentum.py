"""Research run 2026-12-17 (a) -- H26: large-cap stock momentum (12-1, top-N monthly) on a point-in-time
S&P 100 (OEX) universe as of 2005-01-01.

Same rules/engine as H25 (research/runs/2026_12_16f_dow_stock_momentum.py), broader universe.

UNIVERSE RECONSTRUCTION (from memory -- the official S&P constituent history and the iShares OEF N-Q holdings on
sec.gov could not be fetched from this environment). The list below has 101 names for 100 slots, so at least one
name is wrong; additional names that MAY have been members and are NOT included (uncertain): AAPL, GS, UNH, TGT,
LOW, WAG, QCOM, WB (Wachovia), FNM, COP, OXY, UPS, LLY, SLE, DAL, Q (Qwest), FON (Sprint). Least certain of the
included: GD, CPB, CI, HIG, AES, BLS, ATI, UIS, ROK, CSC. Bank One (ONE) is NOT included (merged into JPM July 2004).

Ticker mapping to continuing Yahoo histories:
  SBC -> T (SBC took the T ticker in 2005), UTX -> RTX (as H25), LTD (The Limited) -> BBWI (L Brands -> Bath & Body
  Works, same legal entity), BHI (Baker Hughes) -> BKR (Yahoo BKR history pre-2017 is Baker Hughes Inc; checked
  2005-01-03 close ~41), CSC (Computer Sciences) -> DXC (Yahoo DXC history pre-2017 is CSC; continuous across the
  2017-04 merger), AA stitched old Alcoa/new Alcoa Corp (as H25), ATI (Allegheny Technologies -> ATI Inc).
NO usable Yahoo data (cannot be ranked or held; universe shrinks):
  acquired / taken private (exits usually at a premium -> missing them mostly understates nothing we can know,
  but their pre-deal runs are lost): AVP (Natura 2020), BDK (Stanley 2010), BNI (Berkshire 2010), BUD (InBev 2008;
  Yahoo BUD is the AB InBev ADR from 2009), CCU (Clear Channel LBO 2008; Yahoo CCU is now a Chilean brewer), DELL
  (LBO 2013; Yahoo DELL is Dell Technologies from 2016), DOW (old Dow Chemical -> DowDuPont 2017; Yahoo DOW is the
  2019 spin), EMC (Dell 2016; Yahoo EMC is another issuer), EP (El Paso -> Kinder Morgan 2012; Yahoo EP reused),
  G (Gillette -> P&G 2005; Yahoo G is Genpact), HCA (LBO 2006; Yahoo HCA is the 2011 re-IPO), HET (Harrah's LBO
  2008), HNZ (Heinz 2013), MAY (Federated 2005), MER (BofA 2009, fire sale), NSM (TI 2011), NXTL (Sprint 2005),
  RTN (UTX 2020), S (Sears -> Kmart 2005; Yahoo S reused), T (old AT&T Corp -> SBC 2005; the T ticker is SBC's),
  TOY (LBO 2005), TWX (AT&T 2018), TYC (Tyco -> merged with Johnson Controls 2016; whether Yahoo JCI history is
  Tyco's is unclear, so excluded), VIA (old Viacom -> CBS -> Paramount; no continuous Yahoo history), WYE (Pfizer
  2009), BLS (BellSouth -> AT&T 2006), LU (Lucent -> Alcatel 2006, poor exit).
  bankrupt (large negative exits missing -> results flattered): GM (2009), LEH (2008), EK (2012), RSH (2015).
  survivors that Yahoo currently returns no data for (download glitch, not delisting): BK, AES.
The universe is fixed: names stay eligible while Yahoo has data. Generic delisting rule: a name whose data ends
before today is sold at its last close (prices forward-filled -> zero return) and never ranked again.

Spin-off repairs (event-day close-to-close return set to 0): H25's list + XRX 2017-01-03 (Conduent spin with
1:4 reverse split, +37.6% adjusted jump).

Rules: at each month-end close rank the available names by 12-1 momentum; hold the top N equal-weight from the next
open for one month. Optional filter: only hold stocks if SPY's month-end close > its 10-month SMA, else 100% SHY.
Grid N {5, 10, 20} x filter {off, on} = 6. Costs 5 bps/side. Choose on TRAIN Sharpe; validation needs ret > 0 and
Sharpe > 0.5; test reported once. Train (2005..~2018, incl. 2008) doubles as the older-data check (IN-SAMPLE).
Usage: python research/runs/2026_12_17a_sp100_stock_momentum.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments
COST = 0.0005
# 101 names (original 2005 tickers)
OEX2005 = ("AA AEP AES AIG ALL AMGN ATI AVP AXP BA BAC BAX BDK BHI BK BMY BNI BUD C CCU CI CL CMCSA CPB CSC CSCO "
           "CVX DD DELL DIS DOW EK EMC EP ETR EXC F FDX G GD GE GM HAL HCA HD HET HIG HNZ HON HPQ IBM INTC IP JNJ "
           "JPM KO LEH LTD LU MAY MCD MDT MER MMM MO MRK MS MSFT NSC NSM NXTL ORCL PEP PFE PG ROK RSH RTN S SBC SLB "
           "SO T TOY TWX TXN TYC UIS USB UTX VIA VZ WFC WMB WMT WY XOM XRX ABT WYE BLS").split()
MAP = {"SBC": "T", "UTX": "RTX", "LTD": "BBWI", "BHI": "BKR", "CSC": "DXC"}
NODATA = {  # original ticker -> reason
    **{t: "acquired/private, no Yahoo history" for t in
       "AVP BDK BNI HET HNZ MAY MER NSM NXTL RTN TOY TWX WYE BLS".split()},
    **{t: "acquired/private; Yahoo ticker now a different security" for t in
       "BUD CCU DELL DOW EMC EP G HCA S".split()},
    "T": "old AT&T Corp (acq. by SBC 2005); T ticker is SBC's", "TYC": "Tyco: Yahoo continuation unclear",
    "VIA": "old Viacom->CBS->Paramount: no continuous history", "LU": "Lucent->Alcatel 2006; ticker reused",
    **{t: "BANKRUPT, no data" for t in "GM LEH EK RSH".split()},
    **{t: "survivor, Yahoo returns no data today (glitch)" for t in "BK AES".split()},
}
UNCERTAIN_EXTRA = "AAPL GS UNH TGT LOW QCOM COP OXY UPS LLY".split()   # sensitivity only, not used for decisions
REPAIRS = [("DD", "2019-06-03"), ("HPQ", "2015-11-02"), ("T", "2022-04-11"), ("MMM", "2024-04-01"),
           ("GE", "2023-01-04"), ("XRX", "2017-01-03")]
START, LOAD_START = "2005-01-01", "2003-06-01"


def load(extra=()):
    names = [MAP.get(t, t) for t in OEX2005 if t not in NODATA] + list(extra)
    d = yf.download(names + ["SPY", "SHY"], start=LOAD_START, auto_adjust=True, progress=False, threads=True)
    O, C = d["Open"].copy(), d["Close"].copy()
    C = C.dropna(how="all", subset=["SPY"]); O = O.loc[C.index]
    bad = [t for t in names if t not in C or C[t].loc[:"2004-06-30"].notna().sum() < 100]
    names = [t for t in names if t not in bad]
    for t, day in REPAIRS:
        day = pd.Timestamp(day); i = C.index.get_loc(day)
        k = C[t].iloc[i] / C[t].iloc[i - 1]
        O.loc[O.index < day, t] *= k; C.loc[C.index < day, t] *= k
    last = C.index[-1]; dead = {}
    for t in names:
        s = C[t].dropna()
        if s.index[-1] < last - pd.Timedelta(days=10):
            dead[t] = s.index[-1]
            C.loc[C.index > s.index[-1], t] = s.iloc[-1]; O.loc[O.index > s.index[-1], t] = s.iloc[-1]
    return O, C, names, bad, dead


def build(C, names, dead, N, filt):
    idx = C.index
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    mc = C.loc[me]
    alive = C[names].loc[me].notna()
    for t, dl in dead.items():
        alive.loc[alive.index >= dl, t] = False
    mom = mc[names].shift(1) / mc[names].shift(12) - 1
    spy_ok = mc["SPY"] > mc["SPY"].rolling(10).mean()
    cols = names + ["SHY"]
    tgt = pd.DataFrame(np.nan, index=idx, columns=cols)
    for d in me[12:]:
        w = pd.Series(0.0, index=cols)
        if filt and not spy_ok.loc[d]:
            w["SHY"] = 1.0
        else:
            m = mom.loc[d][alive.loc[d]].dropna()
            top = m.sort_values(ascending=False).index[:N]
            w[top] = 1.0 / len(top)
        tgt.loc[d] = w
    iw = tgt.ffill().shift(1).fillna(0)
    return iw.shift(1).fillna(0), iw


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def backtest(O, C, names, dead, N, filt, ix, cost):
    cols = names + ["SHY"]
    on, iw = build(C, names, dead, N, filt)
    on, iw = on.loc[ix], iw.loc[ix]
    Ci = C[cols].loc[ix]
    r, tr = run(O[cols].loc[ix].fillna(Ci), Ci.ffill(), on, iw, cost)
    return r, tr, iw


if __name__ == "__main__":
    O, C, names, bad, dead = load()
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(1).fillna(0).loc[ix]
    print("# H26 S&P 100 (OEX, as of 2005-01-01, reconstructed) stock momentum (12-1), top-N monthly\n")
    print(f"Reconstructed list: {len(OEX2005)} names (100 slots -> at least one wrong). Held universe: {len(names)} "
          f"names with Yahoo data. Mapped: {MAP}. Spin-day repairs: {REPAIRS}.\n")
    print(f"No usable data ({len(NODATA)}): " + "; ".join(f"{k} ({v})" for k, v in NODATA.items()) + "\n")
    if bad:
        print(f"Dropped at load (no pre-2004-07 history): {bad}\n")
    print(f"Delisted during sample (sold at last close): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side.\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| N | trend filter | train | val |\n|---|---|---|---|")
    rows = []
    for N in [5, 10, 20]:
        for filt in [False, True]:
            r, tr, iw = backtest(O, C, names, dead, N, filt, ix, COST)
            p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
            rows.append(((N, filt), p, r, tr, iw))
            print(f"| {N} | {'on' if filt else 'off'} | {f(p['train'])} | {f(p['val'])} |")
    (N, filt), p, r1, tr1, iw = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _ = backtest(O, C, names, dead, N, filt, ix, 2 * COST)
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: N={N}, trend filter={'on' if filt else 'off'}; validation passed: {passed}\n")
    print("| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |\n|---|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(bs[k])} | {f(be[k])} |")
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f})")
    print(f"Total trades (new entries, all segments): {int(tr1.sum())}")
    held = iw.loc[tt]
    print(f"Test months in SHY: {(held['SHY'].groupby(held.index.to_period('M')).first() > 0).sum()} of "
          f"{held.index.to_period('M').nunique()}")
    last = iw.iloc[-1]; print(f"Current holdings (from last month-end): {sorted(last[last > 0].index)}")
    print("\n## Calendar-year returns\n\n| year | strategy | SPY | EW-all |\n|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye = y(r1), y(spy), y(ew)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} |")
    T, B, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    ntr = int(tr1.sum())
    print("\n## Strict bar (test)\n")
    print(f"1 val passed & >=30 trades: {passed and ntr >= 30}")
    print(f"2 Sharpe beats SPY by >=0.10: {T['sharpe'] - B['sharpe']:+.2f} -> {T['sharpe'] - B['sharpe'] >= 0.10}")
    print(f"3 2x-cost Sharpe beats SPY: {T2['sharpe']:.2f} vs {B['sharpe']:.2f} -> {T2['sharpe'] > B['sharpe']}")
    c4 = T["ret"] >= 0.8 * B["ret"] or (T["maxdd"] >= B["maxdd"] / 2 and T["sharpe"] - B["sharpe"] >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {T['ret']:+.1%} vs {B['ret']:+.1%} -> {c4}")
    print(f"5 test maxDD within 20%: {T['maxdd']:.1%} -> {T['maxdd'] >= -0.20}")
    print("6 fills: decide at month-end close, trade next open -> True")
    print(f"7 older-data (train 2005.., IN-SAMPLE) Sharpe>0 & DD within 20%: Sharpe {Tr['sharpe']:.2f}, "
          f"DD {Tr['maxdd']:.1%} -> {Tr['sharpe'] > 0 and Tr['maxdd'] >= -0.20}")
    print("\n## Higher-risk tier\n")
    print(f"1 val passed & >=30 trades: {passed and ntr >= 30}")
    print(f"2 test CAGR beats SPY: {T['cagr']:+.1%} vs {B['cagr']:+.1%} -> {T['cagr'] > B['cagr']}; "
          f"2x cost {T2['cagr']:+.1%} -> {T2['cagr'] > B['cagr']}")
    print(f"3 maxDD <=50% test ({T['maxdd']:.1%}) and train ({Tr['maxdd']:.1%}): "
          f"{T['maxdd'] >= -0.5 and Tr['maxdd'] >= -0.5}; train CAGR beats SPY: {Tr['cagr']:+.1%} vs "
          f"{Br['cagr']:+.1%} -> {Tr['cagr'] > Br['cagr']}")
    print("4 fills realistic -> True")
    # sensitivity: add possible-but-uncertain members (NOT used for any decision)
    O2, C2, names2, _, dead2 = load(UNCERTAIN_EXTRA)
    print(f"\n## Sensitivity (not used for selection): chosen rule with uncertain extra names {UNCERTAIN_EXTRA}\n")
    print("| segment | strategy | SPY |\n|---|---|---|")
    rs, trs, _ = backtest(O2, C2, names2, dead2, N, filt, ix, COST)
    for k, s in seg.items():
        print(f"| {k} | {f(perf(rs.loc[s], trs.loc[s]))} | {f(bs[k])} |")
