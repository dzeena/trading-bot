"""Research run 2026-12-29a.
H44  Long-horizon mean reversion across national stock markets (Balvers, Wu & Gilliland 2000, J. Finance 55(2);
     Richards 1997; Poterba & Summers 1988). Countries whose market fell far behind the world over several years
     tend to catch up.
Universe: iShares country ETFs on Yahoo since 1996-03: EWA EWC EWD EWG EWH EWI EWJ EWL EWN EWP EWQ EWS EWU EWW EWK
     EWO EWM, plus EWZ (starts 2000-07; eligible only once it has L years of its own history).
World benchmark for the score: equal-weight average of the eligible countries' L-year log returns. Score_i =
     log(P_i(t)/P_i(t-L)) - mean_j log(P_j(t)/P_j(t-L)). (Ranking by score = ranking by own L-year log return,
     because the world term is common to all countries on a date.)
Rule: at the last trading day's close of December (annual) or of June and December (semi-annual), buy the N
     lowest-score countries equal-weight at the NEXT open; hold (weights drift) until the next rebalance.
Grid (chosen on TRAIN Sharpe): L in {3, 5} years x N in {3, 5} x rebalance in {annual, semi} = 8 combos.
Costs: 5 bps per side on turnover (country ETFs are less liquid). Prices: Yahoo daily, auto-adjusted (dividends).
Trading period: common to all combos, from the first trading day of 2002 (first annual L=5 rebalance is the
     close of 2001-12-31) to the latest close; split 60/20/20 by date. Train doubles as the in-sample older-data check
     (there is no country-ETF data before 1996, so no unseen older period exists for L=5; for L=3 the 2000-2001
     pre-period is reported as an extra out-of-sample check).
Engine: own holdings-drift simulator (perf/segments reused from 2026_12_05_etf_effects.py via importlib):
     decision at close(t), trade at open(t+1) with cost on |w_target - w_drifted| at that open.
Usage: python research/runs/2026_12_29a_country_reversal.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


base = _load("base", "2026_12_05_etf_effects.py")
perf, segments, fmt = base.perf, base.segments, base.fmt
COST = 0.0005
COUNTRIES = "EWA EWC EWD EWG EWH EWI EWJ EWL EWN EWP EWQ EWS EWU EWW EWK EWO EWM EWZ".split()
START_TRADE = "2002-01-01"


def load():
    d = yf.download(COUNTRIES + ["SPY", "EFA"], start="1996-01-01", auto_adjust=True, progress=False, threads=False)
    O, C = d["Open"], d["Close"]
    today = pd.Timestamp.now('UTC').tz_localize(None).normalize()
    keep = (C.index < today) & C[COUNTRIES[:-1]].notna().all(axis=1)       # drop today's possibly-partial bar
    return O.loc[keep], C.loc[keep]


def rebalance_dates(idx, freq):
    s = pd.Series(idx, index=idx)
    me = s.groupby(idx.to_period("M")).max()
    months = [12] if freq == "annual" else [6, 12]
    return [d for d in me.values if pd.Timestamp(d).month in months and d != idx[-1]]


def targets(C, idx, L, N, freq):
    """dict decision_date -> {ticker: weight}. Uses closes up to and including the decision date only."""
    out = {}
    for d in rebalance_dates(idx, freq):
        d = pd.Timestamp(d); past = d - pd.DateOffset(years=L)
        hist = C.loc[:past]
        if len(hist) == 0 or (past - hist.index[-1]).days > 7:
            continue
        p0 = hist.iloc[-1]; p1 = C.loc[d]
        lr = np.log(p1[COUNTRIES] / p0[COUNTRIES]).dropna()          # needs L years of own history
        if len(lr) < N + 3:
            continue
        score = lr - lr.mean()                                        # log price relative to EW world
        pick = score.nsmallest(N).index
        out[d] = {a: 1.0 / N for a in pick}
    return out


def simulate(O, C, tg, cost):
    """Holdings drift between rebalances. Return daily close-to-close net returns and entries per day."""
    idx = C.index; assets = list(C.columns)
    pos = {i + 1: tg[d] for i, d in enumerate(idx) if d in tg and i + 1 < len(idx)}   # trade at next open
    units = pd.Series(0.0, index=assets); cash = 1.0
    val_prev = 1.0; r = np.zeros(len(idx)); ent = np.zeros(len(idx))
    Ov, Cv = O.values, C.values
    for i in range(len(idx)):
        if i in pos:
            o = pd.Series(Ov[i], index=assets)
            V = cash + (units * o.fillna(0)).sum()
            cur = (units * o.fillna(0)) / V
            w = pd.Series(0.0, index=assets)
            for a, x in pos[i].items(): w[a] = x
            V -= (w - cur).abs().sum() * cost * V
            ent[i] = int(((w > 0) & (units == 0)).sum())
            units = (w * V / o).fillna(0); cash = V - (units * o.fillna(0)).sum()
        c = pd.Series(Cv[i], index=assets).fillna(0)
        val = cash + (units * c).sum()
        r[i] = val / val_prev - 1; val_prev = val
    return pd.Series(r, idx), pd.Series(ent, idx)


def ew_all(C, idx):
    """Equal-weight of all countries available at each December close (annual rebalance)."""
    out = {}
    for d in rebalance_dates(idx, "annual"):
        av = [a for a in COUNTRIES if not np.isnan(C.loc[d, a])]
        out[pd.Timestamp(d)] = {a: 1.0 / len(av) for a in av}
    return out


def table(rows):
    print("| segment | strategy (ret / CAGR / Sharpe / maxDD / trades) | SPY B&H | EFA B&H | EW countries |")
    print("|---|---|---|---|---|")
    for k, p, b, e, w in rows:
        f = lambda q, t=True: (f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}"
                               + (f" / {q['trades']}" if t else ""))
        print(f"| {k} | {f(p)} | {f(b, False)} | {f(e, False)} | {f(w, False)} |")


if __name__ == "__main__":
    O, C = load()
    first = {a: C[a].first_valid_index().date() for a in COUNTRIES}
    print("# H44 Country long-horizon mean reversion (Balvers-Wu-Gilliland 2000)\n")
    print(f"Data {C.index[0]:%Y-%m-%d} .. {C.index[-1]:%Y-%m-%d}. Cost {COST:.2%} per side on turnover.")
    print("First Yahoo date per ETF: " + ", ".join(f"{a} {v}" for a, v in first.items()))
    print("EWZ starts 2000-07-14 (not after 2000, so kept; eligible only once it has L years of history). "
          "None dropped. EFA (benchmark) starts 2001-08-27.\n")
    O = O.loc[:, COUNTRIES + ["SPY", "EFA"]]; C = C.loc[:, COUNTRIES + ["SPY", "EFA"]]
    Oc, Cc = O[COUNTRIES], C[COUNTRIES]
    ix = C.loc[START_TRADE:].index; seg = segments(ix)
    print("Segments: " + ", ".join(f"{k} {v[0]:%Y-%m-%d}..{v[-1]:%Y-%m-%d}" for k, v in seg.items()) + "\n")
    one = pd.Series([1])
    spy = C["SPY"].pct_change().fillna(0); efa = C["EFA"].pct_change().fillna(0)
    ew_r, _ = simulate(Oc, Cc, ew_all(Cc, Cc.index), COST)

    grid = [dict(L=L, N=N, freq=f) for L in [3, 5] for N in [3, 5] for f in ["annual", "semi"]]
    rows = []
    print("## Train grid (choose on train Sharpe)\n")
    print("| L | N | rebalance | train ret | CAGR | Sharpe | maxDD | trades | val Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|")
    for kw in grid:
        tg = targets(Cc, Cc.index, **kw)
        r, t = simulate(Oc, Cc, tg, COST)
        p = {k: perf(r.loc[v], t.loc[v]) for k, v in seg.items()}
        rows.append((kw, p, r, t, tg))
        q = p["train"]
        print(f"| {kw['L']} | {kw['N']} | {kw['freq']} | {q['ret']:+.1%} | {q['cagr']:+.1%} | {q['sharpe']:.2f} | "
              f"{q['maxdd']:.1%} | {q['trades']} | {p['val']['sharpe']:.2f} |")
    kw, p, r, t, tg = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    print(f"\n**Chosen on train Sharpe: L={kw['L']}y, N={kw['N']}, {kw['freq']} rebalance.**"
          " (val Sharpe column shown for information only; not used for selection.)\n")

    print("## Segments (chosen params)\n")
    tab = []
    for k, v in seg.items():
        tab.append((k, p[k], perf(spy.loc[v], one), perf(efa.loc[v], one), perf(ew_r.loc[v], one)))
    allp = perf(r.loc[ix], t.loc[ix])
    tab.append(("full 2002+", allp, perf(spy.loc[ix], one), perf(efa.loc[ix], one), perf(ew_r.loc[ix], one)))
    table(tab)
    val_ok = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    print(f"\nValidation (ret > 0 and Sharpe > 0.5): {'PASS' if val_ok else 'FAIL'}")
    total_trades = int(t.loc[ix].sum())
    print(f"Total trades (new positions) 2002+: {total_trades}")

    r2, t2 = simulate(Oc, Cc, tg, 2 * COST)
    ts = seg["test"]
    p2 = perf(r2.loc[ts], t2.loc[ts]); bs = perf(spy.loc[ts], one); be = perf(efa.loc[ts], one)
    print(f"\nTest with 2x costs (10 bps/side): {fmt(p2)}  (CAGR {p2['cagr']:+.1%})")
    corr = r.loc[ts].corr(spy.loc[ts]); corr_e = r.loc[ts].corr(efa.loc[ts])
    print(f"Test daily-return correlation with SPY: {corr:.2f} (with EFA: {corr_e:.2f})")

    # extra older-data check for L=3 choices: 2000-01..2001-12 (before the common trading period)
    if kw["L"] == 3:
        pre = C.loc["2000-01-01":"2001-12-31"].index
        pp = perf(r.loc[pre], t.loc[pre]); sp = perf(spy.loc[pre], one)
        print(f"\nPre-period 2000-2001 (unseen, L=3 only): strategy {fmt(pp)} CAGR {pp['cagr']:+.1%} | "
              f"SPY {sp['ret']:+.1%} CAGR {sp['cagr']:+.1%} DD {sp['maxdd']:.1%}")

    print("\n## Holdings at each rebalance (chosen params)\n")
    for d, w in tg.items():
        if d >= pd.Timestamp("2001-06-01"):
            print(f"- {d:%Y-%m-%d}: {' '.join(sorted(w))}")

    print("\n## Calendar-year returns (2002+)\n")
    print("| year | strategy | SPY | EFA | EW countries |"); print("|---|---|---|---|---|")
    yr = lambda s: (1 + s.loc[ix]).groupby(s.loc[ix].index.year).prod() - 1
    Y = pd.DataFrame({"s": yr(r), "spy": yr(spy), "efa": yr(efa), "ew": yr(ew_r)})
    for y, row in Y.iterrows():
        print(f"| {y} | {row.s:+.1%} | {row.spy:+.1%} | {row.efa:+.1%} | {row.ew:+.1%} |")
    print(f"\nYears strategy beat SPY: {(Y.s > Y.spy).sum()}/{len(Y)}; beat EW countries: {(Y.s > Y.ew).sum()}/{len(Y)}")

    # bar checks
    bsh = bs["sharpe"]; s = p["test"]
    print("\n## Bar checks (test vs SPY)\n")
    chk = {
        "strict1 validation passed & >=30 trades": val_ok and total_trades >= 30,
        "strict2 Sharpe >= SPY+0.10": s["sharpe"] >= bsh + 0.10,
        "strict3 2x-cost Sharpe > SPY": p2["sharpe"] > bsh,
        "strict4 ret>=80% SPY or (DD<=half & Sharpe>=+0.20)": s["ret"] >= 0.8 * bs["ret"] or
            (abs(s["maxdd"]) <= abs(bs["maxdd"]) / 2 and s["sharpe"] >= bsh + 0.20),
        "strict5 test maxDD <= 20%": abs(s["maxdd"]) <= 0.20,
        "strict6 next-open fills": True,
        "strict7 older-data (train, in-sample) Sharpe>0 & DD<=20%": p["train"]["sharpe"] > 0 and abs(p["train"]["maxdd"]) <= 0.20,
        "HR1 validation & >=30 trades": val_ok and total_trades >= 30,
        "HR2 test CAGR > SPY CAGR, also at 2x costs": s["cagr"] > bs["cagr"] and p2["cagr"] > bs["cagr"],
        "HR3 DD<=50% test & older; older CAGR > SPY": abs(s["maxdd"]) <= 0.5 and abs(p["train"]["maxdd"]) <= 0.5
            and p["train"]["cagr"] > perf(spy.loc[seg["train"]], one)["cagr"],
        "HR4 next-open fills": True,
    }
    for k, v in chk.items():
        print(f"- {k}: {'PASS' if v else 'FAIL'}")
    print(f"\n(test: strategy Sharpe {s['sharpe']:.2f} CAGR {s['cagr']:+.1%} DD {s['maxdd']:.1%}; "
          f"SPY Sharpe {bsh:.2f} CAGR {bs['cagr']:+.1%} DD {bs['maxdd']:.1%}; EFA Sharpe {be['sharpe']:.2f} "
          f"CAGR {be['cagr']:+.1%})")

    print("\n## Notes\n")
    print("- Older-data check: no country-ETF data exists before 1996, so the 2002-2016 TRAIN segment doubles as the "
          "older-data check. It is in-sample (parameters were chosen on it), so it is weaker evidence than a truly "
          "unseen period.")
    print("- 'trades' counts new positions opened (a country kept from one rebalance to the next is not a new trade). "
          "An annual N=3 rule opens only ~1-2 new positions a year, so per-segment counts are tiny and the test "
          "result rests on ~5 annual decisions.")
    print("- Holding period is a full year (long-term sleeve), far outside this account's short-term focus "
          "(1 hour to ~10 days). For a $500 account it is mechanically easy (3 fractional ETF buys a year, costs "
          "negligible), but the user already holds a large long-term equity portfolio elsewhere, and this sleeve "
          "is 0.62 correlated with SPY (0.75 with EFA), with 57-64% drawdowns in 2008-09 for every grid point. "
          "It would add international value-tilted equity beta, not a new short-term edge.")
    print(f"- Verdict: {'REJECTED' if not val_ok else 'see checks'} -- validation "
          f"{'failed' if not val_ok else 'passed'} (val Sharpe {p['val']['sharpe']:.2f}, ret {p['val']['ret']:+.1%} "
          f"vs SPY {perf(spy.loc[seg['val']], one)['ret']:+.1%}); train max DD {p['train']['maxdd']:.1%}.")
