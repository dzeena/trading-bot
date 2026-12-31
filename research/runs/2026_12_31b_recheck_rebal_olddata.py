"""Research run 2026-12-31 (b). RE-CHECK of the 2026-12-26 (a) H-a older-data result with corrected VUSTX prices.

Why: on 2026-12-30 (run 2026_12_30a) we found that Yahoo's dividend-adjusted VUSTX/VFITX NAV books each month's whole
income dividend on the month's LAST trading day. These funds accrue income daily, so the adjusted series has a fake
month-end jump of ~one month of coupon. H-a's TLT leg is held over the month end, so its older-data check (Sharpe 0.93,
1993-02..2002-07, VUSTX as TLT) may be inflated.

What this does (no rule or parameter changes): imports targets()/perf() from 2026_12_26a_rebalancing_flows.py and the
frozen chosen setting K=5, thr=2%, X=0, cost 2 bps/side, and reruns the 26a older() simulation exactly (decide at close
t, buy at close t+1 -> earn from t+2; cash earns 0 as in 26a), twice:
  (1) "yahoo-adj": VUSTX from yf auto_adjust=True (the original input; should reproduce 26a's numbers)
  (2) "corrected": VUSTX total return = raw NAV change + that month's dividends spread evenly over its trading days
      (same construction as 2026_12_30a load()).
The corrected VUSTX also changes the signal D = SPY MTD - TLT MTD (slightly), which is the honest re-run.
Also reported (new, not in 26a's older check): Sharpe above T-bills (^IRX/252; = Sharpe of the strategy with cash
earning T-bills, minus T-bills), and a per-side event t-stat on the older data (trade return vs all same-length
close-to-close windows), same definition as 26a side_stats() but with the older check's close fills.
Also re-runs the same older-data check of 2026_12_26b (frozen 2x trend + H-a sleeve; already REJECTED by review)
with corrected VUSTX, for the record.
Usage: python research/runs/2026_12_31b_recheck_rebal_olddata.py
"""
import sys, os, warnings, importlib.util, numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
rb = _load("rb", "2026_12_26a_rebalancing_flows.py")
hb = _load("hb", "2026_12_26b_trend_plus_rebalancing.py")
perf, targets, A = rb.perf, rb.targets, rb.A
K, THR, X, COST = 5, 0.02, 0, 0.0002
START, END = "1993-02-01", "2002-07-31"


def load():
    adj = yf.download(["SPY", "VUSTX", "^IRX"], start="1992-01-01", end=END, auto_adjust=True, progress=False,
                      threads=False)["Close"]
    f = yf.download(["VUSTX"], start="1992-01-01", end=END, auto_adjust=False, actions=True, progress=False,
                    threads=False)
    nav = f["Close"]["VUSTX"].dropna(); dv = f["Dividends"]["VUSTX"].reindex(nav.index).fillna(0)
    ym = nav.index.to_period("M")
    inc = dv.groupby(ym).transform("sum") / nav.groupby(ym).transform("count")
    r = nav.pct_change() + inc / nav.shift(1)
    corr = (1 + r.fillna(0)).cumprod()
    return adj, corr, nav, dv


def older(d, rf):
    """Exact copy of 26a older() logic on a given SPY/TLT close frame, plus extra stats."""
    tgt, sigs = targets(d, K, THR, X)
    w = pd.DataFrame({a: (tgt == a).astype(float).shift(2).fillna(0) for a in A})
    ret = d.pct_change().fillna(0)
    turn = w.diff().abs().sum(1).fillna(0)
    r = (w * ret).sum(1) - turn * COST
    tr = ((w.sum(1) > 0) & (w.sum(1).shift(1).fillna(0) == 0)).astype(int)
    # Sharpe above T-bills: cash days earn rf, then subtract rf  ==  w*(ret - rf) - costs
    ex = (w * ret.sub(rf, axis=0)).sum(1) - turn * COST
    xs = ex.mean() / ex.std() * np.sqrt(252)
    # per-side event check: held window = close(i+1) -> close(i+1+H), H = K+X+1 days earned under the shift(2) model
    pos = {t: i for i, t in enumerate(d.index)}
    H = int(w.sum(1).groupby((w.sum(1) == 0).cumsum()).sum().replace(0, np.nan).median())
    side = {}
    for a in A:
        rets = []
        for t, s, _ in sigs:
            if s != a:
                continue
            i = pos[t]
            if i + 1 + H < len(d):
                rets.append(d[a].iloc[i + 1 + H] / d[a].iloc[i + 1] - 1)
        allw = (d[a].shift(-H) / d[a] - 1).dropna()
        e = np.array(rets)
        t = (e.mean() - allw.mean()) / (e.std(ddof=1) / np.sqrt(len(e))) if len(e) > 1 else np.nan
        side[a] = (len(e), e.mean(), allw.mean(), (e > 0).mean(), t)
    return r, tr, xs, sigs, side, H, w


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f}"


def main():
    adj, corr, nav, dv = load()
    rf_all = (adj["^IRX"].ffill() / 100 / 252)
    base = adj[["SPY", "VUSTX"]].dropna()
    versions = {
        "yahoo-adj (26a original input)": base.rename(columns={"VUSTX": "TLT"})[A],
        "corrected VUSTX total return": pd.DataFrame({"SPY": base["SPY"], "TLT": corr.reindex(base.index)})[A],
    }
    print("# Re-check of H-a (2026-12-26 a) older-data result with corrected VUSTX (2026-12-31 b)\n")
    print(f"Frozen rule: K={K}, thr={THR:.0%}, X={X}, cost {COST:.2%}/side; 26a older() fill model (decide close t, buy "
          f"close t+1); period {START[:7]}..{END[:7]}; cash earns 0 in the Sharpe column (as 26a), T-bills in the "
          f"'Sharpe > T-bill' column.\n")
    # size of the bias
    yb = base["VUSTX"].pct_change(); cb = corr.reindex(base.index).pct_change()
    last = pd.Series(base.index.to_period("M"), index=base.index)
    last = last != last.shift(-1)
    print(f"VUSTX mean daily return on month's last trading day: yahoo-adj {yb[last].mean():+.3%}, corrected "
          f"{cb[last].mean():+.3%}; other days: yahoo-adj {yb[~last].mean():+.3%}, corrected {cb[~last].mean():+.3%}\n")
    out = {}
    for name, d in versions.items():
        d = d.loc[START:]                      # 26a downloaded from 1993-02-01, so its signals start there
        r, tr, xs, sigs, side, H, w = older(d, rf_all.reindex(d.index).fillna(0))
        oi = d.index >= START
        p = perf(r[oi], tr[oi])
        out[name] = (p, xs, sigs, side, H, w)
    print("## H-a older-data check, old vs corrected\n")
    print("| VUSTX input | ret | CAGR | Sharpe | Sharpe > T-bill | maxDD | trades | signals (TLT / SPY) |")
    print("|---|---|---|---|---|---|---|---|")
    for name, (p, xs, sigs, side, H, w) in out.items():
        nt = sum(s[1] == "TLT" for s in sigs)
        print(f"| {name} | {fmt(p)} | {xs:.2f} | {p['maxdd']:.1%} | {p['trades']} | {len(sigs)} ({nt} / {len(sigs)-nt}) |")
    one = pd.Series([1])
    print("\nBenchmarks (same period): ")
    for name, d in versions.items():
        q = perf(d["TLT"].loc[START:].pct_change().fillna(0), one)
        print(f"- VUSTX B&H, {name}: {fmt(q)} | maxDD {q['maxdd']:.1%}")
    q = perf(base["SPY"].loc[START:].pct_change().fillna(0), one); print(f"- SPY B&H: {fmt(q)} | maxDD {q['maxdd']:.1%}")
    a, b = list(out.values())
    same = len({x[:2] for x in a[2]} & {y[:2] for y in b[2]})
    print(f"\nSignals identical in date and side between the two inputs: {same} of {len(a[2])} / {len(b[2])}")
    print(f"Days held per trade under the 26a older() fill model: {a[4]} (close t+1 -> close t+1+{a[4]}; this "
          f"INCLUDES the month's last day and, because of the extra day of delay, the next month's first day)\n")

    print("## Per-side event check on older data (NEW: 26a computed this only on 2002+ data)\n")
    print("Trade return close(t+1)->close(t+1+H) vs all H-day close-to-close windows; overlapping windows, t optimistic.\n")
    print("| VUSTX input | side | n | mean trade | mean all windows | hit | t |"); print("|---|---|---|---|---|---|---|")
    for name, (p, xs, sigs, side, H, w) in out.items():
        for s in A:
            n, m, al, h, t = side[s]
            print(f"| {name} | {s} | {n} | {m:+.2%} | {al:+.2%} | {h:.0%} | {t:.2f} |")

    # sleeve contribution by side (corrected)
    print("\n## Return split by side (sum of daily strategy returns, before costs)\n")
    print("| VUSTX input | from TLT days | from SPY days |"); print("|---|---|---|")
    for name, d in versions.items():
        w = out[name][5]; d = d.loc[START:]; ret = d.pct_change().fillna(0); oi = d.index >= START
        print(f"| {name} | {(w['TLT'] * ret['TLT'])[oi].sum():+.1%} | {(w['SPY'] * ret['SPY'])[oi].sum():+.1%} |")

    # 26b older check (frozen 2x trend + sleeve), same correction
    print("\n## For the record: 2026-12-26 (b) older-data check (trend + sleeve; close-to-close, already REJECTED)\n")
    print("| VUSTX input | variant | ret | CAGR | Sharpe | maxDD | trades |"); print("|---|---|---|---|---|---|---|")
    ob = rf_all
    for name, d in versions.items():
        res = hb.build(d, ob.reindex(d.index).fillna(0))
        oi = d.index[d.index >= START]
        for v in ["trend", "combo"]:
            p = perf(res[v][0].loc[oi], res[v][1].loc[oi])
            print(f"| {name} | {v} | {fmt(p)} | {p['maxdd']:.1%} | {p['trades']} |")


if __name__ == "__main__":
    main()
