"""Research run 2026-12-14: FOMC-day intraday effects (long only), 1-minute Alpaca SIP bars, 2018 -> 2026.
H19 Pre-announcement drift (Lucca & Moench 2015): on scheduled FOMC days, buy at the entry bar's open and sell at the
    13:58 bar's close, before the 14:00 statement. Grid entry {09:31, 12:00}.
H20 Post-announcement move: at the 14:29 bar's close compare with the 13:59 close. Mode 'follow': if up by > theta, buy
    the 14:30 open; mode 'fade': if down by > theta, buy the 14:30 open. Sell at the 15:59 close.
    Grid mode {follow, fade} x theta {0, 0.25%} = 4.
Dates: scheduled FOMC statement days, written by hand (2020 emergency moves excluded). A data check prints each date's
14:00-14:10 volume vs that session's 13:00-13:50 average; dates without a spike are reported (a typo check, not tuning).
About 8 events a year, so <100 trades: at best WATCH under the protocol. 3 bps/side; split 60/20/20 by session date;
Sharpe on the daily series (0 on non-trade days), same as the other intraday scripts.
"""
import os, sys, importlib.util
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import fetch_data
s = importlib.util.spec_from_file_location("trio", os.path.join(ROOT, "research/runs/2026_12_10b_intraday_trio.py"))
trio = importlib.util.module_from_spec(s); s.loader.exec_module(trio)
COST = 0.0003
SYMS = [x.strip() for x in os.getenv("RESEARCH_SYMBOLS", "SPY,QQQ").split(",") if x.strip()]
FOMC = """2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09""".split()
FOMC = set(pd.Timestamp(x) for x in FOMC)


def idx_of(d, minute):
    w = np.where(d["m"] == minute)[0]
    return int(w[0]) if len(w) else None


def h19(d, entry_min):
    j, k = idx_of(d, entry_min), idx_of(d, 13 * 60 + 58)
    if j is None or k is None:
        return None
    return d["c"][k] / d["o"][j] - 1


def h20(d, mode, theta):
    a, b, j = idx_of(d, 13 * 60 + 59), idx_of(d, 14 * 60 + 29), idx_of(d, 14 * 60 + 30)
    if a is None or b is None or j is None:
        return None
    mv = d["c"][b] / d["c"][a] - 1
    if (mode == "follow" and mv > theta) or (mode == "fade" and mv < -theta):
        return d["c"][-1] / d["o"][j] - 1
    return None


HYP = {"H19 pre-FOMC drift": (h19, [(9 * 60 + 31,), (12 * 60,)]),
       "H20 post-FOMC move": (h20, [(m, t) for m in ("follow", "fade") for t in (0.0, 0.0025)])}


def sim(days, dates, fn, p, cost):
    r = pd.Series(0.0, index=dates); n = 0
    for d in dates:
        if d in FOMC:
            g = fn(days[d], *p)
            if g is not None:
                r[d] = (1 + g) * (1 - cost) ** 2 - 1; n += 1
    return r, n


def main():
    if "SPY" not in SYMS:
        SYMS.insert(0, "SPY")
    print("# FOMC-day intraday effects (long only), 1-minute SIP bars\n")
    data, spy = {}, None
    for sym in SYMS:
        days = trio.sessions(fetch_data.load(sym, 2018)); dates = sorted(days)
        data[sym] = (days, dates)
        close = pd.Series({d: days[d]["c"][-1] for d in dates})
        if sym == "SPY":
            spy = close.pct_change().fillna(0)
            print("## Date check (SPY): 14:00-14:10 volume / 13:00-13:50 avg volume per minute\n")
            missing = sorted(d.date() for d in FOMC if d not in days and d <= dates[-1])
            ratios = []
            for f in sorted(x for x in FOMC if x in days):
                d = days[f]; m = d["m"]; v = d["v"]
                post = v[(m >= 840) & (m < 850)].mean(); pre = v[(m >= 780) & (m < 830)].mean()
                ratios.append((f.date(), post / pre if pre else np.nan))
            low = [f"{a} ({r:.1f}x)" for a, r in ratios if not r > 1.5]
            print(f"- {len(ratios)} dates found; median spike {np.nanmedian([r for _, r in ratios]):.1f}x; "
                  f"dates without a >1.5x spike: {', '.join(low) or 'none'}; missing from data: {missing or 'none'}\n")
        a, b = int(len(dates) * .6), int(len(dates) * .8)
        print(f"{sym}: {len(dates)} sessions; validation from {dates[a].date()}, test from {dates[b].date()}")
    print("\n## Results (return / Sharpe / max DD)\n")
    print("| Idea | Symbol | Chosen | Train | Validation | Test | Test trades | Test 2x costs | B&H test | Corr SPY | Total trades |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for name, (fn, grid) in HYP.items():
        for sym in SYMS:
            days, dates = data[sym]
            a, b = int(len(dates) * .6), int(len(dates) * .8)
            tr, va, te = dates[:a], dates[a:b], dates[b:]
            best = max(grid, key=lambda p: trio.stats(sim(days, tr, fn, p, COST)[0])[1])
            rtr, ntr = sim(days, tr, fn, best, COST); rv, nv = sim(days, va, fn, best, COST)
            rt, nt = sim(days, te, fn, best, COST); rt2, _ = sim(days, te, fn, best, 2 * COST)
            sv = trio.stats(rv); ok = sv[0] > 0 and sv[1] > 0.5
            bh = pd.Series({d: days[d]["c"][-1] for d in te}).pct_change().fillna(0)
            corr = rt.corr(spy.reindex(rt.index).fillna(0))
            print(f"| {name} | {sym} | {best} | {trio.fmt(trio.stats(rtr))} | {trio.fmt(sv)} {'(pass)' if ok else '(fail)'} | "
                  f"{trio.fmt(trio.stats(rt))} | {nt} | {trio.fmt(trio.stats(rt2))} | {trio.fmt(trio.stats(bh))} | "
                  f"{corr:.2f} | {ntr + nv + nt} |")
    print("\n## Average return per event, all years (before costs)\n")
    for name, (fn, grid) in HYP.items():
        for sym in SYMS:
            days, dates = data[sym]
            for p in grid:
                g = [fn(days[d], *p) for d in dates if d in FOMC]
                g = np.array([x for x in g if x is not None])
                if len(g):
                    print(f"- {name} {sym} {p}: {len(g)} events, mean {g.mean():+.3%}, win {(g > 0).mean():.0%}, "
                          f"t-stat {g.mean() / g.std(ddof=1) * np.sqrt(len(g)):.2f}")


if __name__ == "__main__":
    main()
