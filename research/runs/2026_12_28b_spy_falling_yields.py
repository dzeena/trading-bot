"""Research run 2026-12-28 (b). H42: S&P 500 with a falling-yields filter.
Source: Quantified Strategies (YouTube), "What Happens to an S&P 500 Strategy When Bond Yields Fall?"
https://youtu.be/Prbu37wpVnA  (title/description only; standard version tested).
Rule: hold SPY only when the 10-year Treasury yield (^TNX) is "falling", else the off-asset.
  falling := TNX < SMA_N(TNX), N in {20, 50, 200}   or   TNX - TNX[N days ago] < 0, N in {20, 50}
  off-asset in {CASH (T-bills, earns ^IRX/252 per day), IEF (before IEF exists, 2002-07, it uses CASH)}
  = 10 combos, chosen on TRAIN Sharpe. Decide at the close (TNX close aligned to SPY dates, ffill), trade at the
  next open. 2 bps per side on every weight change (the cash leg is charged too, as if trading a T-bill ETF).
Main data: SPY from 1993 (Yahoo, adjusted), 60/20/20 split by date.
Older-data check: ^GSPC (price index, NO dividends) with ^TNX 1962-1992, close-to-close, one-day-late entry
(signal at close t -> held for close(t+1)->close(t+2)), cash leg earns ^IRX. Proxy only.
Usage: python research/runs/2026_12_28b_spy_falling_yields.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
ASSETS = ["SPY", "IEF", "CASH"]
GRID = [dict(kind="sma", N=n, off=o) for n in (20, 50, 200) for o in ("CASH", "IEF")] + \
       [dict(kind="chg", N=n, off=o) for n in (20, 50) for o in ("CASH", "IEF")]


def dl(t, start):
    return yf.download(t, start=start, auto_adjust=True, progress=False, threads=False)


def load():
    e = dl(["SPY", "IEF"], "1993-01-01")
    O, C = e["Open"].copy(), e["Close"].copy()
    idx = C["SPY"].dropna().index
    O, C = O.loc[idx], C.loc[idx]
    r = dl(["^TNX", "^IRX"], "1960-01-01")["Close"]
    tnx = r["^TNX"].reindex(idx, method="ffill")
    irx = r["^IRX"].reindex(idx, method="ffill")
    cash_r = (irx.shift(1) / 100 / 252).fillna(0)          # yield known at prior close
    cc = (1 + cash_r).cumprod()
    C["CASH"] = cc; O["CASH"] = cc.shift(1).fillna(1.0)    # cash accrues within the day leg
    return O[ASSETS], C[ASSETS], tnx, irx


def signal(tnx, kind, N):
    if kind == "sma":
        return (tnx < tnx.rolling(N).mean()).fillna(False)
    return ((tnx - tnx.shift(N)) < 0).fillna(False)


def build(O, C, tnx, kind, N, off):
    idx = O.index
    on_sig = signal(tnx, kind, N)
    ief_ok = C["IEF"].notna() & O["IEF"].notna()
    offa = pd.Series(off, index=idx)
    if off == "IEF":   # IEF before it trades -> cash; need it trading on the hold day (t+1)
        offa[~ief_ok.shift(-1, fill_value=True) | ~ief_ok] = "CASH"
    tgt = pd.DataFrame(0.0, index=idx, columns=ASSETS)
    tgt.loc[on_sig.values, "SPY"] = 1.0
    for a in ("IEF", "CASH"):
        tgt.loc[(~on_sig & (offa == a)).values, a] = 1.0
    iw = tgt.shift(1).fillna(0)          # decided at close t, held from open t+1
    on = iw.shift(1).fillna(0)
    return on, iw, on_sig


def evalc(O, C, tnx, cost, kw):
    on, iw, sig = build(O, C, tnx, **kw)
    r, tr = run(O.ffill().bfill(), C.ffill().bfill(), on, iw, cost)
    spy_entries = (iw["SPY"].gt(0) & iw["SPY"].shift(1).fillna(0).eq(0)).astype(int)
    return r, tr, spy_entries, iw["SPY"]


def seg_perf(r, tr, ent, expo, seg):
    out = {}
    for k, ix in seg.items():
        p = perf(r.loc[ix], tr.loc[ix]); p["spy_entries"] = int(ent.loc[ix].sum()); p["expo"] = expo.loc[ix].mean()
        out[k] = p
    return out


def hac_t(y, x=None, L=19):
    """OLS of y on [1, x] with Newey-West SE (lag L). Returns (coef, t) for the last regressor."""
    y = np.asarray(y, float)
    X = np.ones((len(y), 1)) if x is None else np.column_stack([np.ones(len(y)), np.asarray(x, float)])
    XtX_i = np.linalg.inv(X.T @ X); b = XtX_i @ X.T @ y; u = y - X @ b
    Xu = X * u[:, None]; S = Xu.T @ Xu
    for l in range(1, L + 1):
        w = 1 - l / (L + 1); G = Xu[l:].T @ Xu[:-l]; S += w * (G + G.T)
    V = XtX_i @ S @ XtX_i
    return b[-1], b[-1] / np.sqrt(V[-1, -1])


def older_check(kw, cost):
    g = dl(["^GSPC", "^TNX", "^IRX"], "1960-01-01")["Close"]
    g = g.loc["1962-01-02":"1992-12-31"]
    idx = g["^GSPC"].dropna().index
    px = g["^GSPC"].loc[idx]; tnx = g["^TNX"].reindex(idx).ffill(); irx = g["^IRX"].reindex(idx).ffill()
    sig = signal(tnx, kw["kind"], kw["N"]).astype(float)
    pos = sig.shift(2).fillna(0)              # signal close t -> return close(t+1)->close(t+2)
    pr = px.pct_change().fillna(0); cr = (irx.shift(1) / 100 / 252).fillna(0)
    sw = pos.diff().abs().fillna(0)
    r = pos * pr + (1 - pos) * cr - sw * 2 * cost   # off-asset = cash in this period (IEF does not exist)
    ent = ((pos > 0) & (pos.shift(1).fillna(0) == 0)).astype(int)
    p = perf(r, ent); p["spy_entries"] = int(ent.sum()); p["expo"] = pos.mean()
    bh = perf(pr, pd.Series([1])); bh["expo"] = 1.0
    # rough dividend sensitivity: add 3.5%/yr on days held in stocks (and every day for B&H)
    dv = 0.035 / 252
    p_d = perf(r + pos * dv, ent); bh_d = perf(pr + dv, pd.Series([1]))
    return p, bh, p_d, bh_d, idx[0], idx[-1]


def main():
    O, C, tnx, irx = load()
    idx = O.index; seg = segments(idx)
    spy_r = C["SPY"].pct_change().fillna(0)
    out = []
    P = lambda *a: out.append(" ".join(str(x) for x in a))
    P("# H42 — S&P 500 with a falling-yields filter (2026-12-28b)\n")
    P("Source: Quantified Strategies, *What Happens to an S&P 500 Strategy When Bond Yields Fall?* "
      "(https://youtu.be/Prbu37wpVnA). Only title/description available; standard version tested.\n")
    P(f"Data: SPY {idx[0].date()} → {idx[-1].date()} (Yahoo adjusted); ^TNX/^IRX closes ffilled to SPY dates. "
      f"IEF from 2002-07-30; before that the IEF variant holds CASH (T-bills via ^IRX). Cost {COST*1e4:.0f} bps/side "
      "on every weight change (cash leg charged as if trading a T-bill ETF). Decide at close, trade at next open.\n")
    P("Segments: " + ", ".join(f"{k} {v[0].date()}→{v[-1].date()}" for k, v in seg.items()) + "\n")

    rows = []
    for kw in GRID:
        r, tr, ent, ex = evalc(O, C, tnx, COST, kw)
        rows.append((kw, seg_perf(r, tr, ent, ex, seg)))
    P("## Train grid (choose on train Sharpe)\n")
    P("| rule | off | train ret | CAGR | Sharpe | maxDD | switches | SPY entries | exposure |")
    P("|---|---|---|---|---|---|---|---|---|")
    for kw, res in rows:
        p = res["train"]
        P(f"| {kw['kind']} N={kw['N']} | {kw['off']} | {p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | "
          f"{p['maxdd']:.1%} | {p['trades']} | {p['spy_entries']} | {p['expo']:.0%} |")
    kw, res = max(rows, key=lambda x: x[1]["train"]["sharpe"])
    desc = f"{'TNX < SMA' if kw['kind']=='sma' else 'TNX N-day change < 0'} N={kw['N']}, off-asset {kw['off']}"
    P(f"\n**Chosen on train:** {desc}\n")

    r, tr, ent, ex = evalc(O, C, tnx, COST, kw)
    r2, tr2, ent2, ex2 = evalc(O, C, tnx, 2 * COST, kw)
    res2 = seg_perf(r2, tr2, ent2, ex2, seg)
    bh = {k: dict(perf(spy_r.loc[ix], pd.Series([1])), expo=1.0) for k, ix in seg.items()}
    P("## Results (chosen rule)\n")
    P("| segment | series | return | CAGR | Sharpe | maxDD | switches | SPY entries | exposure |")
    P("|---|---|---|---|---|---|---|---|---|")
    for k in seg:
        p = res[k]; b = bh[k]
        P(f"| {k} | strategy | {p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | "
          f"{p['trades']} | {p['spy_entries']} | {p['expo']:.0%} |")
        P(f"| {k} | SPY B&H | {b['ret']:+.1%} | {b['cagr']:+.1%} | {b['sharpe']:.2f} | {b['maxdd']:.1%} | 1 | 1 | 100% |")
    t2 = res2["test"]
    P(f"\nTest with 2x costs ({2*COST*1e4:.0f} bps/side): return {t2['ret']:+.1%}, CAGR {t2['cagr']:+.1%}, "
      f"Sharpe {t2['sharpe']:.2f}, maxDD {t2['maxdd']:.1%}")
    ti = seg["test"]
    corr = np.corrcoef(r.loc[ti], spy_r.loc[ti])[0, 1]
    P(f"\nTest correlation of daily returns with SPY: {corr:.2f}")
    val = res["val"]; passed = val["ret"] > 0 and val["sharpe"] > 0.5
    P(f"\nValidation gate (ret > 0 and Sharpe > 0.5): {'PASS' if passed else 'FAIL'}")
    tot_trades = sum(res[k]["spy_entries"] for k in seg); tot_sw = sum(res[k]["trades"] for k in seg)
    P(f"Total SPY entries (round trips) all segments: {tot_trades}; total position switches: {tot_sw}")

    # older data
    po, bo, po_d, bo_d, a0, a1 = older_check(kw, COST)
    P(f"\n## Older-data check (proxy): ^GSPC price index + ^TNX, {a0.date()} → {a1.date()}\n")
    P("Close-to-close, one-day-late entry, off-asset = cash earning ^IRX (IEF did not exist), "
      f"{COST*1e4:.0f} bps/side x2 legs per switch. ^GSPC has NO dividends, which flatters the strategy vs B&H "
      "(cash leg earns interest, B&H gets no dividends); a rough sensitivity adds 3.5%/yr dividends on stock days.\n")
    P("| series | return | CAGR | Sharpe | maxDD | SPY entries | exposure |")
    P("|---|---|---|---|---|---|---|")
    P(f"| strategy (price only) | {po['ret']:+.1%} | {po['cagr']:+.1%} | {po['sharpe']:.2f} | {po['maxdd']:.1%} | {po['spy_entries']} | {po['expo']:.0%} |")
    P(f"| ^GSPC B&H (price only) | {bo['ret']:+.1%} | {bo['cagr']:+.1%} | {bo['sharpe']:.2f} | {bo['maxdd']:.1%} | 1 | 100% |")
    P(f"| strategy (+3.5% div approx) | {po_d['ret']:+.1%} | {po_d['cagr']:+.1%} | {po_d['sharpe']:.2f} | {po_d['maxdd']:.1%} | - | - |")
    P(f"| ^GSPC B&H (+3.5% div approx) | {bo_d['ret']:+.1%} | {bo_d['cagr']:+.1%} | {bo_d['sharpe']:.2f} | {bo_d['maxdd']:.1%} | - | - |")

    # calendar years
    P("\n## Calendar-year returns (chosen rule vs SPY)\n")
    P("| year | strategy | SPY | segment |"); P("|---|---|---|---|")
    yr_s = (1 + r).groupby(r.index.year).prod() - 1; yr_b = (1 + spy_r).groupby(spy_r.index.year).prod() - 1
    for y in yr_s.index:
        sg = next(k for k, ix in seg.items() if ix[0].year <= y <= ix[-1].year)
        P(f"| {y} | {yr_s[y]:+.1%} | {yr_b[y]:+.1%} | {sg} |")

    # diagnostic
    sig = signal(tnx, kw["kind"], kw["N"])
    fwd = (O["SPY"].shift(-21) / O["SPY"].shift(-1) - 1)     # next open -> open 20 days later
    P("\n## Diagnostic: average next-20-day SPY return (open t+1 → open t+21) by filter state at close t\n")
    P("Newey-West t-stats (lag 19, overlapping windows). 'diff t' = on minus off.\n")
    P("| segment | filter ON mean | t | n | filter OFF mean | t | n | diff | diff t |")
    P("|---|---|---|---|---|---|---|---|---|")
    for k, ix in seg.items():
        f = fwd.loc[ix]; s = sig.loc[ix]; m = f.notna()
        if kw["kind"] == "sma":
            m &= tnx.rolling(kw["N"]).mean().loc[ix].notna()
        f, s = f[m], s[m]
        mo, to = hac_t(f[s].values); mf, tf = hac_t(f[~s].values); d, td = hac_t(f.values, s.astype(float).values)
        P(f"| {k} | {mo:+.2%} | {to:.2f} | {int(s.sum())} | {mf:+.2%} | {tf:.2f} | {int((~s).sum())} | {d:+.2%} | {td:.2f} |")
    print("\n".join(out))


if __name__ == "__main__":
    main()
