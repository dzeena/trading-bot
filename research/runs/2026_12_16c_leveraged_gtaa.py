"""Research run 2026-12-16 (c): leverage the best risk-adjusted idea found so far instead of the S&P.
GTAA (2026-12-07 H7, params FIXED: SPY/EFA/IEF/GLD/VNQ 1/5 each, hold an asset when its month-end close > its 6-month
SMA, else SHY) run at leverage L via 2x daily ETFs (SSO, EFO, UST, UGL, URE exist on Alpaca; simulated here as
L x daily return - (L-1) x T-bill - 0.95%/yr fee; cash sleeve unlevered). Grid L {1, 1.5, 2} reported in full; L=2 is
the pre-registered pick (the user asked for more risk), so there is no selection on test.
Costs 10 bps/side (2x sector/bond/gold ETFs have wider spreads). Same engine/split as 2026_12_07b.
"""
import sys, os, importlib.util, numpy as np, pandas as pd
here = os.path.dirname(__file__)
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); b7 = _load("b7", "2026_12_07b_gtaa_3sleeve.py")
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0010
P = b7.load_all()
import yfinance as yf
rf = (yf.download("^IRX", start="2000-01-01", progress=False, auto_adjust=True)["Close"].squeeze().ffill() / 100 / 252)
assets = ["SPY", "EFA", "IEF", "GLD", "VNQ", "SHY"]
O = P["Open"][assets].loc["2005-01-01":].dropna(); C = P["Close"][assets].loc[O.index]
seg = base.segments(O.index); rfx = rf.reindex(O.index).ffill().fillna(0)
on, iw = b7.gtaa(P, O.index, assets, L=6, cash="SHY")
risky = ["SPY", "EFA", "IEF", "GLD", "VNQ"]
spy = P["Close"]["SPY"].loc[O.index].pct_change().fillna(0)
print(f"# Leveraged GTAA (simulated 2x ETFs), cost {COST:.2%}/side; test {seg['test'][0]:%Y-%m} →\n")
for L in (1.0, 1.5, 2.0):
    r, tr = base.run(O, C, on, iw, COST)
    w_risky = iw[risky].sum(1)                                   # fraction in risky assets (levered)
    r = r + (L - 1) * (r - iw["SHY"] * 0) * 0                   # placeholder kept simple below
    gross = (iw[risky] * (C[risky] / C[risky].shift(1) - 1).fillna(0)).sum(1)
    cash = iw["SHY"] * (C["SHY"] / C["SHY"].shift(1) - 1).fillna(0)
    turn = (iw.diff().abs().sum(1)).fillna(0) * L
    r = L * gross - (L - 1) * w_risky * rfx - w_risky * (0.0095 / 252 if L > 1 else 0) + cash - turn * COST
    out = [base.perf(r.loc[ix], tr.loc[ix]) for ix in seg.values()]
    print(f"- L={L}: " + " | ".join(f"{k} {base.fmt(p)} cagr {p['cagr']:+.1%}" for k, p in zip(seg, out))
          + f" | corr SPY test {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}")
    if L == 2.0:
        eq = (1 + r).cumprod(); y1 = eq.pct_change(252).dropna()
        print(f"  full 2005→: CAGR {eq.iloc[-1] ** (252 / len(r)) - 1:.1%}, max DD {(eq / eq.cummax() - 1).min():.0%}, "
              f"1-yr worst {y1.min():+.0%}, median {y1.median():+.0%}, losing 1-yr windows {(y1 < 0).mean():.0%}")
        print("  by year: " + ", ".join(f"{y} {x:+.0%}" for y, x in ((1 + r).groupby(r.index.year).prod() - 1).items()))
for k, ix in seg.items():
    p = base.perf(spy.loc[ix], pd.Series([1])); print(f"- SPY B&H {k}: {base.fmt(p)} cagr {p['cagr']:+.1%}")
