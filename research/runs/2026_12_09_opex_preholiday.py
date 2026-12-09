"""Research run 2026-12-09 (short-term, event/calendar based; intraday blocked: Alpaca keys rejected here).
H11 Options-expiration week (Stivers & Sun 2013: high equity returns in monthly opex weeks). Hold an index ETF over
    the week containing the 3rd Friday of each month. Grid: entry {close of prior Friday, close of opex-week Monday}
    x exit {close of opex Friday, close of next Monday}. Tickers SPY, QQQ, IWM (best ticker NOT chosen; each reported).
H12 Pre-holiday effect (Ariel 1990; Kim & Park 1994): hold over the last N trading days before a US market holiday.
    Holidays found from the data (a weekday with no trading that is not a weekend). Grid N {1,2,3} x exit
    {close of the pre-holiday day, close of the first day after the holiday} = 6. SPY, QQQ, IWM.
Calendar rules are known in advance, so entering at the close is allowed (as with turn-of-month on 2026-12-05).
Engine, costs (2 bps/side), 60/20/20 split as earlier runs. Benchmark: buy & hold of the same ETF.
Usage: python research/runs/2026_12_09_opex_preholiday.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(__file__)
s = importlib.util.spec_from_file_location("base", os.path.join(here, "2026_12_05_etf_effects.py"))
base = importlib.util.module_from_spec(s); a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(base); sys.argv = a
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002


def hold_days(idx, held, assets, a):
    """held: boolean Series of days whose close-to-close return is held."""
    on = base.zeros(None, idx, assets); iw = base.zeros(None, idx, assets)
    on[a] = held.astype(float).values; iw[a] = held.astype(float).values
    return on, iw


def opex(P, idx, assets, entry, exit_):
    a = assets[0]; d = pd.Series(idx, index=idx)
    third_fri = {}
    for (y, m), g in d.groupby([idx.year, idx.month]):
        fr = pd.date_range(f"{y}-{m:02d}-01", periods=31, freq="D")
        fr = fr[(fr.month == m) & (fr.weekday == 4)][2]
        # opex is the 3rd Friday, or the prior trading day if that Friday is a holiday
        if (g <= fr).any():
            third_fri[(y, m)] = g[g <= fr].iloc[-1]
    held = pd.Series(False, index=idx); pos = {t: i for i, t in enumerate(idx)}
    for f in third_fri.values():
        i = pos[f]
        wk_start = i - f.weekday()                      # opex-week Monday (approx, by position)
        while wk_start > 0 and idx[wk_start].isocalendar()[1] != f.isocalendar()[1]:
            wk_start += 1
        start = wk_start if entry == "prior_fri_close" else wk_start + 1   # first held return day
        end = i if exit_ == "opex_fri" else min(i + 1, len(idx) - 1)
        held.iloc[start:end + 1] = True
    return hold_days(idx, held, assets, a)


def preholiday(P, idx, assets, N, exit_):
    a = assets[0]
    bdays = pd.bdate_range(idx[0], idx[-1]); missing = set(bdays.difference(idx))
    held = pd.Series(False, index=idx)
    for i in range(len(idx) - 1):
        gap = pd.bdate_range(idx[i], idx[i + 1])[1:-1]
        if any(g in missing for g in gap):             # idx[i] is the last trading day before a holiday
            lo = max(0, i - N + 1); hi = i if exit_ == "pre_close" else i + 1
            held.iloc[lo:hi + 1] = True
    return hold_days(idx, held, assets, a)


if __name__ == "__main__":
    P = base.load(); print(f"cost per side {COST:.4%}")
    tests = [("H11 opex week", opex, [dict(entry=e, exit_=x) for e in ["prior_fri_close", "mon_close"]
                                      for x in ["opex_fri", "next_mon"]]),
             ("H12 pre-holiday", preholiday, [dict(N=n, exit_=x) for n in [1, 2, 3] for x in ["pre_close", "post_close"]])]
    for name, fn, grid in tests:
        for t in ["SPY", "QQQ", "IWM"]:
            o = base.evaluate(f"{name} {t}", P, [t], base.START, grid, fn, COST, bh=t)
            O = P["Open"][[t]].loc[base.START:].dropna(); seg = o["seg"]
            on, iw = fn(P, O.index, [t], **o["params"]); r, _ = base.run(O, P["Close"][[t]].loc[O.index], on, iw, COST)
            spy = P["Close"]["SPY"].loc[O.index].pct_change().fillna(0)
            print(f"\n## {o['name']} {o['params']} passed_val={o['passed']}  test {seg['test'][0]:%Y-%m}..")
            for k in ["train", "val", "test"]:
                print(f"   {k:5s} {base.fmt(o['res'][k])}   | B&H {base.fmt(o['bh'][k])}")
            print(f"   test corr with SPY {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}, "
                  f"exposure {(iw.iloc[:, 0] > 0).loc[seg['test']].mean():.0%}")
