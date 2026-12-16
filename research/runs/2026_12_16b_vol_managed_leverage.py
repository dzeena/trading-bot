"""Research run 2026-12-16 (b): volatility-managed leveraged S&P 500 (Moreira & Muir 2017, "Volatility-Managed
Portfolios"; Harvey et al. 2018). Exposure to the S&P = min(L_max, target_vol / realized_vol(20d)), held via a 3x ETF
(UPRO-like) plus T-bills, optionally only while SPY > its 200-day SMA. Rebalanced only when the target exposure moves
by more than 0.25 (fewer trades). Grid target {15, 20, 25}% x trend filter {off, on} = 6; L_max = 3.
Same simulation, costs (5 bps/side on traded exposure), one-day-late fills and 60/20/20 split as 2026_12_16.
Also reports the 2026-12-16 plain 2x/3x trend versions for comparison.
"""
import sys, os, importlib.util, io, contextlib
import numpy as np, pandas as pd
s = importlib.util.spec_from_file_location("lt", os.path.join(os.path.dirname(__file__), "2026_12_16_leveraged_trend.py"))
lt = importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()):
    s.loader.exec_module(lt)
d, rf, perf, f = lt.d, lt.rf, lt.perf, lt.f
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0005


def volman(target, trend, lmax=3.0, band=0.25, cost=COST):
    c = d["SPY"].dropna(); r = c.pct_change().fillna(0)
    vol = r.rolling(20).std() * np.sqrt(252)
    w = (target / vol).clip(upper=lmax).fillna(0)
    if trend:
        w = w.where(c > c.rolling(200).mean(), 0.0)
    pos = np.zeros(len(w)); cur = 0.0
    for i, x in enumerate(w.values):
        if (x == 0 and cur != 0) or abs(x - cur) > band:
            cur = x
        pos[i] = cur
    e = pd.Series(pos, index=c.index).shift(2).fillna(0)          # decided at close t, held from close t+1
    out = e * r - np.maximum(e - 1, 0) * rf.reindex(r.index) - (e / 3) * 0.0095 / 252 + (1 - np.minimum(e, 1)) * rf.reindex(r.index)
    out -= e.diff().abs().fillna(0) * cost
    return out.iloc[200:], int((e.diff().abs() > 0).sum()), e.iloc[200:]


if __name__ == "__main__":
    print(f"# Volatility-managed leveraged S&P 500 (simulated), cost {COST:.2%}/side\n")
    base, _, _ = volman(0.2, True); idx = base.index; a, b = int(len(idx) * .6), int(len(idx) * .8)
    seg = {"train": idx[:a], "val": idx[a:b], "test": idx[b:]}
    print(f"train {idx[0]:%Y-%m}..{idx[a-1]:%Y-%m}, validation ..{idx[b-1]:%Y-%m}, test {idx[b]:%Y-%m} →\n")
    res = {}
    for t in (0.15, 0.20, 0.25):
        for tr in (False, True):
            r, k, e = volman(t, tr); res[(t, tr)] = (r, k, e)
            print(f"- target {t:.0%} trend {tr}: " + " | ".join(f"{n} {f(perf(r.loc[ix]))}" for n, ix in seg.items())
                  + f" | rebalances {k}, avg exposure {e.mean():.2f}x")
    for L in (2, 3):
        r, k = lt.strat("SPY", L, 200); r = r.reindex(idx).fillna(0)
        print(f"- plain {L}x + 200d trend: " + " | ".join(f"{n} {f(perf(r.loc[ix]))}" for n, ix in seg.items()))
    bh = d["SPY"].pct_change().reindex(idx).fillna(0)
    print("- SPY buy & hold: " + " | ".join(f"{n} {f(perf(bh.loc[ix]))}" for n, ix in seg.items()))
    best = max(res, key=lambda p: perf(res[p][0].loc[seg["train"]])["sh"])
    r = res[best][0]
    print(f"\nChosen on train Sharpe: target {best[0]:.0%}, trend {best[1]}")
    eq = (1 + r).cumprod(); y1 = eq.pct_change(252).dropna()
    print(f"Full period: CAGR {eq.iloc[-1] ** (252 / len(r)) - 1:.1%}, max DD {(eq / eq.cummax() - 1).min():.0%}, "
          f"1-yr median {y1.median():+.0%}, worst {y1.min():+.0%}, best {y1.max():+.0%}, losing 1-yr windows {(y1 < 0).mean():.0%}")
    yr = (1 + r).groupby(r.index.year).prod() - 1
    print("By year: " + ", ".join(f"{y} {x:+.0%}" for y, x in yr.items()))
