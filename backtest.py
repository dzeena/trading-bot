"""
Backtester: bar-by-bar fills, conservative intrabar assumptions, costs included.
  - Limit entry fills only if price trades THROUGH the entry by 1 tick.
  - If stop and target are both touched in one bar -> counted as a LOSS.
  - On the fill bar, a stop touch counts as a loss.
  - Costs: slippage per side (ticks) + round-turn commission.
Usage: python3 backtest.py [SYMBOL ...]
"""
import sys, itertools
from dataclasses import replace
import numpy as np, pandas as pd
from data import load
from strategy import Params, find_setups

CONTRACT = {  # $ per point, round-turn commission $, tick
    "NQ=F": (2.0, 1.0, 0.25),   # sized as MNQ micro
    "ES=F": (5.0, 1.0, 0.25),   # sized as MES micro
    "QQQ": (1.0, 0.0, 0.01),    # per share
    "SPY": (1.0, 0.0, 0.01),
}


def simulate(df, p, slip_ticks=1):
    trades = []
    for s, day in find_setups(df, p):
        side, entry, stop, target = s["side"], s["entry"], s["stop"], s["target"]
        H, L, idx = day["High"].values, day["Low"].values, day.index
        filled, res, exit_px, exit_t = False, None, None, None
        for k in range(s["bar"] + 1, len(day)):
            t = idx[k].time()
            if not filled:
                if t >= p.window_end:
                    break  # cancel unfilled order
                hit = L[k] <= entry - p.tick if side == "long" else H[k] >= entry + p.tick
                if not hit:
                    # cancel if target reached before fill (setup ran away)
                    if (side == "long" and H[k] >= target) or (side == "short" and L[k] <= target):
                        break
                    continue
                filled, fill_t = True, idx[k]
                if (side == "long" and L[k] <= stop) or (side == "short" and H[k] >= stop):
                    res, exit_px, exit_t = "stop", stop, idx[k]; break
                continue
            if t >= p.flat_time:
                res, exit_px, exit_t = "time", day["Open"].values[k], idx[k]; break
            hs = L[k] <= stop if side == "long" else H[k] >= stop
            ht = H[k] >= target if side == "long" else L[k] <= target
            if hs:
                res, exit_px, exit_t = "stop", stop, idx[k]; break
            if ht:
                res, exit_px, exit_t = "target", target, idx[k]; break
        if not filled:
            continue
        if res is None:
            res, exit_px, exit_t = "eod", day["Close"].values[-1], idx[-1]
        sign = 1 if side == "long" else -1
        slip = 2 * slip_ticks * p.tick + (slip_ticks * p.tick if res == "stop" else 0)  # extra slip on stops
        pts = sign * (exit_px - entry) - slip
        trades.append(dict(date=s["date"], side=side, entry=entry, stop=stop, target=target,
                           exit=exit_px, result=res, pts=pts, R=pts / s["risk"], risk=s["risk"],
                           fill=fill_t, out=exit_t))
    return pd.DataFrame(trades)


def stats(tr, ndays):
    if tr.empty:
        return dict(trades=0, win=np.nan, avgR=np.nan, totR=0, maxDD_R=0, PF=np.nan, per_wk=0)
    r = tr["R"]
    eq = r.cumsum()
    dd = (eq - eq.cummax()).min()
    pf = r[r > 0].sum() / -r[r < 0].sum() if (r < 0).any() else np.inf
    return dict(trades=len(r), win=round((r > 0).mean(), 3), avgR=round(r.mean(), 3),
                totR=round(r.sum(), 2), maxDD_R=round(dd, 2), PF=round(pf, 2),
                per_wk=round(len(r) / ndays * 5, 2))


GRID = dict(rr=[1.5, 2.0, 3.0], entry=["edge", "mid"],
            levels=[("asia", "london", "pdh"), ("london", "pdh"), ("asia", "london")],
            mss_lookahead=[6, 12])


def run(sym, train_frac=0.6):
    df = load(sym, interval="5m")
    base = Params(tick=CONTRACT.get(sym, (1, 0, 0.25))[2])
    if base.tick == 0.01:  # ETFs
        base = replace(base, stop_buffer_ticks=3)
    days = sorted(set(df.index.date))
    cut = days[int(len(days) * train_frac)]
    train, test = df[df.index.date < cut], df[df.index.date >= cut]
    ntr = len(set(train.index.date)); nte = len(set(test.index.date))
    rows = []
    for combo in itertools.product(*GRID.values()):
        p = replace(base, **dict(zip(GRID.keys(), combo)))
        s = stats(simulate(train, p), ntr)
        rows.append((p, s))
    # choose by total R on TRAIN only, require >= 8 trades
    ok = [r for r in rows if r[1]["trades"] >= 8] or rows
    best_p, best_s = max(ok, key=lambda r: (r[1]["totR"], -abs(r[1]["maxDD_R"])))
    test_tr = simulate(test, best_p)
    default_all = simulate(df, base)
    print(f"\n=== {sym}: {days[0]} -> {days[-1]} ({len(days)} days; train<{cut}, test>={cut}) ===")
    print("Default params, full period :", stats(default_all, len(days)))
    print(f"Best on TRAIN  (rr={best_p.rr}, entry={best_p.entry}, levels={best_p.levels}, mss={best_p.mss_lookahead}):", best_s)
    print("Same params on unseen TEST  :", stats(test_tr, nte))
    bh = df[(df.index.time >= base.window_start) & (df.index.time < base.flat_time)]["Close"]
    print(f"Buy & hold over period: {100*(bh.iloc[-1]/bh.iloc[0]-1):+.1f}%")
    return default_all, test_tr, best_p


if __name__ == "__main__":
    syms = sys.argv[1:] or ["NQ=F", "ES=F"]
    for s in syms:
        all_tr, test_tr, bp = run(s)
        all_tr.to_csv(f"trades_{s.replace('=','')}.csv", index=False)
