"""Research run 2026-12-16 (f) -- H25: large-cap stock momentum (Jegadeesh & Titman 1993) on a point-in-time universe.

Universe (fixed, point-in-time): the 30 Dow Jones Industrial Average members as of 2005-01-01 (after the April 2004
change that added AIG, PFE, VZ and removed T (old AT&T Corp), EK, IP):
  MMM, AA, MO, AXP, AIG, SBC (now T), BA, CAT, C, KO, DD, XOM, GE, GM, HPQ, HD, HON, INTC, IBM, JNJ, JPM, MCD, MRK,
  MSFT, PFE, PG, UTX (now RTX), VZ, WMT, DIS.
The universe is NOT updated for later index changes: names stay eligible as long as Yahoo has data for them.

Ticker mapping (Yahoo, auto-adjusted daily OHLC):
  SBC -> T     (SBC bought AT&T Corp in 2005 and took the T ticker; Yahoo's T history is SBC's)
  UTX -> RTX   (UTX was the legal survivor of the 2020 Raytheon merger; Yahoo's RTX history is UTX's, spin-offs of
                Carrier/Otis handled by Yahoo as split-factor adjustments)
  AA  -> AA    (Yahoo stitches old Alcoa (pre 2016-11) onto the new Alcoa Corp spun off in 2016. Old Alcoa's legal
                successor is Arconic -> Howmet (HWM), whose Yahoo history only starts 2016-11. So after 2016-11 we track
                the Alcoa Corp piece, not the Arconic/Howmet piece. Approximation.)
  DD  -> DD    (DuPont -> DowDuPont 2017 -> DuPont de Nemours 2019; Dow and Corteva spins adjusted by Yahoo)
  GM  -> NONE  (old General Motors went bankrupt in 2009; Yahoo has NO data for it -- "GM" on Yahoo starts 2010-11 and
                is the new company, a different security. Old GM cannot be ranked or held at all, so it is EXCLUDED:
                the universe is effectively 29 names. Its 2005-2009 collapse (it could never have ranked top-N on
                12-1 momentum for long, but it is a loser a real investor could have held) is NOT captured, so
                results are somewhat optimistic.)
Generic rule for delisted names: a name whose data ends before today is treated as sold at its last available
close (prices forward-filled -> zero return afterwards) and is not ranked after that. (No name in the mapped
universe needs it, because Yahoo has no data at all for old GM.)

Data repairs: Yahoo models spin-offs as split factors; on a few spin-off days the adjusted series shows an
implausible one-day jump. On these days the close-to-close return is set to 0 (earlier prices rescaled):
  DD 2019-06-03 (Corteva spin + 1:3 reverse split, +17.8% adjusted jump), HPQ 2015-11-02 (HPE spin, +13%),
  T 2022-04-11 (WBD spin, +7.7%), MMM 2024-04-01 (Solventum spin, +6%), GE 2023-01-04 (GE HealthCare spin, +5.8%).

Rules: at each month-end close rank the available names by 12-1 momentum (return from month-end t-12 to month-end
t-1, skipping the latest month); hold the top N equal-weight from the next open for one month.
Trend filter (optional): only hold stocks if SPY's month-end close > its 10-month SMA of month-end closes, else 100% SHY.
Grid: N in {3, 5, 8} x filter {off, on} = 6 combos. Costs 5 bps per side (on every weight change).
Engine: research/runs/2026_12_05_etf_effects.py run()/perf()/segments() (60/20/20 by date; decide at close, trade
at next open). Weights are held constant within the month (i.e. daily rebalanced to equal weight, a small
simplification). Params chosen on TRAIN Sharpe; validation needs return > 0 and Sharpe > 0.5; test reported once.

Bias caveats: (1) old GM's bankruptcy is missing; (2) the 2005 Dow list is itself a list of firms that had already
succeeded (large, mature), but it is fixed in advance so later winners (AAPL, NVDA, ...) are not included;
(3) Yahoo spin-off adjustments are imperfect (see repairs); (4) AA after 2016 follows the spun-off piece.
Usage: python research/runs/2026_12_16f_dow_stock_momentum.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments
COST = 0.0005
DOW2005 = ["MMM", "AA", "MO", "AXP", "AIG", "T", "BA", "CAT", "C", "KO", "DD", "XOM", "GE", "GM", "HPQ", "HD",
           "HON", "INTC", "IBM", "JNJ", "JPM", "MCD", "MRK", "MSFT", "PFE", "PG", "RTX", "VZ", "WMT", "DIS"]
MAP_NOTE = {"T": "SBC->T", "RTX": "UTX->RTX", "AA": "AA (stitched old Alcoa/new Alcoa Corp)", "GM": "old GM: no data, excluded"}
EXCLUDE = ["GM"]           # Yahoo's GM is the post-2010 company, not the 2005 member
REPAIRS = [("DD", "2019-06-03"), ("HPQ", "2015-11-02"), ("T", "2022-04-11"), ("MMM", "2024-04-01"),
           ("GE", "2023-01-04")]
START, LOAD_START = "2005-01-01", "2003-06-01"
DEAD = {}                  # name -> last real data date


def load():
    names = [t for t in DOW2005 if t not in EXCLUDE]
    d = yf.download(names + ["SPY", "SHY"], start=LOAD_START, auto_adjust=True, progress=False, threads=False)
    O, C = d["Open"].copy(), d["Close"].copy()
    for t, day in REPAIRS:
        day = pd.Timestamp(day); i = C.index.get_loc(day)
        k = C[t].iloc[i] / C[t].iloc[i - 1]            # scale earlier history so the event-day return is 0
        O.loc[O.index < day, t] *= k; C.loc[C.index < day, t] *= k
    last = C.index[-1]; DEAD.clear()
    for t in names:                                     # delisted: hold at last price, never rank again
        s = C[t].dropna()
        if len(s) and s.index[-1] < last - pd.Timedelta(days=10):
            DEAD[t] = s.index[-1]
            C.loc[C.index > s.index[-1], t] = s.iloc[-1]; O.loc[O.index > s.index[-1], t] = s.iloc[-1]
    return O, C, names


def build(O, C, names, N, filt):
    idx = C.index
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    mc = C.loc[me]
    raw = C[names].loc[me]                             # NaN before listing
    alive = raw.notna()
    for t, dl in DEAD.items():
        alive.loc[alive.index >= dl, t] = False
    mom = mc[names].shift(1) / mc[names].shift(12) - 1   # 12-1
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
    iw = tgt.ffill().shift(1).fillna(0)                # decided at month-end close, traded at next open
    return iw.shift(1).fillna(0), iw


def ew_bench(C, names, ix):
    r = C[names].pct_change()
    return r.mean(1).fillna(0).loc[ix]


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names = load()
    cols = names + ["SHY"]
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0).loc[ix]; ew = ew_bench(C, names, ix)
    print("# H25 Dow-2005 point-in-time stock momentum (12-1), top-N monthly\n")
    print(f"Universe: {len(names)} of 30 Dow members at 2005-01-01 (old GM excluded: no Yahoo data). "
          f"Mapping: {MAP_NOTE}. Spin-day repairs: {REPAIRS}.\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. Cost {COST:.2%}/side.\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| N | trend filter | train | val |\n|---|---|---|---|")
    rows = []
    Oi, Ci = O[cols].loc[ix], C[cols].loc[ix]
    for N in [3, 5, 8]:
        for filt in [False, True]:
            on, iw = build(O, C, names, N, filt)
            on, iw = on.loc[ix], iw.loc[ix]
            r, tr = run(Oi.fillna(Ci), Ci.ffill(), on, iw, COST)
            p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
            rows.append(((N, filt), p, on, iw))
            print(f"| {N} | {'on' if filt else 'off'} | {f(p['train'])} | {f(p['val'])} |")
    (N, filt), p, on, iw = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2 = run(Oi.fillna(Ci), Ci.ffill(), on, iw, 2 * COST)
    r1, tr1 = run(Oi.fillna(Ci), Ci.ffill(), on, iw, COST)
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
    print("\n## Calendar-year returns\n\n| year | strategy | SPY | EW-30 |\n|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye = y(r1), y(spy), y(ew)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} |")
    # bar checks
    T, B, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    print("\n## Strict bar (test)\n")
    print(f"1 val passed & >=30 trades: {passed and int(tr1.sum()) >= 30}")
    print(f"2 Sharpe beats SPY by >=0.10: {T['sharpe'] - B['sharpe']:+.2f} -> {T['sharpe'] - B['sharpe'] >= 0.10}")
    print(f"3 2x-cost Sharpe beats SPY: {T2['sharpe']:.2f} vs {B['sharpe']:.2f} -> {T2['sharpe'] > B['sharpe']}")
    c4 = T["ret"] >= 0.8 * B["ret"] or (T["maxdd"] >= B["maxdd"] / 2 and T["sharpe"] - B["sharpe"] >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {c4}")
    print(f"5 test maxDD within 20%: {T['maxdd']:.1%} -> {T['maxdd'] >= -0.20}")
    print("6 fills: decide at month-end close, trade next open -> True")
    print(f"7 older-data (train 2005..) Sharpe>0 & DD within 20%: Sharpe {Tr['sharpe']:.2f}, DD {Tr['maxdd']:.1%} -> "
          f"{Tr['sharpe'] > 0 and Tr['maxdd'] >= -0.20}")
    print("\n## Higher-risk tier\n")
    print(f"1 val passed & >=30 trades: {passed and int(tr1.sum()) >= 30}")
    print(f"2 test CAGR beats SPY: {T['cagr']:+.1%} vs {B['cagr']:+.1%} -> {T['cagr'] > B['cagr']}; "
          f"2x cost {T2['cagr']:+.1%} -> {T2['cagr'] > B['cagr']}")
    print(f"3 maxDD <=50% test ({T['maxdd']:.1%}) and train ({Tr['maxdd']:.1%}): "
          f"{T['maxdd'] >= -0.5 and Tr['maxdd'] >= -0.5}; train CAGR beats SPY: {Tr['cagr']:+.1%} vs "
          f"{Br['cagr']:+.1%} -> {Tr['cagr'] > Br['cagr']}")
    print("4 fills realistic -> True")
