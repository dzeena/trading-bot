"""Research run 2026-12-15: gap trading on macro-news mornings (CPI, jobs report, PPI, retail sales, ... at 08:30 ET).
News morning = the 08:30-08:34 pre-market volume is at least k x the 08:00-08:29 per-minute average (known at 08:35,
so a live bot could use it; no hand-typed date list). Long only:
H21 follow: if the 09:30 open gaps UP by >= g vs the prior close, buy the 09:31 open, sell the 15:59 close.
    fade:   if it gaps DOWN by >= g, buy the 09:31 open, sell the 15:59 close.
Grid k {3, 5} x mode {follow, fade} x g {0.3%, 0.6%} = 8. Control (report only): the same rule on non-news days.
3 bps/side, PDT cap, 60/20/20 by date, Sharpe on the daily series. Older-data check isn't possible (needs pre-market
volume); if anything passes, a CPI-date list check on daily data comes next.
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


def premarket_spike(df):
    m = df.index.hour * 60 + df.index.minute
    out = {}
    for d, g in df[(m >= 480) & (m < 515)].groupby(df[(m >= 480) & (m < 515)].index.date):
        mm = g.index.hour * 60 + g.index.minute
        base = g["Volume"][(mm >= 480) & (mm < 510)].sum() / 30.0
        spike = g["Volume"][(mm >= 510) & (mm < 515)].sum() / 5.0
        out[pd.Timestamp(d)] = spike / base if base > 0 else (np.inf if spike > 0 else 0.0)
    return out


def trade(d, prev_close, mode, g):
    if prev_close is None or len(d["o"]) < 3 or d["m"][0] != 570:
        return None
    gap = d["o"][0] / prev_close - 1
    if (mode == "follow" and gap >= g) or (mode == "fade" and gap <= -g):
        return d["c"][-1] / d["o"][1] - 1
    return None


def sim(days, prev, dates, news, p, cost, want_news=True):
    k, mode, g = p
    r = pd.Series(0.0, index=dates); td = []
    for i, d in enumerate(dates):
        is_news = news.get(d, 0.0) >= k
        if is_news != want_news or sum(1 for x in td if x > i - 5) >= 3:
            continue
        x = trade(days[d], prev.get(d), mode, g)
        if x is not None:
            r[d] = (1 + x) * (1 - cost) ** 2 - 1; td.append(i)
    return r, len(td)


def main():
    if "SPY" not in SYMS:
        SYMS.insert(0, "SPY")
    print("# Gap trading on macro-news mornings (08:30 pre-market volume spike), long only\n")
    grid = [(k, m, g) for k in (3, 5) for m in ("follow", "fade") for g in (0.003, 0.006)]
    spy = None
    rows = []
    for sym in SYMS:
        raw = fetch_data.load(sym, 2018)
        news = premarket_spike(raw)
        days = trio.sessions(raw); dates = sorted(days)
        prev = {d: days[dates[i - 1]]["c"][-1] for i, d in enumerate(dates) if i > 0}
        close = pd.Series({d: days[d]["c"][-1] for d in dates})
        if sym == "SPY":
            spy = close.pct_change().fillna(0)
            n3 = sum(1 for d in dates if news.get(d, 0) >= 3); n5 = sum(1 for d in dates if news.get(d, 0) >= 5)
            fri = [d for d in dates if d.weekday() == 4 and d.day <= 7]
            hit = np.mean([news.get(d, 0) >= 3 for d in fri])
            print(f"Data check (SPY): {n3} news mornings at k=3 ({n3 / len(dates) * 252:.0f}/yr), {n5} at k=5. "
                  f"First-Friday-of-month mornings (usually the jobs report) flagged at k=3: {hit:.0%}.\n")
        a, b = int(len(dates) * .6), int(len(dates) * .8)
        tr, va, te = dates[:a], dates[a:b], dates[b:]
        best = max(grid, key=lambda p: trio.stats(sim(days, prev, tr, news, p, COST)[0])[1])
        out = [sim(days, prev, x, news, best, COST) for x in (tr, va, te)]
        rt2, _ = sim(days, prev, te, news, best, 2 * COST)
        ctrl, nc = sim(days, prev, te, news, best, COST, want_news=False)
        sv = trio.stats(out[1][0]); ok = sv[0] > 0 and sv[1] > 0.5
        bh = close.loc[te].pct_change().fillna(0)
        corr = out[2][0].corr(spy.reindex(te).fillna(0))
        rows.append(f"| {sym} | {best} | {trio.fmt(trio.stats(out[0][0]))} | {trio.fmt(sv)} {'(pass)' if ok else '(fail)'} | "
                    f"{trio.fmt(trio.stats(out[2][0]))} | {out[2][1]} | {trio.fmt(trio.stats(rt2))} | "
                    f"{trio.fmt(trio.stats(ctrl))} ({nc}) | {trio.fmt(trio.stats(bh))} | {corr:.2f} | "
                    f"{sum(x[1] for x in out)} |")
        print(f"### {sym} train grid\n")
        for p in grid:
            r, n = sim(days, prev, tr, news, p, COST)
            print(f"- {p}: {trio.fmt(trio.stats(r))} | {n}")
        print()
    print("## Results (return / Sharpe / max DD)\n")
    print("| Symbol | Chosen (k, mode, gap) | Train | Validation | Test | Test trades | Test 2x costs | "
          "Control: same rule, non-news days (test) | B&H test | Corr SPY | Total trades |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
