"""Research run 2026-12-11 (b). Daily Yahoo data 2000 -> 2026, so the train period IS the older-data check.
H18 Turnaround Tuesday (practitioner effect): if Monday's close is below Friday's close by more than m, buy at
    Tuesday's open and sell at Tuesday's close (a same-day trade; <= 1 per week, so the PDT cap never binds).
    Grid m {0%, 0.5%, 1.0%}. SPY, QQQ, IWM each reported (no picking of the best ticker).
H17 "Mostly in cash" SPY combo of two WATCH ideas, parameters FIXED from earlier runs (no new tuning):
    hold 100% SPY when EITHER (a) pre-holiday window (last 3 trading days before a US market holiday, through the
    first close after it; entered at the close) OR (b) RSI(2) pullback (RSI(2)<20 and close>200d SMA, exit RSI>55;
    entered/exited at the next open). Otherwise cash.
Costs 2 bps/side, 60/20/20 by date, benchmark buy & hold. Usage: python ... [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(__file__)
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
ph = _load("ph", "2026_12_09_opex_preholiday.py")
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002


def tuesday(P, idx, assets, m):
    a = assets[0]; c = P["Close"][a].reindex(idx)
    prev_ret = c.pct_change()
    is_tue = pd.Series(idx.weekday == 1, index=idx)
    prev_is_mon = pd.Series(np.r_[False, idx[:-1].weekday == 0], index=idx)
    sig = is_tue & prev_is_mon & (prev_ret.shift(1) < -m)     # Monday's close-to-close return, known before Tue open
    iw = base.zeros(None, idx, assets); iw[a] = sig.astype(float).values
    on = base.zeros(None, idx, assets)                        # never held overnight
    return on, iw


def combo(P, idx, assets):
    a = assets[0]
    on1, iw1 = ph.preholiday(P, idx, assets, N=3, exit_="post_close")
    on2, iw2 = pv.rsi2(P, idx, assets, lo=20)
    return np.maximum(on1, on2), np.maximum(iw1, iw2)


def show(name, P, a, build, grid):
    o = base.evaluate(name, P, [a], base.START, grid, build, COST, bh=a)
    O = P["Open"][[a]].loc[base.START:].dropna(); seg = o["seg"]
    on, iw = build(P, O.index, [a], **o["params"]); r, _ = base.run(O, P["Close"][[a]].loc[O.index], on, iw, COST)
    spy = P["Close"]["SPY"].loc[O.index].pct_change().fillna(0)
    print(f"\n## {name} {o['params']} passed_val={o['passed']}  "
          f"train {seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m}, test {seg['test'][0]:%Y-%m}..")
    for k in ["train", "val", "test"]:
        print(f"   {k:5s} {base.fmt(o['res'][k])}   | B&H {base.fmt(o['bh'][k])}")
    ex = ((on.iloc[:, 0] > 0) | (iw.iloc[:, 0] > 0)).loc[seg["test"]].mean()
    print(f"   test corr SPY {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}, exposure {ex:.0%}")
    yr = (1 + r).groupby(r.index.year).prod() - 1
    print("   by year: " + ", ".join(f"{y} {v:+.0%}" for y, v in yr.items()))


if __name__ == "__main__":
    P = base.load(); print(f"cost per side {COST:.4%}")
    for a in ["SPY", "QQQ", "IWM"]:
        show(f"H18 Turnaround Tuesday {a}", P, a, tuesday, [dict(m=m) for m in [0.0, 0.005, 0.01]])
    show("H17 SPY combo pre-holiday OR RSI(2)", P, "SPY", lambda P_, idx, assets: combo(P_, idx, assets), [dict()])
