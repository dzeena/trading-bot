"""Research run 2026-12-25 — H38: oil predicts stocks with a lag (Driesprong, Jacobsen & Maat 2008,
"Striking oil: Another puzzle?", J. Financial Economics 89(2)).
Rule: at each close t compute oil's return over a window W ending L trading days ago: P[t-L]/P[t-L-W]-1.
If it is < 0 (oil fell), hold SPY from the next open for H=5 trading days (signal re-checked daily, holding continues
while the signal stays on: target(t) = 1 if any signal in closes t-4..t). Otherwise hold the off-asset (cash at 0% or IEF).
Oil = CL=F (Yahoo continuous front month, from 2000-08-23; not roll-adjusted). On 2020-04-20 CL=F settled at -37.63:
the SIGNAL only uses the sign of P[t-L]-P[t-L-W] (well defined even with a negative price; equals the sign of the
return whenever the start price is positive); the REGRESSION drops windows containing a non-positive price.
USO (from 2006-04) is a robustness check of the signal and regression.
Grid (train Sharpe): W {5,20} x L {0,5} x off {cash, IEF} = 8. Costs 2 bps/side. 60/20/20 split on SPY dates from
the first CL=F date. IEF starts 2002-07: before that the IEF variant sits in cash. Cash earns 0% (engine convention).
Train (~2000-2016, incl. 2008) is in-sample; there is no separate pre-sample older data for CL=F.
Usage: python research/runs/2026_12_25a_oil_stocks_lag.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(__file__)
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments, zeros = base.run, base.perf, base.segments, base.zeros
COST = 0.0002
H = 5
ASSETS = ["SPY", "EFA", "IEF"]


def load():
    d = yf.download(ASSETS + ["CL=F", "USO"], start="2000-01-01", auto_adjust=True, progress=False, threads=False)
    start = d["Close"]["CL=F"].first_valid_index()
    idx = d["Close"]["SPY"].loc[start:].dropna().index
    O = d["Open"][ASSETS].reindex(idx); C = d["Close"][ASSETS].reindex(idx)
    oil = d["Close"]["CL=F"].reindex(idx).ffill()          # oil missing on a few SPY days -> last settle
    uso = d["Close"]["USO"].reindex(idx).ffill()
    return O, C, oil, uso, d["Close"]["CL=F"]


def signal(oil, W, L):
    a = oil.shift(L); b = oil.shift(L + W)
    return ((a - b) < 0) & a.notna() & b.notna()


def build(idx, sig, risky, off, C):
    tgt = sig.astype(float).rolling(H, min_periods=1).max().reindex(idx).fillna(0).values
    iw = zeros(None, idx, ASSETS)
    iw[risky] = pd.Series(tgt, index=idx).shift(1).fillna(0).values
    if off == "IEF":
        have = C["IEF"].notna().shift(1).fillna(False).astype(bool).values
        iw["IEF"] = np.where(have, 1 - iw[risky].values, 0.0)
    on = iw.shift(1).fillna(0)
    return on, iw


def strat(O, C, oil, W, L, off, risky="SPY", cost=COST):
    on, iw = build(O.index, signal(oil, W, L), risky, off, C)
    r, tr = run(O.fillna(0).replace(0, np.nan).ffill().fillna(1), C.ffill().fillna(1), on, iw, cost)
    # entries into the risky asset only (IEF switches are the other side of the same trade)
    ent = (iw[risky].gt(0) & on[risky].eq(0)).astype(int)
    return r, ent, iw[risky]


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def nw_t(y, x, lags):
    X = np.column_stack([np.ones(len(x)), x]); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    XtXi = np.linalg.inv(X.T @ X); S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, lags + 1):
        w = 1 - l / (lags + 1); G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None]); S += w * (G + G.T)
    V = XtXi @ S @ XtXi
    return b[1], b[1] / np.sqrt(V[1, 1])


def ols_t(y, x):
    X = np.column_stack([np.ones(len(x)), x]); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    V = (e @ e) / (len(y) - 2) * np.linalg.inv(X.T @ X)
    return b[1], b[1] / np.sqrt(V[1, 1])


if __name__ == "__main__":
    O, C, oil, uso, raw = load()
    idx = O.index; seg = segments(idx)
    print("# H38 — Oil predicts stocks with a lag (Driesprong, Jacobsen & Maat 2008)\n")
    print(f"Data: Yahoo daily, {idx[0].date()} -> {idx[-1].date()} ({len(idx)} SPY days). "
          + ", ".join(f"{k} {v[0].date()}–{v[-1].date()}" for k, v in seg.items()))
    print(f"\nCL=F data quality: first {raw.first_valid_index().date()}; NaN closes on SPY days after start: "
          f"{int(raw.reindex(idx).isna().sum())} (forward-filled); non-positive prices: "
          f"{', '.join(f'{d.date()} {v:.2f}' for d, v in raw[raw <= 0].items())}. "
          "Continuous front-month series is not roll-adjusted (roll gaps add noise to the window return). "
          "Signal uses the sign of the price difference (valid through the negative print); regression drops "
          "windows containing a price <= 0.")
    print(f"\nCosts {COST*1e4:.0f} bps/side; H = {H}; cash earns 0%; IEF variant in cash before IEF exists (2002-07). "
          "Decide at close, trade at next open.\n")

    grid = [(W, L, off) for W in (5, 20) for L in (0, 5) for off in ("cash", "IEF")]
    rows = []
    print("## Train grid (chosen on train Sharpe)\n\n| W | L | off | train ret | CAGR | Sharpe | maxDD | SPY entries | exposure |\n|---|---|---|---|---|---|---|---|---|")
    for W, L, off in grid:
        r, ent, pos = strat(O, C, oil, W, L, off)
        p = perf(r.loc[seg["train"]], ent.loc[seg["train"]])
        rows.append(((W, L, off), p))
        print(f"| {W} | {L} | {off} | {f(p)} | {pos.loc[seg['train']].mean():.0%} |")
    (W, L, off), _ = max(rows, key=lambda x: x[1]["sharpe"])
    print(f"\n**Chosen: W={W}, L={L}, off={off}**\n")

    spy = C["SPY"].pct_change().fillna(0)
    r, ent, pos = strat(O, C, oil, W, L, off)
    r2, ent2, _ = strat(O, C, oil, W, L, off, cost=2 * COST)
    res = {k: perf(r.loc[ix], ent.loc[ix]) for k, ix in seg.items()}
    bh = {k: perf(spy.loc[ix], pd.Series([1])) for k, ix in seg.items()}
    print("## Results (ret | CAGR | Sharpe | maxDD | trades)\n\n| segment | strategy | exposure | SPY buy & hold |\n|---|---|---|---|")
    for k, ix in seg.items():
        print(f"| {k} | {f(res[k])} | {pos.loc[ix].mean():.0%} | {f(bh[k])} |")
    p2 = perf(r2.loc[seg["test"]], ent2.loc[seg["test"]])
    print(f"| test, 2x costs | {f(p2)} | | |")
    print(f"\nTotal SPY entries (all segments): {int(ent.sum())}")
    val_ok = res["val"]["ret"] > 0 and res["val"]["sharpe"] > 0.5
    print(f"\nValidation gate (ret > 0 and Sharpe > 0.5): **{'PASS' if val_ok else 'FAIL'}**")
    corr = r.loc[seg["test"]].corr(spy.loc[seg["test"]])
    print(f"\nTest correlation of daily returns with SPY: {corr:.2f}")

    # always-on alternative check: same rule with USO as oil source (robustness, 2006+)
    ru, eu, pu = strat(O, C, uso, W, L, off)
    print("\n## Robustness: USO instead of CL=F (same params; USO from 2006-04, earlier days = no signal)\n\n| segment | strategy | exposure |\n|---|---|---|")
    for k, ix in seg.items():
        ix2 = ix[ix >= uso.first_valid_index() + pd.Timedelta(days=60)]
        print(f"| {k} (from {ix2[0].date()}) | {f(perf(ru.loc[ix2], eu.loc[ix2]))} | {pu.loc[ix2].mean():.0%} |")

    # EFA variant (information only)
    Oe = O.copy(); Ce = C.copy()
    re_, ee, pe = strat(Oe, Ce, oil, W, L, off, risky="EFA")
    efa = C["EFA"].pct_change().fillna(0)
    print("\n## Same rule on EFA instead of SPY (information only; EFA from 2001-08, cash before)\n\n| segment | strategy | exposure | EFA buy & hold |\n|---|---|---|---|")
    for k, ix in seg.items():
        ix2 = ix[ix >= C["EFA"].first_valid_index() + pd.Timedelta(days=40)]
        print(f"| {k} | {f(perf(re_.loc[ix2], ee.loc[ix2]))} | {pe.loc[ix2].mean():.0%} | {f(perf(efa.loc[ix2], pd.Series([1])))} |")

    # calendar years
    print("\n## Calendar-year returns (chosen rule vs SPY)\n\n| year | strategy | SPY |\n|---|---|---|")
    yr = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    for y, a, b in zip(yr(r).index, yr(r).values, yr(spy).values):
        print(f"| {y} | {a:+.1%} | {b:+.1%} |")

    # predictive regression: next-5-day SPY return (close t -> close t+5) on lagged oil return
    print("\n## Predictive regression: SPY return close(t)->close(t+5) on oil return over W days ending L days before t\n")
    print("Slope per 1.0 (100%) oil return. NW = Newey-West (4 lags) on overlapping daily obs; NO = OLS on non-overlapping obs (every 5th day).\n")
    print("| oil | W | L | segment | n | slope | t NW | n NO | slope NO | t NO |\n|---|---|---|---|---|---|---|---|---|---|")
    fwd = C["SPY"].shift(-5) / C["SPY"] - 1
    for name, px in (("CL=F", oil), ("USO", uso)):
        for (w, l) in [(5, 0), (5, 5), (20, 0), (20, 5)]:
            a = px.shift(l); b = px.shift(l + w)
            minp = px.rolling(w + 1).min().shift(l)
            x = (a / b - 1).where(minp > 0)
            for k, ix in seg.items():
                d = pd.DataFrame({"y": fwd, "x": x}).loc[ix].dropna()
                if len(d) < 50: continue
                s, t = nw_t(d.y.values, d.x.values, 4)
                dn = d.iloc[::5]; s2, t2 = ols_t(dn.y.values, dn.x.values)
                print(f"| {name} | {w} | {l} | {k} | {len(d)} | {s:+.4f} | {t:+.2f} | {len(dn)} | {s2:+.4f} | {t2:+.2f} |")
