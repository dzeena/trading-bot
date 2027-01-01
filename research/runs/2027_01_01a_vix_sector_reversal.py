"""Research run 2027-01-01a.
H52 Sector reversal conditioned on high VIX (Nagel 2012, "Evaporating Liquidity", RFS 25(7)): short-term reversal
    returns are small on average but large when VIX is high (liquidity providers demand more compensation).
    Rule: at each weekly close (last trading day of the week), if the VIX condition holds, rank the 9 SPDR sector ETFs
    (XLB XLE XLF XLI XLK XLP XLU XLV XLY) by past-N-day return and buy the k worst equal-weight at the next open, hold
    to the next week's open (one week, ~5 trading days); otherwise T-bills (^IRX).
    Grid (chosen on TRAIN Sharpe ABOVE T-bills, >= 30 train trades if possible):
      VIX condition {VIX>25, VIX>30, VIX > its trailing 252-day 80th percentile} x k {1,2} x N {5,10} = 12.
    Control: H9 (2026-12-08), the UNCONDITIONAL sector reversal, REJECTED.
Same engine (run/perf/segments from 2026_12_05_etf_effects.py): decide at close, trade at next open, 2 bps/side,
60/20/20 split by date. Cash (un-invested weight) earns the T-bill rate (^IRX/252).
Train (~1999-2015, incl. 2000-02 and 2008) doubles as the in-sample older-data check (PROTOCOL rule 7).
Usage: python research/runs/2027_01_01a_vix_sector_reversal.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py")
run, segments = base.run, base.segments
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
SECT = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
CONDS = ["vix>25", "vix>30", "vix>p80_252"]


def load():
    d = yf.download(SECT + ["SPY", "^VIX", "^IRX"], start="1998-01-01", auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def perf(r, rf, n_trades):
    eq = (1 + r).cumprod(); yrs = len(r) / 252; x = r - rf
    return dict(ret=eq.iloc[-1] - 1, cagr=eq.iloc[-1] ** (1 / yrs) - 1,
                sharpe=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
                xs=x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else 0,
                maxdd=(eq / eq.cummax() - 1).min(), trades=int(n_trades.sum()))


def fmt(p):
    return (f"{p['ret']:+8.1%} | {p['cagr']:+6.1%} | {p['sharpe']:5.2f} | {p['xs']:5.2f} | {p['maxdd']:6.1%} | "
            f"{p['trades']:4d}")


def week_ends(idx):
    s = pd.Series(np.arange(len(idx)), index=idx)
    return s.groupby(idx.to_period("W-FRI")).max().values   # positional index of last trading day of each week


def vix_signal(vix, cond):
    if cond == "vix>25": return vix > 25
    if cond == "vix>30": return vix > 30
    return vix > vix.rolling(252, min_periods=252).quantile(0.8)


def build(P, idx, vix, cond, k, N):
    C = P["Close"][SECT].reindex(idx); ret = C / C.shift(N) - 1
    sig = vix_signal(vix, cond)
    tgt = pd.DataFrame(np.nan, index=idx, columns=SECT); active = []
    for i in week_ends(idx):
        w = pd.Series(0.0, index=SECT)
        on = bool(sig.iloc[i]) and ret.iloc[i].notna().all()
        if on: w[ret.iloc[i].nsmallest(k).index] = 1.0 / k
        tgt.iloc[i] = w; active.append((idx[i], on))
    iw = tgt.ffill().shift(1).fillna(0)
    return iw.shift(1).fillna(0), iw, pd.Series(dict(active))


def strat(P, O, C, rf, vix, cost, **kw):
    on, iw, act = build(P, O.index, vix, **kw)
    r, tr = run(O, C, on, iw, cost)
    r = r + rf * (1 - iw.sum(1))          # un-invested weight earns T-bills
    return r, tr, act


def events(P, O, vix, cond, k, N):
    """Per week (non-overlapping): return of k worst (open after decision -> open after next decision) minus EW of 9."""
    idx = O.index; C = P["Close"][SECT].reindex(idx); ret = C / C.shift(N) - 1
    we = week_ends(idx); sig = vix_signal(vix, cond); rows = []
    for a, b in zip(we[:-1], we[1:]):
        if a + 1 >= len(idx) or b + 1 >= len(idx) or ret.iloc[a].isna().any(): continue
        g = O.iloc[b + 1] / O.iloc[a + 1] - 1
        worst = ret.iloc[a].nsmallest(k).index
        rows.append((idx[a], g[worst].mean() - g.mean(), bool(sig.iloc[a])))
    return pd.DataFrame(rows, columns=["date", "spread", "high"]).set_index("date")


def tstat(x):
    return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 1 and x.std() > 0 else np.nan


if __name__ == "__main__":
    P = load()
    O = P["Open"][SECT].dropna(); C = P["Close"][SECT].loc[O.index]; idx = O.index
    seg = segments(idx)
    rf = (P["Close"]["^IRX"].reindex(idx).ffill() / 100 / 252).fillna(0)
    vix = P["Close"]["^VIX"].reindex(P["Close"].index).ffill().reindex(idx)
    spy = P["Close"]["SPY"].reindex(idx).pct_change().fillna(0)
    print(f"# H52 VIX-conditioned sector reversal (Nagel 2012)\n\ncost per side {COST:.4%}; data {idx[0]:%Y-%m-%d}..{idx[-1]:%Y-%m-%d}")
    print("segments: " + ", ".join(f"{k} {v[0]:%Y-%m-%d}..{v[-1]:%Y-%m-%d}" for k, v in seg.items()))
    print("columns: total return | CAGR | raw Sharpe | Sharpe above T-bills | max DD | trades\n")

    grid = [dict(cond=c, k=k, N=n) for c in CONDS for k in [1, 2] for n in [5, 10]]
    rows = []
    print("## Train grid (choose on train Sharpe above T-bills)\n")
    print("| cond | k | N | train | % weeks active |\n|---|---|---|---|---|")
    for kw in grid:
        r, tr, act = strat(P, O, C, rf, vix, COST, **kw)
        p = perf(r.loc[seg["train"]], rf.loc[seg["train"]], tr.loc[seg["train"]])
        pa = act.loc[seg["train"][0]:seg["train"][-1]].mean()
        rows.append((kw, p, r, tr, act))
        print(f"| {kw['cond']} | {kw['k']} | {kw['N']} | {fmt(p)} | {pa:.0%} |")
    cand = [x for x in rows if x[1]["trades"] >= 30] or rows
    kw, _, r, tr, act = max(cand, key=lambda x: x[1]["xs"])
    print(f"\n**Chosen on train: {kw}**\n")

    print("## Segment results (chosen params)\n")
    print("| seg | strategy: ret / CAGR / Sharpe / Sharpe>Tbill / maxDD / trades | % weeks active | SPY B&H: ret / CAGR / Sharpe / Sharpe>Tbill / maxDD |")
    print("|---|---|---|---|")
    res = {}; bh = {}
    for k_, s in seg.items():
        res[k_] = perf(r.loc[s], rf.loc[s], tr.loc[s]); bh[k_] = perf(spy.loc[s], rf.loc[s], pd.Series([1]))
        pa = act.loc[s[0]:s[-1]].mean()
        print(f"| {k_} | {fmt(res[k_])} | {pa:.0%} | {fmt(bh[k_])[:-7]} |")
    r2, tr2, _ = strat(P, O, C, rf, vix, 2 * COST, **kw)
    t2 = perf(r2.loc[seg["test"]], rf.loc[seg["test"]], tr2.loc[seg["test"]])
    print(f"\ntest at 2x costs ({2*COST:.4%}/side): {fmt(t2)}")
    te = seg["test"]
    print(f"test corr of daily returns with SPY: {r.loc[te].corr(spy.loc[te]):.2f}")
    print(f"test corr with SPY on active days only: {r.loc[te][r.loc[te].ne(rf.loc[te])].corr(spy.loc[te][r.loc[te].ne(rf.loc[te])]):.2f}")
    print(f"total trades all segments: {int(tr.sum())}")
    v = res["val"]
    print(f"validation gate (ret>0 and Sharpe>0.5): raw {'PASS' if v['ret']>0 and v['sharpe']>0.5 else 'FAIL'}, "
          f"above T-bills {'PASS' if v['ret']>0 and v['xs']>0.5 else 'FAIL'}")

    print("\n## Calendar-year returns (chosen params, 2 bps)\n\n| year | strategy | SPY | weeks active |\n|---|---|---|---|")
    for y, g in r.groupby(r.index.year):
        sy = (1 + spy.loc[g.index]).prod() - 1; a = act[act.index.year == y]
        print(f"| {y} | {(1+g).prod()-1:+.1%} | {sy:+.1%} | {int(a.sum())}/{len(a)} |")

    print("\n## Event comparison (core test of Nagel's claim)\n")
    print(f"Weekly, non-overlapping: 1-week return (open after decision -> next week's open) of the k={kw['k']} worst "
          f"sectors by N={kw['N']}-day return MINUS equal-weight of all 9; high-VIX weeks vs other weeks. No costs.\n")
    print("| cond | seg | high-VIX: n / mean / t | other: n / mean / t | diff (Welch t) |\n|---|---|---|---|---|")
    for c in CONDS:
        ev = events(P, O, vix, c, kw["k"], kw["N"])
        for k_, s in list(seg.items()) + [("all", idx)]:
            e = ev.loc[s[0]:s[-1]]; h = e[e.high].spread; o = e[~e.high].spread
            wt = (h.mean() - o.mean()) / np.sqrt(h.var() / len(h) + o.var() / len(o)) if len(h) > 1 else np.nan
            print(f"| {c} | {k_} | {len(h)} / {h.mean():+.2%} / {tstat(h):.2f} | {len(o)} / {o.mean():+.2%} / {tstat(o):.2f} | "
                  f"{h.mean()-o.mean():+.2%} ({wt:.2f}) |")
