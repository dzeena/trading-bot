"""Research run 2026-12-31 (a). H50 (pre-registered, NO tuning): frozen sso_trend200_v1 + H47 Treasury month-end
overlay on the trend leg's cash days.

Rules
- Trend leg (identical to strategies/frozen/sso_trend200_v1 and research/runs/2026_12_16_leveraged_trend.py):
  signal = SPY close > its 200-day SMA at close t; position held from close t+1 (one full day late,
  pos = sig.shift(2) on close-to-close returns). In SSO, simulated as 2*SPY - T-bill - 0.95%/yr. 5 bps per side.
- Overlay (H47 as chosen on its train set: IEF, K = 2, exit at the month's last close): on days whose trend position is
  CASH, hold IEF over the last 2 trading days of each month (enter at the close 3 trading days before month end -- a
  calendar rule known in advance -- exit at the month's last close). 2 bps per side. Otherwise T-bills (^IRX / 252).
  Eligibility uses the trend position of each held day, which was fixed at least one close earlier (pos = sig.shift(2)),
  so no decision uses the close it trades at except the calendar entry/exit, as in H47.
  When the trend leg is in SSO there is no overlay.
- IEF exists from 2002-07-30. Before that the overlay uses VFITX (Vanguard Intermediate-Term Treasury fund) as a PROXY,
  with the CORRECTED total return (raw NAV change + each month's dividend spread evenly over its trading days), as in
  research/runs/2026_12_30a_treasury_month_end.py; Yahoo's adjusted NAV books the month's dividend on the last day and
  fakes a month-end jump.
- Window: SPY 200-day history -> 1993-11 .. latest close; 60/20/20 by date exactly as 2026-12-16.
  The month-end position for the final (incomplete) month uses the remaining weekdays of that month as the calendar.
Caveat: H47's grid (IEF, K=2, last) was chosen on 2002-2017, which overlaps this train/val; H50's test (2020-05 ->) was
already seen in H47's val/test. The overlay is not untouched data in the test.
Usage: python research/runs/2026_12_31a_trend_plus_monthend.py
"""
import numpy as np, pandas as pd, yfinance as yf

FEE, C_SSO, C_IEF, L, N = 0.0095, 0.0005, 0.0002, 2, 200


def load():
    d = yf.download(["SPY", "IEF", "^IRX"], start="1990-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
    f = yf.download(["VFITX"], start="1990-01-01", auto_adjust=False, actions=True, progress=False, threads=False)
    nav = f["Close"]["VFITX"].dropna(); dv = f["Dividends"]["VFITX"].reindex(nav.index).fillna(0)
    ym = nav.index.to_period("M")
    inc = dv.groupby(ym).transform("sum") / nav.groupby(ym).transform("count")
    vf = (nav.pct_change() + inc / nav.shift(1)).fillna(0)
    return d, vf


def from_end(idx):
    """Trading days to month end (0 = last trading day). The final month is completed with its remaining weekdays."""
    last = idx[-1]; me = last + pd.offsets.BMonthEnd(0)
    ext = idx.append(pd.bdate_range(last + pd.Timedelta(days=1), me)) if me > last else idx
    s = pd.Series(np.arange(len(ext)), index=ext)
    fe = s.groupby(ext.to_period("M")).cumcount(ascending=False)
    return fe.reindex(idx)


def perf(r, rf):
    eq = (1 + r).cumprod(); yrs = len(r) / 252; e = r - rf
    return dict(ret=eq.iloc[-1] - 1, cagr=eq.iloc[-1] ** (1 / yrs) - 1,
                sh=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
                xs=e.mean() / e.std() * np.sqrt(252) if e.std() > 0 else 0,
                dd=(eq / eq.cummax() - 1).min(),
                w1y=((1 + r).rolling(252).apply(np.prod, raw=True) - 1).min())


def main():
    d, vf = load()
    c = d["SPY"].dropna(); idx0 = c.index
    rf = (d["^IRX"].reindex(idx0).ffill().bfill() / 100 / 252).fillna(0)
    r = c.pct_change().fillna(0)
    sso = L * r - (L - 1) * rf - FEE / 252
    ief = d["IEF"].reindex(idx0).pct_change()
    first_ief = d["IEF"].dropna().index[0]
    bond = pd.Series(np.where(idx0 > first_ief, ief, vf.reindex(idx0)), index=idx0)
    src = pd.Series(np.where(idx0 > first_ief, "IEF", "VFITX"), index=idx0)
    sig = (c > c.rolling(N).mean()).astype(float)
    pos = sig.shift(2).fillna(0)
    held = (from_end(idx0) < 2).astype(float)          # last 2 trading days' close-to-close returns
    if bond.loc[idx0[N]:][held.loc[idx0[N]:] > 0].isna().any():
        raise SystemExit("missing bond data on a held day")
    bond = bond.fillna(0)

    def run(overlay, k=1.0):
        wI = held * (1 - pos) if overlay else held * 0
        out = pos * sso + wI * bond + (1 - pos - wI) * rf
        out = out - pos.diff().abs().fillna(0) * C_SSO * k - wI.diff().abs().fillna(0) * C_IEF * k
        ent_s = (pos.diff() > 0).astype(int); ent_i = (wI.diff() > 0).astype(int)
        return out.iloc[N:], ent_s.iloc[N:], ent_i.iloc[N:], wI.iloc[N:]

    idx = idx0[N:]; a, b = int(len(idx) * .6), int(len(idx) * .8)
    seg = {"train": idx[:a], "val": idx[a:b], "test": idx[b:]}
    rfi = rf.loc[idx]; spy = r.loc[idx]
    h50, es, ei, wI = run(True); v1, es1, _, _ = run(False)
    h50x, *_ = run(True, 2); v1x, *_ = run(False, 2)
    S = {"H50 (trend + month-end IEF)": (h50, es + ei), "Frozen v1 (T-bills when out)": (v1, es1),
         "SPY buy & hold": (spy, None)}

    def fm(p):
        return (f"{p['cagr']:+.1%} | {p['sh']:.2f} | {p['xs']:.2f} | {p['dd']:.1%} | {p['w1y']:.1%}")

    print("# H50: frozen 2x S&P 200-day trend + H47 Treasury month-end overlay on cash days (pre-registered)\n")
    print(f"Data {idx[0]:%Y-%m-%d}..{idx[-1]:%Y-%m-%d}. Train {seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m}, "
          f"val {seg['val'][0]:%Y-%m}..{seg['val'][-1]:%Y-%m}, test {seg['test'][0]:%Y-%m}..{seg['test'][-1]:%Y-%m}.")
    print(f"Overlay bond: VFITX corrected total-return PROXY until {first_ief:%Y-%m-%d}, IEF after "
          f"(proxy used on {int(((src.loc[idx] == 'VFITX') & (wI > 0)).sum())} held days, IEF on "
          f"{int(((src.loc[idx] == 'IEF') & (wI > 0)).sum())}).")
    print("Trend leg: signal at close t, held from close t+1 (one day late). Costs 5 bps/side SSO, 2 bps/side IEF.\n")
    print("| strategy | segment | CAGR | Sharpe | Sharpe above T-bills | max DD | worst 1-yr | trades (SSO+IEF entries) |")
    print("|---|---|---|---|---|---|---|---|")
    for name, (x, tr) in S.items():
        for k, s in list(seg.items()) + [("full", idx)]:
            n = "" if tr is None else (f"{int(es.loc[s].sum())}+{int(ei.loc[s].sum())}" if name.startswith("H50")
                                       else f"{int(tr.loc[s].sum())}")
            print(f"| {name} | {k} | {fm(perf(x.loc[s], rfi.loc[s]))} | {n} |")
    t = seg["test"]
    p50, p1, pS = perf(h50.loc[t], rfi.loc[t]), perf(v1.loc[t], rfi.loc[t]), perf(spy.loc[t], rfi.loc[t])
    p50x, p1x = perf(h50x.loc[t], rfi.loc[t]), perf(v1x.loc[t], rfi.loc[t])
    print(f"\nTest at 2x costs: H50 {fm(p50x)}; v1 {fm(p1x)} (CAGR | Sharpe | above T-bills | maxDD | worst 1-yr)")
    print(f"Test total return: H50 {p50['ret']:+.1%}, v1 {p1['ret']:+.1%}, SPY {pS['ret']:+.1%}")
    print(f"Test corr with SPY daily: H50 {h50.loc[t].corr(spy.loc[t]):.2f}, v1 {v1.loc[t].corr(spy.loc[t]):.2f}")
    print(f"Exposure: in SSO {pos.loc[idx].mean():.0%} of days; IEF overlay {wI.mean():.1%} of days "
          f"(test {wI.loc[t].mean():.1%})\n")

    # overlay episodes
    ep = (wI > 0).astype(int); gid = (ep.diff() == 1).cumsum()
    add = (h50 - v1)
    epi = add[ep > 0].groupby(gid[ep > 0]).agg(["sum", "count"])
    epi.index = [add[ep > 0][gid[ep > 0] == g].index[0] for g in epi.index]
    print("## Overlay episodes (excess of H50 over v1, sum per episode, incl. costs)\n")
    print("| segment | episodes | total added (sum) | mean | hit rate | best 3 share of total |")
    print("|---|---|---|---|---|---|")
    for k, s in list(seg.items()) + [("full", idx)]:
        e = epi.loc[(epi.index >= s[0]) & (epi.index <= s[-1]), "sum"]
        b3 = e.nlargest(3).sum() / e.sum() if len(e) and e.sum() != 0 else np.nan
        print(f"| {k} | {len(e)} | {e.sum():+.2%} | {e.mean():+.3%} | {(e > 0).mean():.0%} | {b3:.0%} |")
    et = epi.loc[epi.index >= t[0], "sum"]
    print("\nTest episodes: " + ", ".join(f"{d_:%Y-%m-%d} {v:+.2%}" for d_, v in et.items()) + "\n")

    print("## Calendar-year returns\n")
    print("| year | H50 | v1 | SPY | H50 − v1 |"); print("|---|---|---|---|---|")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    a_, b_, c_ = yr(h50), yr(v1), yr(spy)
    for y in a_.index:
        print(f"| {y} | {a_[y]:+.1%} | {b_[y]:+.1%} | {c_[y]:+.1%} | {a_[y] - b_[y]:+.1%} |")

    # rule checks
    pv = perf(h50.loc[seg["val"]], rfi.loc[seg["val"]]); ptr = perf(h50.loc[seg["train"]], rfi.loc[seg["train"]])
    pStr = perf(spy.loc[seg["train"]], rfi.loc[seg["train"]])
    ntr = int(es.sum() + ei.sum())
    ok = lambda x: "PASS" if x else "FAIL"
    print("\n## Rule checks for H50 (test segment; older data = train 1993-11..2013, the period before validation)\n")
    print("Higher-risk tier:")
    print(f"- HR1 validation ret>0 & Sharpe>0.5 ({pv['ret']:+.1%}, {pv['sh']:.2f}) and >=30 trades ({ntr}): "
          f"{ok(pv['ret'] > 0 and pv['sh'] > 0.5 and ntr >= 30)}")
    print(f"- HR2 test CAGR {p50['cagr']:+.1%} > SPY {pS['cagr']:+.1%}, and at 2x costs {p50x['cagr']:+.1%}: "
          f"{ok(p50['cagr'] > pS['cagr'] and p50x['cagr'] > pS['cagr'])}")
    print(f"- HR3 max DD test {p50['dd']:.1%} and older {ptr['dd']:.1%} within 50%, older CAGR {ptr['cagr']:+.1%} > SPY "
          f"{pStr['cagr']:+.1%}: {ok(p50['dd'] >= -.5 and ptr['dd'] >= -.5 and ptr['cagr'] > pStr['cagr'])}")
    print("- HR4 realistic fills: trend leg one day late; overlay enters/exits at closes fixed by the calendar "
          "(as H47); PASS")
    print("Strict bar:")
    print(f"- S1 validation + >=30 trades: {ok(pv['ret'] > 0 and pv['sh'] > 0.5 and ntr >= 30)}")
    print(f"- S2 Sharpe {p50['sh']:.2f} >= SPY {pS['sh']:.2f} + 0.10: {ok(p50['sh'] >= pS['sh'] + .1)}")
    print(f"- S3 2x costs Sharpe {p50x['sh']:.2f} > SPY {pS['sh']:.2f}: {ok(p50x['sh'] > pS['sh'])}")
    print(f"- S4 return {p50['ret']:+.1%} >= 80% of SPY {pS['ret']:+.1%} ({p50['ret'] / pS['ret']:.0%}), or DD half & "
          f"Sharpe +0.20: {ok(p50['ret'] >= .8 * pS['ret'] or (p50['dd'] >= pS['dd'] / 2 and p50['sh'] >= pS['sh'] + .2))}")
    print(f"- S5 max DD {p50['dd']:.1%} within 20%: {ok(p50['dd'] >= -.2)}")
    print("- S6 realistic fills: PASS (as HR4)")
    print(f"- S7 older data Sharpe {ptr['sh']:.2f} > 0 and DD {ptr['dd']:.1%} within 20%: "
          f"{ok(ptr['sh'] > 0 and ptr['dd'] >= -.2)}")
    print("\n## H50 vs frozen v1\n")
    for k, s in list(seg.items()) + [("full", idx)]:
        q, q1 = perf(h50.loc[s], rfi.loc[s]), perf(v1.loc[s], rfi.loc[s])
        print(f"- {k}: CAGR {q['cagr'] - q1['cagr']:+.2%} pts/yr, Sharpe {q['sh'] - q1['sh']:+.3f}, "
              f"above T-bills {q['xs'] - q1['xs']:+.3f}, max DD {q['dd'] - q1['dd']:+.1%} pts")
    print(f"- test overlay episodes: {len(et)}")


if __name__ == "__main__":
    main()
