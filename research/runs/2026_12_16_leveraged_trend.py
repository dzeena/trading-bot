"""Research run 2026-12-16 (user asked for more risk / bigger returns). Higher-risk, evidence-backed idea:
H22 Leveraged index ETF with a trend filter (Gayed & Bilello 2016, "Leverage for the Long Run"): hold a 2x or 3x daily
    S&P 500 / Nasdaq-100 ETF while the UNDERLYING closes above its n-day SMA, else T-bills. Volatility clusters in
    downtrends, so the filter dodges most of the leverage decay and crash risk.
    Grid L {2, 3} x n {100, 200} per underlying (SPY -> SSO/UPRO, QQQ -> QLD/TQQQ). Params chosen on train Sharpe.
Leveraged returns are SIMULATED from the underlying so the test covers 1993/1999 -> 2026 (dot-com and 2008 included):
    r_L = L * r - (L - 1) * T-bill - 0.95%/yr fee.  Checked against the real ETFs where they exist (printed).
Fills: signal at the close of day t, trade at the close of day t+1 (one full day late; stricter than next open).
Costs 5 bps per side on switches. Cash earns the 13-week T-bill. 60/20/20 by date. Benchmarks: SPY and QQQ buy & hold.
"""
import numpy as np, pandas as pd, yfinance as yf

FEE, COST = 0.0095, 0.0005
d = yf.download(["SPY", "QQQ", "^IRX", "SSO", "UPRO", "QLD", "TQQQ"], start="1993-01-01", auto_adjust=True,
                progress=False, threads=False)["Close"]
rf = (d["^IRX"].ffill() / 100 / 252).fillna(0)


def lev(r, L):
    return L * r - (L - 1) * rf.reindex(r.index) - FEE / 252


def perf(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 252
    return dict(ret=eq.iloc[-1] - 1, cagr=eq.iloc[-1] ** (1 / yrs) - 1,
                sh=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0, dd=(eq / eq.cummax() - 1).min())


def f(p):
    return f"{p['ret']:+.0%} / CAGR {p['cagr']:+.1%} / Sharpe {p['sh']:.2f} / max DD {p['dd']:.0%}"


def strat(u, L, n, cost=COST):
    c = d[u].dropna(); r = c.pct_change().fillna(0)
    sig = (c > c.rolling(n).mean()).astype(float)
    pos = sig.shift(2).fillna(0)                         # decided at close t, held from close t+1
    out = pos * lev(r, L) + (1 - pos) * rf.reindex(r.index)
    out -= pos.diff().abs().fillna(0) * cost
    return out.iloc[n:], int((pos.diff() > 0).sum())


print("# Leveraged index ETF + trend filter (simulated leverage, 1993/1999 -> 2026)\n")
print("## Simulation check vs real ETFs (CAGR over each ETF's life)\n")
for u, L, real in [("SPY", 2, "SSO"), ("SPY", 3, "UPRO"), ("QQQ", 2, "QLD"), ("QQQ", 3, "TQQQ")]:
    x = d[real].dropna(); rr = x.pct_change().dropna()
    sim = lev(d[u].pct_change().reindex(rr.index), L)
    print(f"- {real}: real {perf(rr)['cagr']:+.1%}/yr, simulated {perf(sim)['cagr']:+.1%}/yr, "
          f"daily corr {rr.corr(sim):.3f} ({x.index[0]:%Y} →)")
rows = []
for u in ["SPY", "QQQ"]:
    base, _ = strat(u, 1, 200)
    idx = base.index; a, b = int(len(idx) * .6), int(len(idx) * .8)
    seg = {"train": idx[:a], "val": idx[a:b], "test": idx[b:]}
    print(f"\n## {u}: train {idx[0]:%Y-%m}..{idx[a - 1]:%Y-%m}, validation ..{idx[b - 1]:%Y-%m}, test {idx[b]:%Y-%m} → \n")
    res = {}
    for L in (1, 2, 3):
        for n in (100, 200):
            r, k = strat(u, L, n); r = r.reindex(idx).fillna(0)
            res[(L, n)] = (r, k)
            print(f"- L={L} n={n}: " + " | ".join(f"{s} {f(perf(r.loc[ix]))}" for s, ix in seg.items()) + f" | entries {k}")
    for name, bh in [(u, d[u].pct_change()), ("SPY", d["SPY"].pct_change())]:
        bh = bh.reindex(idx).fillna(0)
        print(f"- {name} buy & hold: " + " | ".join(f"{s} {f(perf(bh.loc[ix]))}" for s, ix in seg.items()))
    best = max([(L, n) for L in (2, 3) for n in (100, 200)], key=lambda p: perf(res[p][0].loc[seg["train"]])["sh"])
    r, k = res[best]; r2, _ = strat(u, best[0], best[1], 2 * COST); r2 = r2.reindex(idx).fillna(0)
    v = perf(r.loc[seg["val"]]); t = perf(r.loc[seg["test"]]); t2 = perf(r2.loc[seg["test"]])
    spy = perf(d["SPY"].pct_change().reindex(seg["test"]).fillna(0))
    yr = (1 + r).groupby(r.index.year).prod() - 1
    rows.append((u, best, v, t, t2, spy, k, perf(r.loc[seg["train"]]), yr))
print("\n## Chosen (on train Sharpe) and verdict inputs\n")
for u, best, v, t, t2, spy, k, tr, yr in rows:
    print(f"- {u} L={best[0]} n={best[1]}: train {f(tr)}; validation {f(v)} ({'pass' if v['ret'] > 0 and v['sh'] > 0.5 else 'fail'}); "
          f"TEST {f(t)}; test 2x costs {f(t2)}; SPY B&H test {f(spy)}; entries {k}")
    print("  by year: " + ", ".join(f"{y} {x:+.0%}" for y, x in yr.items()))
