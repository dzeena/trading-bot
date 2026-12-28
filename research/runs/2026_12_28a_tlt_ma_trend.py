"""Research run 2026-12-28 — H41 TLT moving-average trend (bond time-series momentum).
Source: Quantified Strategies (YouTube) "TLT 50 Day Moving Average Strategy Backtest" https://youtu.be/3jJ2wcnhIYE ;
academic backing: Moskowitz, Ooi & Pedersen (2012) time-series momentum (incl. bond futures).
Rule: at each close, if TLT close > its N-day SMA, hold TLT from the next open; else hold the off-asset from the
next open. Grid (chosen on TRAIN Sharpe): N in {50, 100, 200} x off in {cash, SHY} = 6 combos.
Cash = T-bills: daily accrual of ^IRX (13-week T-bill yield) / 252 on every day the position is not TLT/SHY.
Costs 2 bps/side on every weight change (also 4 bps for the 2x-cost check). 60/20/20 date split.
Older-data check (unseen): VUSTX (Vanguard Long-Term Treasury fund, NAV, close-to-close, one-day-delayed entry)
1986-05 -> 2002-06 as a PROXY for TLT, chosen N unchanged. If off = SHY, proxy is VFISX (from 1991-10), T-bills before.
Usage: python research/runs/2026_12_28a_tlt_ma_trend.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments, zeros = base.run, base.perf, base.segments, base.zeros
COST = 0.0002
NS = [50, 100, 200]; OFFS = ["cash", "SHY"]


def dl(t, start="1980-01-01"):
    d = yf.download(t, start=start, auto_adjust=True, progress=False, threads=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    return d


def load():
    d = yf.download(["TLT", "SHY", "SPY"], start="2002-01-01", auto_adjust=True, progress=False, threads=False)
    P = {f: d[f] for f in ["Open", "Close"]}
    irx = dl("^IRX")["Close"]
    return P, irx


def build(P, idx, N, off):
    """Returns on_w, id_w (assets TLT, SHY) and the boolean series 'in cash' per day (from that day's open)."""
    assets = ["TLT", "SHY"]
    c = P["Close"]["TLT"].reindex(idx)
    sig = (c > c.rolling(N).mean()) & c.rolling(N).mean().notna()
    tlt = sig.astype(float).shift(1).fillna(0)        # decided at close t-1, held from open t
    iw = zeros(None, idx, assets); iw["TLT"] = tlt.values
    if off == "SHY":
        iw["SHY"] = (1 - tlt).values
    on = iw.shift(1).fillna(0)
    cash = (iw.sum(1) == 0)
    return on, iw, cash


def strat(P, irx, idx, N, off, cost):
    on, iw, cash = build(P, idx, N, off)
    O = P["Open"][["TLT", "SHY"]].loc[idx]; C = P["Close"][["TLT", "SHY"]].loc[idx]
    r, _ = run(O, C, on, iw, cost)
    rf = (irx.reindex(idx).ffill() / 100 / 252).fillna(0)
    r = r + cash.astype(float) * rf
    entries = ((iw["TLT"] > 0) & (iw["TLT"].shift(1).fillna(0) == 0)).astype(int)   # TLT entries
    return r, entries, iw["TLT"]


def p_full(r, tr, expo=None):
    p = perf(r, tr)
    p["expo"] = np.nan if expo is None else float(expo.mean())
    return p


def row(name, p):
    e = "" if np.isnan(p.get("expo", np.nan)) else f"{p['expo']:.0%}"
    return (f"| {name} | {p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | "
            f"{p['trades']} | {e} |")


HDR = "| | return | CAGR | Sharpe | max DD | trades (TLT entries) | exposure (in TLT) |\n|---|---|---|---|---|---|---|"


def older(N, off, cost):
    v = dl("VUSTX")["Close"].loc[:"2002-06-30"]
    irx = dl("^IRX")["Close"]
    idx = v.index
    sma = v.rolling(N).mean()
    sig = ((v > sma) & sma.notna()).astype(float)
    pos = sig.shift(2).fillna(0)                 # decided at close t, fill at NAV close t+1, earns from t+2
    rv = v.pct_change().fillna(0)
    rf = (irx.reindex(idx).ffill() / 100 / 252).fillna(0)
    if off == "SHY":
        f = dl("VFISX")["Close"].reindex(idx)
        roff = f.pct_change()
        roff = roff.where(f.shift(1).notna(), rf).fillna(rf)
        offname = "VFISX (T-bills before 1991-10)"
    else:
        roff = rf; offname = "T-bills (^IRX)"
    r = pos * rv + (1 - pos) * roff - pos.diff().abs().fillna(0) * cost * (2 if off == "SHY" else 1)
    ent = ((pos > 0) & (pos.shift(1).fillna(0) == 0)).astype(int)
    start = idx[N + 2]
    r, ent, pos, rv = r.loc[start:], ent.loc[start:], pos.loc[start:], rv.loc[start:]
    return r, ent, pos, rv, offname


if __name__ == "__main__":
    P, irx = load()
    idx = P["Close"][["TLT", "SHY", "SPY"]].dropna().index
    idx = idx[max(NS):]                     # same start for every N (SMA warm-up)
    seg = segments(idx)
    print("# H41 TLT moving-average trend (bond time-series momentum)\n")
    print(f"Data: Yahoo daily adjusted, {idx[0]:%Y-%m-%d} .. {idx[-1]:%Y-%m-%d} (first 200 days used as SMA warm-up)."
          f" Segments: train {seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m}, val {seg['val'][0]:%Y-%m}.."
          f"{seg['val'][-1]:%Y-%m}, test {seg['test'][0]:%Y-%m}..{seg['test'][-1]:%Y-%m}.")
    print("Cash = T-bills via ^IRX/252 daily accrual. Costs 2 bps/side. Decide at close, trade next open.\n")

    rows = []
    for N in NS:
        for off in OFFS:
            r, e, x = strat(P, irx, idx, N, off, COST)
            rows.append(((N, off), {k: p_full(r.loc[s], e.loc[s], x.loc[s]) for k, s in seg.items()}))
    print("## Train grid (choice = best train Sharpe)\n")
    print("| N | off | train ret | train CAGR | train Sharpe | train maxDD | TLT entries | val Sharpe | val ret |")
    print("|---|---|---|---|---|---|---|---|---|")
    for (N, off), res in rows:
        t = res["train"]
        print(f"| {N} | {off} | {t['ret']:+.1%} | {t['cagr']:+.1%} | {t['sharpe']:.2f} | {t['maxdd']:.1%} | "
              f"{t['trades']} | {res['val']['sharpe']:.2f} | {res['val']['ret']:+.1%} |")
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30 * 0.6] or rows
    (N, off), res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    print(f"\n**Chosen: N = {N}, off-asset = {off}.**\n")

    r, e, x = strat(P, irx, idx, N, off, COST)
    r2, e2, _ = strat(P, irx, idx, N, off, 2 * COST)
    tlt = P["Close"]["TLT"].loc[idx].pct_change().fillna(0)
    spy = P["Close"]["SPY"].loc[idx].pct_change().fillna(0)
    one = pd.Series([1])
    print("## Segments (chosen params)\n")
    for k, s in seg.items():
        print(f"### {k} {s[0]:%Y-%m-%d} .. {s[-1]:%Y-%m-%d}\n")
        print(HDR)
        print(row("Strategy", p_full(r.loc[s], e.loc[s], x.loc[s])))
        if k == "test":
            print(row("Strategy, 2x costs", p_full(r2.loc[s], e2.loc[s], x.loc[s])))
        print(row("TLT buy & hold", p_full(tlt.loc[s], one, pd.Series(1.0, index=s))))
        print(row("SPY buy & hold (bar's benchmark)", p_full(spy.loc[s], one, None)))
        print()
    vp = perf(r.loc[seg["val"]], e.loc[seg["val"]])
    print(f"Validation gate (ret > 0 and Sharpe > 0.5): {'PASS' if vp['ret'] > 0 and vp['sharpe'] > 0.5 else 'FAIL'}\n")
    ts = seg["test"]
    print(f"Test correlation of daily returns: with SPY {r.loc[ts].corr(spy.loc[ts]):+.2f}, "
          f"with TLT {r.loc[ts].corr(tlt.loc[ts]):+.2f}\n")
    print(f"Total TLT entries (all segments): {int(e.sum())}\n")

    print("## Calendar-year returns\n")
    print("| year | strategy | TLT B&H | SPY B&H |\n|---|---|---|---|")
    for y in sorted(set(idx.year)):
        m = idx.year == y
        f = lambda z: (1 + z[m]).prod() - 1
        print(f"| {y} | {f(r):+.1%} | {f(tlt):+.1%} | {f(spy):+.1%} |")

    print("\n## Older-data check (unseen): VUSTX proxy, 1986 -> 2002-06\n")
    ro, eo, po, rv, offname = older(N, off, COST)
    print(f"Proxy for TLT: VUSTX (Vanguard Long-Term Treasury fund) NAV close-to-close, one-day-delayed entries; "
          f"off-asset {offname}. N = {N} unchanged. Period {ro.index[0]:%Y-%m-%d} .. {ro.index[-1]:%Y-%m-%d}. "
          "This is a PROXY (mutual fund NAV, not the ETF).\n")
    gspc = dl("^GSPC")["Close"].pct_change().reindex(ro.index).fillna(0)
    sptr = dl("^SP500TR")["Close"].pct_change()
    spyo = dl("SPY")["Close"].pct_change()
    print(HDR)
    print(row("Strategy (VUSTX proxy), full", p_full(ro, eo, po)))
    print(row("VUSTX buy & hold, full", p_full(rv, one, pd.Series(1.0, index=ro.index))))
    print(row("S&P 500 price index ^GSPC (no dividends), full", p_full(gspc, one)))
    w = ro.loc["1988-01-05":]
    print(row("Strategy, 1988-01..2002-06", p_full(w, eo.loc[w.index], po.loc[w.index])))
    print(row("S&P 500 total return ^SP500TR, 1988-01..2002-06", p_full(sptr.reindex(w.index).fillna(0), one)))
    w2 = ro.loc["1993-02-01":]
    print(row("Strategy, 1993-02..2002-06", p_full(w2, eo.loc[w2.index], po.loc[w2.index])))
    print(row("SPY buy & hold, 1993-02..2002-06", p_full(spyo.reindex(w2.index).fillna(0), one)))
    print(f"\nOlder-data corr with S&P 500 (^GSPC daily): {ro.corr(gspc):+.2f}")
