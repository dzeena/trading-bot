"""Research run 2026-12-30 (a). H47: Treasury month-end effect.

Effect: Treasuries earn unusually high returns over the last few trading days of each month, as index-tracking and
insurer demand rises when the Treasury index extends its duration at month end.
Sources:
  - Hartley, J. & Schwarz, K. (2019), "Predictable End-of-Month Treasury Returns", working paper.
  - Federal Reserve Bank of New York, Liberty Street Economics (Sept 2024), "End-of-Month Liquidity in the Treasury
    Market".
Rule (calendar, known in advance, so entering at the close is allowed -- as in 2026-12-05 turn-of-month and
2026-12-09 opex/pre-holiday): hold the bond ETF over the last K trading days of each month, i.e. buy at the close
K trading days before the month's last close (the close of the (K+1)-th last trading day) and sell at the month's last
close (variant: sell at the first close of the next month, one more day held). Otherwise cash earning T-bills
(^IRX / 252). Close-to-close returns of auto-adjusted Yahoo prices.
Grid (chosen on TRAIN Sharpe, >= 30 train trades): bond {IEF, TLT} x K {1, 2, 3} x exit {last close, next first
close} = 12. Costs 2 bps per side (argv[1] overrides). 60/20/20 date split. Data 2002-07-30 .. 2026-11-30 (the last
complete month, so the month-end position never uses an unknown month end).
Older-data check (rule 7), UNSEEN 1991-01-02..2002-06-28: PROXIES -- VFITX (Vanguard Intermediate-Term Treasury fund
NAV, from 1991-10-28) for IEF and VUSTX (Vanguard Long-Term Treasury fund NAV) for TLT, as a total-return index built
from the RAW NAV plus each month's income dividend accrued evenly over its trading days (the funds accrue daily; Yahoo's
adjusted NAV books the whole month's dividend on the last day, which fakes a month-end jump -- shown for the record
as "Yahoo-adjusted (biased)"); close-to-close with the same
calendar rule (no extra delay needed, the dates are known in advance; mutual-fund orders fill at the day's NAV).
^GSPC (price index, no dividends) is the stock benchmark there, since SPY starts 1993.
Usage: python research/runs/2026_12_30a_treasury_month_end.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
s_ = importlib.util.spec_from_file_location("base", os.path.join(here, "2026_12_05_etf_effects.py"))
base = importlib.util.module_from_spec(s_); a_ = sys.argv; sys.argv = a_[:1]; s_.loader.exec_module(base); sys.argv = a_
perf, segments = base.perf, base.segments
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
GRID = [dict(bond=b, K=k, exit=x) for b in ["IEF", "TLT"] for k in [1, 2, 3] for x in ["last", "next1"]]
PROXY = {"TLT": "VUSTX", "IEF": "VFITX"}
MAIN = ("2002-07-30", "2026-11-30")
OLD = ("1991-01-02", "2002-06-28")
ONE = pd.Series([1])


def load():
    d = yf.download(["SPY", "TLT", "IEF", "^IRX", "^GSPC"], start="1990-01-01",
                    auto_adjust=True, progress=False, threads=False)
    C = d["Close"].copy()
    # Fund proxies: Yahoo books each month's whole income dividend on the LAST trading day of the month and its
    # dividend-adjusted NAV therefore jumps by ~one month of coupon on exactly the day this rule holds. These funds
    # accrue income DAILY (the NAV does not drop on the pay date), so that adjusted series fakes a month-end effect.
    # Build a total-return index instead: raw NAV change + the month's dividend spread evenly over its trading days.
    f = yf.download(list(PROXY.values()), start="1990-01-01", auto_adjust=False, actions=True,
                    progress=False, threads=False)
    for sym in PROXY.values():
        nav = f["Close"][sym].dropna(); dv = f["Dividends"][sym].reindex(nav.index).fillna(0)
        ym = nav.index.to_period("M")
        inc = dv.groupby(ym).transform("sum") / nav.groupby(ym).transform("count")
        r = nav.pct_change() + inc / nav.shift(1)
        C[sym] = (1 + r.fillna(0)).cumprod().reindex(C.index)
        C[sym + "_yahooadj"] = (1 + (nav + dv).div(nav.shift(1)).sub(1).fillna(0)).cumprod().reindex(C.index)
    return C


def held_mask(idx, K, exit_):
    """True on days whose close-to-close return is held."""
    s = pd.Series(idx, index=idx); ym = idx.to_period("M")
    from_end = s.groupby(ym).cumcount(ascending=False).values      # 0 = last trading day of month
    from_start = s.groupby(ym).cumcount().values                  # 0 = first trading day of month
    h = from_end < K
    if exit_ == "next1":
        first = from_start == 0
        first[0] = False                                          # no previous month in sample
        h = h | first
    return pd.Series(h, index=idx)


def rf_daily(C, idx):
    return (C["^IRX"].reindex(idx).ffill().bfill() / 100 / 252).fillna(0)


def strat(C, idx, px, K, exit_, cost):
    """px: price series of the bond (ETF or proxy NAV). Returns net daily returns, entries, weight."""
    w = held_mask(idx, K, exit_).astype(float)
    ret = px.reindex(idx).pct_change().fillna(0)
    rf = rf_daily(C, idx)
    # cost charged at entry (close before the first held day) and at exit (close of the last held day)
    turn = (w - w.shift(1).fillna(0)).abs()            # entry: on the first held day; exit: on the first unheld day
    r = w * ret + (1 - w) * rf - turn * cost
    entries = ((w > 0) & (w.shift(1).fillna(0) == 0)).astype(int)
    return r, entries, w


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def xs(r, rf):
    e = r - rf
    return e.mean() / e.std() * np.sqrt(252) if e.std() > 0 else np.nan


def event(px, idx, K, exit_, ix):
    """Held window return (one per month) vs all other K'-day rolling windows (K' = days held)."""
    n = K + (1 if exit_ == "next1" else 0)
    p = px.reindex(idx)
    win = p / p.shift(n) - 1                                   # n-day return ending at day t
    h = held_mask(idx, K, exit_)
    end = h & ~h.shift(-1, fill_value=False)                   # last held day of each window
    w = win.loc[ix].dropna(); e = end.reindex(w.index)
    he, ot = w[e], w[~e]
    t = (he.mean() - ot.mean()) / np.sqrt(he.var() / len(he) + ot.var() / len(ot) * n) if len(he) > 2 else np.nan
    return len(he), he.mean(), ot.mean(), (he > 0).mean(), t


def main():
    C = load()
    idx = C["TLT"].dropna().index.intersection(C["IEF"].dropna().index)
    idx = idx[(idx >= MAIN[0]) & (idx <= MAIN[1])]; seg = segments(idx)
    rows = []
    for g in GRID:
        r, tr, w = strat(C, idx, C[g["bond"]], g["K"], g["exit"], COST)
        rows.append((g, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()},
                     {k: xs(r.loc[s], rf_daily(C, s)) for k, s in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    g, res, _ = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    b, K, ex = g["bond"], g["K"], g["exit"]
    r, tr, w = strat(C, idx, C[b], K, ex, COST)
    r2, tr2, _ = strat(C, idx, C[b], K, ex, 2 * COST)
    rf = rf_daily(C, idx)
    bh = {s: C[s].reindex(idx).pct_change().fillna(0) for s in ["SPY", "TLT", "IEF"]}

    print("# H47 Treasury month-end effect (Hartley & Schwarz 2019; NY Fed Liberty Street Economics, Sept 2024)\n")
    print(f"cost per side {COST:.4%}; hold bond close-to-close over the last K trading days of each month "
          "(exit 'last' = month's last close, 'next1' = first close of next month); else T-bills (^IRX).\n")
    print(f"Chosen on TRAIN Sharpe (>= 30 train trades): bond = {b}, K = {K}, exit = {ex}\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | ret | CAGR | raw Sharpe | maxDD | trades | Sharpe above T-bills | exposure |")
    print("|---|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {fmt(perf(r.loc[s], tr.loc[s]))} | {xs(r.loc[s], rf.loc[s]):.2f} | {w.loc[s].mean():.0%} |")
    print("\nBuy & hold per segment (ret / CAGR / raw Sharpe / maxDD / Sharpe above T-bills):\n")
    print("| segment | SPY | TLT | IEF |"); print("|---|---|---|---|")
    for k, s in seg.items():
        cells = []
        for sym in ["SPY", "TLT", "IEF"]:
            q = perf(bh[sym].loc[s], ONE)
            cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%} / "
                         f"{xs(bh[sym].loc[s], rf.loc[s]):.2f}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    t = seg["test"]
    q2 = perf(r2.loc[t], tr2.loc[t])
    print(f"\nTest at 2x costs: {fmt(q2)} (ret | CAGR | Sharpe | maxDD | trades); above T-bills "
          f"{xs(r2.loc[t], rf.loc[t]):.2f}")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh['SPY'].loc[t]):.2f}; with {b}: "
          f"{r.loc[t].corr(bh[b].loc[t]):.2f}")
    vv = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {vv['ret'] > 0 and vv['sharpe'] > 0.5}")
    print(f"Total trades (all segments): {int(tr.sum())}\n")

    print("## Calendar-year returns (strategy / SPY / bond B&H)\n")
    print(f"| year | strategy | SPY | {b} | T-bills |"); print("|---|---|---|---|---|")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    ys, yspy, yb, yrf = yr(r), yr(bh["SPY"]), yr(bh[b]), yr(rf)
    for y in ys.index:
        print(f"| {y} | {ys[y]:+.1%} | {yspy[y]:+.1%} | {yb[y]:+.1%} | {yrf[y]:+.1%} |")

    print("\n## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; above T-bills; val/test Sharpe for record)\n")
    print("| bond | K | exit | train ret | CAGR | Sharpe | maxDD | trades | train above T-bills | val Sharpe | val above T-bills | test Sharpe | test above T-bills |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for gk, q, x in rows:
        print(f"| {gk['bond']} | {gk['K']} | {gk['exit']} | {fmt(q['train'])} | {x['train']:.2f} | "
              f"{q['val']['sharpe']:.2f} | {x['val']:.2f} | {q['test']['sharpe']:.2f} | {x['test']:.2f} |")

    # ---------- older data ----------
    print(f"\n## Older-data check (rule 7), UNSEEN {OLD[0]}..{OLD[1]}, PROXY fund NAVs (VFITX for IEF, VUSTX for TLT)\n")
    print("Proxy: Vanguard Treasury mutual-fund NAVs, close-to-close, same calendar rule; total return = raw NAV change + "
          "monthly income dividend accrued evenly over the month (these funds accrue daily). Yahoo's dividend-adjusted "
          "NAV puts the whole month's dividend on the last trading day, creating a FAKE month-end jump; it is shown only "
          "to document the bias. VFITX starts 1991-10-28. ^GSPC = S&P 500 price index (no dividends) as stock "
          "benchmark.\n")
    print("| | ret | CAGR | raw Sharpe | maxDD | trades | above T-bills | exposure |"); print("|---|---|---|---|---|---|---|---|")
    old = {}
    for bb in ["IEF", "TLT"]:
        f = PROXY[bb]; oi = C[f].loc[OLD[0]:OLD[1]].dropna().index
        ro, tro, wo = strat(C, oi, C[f], K, ex, COST)
        ro2, tro2, _ = strat(C, oi, C[f], K, ex, 2 * COST)
        rfo = rf_daily(C, oi); so = C["^GSPC"].reindex(oi).pct_change().fillna(0)
        go = C[f].reindex(oi).pct_change().fillna(0)
        old[bb] = (ro, oi, so)
        tag = " (chosen bond)" if bb == b else " (other bond, info)"
        print(f"| strategy {f}{tag} {oi[0]:%Y-%m}..| {fmt(perf(ro, tro))} | {xs(ro, rfo):.2f} | {wo.mean():.0%} |")
        print(f"| strategy {f} at 2x costs | {fmt(perf(ro2, tro2))} | {xs(ro2, rfo):.2f} | |")
        print(f"| {f} B&H | {fmt(perf(go, ONE))} | {xs(go, rfo):.2f} | |")
        print(f"| S&P 500 price B&H (same dates) | {fmt(perf(so, ONE))} | {xs(so, rfo):.2f} | |")
        rb, trb, _ = strat(C, oi, C[f + "_yahooadj"], K, ex, COST)
        print(f"| strategy on Yahoo-adjusted {f} (BIASED, record only) | {fmt(perf(rb, trb))} | {xs(rb, rfo):.2f} | |")
    ro, oi, so = old[b]
    print(f"\nOlder corr with S&P 500 daily returns (chosen bond): {ro.corr(so):.2f}")

    # ---------- event study ----------
    n = K + (1 if ex == "next1" else 0)
    print(f"\n## Event study: {n}-day bond return over the held window (one per month) vs all other {n}-day rolling "
          "windows\n")
    print("t = (held mean - other mean) / sqrt(var_held/n_held + var_other*len/n_other) (other windows overlap, so "
          "their variance is inflated by the window length).\n")
    print("| bond (data) | segment | months | mean held window | mean other windows | held hit rate | t |")
    print("|---|---|---|---|---|---|---|")
    for bb in ["IEF", "TLT"]:
        for k, s in seg.items():
            m, h, o, hr, tt = event(C[bb], idx, K, ex, s)
            print(f"| {bb} | {k} | {m} | {h:+.3%} | {o:+.3%} | {hr:.0%} | {tt:.2f} |")
        f = PROXY[bb]; oi = C[f].loc[OLD[0]:OLD[1]].dropna().index
        m, h, o, hr, tt = event(C[f], oi, K, ex, oi)
        print(f"| {f} (older proxy) | {oi[0]:%Y}-{oi[-1]:%Y} | {m} | {h:+.3%} | {o:+.3%} | {hr:.0%} | {tt:.2f} |")
        m, h, o, hr, tt = event(C[f + "_yahooadj"], oi, K, ex, oi)
        print(f"| {f} Yahoo-adjusted (BIASED) | {oi[0]:%Y}-{oi[-1]:%Y} | {m} | {h:+.3%} | {o:+.3%} | {hr:.0%} | {tt:.2f} |")

    print("\n## Event study, every grid cell (t, train / val / test / older proxy)\n")
    print("| bond | K | exit | train | val | test | older |"); print("|---|---|---|---|---|---|---|")
    for gk in GRID:
        cells = [f"{event(C[gk['bond']], idx, gk['K'], gk['exit'], s)[4]:.2f}" for s in seg.values()]
        f = PROXY[gk["bond"]]; oi = C[f].loc[OLD[0]:OLD[1]].dropna().index
        cells.append(f"{event(C[f], oi, gk['K'], gk['exit'], oi)[4]:.2f}")
        print(f"| {gk['bond']} | {gk['K']} | {gk['exit']} | " + " | ".join(cells) + " |")

    # ---------- bar checks ----------
    qs, qb = perf(r.loc[t], tr.loc[t]), perf(bh["SPY"].loc[t], ONE)
    print("\n## Bar checks (test segment, benchmark SPY)\n")
    print(f"- strategy Sharpe {qs['sharpe']:.2f} (above T-bills {xs(r.loc[t], rf.loc[t]):.2f}) vs SPY {qb['sharpe']:.2f}; "
          f"2x costs {q2['sharpe']:.2f}")
    print(f"- return {qs['ret']:+.1%} vs SPY {qb['ret']:+.1%} ({qs['ret'] / qb['ret']:.0%} of SPY); maxDD "
          f"{qs['maxdd']:.1%} vs SPY {qb['maxdd']:.1%}")
    print(f"- CAGR {qs['cagr']:+.1%} vs SPY {qb['cagr']:+.1%}; 2x costs CAGR {q2['cagr']:+.1%}")
    po, ps = perf(ro, ONE), perf(so, ONE)
    print(f"- older ({PROXY[b]}): Sharpe {po['sharpe']:.2f}, maxDD {po['maxdd']:.1%}, CAGR {po['cagr']:+.1%} vs "
          f"S&P price CAGR {ps['cagr']:+.1%}")


if __name__ == "__main__":
    main()
