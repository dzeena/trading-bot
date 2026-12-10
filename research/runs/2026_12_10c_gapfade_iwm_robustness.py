"""Robustness report (REPORT ONLY, no re-tuning) for H15 gap-down fade on IWM, params fixed from 2026-12-10b:
gap >= 1.0% down at the 09:30 open, buy the 09:31 open, sell at the 15:59 close, no stop, PDT cap, 3 bps/side.
Prints: per-year returns, trade stats and longest losing streak per segment, all 12 grid neighbours on
validation/test, and the SAME fixed rule on other ETFs (an out-of-sample check across markets).
"""
import os, sys, importlib.util
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import fetch_data
s = importlib.util.spec_from_file_location("trio", os.path.join(ROOT, "research/runs/2026_12_10b_intraday_trio.py"))
trio = importlib.util.module_from_spec(s); s.loader.exec_module(trio)
FIX = (0.01, "close", False)
SYMS = [x.strip() for x in os.getenv("RESEARCH_SYMBOLS", "IWM,SPY,QQQ,DIA,XLK,SMH").split(",") if x.strip()]


def trades(days, prev, dates, p, cost):
    out, td = [], []
    for i, d in enumerate(dates):
        if sum(1 for x in td if x > i - 5) < 3:
            g = trio.h15(days[d], prev.get(d), *p)
            if g is not None:
                out.append((d, (1 + g) * (1 - cost) ** 2 - 1)); td.append(i)
    return pd.Series(dict(out), dtype=float)


def streak(t):
    best = cur = 0
    for x in t:
        cur = cur + 1 if x < 0 else 0; best = max(best, cur)
    return best


def tstats(t):
    if len(t) == 0:
        return "0 trades"
    w, l = t[t > 0], t[t <= 0]
    return (f"{len(t)} trades, win {len(w) / len(t):.0%}, avg win {w.mean():+.2%}, avg loss {l.mean():+.2%}, "
            f"worst {t.min():+.2%}, longest losing streak {streak(t)}")


def main():
    print("# Gap-down fade robustness (report only; params fixed: gap 1.0%, exit close, no stop)\n")
    data = {}
    for sym in SYMS:
        days = trio.sessions(fetch_data.load(sym, 2018)); dates = sorted(days)
        prev = {d: days[dates[i - 1]]["c"][-1] for i, d in enumerate(dates) if i > 0}
        a, b = int(len(dates) * .6), int(len(dates) * .8)
        data[sym] = (days, dates, prev, dates[:a], dates[a:b], dates[b:])
    days, dates, prev, tr, va, te = data["IWM"]
    r, _ = trio.simulate(days, prev, dates, trio.h15, FIX, trio.COST)
    print("## IWM by calendar year (fixed params)\n\n| Year | Return | Trades |\n|---|---|---|")
    t_all = trades(days, prev, dates, FIX, trio.COST)
    for y, g in r.groupby(r.index.year):
        print(f"| {y} | {(1 + g).prod() - 1:+.1%} | {(t_all.index.year == y).sum()} |")
    print("\n## IWM trade stats\n")
    for name, seg in [("train", tr), ("validation", va), ("test", te), ("all", dates)]:
        print(f"- {name}: {tstats(trades(days, prev, seg, FIX, trio.COST))}")
    print("\n## IWM: all 12 grid settings (validation | test), return / Sharpe / max DD\n")
    for p in [(g, e, st) for g in (0.005, 0.01, 0.015) for e in ("close", "fill") for st in (False, True)]:
        sv = trio.stats(trio.simulate(days, prev, va, trio.h15, p, trio.COST)[0])
        stt = trio.stats(trio.simulate(days, prev, te, trio.h15, p, trio.COST)[0])
        print(f"- {p}{' <- frozen' if p == FIX else ''}: {trio.fmt(sv)} | {trio.fmt(stt)}")
    print("\n## Same fixed rule on other ETFs (train | validation | test), return / Sharpe / max DD | test trades\n")
    for sym in SYMS:
        if sym == "IWM":
            continue
        days, dates, prev, tr, va, te = data[sym]
        seg = [trio.stats(trio.simulate(days, prev, x, trio.h15, FIX, trio.COST)[0]) for x in (tr, va, te)]
        bh = pd.Series({d: days[d]["c"][-1] for d in te}).pct_change().fillna(0)
        print(f"- {sym}: {' | '.join(trio.fmt(x) for x in seg)} | {len(trades(days, prev, te, FIX, trio.COST))} "
              f"(B&H test {trio.fmt(trio.stats(bh))})")


if __name__ == "__main__":
    main()
