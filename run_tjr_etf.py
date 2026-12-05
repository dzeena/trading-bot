"""
TJR rules on QQQ (in the NQ slot) and SPY (in the ES slot), 1-minute Alpaca SIP bars incl.
extended hours (04:00-20:00 ET), cached in data/ by fetch_data.py.
  tick 0.01, no commission, 1 tick (0.01/share) slippage on entry and on stop exits.
  NOTE: ETFs don't trade overnight, so the "Asia" range (18:00-00:00) only sees the previous
  evening's 18:00-20:00 after-hours bars, and "London" (02:00-05:00) only 04:00-05:00 pre-market.
Out-of-sample: last 30% of trading days. Nothing is tuned anywhere; the split is a stability check.
    python3 run_tjr_etf.py
"""
import time
from dataclasses import replace
import numpy as np, pandas as pd
import fetch_data
from tjr import TJRBacktest, TJRParams, summarize

pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)


def stats(tr, ndays):
    s = summarize(tr, ndays)
    if tr.empty: return s
    r = tr.R
    w, l = r[r > 0], r[r <= 0]
    s["payoff"] = round(w.mean() / -l.mean(), 2) if len(w) and len(l) else np.nan
    s["t_stat"] = round(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))), 2) if len(r) > 2 else np.nan
    s["median_risk_$"] = round(tr.risk_pts.median(), 3)
    return s


if __name__ == "__main__":
    t0 = time.time()
    qqq, spy = fetch_data.load("QQQ"), fetch_data.load("SPY")
    end = min(qqq.index.max(), spy.index.max())
    days = sorted(pd.Timestamp(d) for d in set(qqq.index.date) & set(spy.index.date))
    split = days[int(len(days) * 0.7)]
    print(f"Data {days[0].date()} -> {end.date()}: {len(days)} days; OOS from {split.date()}")

    base = TJRParams(tick=0.01, slip_ticks=1, stop_buffer_ticks=2,
                     commission_pts={"NQ": 0.0, "ES": 0.0}, names={"NQ": "QQQ", "ES": "SPY"})
    variants = {
        "TJR rules (as in video)":            base,
        "  no ES/NQ alignment filter":        replace(base, require_alignment=False),
        "  no 1m continuation (enter on 5m)": replace(base, require_continuation=False),
        "  entries until 10:30 only":         replace(base, entry_end=pd.Timestamp("10:30").time()),
        "  entries until 11:30":              replace(base, entry_end=pd.Timestamp("11:30").time()),
        "  BOS only (no inverse FVGs)":       replace(base, use_ifvg=False),
        "  always trade QQQ":                 replace(base, trade="NQ"),
    }
    rows, main = [], None
    for name, p in variants.items():
        t1 = time.time()
        tr = TJRBacktest(qqq, spy, p, cache_key="etf").run()
        if len(tr): tr["date"] = pd.to_datetime(tr["date"])
        nis = sum(d < split for d in days)
        ins, oos = (tr[tr.date < split], tr[tr.date >= split]) if len(tr) else (tr, tr)
        for part, t, nd in (("all", tr, len(days)), ("in-sample 70%", ins, nis), ("OOS 30%", oos, len(days) - nis)):
            rows.append(dict(variant=name, period=part, **stats(t, nd)))
        if main is None: main = tr
        print(f"{name}: {len(tr)} trades ({time.time() - t1:.0f}s)", flush=True)
    res = pd.DataFrame(rows).set_index(["variant", "period"])
    print(res.to_string())
    res.to_csv("results/tjr_etf_summary.csv")
    main.to_csv("results/tjr_etf_trades.csv", index=False)
    yr = pd.DataFrame([dict(year=y, **stats(g, 0)) for y, g in main.groupby(main.date.dt.year)]).set_index("year")
    print(yr.drop(columns=["days"]).to_string())
    yr.drop(columns=["days"]).to_csv("results/tjr_etf_by_year.csv")
    print("\nBy symbol:"); print(main.groupby("sym").R.agg(["count", "mean", "sum", lambda r: (r > 0).mean()]))
    print("\nBy side:"); print(main.groupby("side").R.agg(["count", "mean", "sum", lambda r: (r > 0).mean()]))
    print("\nExit types:"); print(main.exits.value_counts())
    print("\nRisk (stop distance, $/share) quantiles:"); print(main.risk_pts.quantile([.1, .25, .5, .75, .9]))
    print(f"\nTotal time {time.time() - t0:.0f}s")
