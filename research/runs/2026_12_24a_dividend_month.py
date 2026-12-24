"""Research run 2026-12-24 (a) -- H35: dividend-month premium, short window, on the reconstructed S&P 100 (OEX)
universe as of 2005-01-01.

Evidence: Hartzmark & Solomon (2013) "The Dividend Month Premium", J. Financial Economics 109(3): stocks earn
abnormal returns in months in which a dividend is PREDICTED (from the dividend paid ~one year earlier), concentrated
around the ex-date; attributed to dividend-seeking demand / price pressure.

UNIVERSE / DATA: reused from research/runs/2026_12_17a_sp100_stock_momentum.py (H26) via importlib: OEX2005 list,
ticker MAP, NODATA (missing names incl. BANKRUPT GM/LEH/EK/RSH), spin-off REPAIRS, delisting rule (data ending early
-> price forward-filled, never entered again). Total-return prices = yfinance auto_adjust=True. Price-only version
uses auto_adjust=False Open/Close (split-adjusted, not dividend-adjusted) with the same repairs; SHY stays total-
return in both. Ex-dividend dates from yfinance Ticker(t).dividends.

PREDICTION (information available at decision close D only): a stock is eligible if its last 4 ex-dates (all <= D)
are QUARTERLY (consecutive gaps 50..135 days) and the oldest of them is within 400 days of D (QUARTERLY PAYERS ONLY).
Predicted next ex-date p = (ex-date 4 back) + 364 days (same weekday). If that is <= D (dividend overdue) the
stock has no prediction. If an actual ex-date already occurred in [p-45, D] (paid early) there is no prediction.
k = trading days from D to p (first trading day >= p).

RULES: at each close D, candidates = eligible, alive names with E1 <= k <= E2, not already held. Fill free slots
(max M=5, equal 1/M sleeves) with the nearest predicted dates; buy at the next open. Exit at the open of the day
AFTER the first actual ex-date on/after the entry day; if none within 15 trading days of entry, exit at the open 15
trading days after entry. Idle money sits in SHY (cash pool); each entry is sized at 1/M of current equity at the
entry open (capped by the SHY balance); no rebalancing while held. Costs 5 bps/side on each stock and SHY leg. Market filter on: new entries only if SPY close > its 200-day SMA at D.
Grid [E1,E2] {[3,8],[5,10],[8,15]} x M {5} x filter {off,on} = 6, chosen on TRAIN Sharpe.
Segments 60/20/20 of 2005-01-03..today; TRAIN (2005..~2018, incl. 2008) doubles as the older-data check (IN-SAMPLE).
Usage: python research/runs/2026_12_24a_dividend_month.py
"""
import sys, os, time, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
perf, segments = h26.perf, h26.segments
START = h26.START
COST = 0.0005
M = 5
MAXHOLD = 15


def load_raw(names, idx):
    """Price-only (split-adjusted, not dividend-adjusted) Open/Close with H26's repairs and delisting rule."""
    d = yf.download(names + ["SPY", "SHY"], start=h26.LOAD_START, auto_adjust=False, progress=False, threads=True)
    O, C = d["Open"].reindex(idx).copy(), d["Close"].reindex(idx).copy()
    for t, day in h26.REPAIRS:
        if t not in names:
            continue
        day = pd.Timestamp(day); i = C.index.get_loc(day)
        k = C[t].iloc[i] / C[t].iloc[i - 1]
        O.loc[O.index < day, t] *= k; C.loc[C.index < day, t] *= k
    last = C.index[-1]
    for t in names:
        s = C[t].dropna()
        if s.index[-1] < last - pd.Timedelta(days=10):
            C.loc[C.index > s.index[-1], t] = s.iloc[-1]; O.loc[O.index > s.index[-1], t] = s.iloc[-1]
    return O, C


def get_divs(names):
    out = {}
    for t in names:
        for a in range(4):
            try:
                s = yf.Ticker(t).dividends
                break
            except Exception:
                time.sleep(2 + 3 * a); s = pd.Series(dtype=float)
        ix = pd.DatetimeIndex(s.index)
        if ix.tz is not None:
            ix = ix.tz_localize(None)
        out[t] = np.array(sorted(set(ix.normalize())), dtype="datetime64[ns]")
    return out


def predict(idx, names, divs, alive):
    """k[t, j] = trading days from close t to predicted next ex-date (or -1). Also ex-date positions per stock."""
    n = len(idx); dates = idx.values
    K = -np.ones((n, len(names)), dtype=int)
    expos = {}
    d364, d45, d400 = np.timedelta64(364, "D"), np.timedelta64(45, "D"), np.timedelta64(400, "D")
    for j, t in enumerate(names):
        ex = divs[t]
        expos[t] = np.searchsorted(dates, ex)  # first trading day >= ex-date
        if len(ex) < 4:
            continue
        cnt = np.searchsorted(ex, dates, side="right")
        for i in range(n):
            c = cnt[i]
            if c < 4 or not alive[i, j]:
                continue
            last4 = ex[c - 4:c]
            if dates[i] - last4[0] > d400:
                continue
            g = np.diff(last4).astype("timedelta64[D]").astype(int)
            if g.min() < 50 or g.max() > 135:
                continue
            p = last4[0] + d364
            if p <= dates[i]:
                continue
            # already paid early?  any actual ex in [p-45, D]
            if c > 0 and ex[c - 1] >= p - d45:
                continue
            pp = np.searchsorted(dates, p)
            if pp >= n:
                pp = i + int(np.busday_count(dates[i].astype("datetime64[D]"), p.astype("datetime64[D]")))
            K[i, j] = pp - i
    return K, expos


def exit_day(e, ep, n):
    """Exit open position for entry day e given sorted ex-date positions ep."""
    q = np.searchsorted(ep, e)  # first ex-date position >= e
    if q < len(ep) and ep[q] <= e + MAXHOLD - 1:
        return ep[q] + 1, True
    return e + MAXHOLD, False


def simulate(O, C, names, K, expos, alive, E1, E2, filt, cost, spy_ok):
    """Cash-pool simulation: idle money sits in SHY; each entry is sized at 1/M of current equity (at the entry
    open, capped by the SHY balance); exits return proceeds to SHY. Returns daily net returns, entries per day,
    exposure (stock value / equity at close), list of trades."""
    idx = C.index; n = len(idx)
    Cs = C[names].ffill().values; Os = O[names].values; Os = np.where(np.isnan(Os), Cs, Os)
    shyC = C["SHY"].ffill().values; shyO = O["SHY"].values; shyO = np.where(np.isnan(shyO), shyC, shyO)
    cash = 1.0
    pos = {}   # j -> [value, entry, exit]
    pend = []  # (j, entry, exit) to enter at next open
    ret = np.zeros(n); ent = np.zeros(n); expo = np.zeros(n); trades = []; trades_hit = {}
    for t in range(1, n):
        v0 = cash + sum(p[0] for p in pos.values())
        # overnight legs to the open
        cash *= shyO[t] / shyC[t - 1]
        for j, p in pos.items():
            p[0] *= Os[t, j] / Cs[t - 1, j]
        for j in [j for j, p in pos.items() if p[2] == t]:  # exits at open
            cash += pos.pop(j)[0] * (1 - cost) * (1 - cost)  # sell stock, buy SHY
        V = cash + sum(p[0] for p in pos.values())
        for j, e, x in pend:  # entries at open
            amt = min(V / M, cash)
            if amt <= 0:
                continue
            cash -= amt; pos[j] = [amt * (1 - cost) * (1 - cost), e, x]
            ent[t] += 1; trades.append((names[j], e, x, trades_hit.pop((names[j], e))))
        pend = []
        # intraday legs to the close
        cash *= shyC[t] / shyO[t]
        for j, p in pos.items():
            p[0] *= Cs[t, j] / Os[t, j]
        sv = sum(p[0] for p in pos.values())
        ret[t] = (cash + sv) / v0 - 1
        expo[t] = sv / (cash + sv)
        if t + 1 >= n or (filt and not spy_ok[t]):
            continue
        nfree = M - sum(1 for p in pos.values() if p[2] != t + 1)
        if nfree <= 0:
            continue
        k = K[t]
        cand = [j for j in np.where((k >= E1) & (k <= E2) & alive[t])[0] if j not in pos]
        cand.sort(key=lambda j: k[j])
        for j in cand[:nfree]:
            e = t + 1; x, hit = exit_day(e, expos[names[j]], n)
            pend.append((j, e, x)); trades_hit[(names[j], e)] = hit
    return pd.Series(ret, index=idx), pd.Series(ent, index=idx), pd.Series(expo, index=idx), trades


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def cl_t(a, g):
    """mean, plain t, and cluster-robust t (clusters g) of abnormal returns a."""
    a = np.asarray(a, float); g = np.asarray(g)
    m = a.mean(); N = len(a)
    tp = m / (a.std(ddof=1) / np.sqrt(N)) if N > 1 else np.nan
    u = pd.Series(a - m).groupby(g).sum().values
    G = len(u); se = np.sqrt((u ** 2).sum() * G / max(G - 1, 1)) / N
    return m, tp, (m / se if se > 0 else np.nan), N, G


def event_rows(evts, Os, ewO, idx, n):
    """evts: list of (j, e, x). Abnormal = stock open(e)->open(x) minus EW-universe open(e)->open(x)."""
    out = []
    for j, e, x in evts:
        if x >= n:
            continue
        r = Os[x, j] / Os[e, j] - 1; b = ewO[x] / ewO[e] - 1
        out.append((idx[e], r - b, r))
    return out


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    idx = C.index; n = len(idx)
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    alive = C[names].notna().values.copy()
    for t, dl in dead.items():
        alive[idx >= dl, names.index(t)] = False
    spy_ok = (C["SPY"] > C["SPY"].rolling(200).mean()).values
    divs = get_divs(names)
    K, expos = predict(idx, names, divs, alive)
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(axis=1).fillna(0).loc[ix]
    Cs = C[names].ffill().values; Os = np.where(np.isnan(O[names].values), Cs, O[names].values)
    ewO = np.r_[1.0, np.cumprod(1 + np.nanmean(Os[1:] / Os[:-1] - 1, axis=1))]
    print("# H35 Dividend-month premium, short window (predicted ex-dates; S&P 100 as of 2005, H26 universe)\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs {h26.REPAIRS}. Missing {len(h26.NODATA)} names "
          f"(see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    print(f"Delisted during sample (price frozen at last close, not entered again): {dead or 'none'}\n")
    nq = sum(len(divs[t]) for t in names)
    print(f"Dividend ex-dates loaded: {nq} across {sum(len(divs[t]) > 0 for t in names)} names. "
          f"QUARTERLY PAYERS ONLY (last 4 gaps 50..135 days). Prediction = ex-date 4 back + 364 days.\n")
    # prediction accuracy: for each (stock, predicted date) first seen, distance to actual ex-date
    i0 = idx.get_loc(ix[0]); errs = []
    for j, t in enumerate(names):
        seen = set()
        for i in range(i0, n):
            k = K[i, j]
            if 15 <= k <= 25 and i + k < n and i + k not in seen:
                pp = i + k; seen.add(pp)
                ep = expos[t]; q = np.searchsorted(ep, pp)
                errs.append(min(abs(ep[q] - pp) if q < len(ep) else 999, abs(ep[q - 1] - pp) if q > 0 else 999))
    errs = np.array(errs)
    print(f"Prediction accuracy (unique predicted dates, as seen 15-25 trading days ahead, n={len(errs)}): actual ex-date within "
          f"0 / <=2 / <=5 trading days of predicted: {np.mean(errs == 0):.0%} / {np.mean(errs <= 2):.0%} / "
          f"{np.mean(errs <= 5):.0%}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. "
          f"Cost {COST:.2%}/side on every stock and SHY leg (2x = {2*COST:.2%}). M={M}, max hold {MAXHOLD} days.\n")
    print("## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades\n")
    print("| window [E1,E2] | SPY>200d filter | train | val | train exposure |\n|---|---|---|---|---|")
    rows = []
    for E1, E2 in [(3, 8), (5, 10), (8, 15)]:
        for filt in [False, True]:
            r, tr, ex, trades = simulate(O, C, names, K, expos, alive, E1, E2, filt, COST, spy_ok)
            r, tr = r.loc[ix], tr.loc[ix]
            p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
            rows.append(((E1, E2, filt), p, r, tr, ex.loc[ix], trades))
            print(f"| [{E1},{E2}] | {'on' if filt else 'off'} | {f(p['train'])} | {f(p['val'])} | "
                  f"{ex.loc[seg["train"]].mean():.0%} |")
    (E1, E2, filt), p, r1, tr1, ex1, trades = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    r2, tr2, _, _ = simulate(O, C, names, K, expos, alive, E1, E2, filt, 2 * COST, spy_ok)
    r2, tr2 = r2.loc[ix], tr2.loc[ix]
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    Or, Cr = load_raw(names, idx)
    Or["SHY"], Cr["SHY"] = O["SHY"], C["SHY"]  # SHY stays total-return
    rp, trp, _, _ = simulate(Or, Cr, names, K, expos, alive, E1, E2, filt, COST, spy_ok)
    rp, trp = rp.loc[ix], trp.loc[ix]
    pp_ = {k: perf(rp.loc[s], trp.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe: window [{E1},{E2}], M={M}, filter={'on' if filt else 'off'}; "
          f"validation passed: {passed}\n")
    print("| segment | strategy total-return (5 bps) | strategy (10 bps) | price-only (5 bps) | SPY B&H | "
          "EW hold-all | exposure |\n|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {f(p[k])} | {f(p2[k])} | {f(pp_[k])} | {f(bs[k])} | {f(be[k])} | {ex1.loc[s].mean():.0%} |")
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f})")
    ntr = int(tr1.sum())
    hits = [h for (_, e, x, h) in trades if idx[e] >= ix[0]]
    print(f"Total trades (entries, all segments): {ntr}; exits after an actual ex-date: {np.mean(hits):.0%} "
          f"(rest timed out after {MAXHOLD} days)")
    hl = [x - e for (_, e, x, _) in trades if idx[e] >= ix[0] and x < n]
    print(f"Average holding period: {np.mean(hl):.1f} trading days")
    opn = [(t, idx[e].date(), (idx[x].date() if x < n else 'open')) for (t, e, x, _) in trades if x >= n - 15]
    print(f"Latest positions (name, entry, exit): {opn}")
    print("\n## Calendar-year returns (chosen rule, total-return, 5 bps)\n\n| year | strategy | price-only | SPY | EW-all |"
          "\n|---|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yp, yb, ye = y(r1), y(rp), y(spy), y(ew)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yp[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} |")
    # ---- event study
    print("\n## Event study (abnormal = stock open(entry)->open(exit) total return minus EW-universe same window)\n")
    print("t-stats: plain, and clustered by calendar month of entry (overlapping events in the same month share "
          "market shocks).\n")
    tidx = {k: (s[0], s[-1]) for k, s in seg.items()}

    def report(lbl, ev):
        rows_ = event_rows(ev, Os, ewO, idx, n)
        df = pd.DataFrame(rows_, columns=["d", "ab", "raw"])
        print(f"**{lbl}**\n\n| segment | events | mean abnormal | median | t (plain) | t (month-clustered) | "
              f"months | mean raw stock ret |\n|---|---|---|---|---|---|---|---|")
        for k, (a, b) in [("all 2005..", (ix[0], ix[-1]))] + list(tidx.items()):
            d = df[(df.d >= a) & (df.d <= b)]
            if len(d) < 3:
                continue
            m, tp, tc, N, G = cl_t(d.ab, d.d.dt.to_period("M"))
            print(f"| {k} | {N} | {m:+.3%} | {d.ab.median():+.3%} | {tp:.2f} | {tc:.2f} | {G} | {d.raw.mean():+.3%} |")
        print()
    report(f"Strategy trades (chosen rule, capped at M={M})", [(names.index(t), e, x) for (t, e, x, _) in trades])
    # unconstrained: every first entry of a predicted ex-date into the window
    for (a1, a2) in [(E1, E2)] + [w for w in [(3, 8), (5, 10), (8, 15)] if w != (E1, E2)]:
        ev = []
        for j in range(len(names)):
            inwin = (K[:, j] >= a1) & (K[:, j] <= a2) & alive[:, j]
            last_x = -1
            for t in np.where(inwin)[0]:
                if t + 1 >= n or t + 1 < last_x or (t > 0 and inwin[t - 1]):
                    continue
                x, _ = exit_day(t + 1, expos[names[j]], n)
                ev.append((j, t + 1, x)); last_x = x
        report(f"All universe events, window [{a1},{a2}] (no cap, no filter)", ev)
    T, B, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    print("## Strict bar (test)\n")
    print(f"1 val passed & >=30 trades: val ret {p['val']['ret']:+.1%}, Sharpe {p['val']['sharpe']:.2f}, trades {ntr} "
          f"-> {passed and ntr >= 30}")
    print(f"2 Sharpe beats SPY by >=0.10: {T['sharpe']:.2f} vs {B['sharpe']:.2f} ({T['sharpe'] - B['sharpe']:+.2f}) "
          f"-> {T['sharpe'] - B['sharpe'] >= 0.10}")
    print(f"3 2x-cost Sharpe beats SPY: {T2['sharpe']:.2f} vs {B['sharpe']:.2f} -> {T2['sharpe'] > B['sharpe']}")
    c4 = T["ret"] >= 0.8 * B["ret"] or (T["maxdd"] >= B["maxdd"] / 2 and T["sharpe"] - B["sharpe"] >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {T['ret']:+.1%} vs {B['ret']:+.1%}, DD {T['maxdd']:.1%} "
          f"vs {B['maxdd']:.1%} -> {c4}")
    print(f"5 test maxDD within 20%: {T['maxdd']:.1%} -> {T['maxdd'] >= -0.20}")
    print("6 fills: decide at close, trade next open (exit decided at ex-date close, sold next open) -> True")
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
    print("- Survivorship: universe is a from-memory reconstruction of the 2005 S&P 100; 33 names have no usable "
          "Yahoo data, incl. bankrupt GM/LEH/EK/RSH (a dividend-capture rule would have held cutters/failers such as "
          "LEH, C, BAC, GE before their 2008-09 cuts), so train results are likely flattered.")
    print("- Dividend histories come from today's Yahoo tickers; mapped names (BKR, DXC, AA, BBWI, RTX) may have "
          "incomplete or post-merger dividend records, which only removes events (eligibility needs 4 quarterly gaps).")
    print("- Prediction uses only past ex-dates, but Yahoo's ex-date list itself is today's record (no announcement "
          "dates); cuts/suspensions are handled because no actual ex-date -> 15-day timeout exit.")
    print("- TRAIN doubles as the older-data check and is IN-SAMPLE (the window was chosen on it), so rule 7 here is "
          "not an unseen test.")
    print("- Total-return prices assume dividends are reinvested at the ex-date close and untaxed; the price-only "
          "column shows the strategy without dividends (an upper bound on tax drag); in a taxable account most of these "
          "dividends would be non-qualified (holding < 61 days) and taxed as income.")
    print("- Yahoo auto-adjusted opens are adjusted with the same factor as closes; dividend credit timing at the "
          "ex-date open is approximate.")

