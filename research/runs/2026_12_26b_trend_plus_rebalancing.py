"""Research run 2026-12-26 (b). Combination, PRE-REGISTERED (no tuning): frozen sso_trend200_v1 (2x S&P when SPY >
# NOTE (2026-12-26 review): this script fills at the SAME close the signal used (close-to-close weights). Its
# headline numbers are optimistic; see research/reviews/2026-12-26_sso_trend200_rebal.md (FAIL). Do not reuse.
its 200-day average, cash otherwise) + the month-end rebalancing sleeve from run 2026-12-26a, used ONLY on days the
trend strategy is in cash. Sleeve settings fixed from 26a's TRAIN choice: K=5 trading days before month end,
thr=2%, exit at the month's last close; D = SPY MTD - TLT MTD; D > thr -> TLT, D < -thr -> SPY.
Question: does filling the trend strategy's idle cash with the sleeve raise return / Sharpe without a worse drawdown?
Simplifications (same for both versions): close-to-close returns, weights decided at close t earn day t+1;
2x leg = SSO from 2006-06-21, before that 2 x SPY daily minus 0.9%/yr fee; cash earns the 13-week T-bill (^IRX);
costs 2 bps per side on every weight change. Same 60/20/20 date split as 26a (from 2002-07-30).
Older-data check: 1993-02..2002-07 with 2 x SPY - fee and VUSTX for TLT.
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
rb = _load("rb", "2026_12_26a_rebalancing_flows.py")
perf, segments = rb.perf, rb.segments
COST, FEE = 0.0002, 0.009
K, THR, X = 5, 0.02, 0


def build(px, bill):
    r = px.pct_change().fillna(0)
    lev = 2 * r["SPY"] - FEE / 252
    if "SSO" in px:
        lev = lev.where(px["SSO"].isna(), r["SSO"])
    trend_on = px["SPY"] > px["SPY"].rolling(200).mean()
    tgt, sigs = rb.targets(px[["SPY", "TLT"]], K, THR, X)
    W = {}
    W["trend"] = pd.DataFrame({"LEV": trend_on.astype(float), "SPY": 0.0, "TLT": 0.0})
    w = W["trend"].copy()
    off = ~trend_on
    w.loc[off & (tgt == "SPY"), "SPY"] = 1.0
    w.loc[off & (tgt == "TLT"), "TLT"] = 1.0
    W["combo"] = w
    rets = pd.DataFrame({"LEV": lev, "SPY": r["SPY"], "TLT": r["TLT"]})
    out = {}
    for k, w in W.items():
        h = w.shift(1).fillna(0)                       # decided at close t -> earns t+1
        cash = 1 - h.sum(1)
        g = (h * rets).sum(1) + cash * bill
        g -= w.diff().abs().sum(1).fillna(0).shift(1).fillna(0) * COST
        out[k] = (g, (w.diff().clip(lower=0).sum(1) > 0).astype(int), h)
    return out


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def main():
    d = yf.download(["SPY", "TLT", "SSO", "^IRX"], start="2001-01-01", auto_adjust=True, progress=False,
                    threads=False)["Close"]
    bill = (d["^IRX"].ffill() / 100 / 252)
    px = d[["SPY", "TLT", "SSO"]]
    px = px[px[["SPY", "TLT"]].notna().all(1)]
    px = px[px.index < pd.Timestamp.now().normalize()]
    res = build(px, bill.reindex(px.index).fillna(0))
    idx = px.index[px.index >= "2002-07-30"]
    seg = segments(idx)
    spy = px["SPY"].pct_change().fillna(0)
    one = pd.Series([1])
    print("# Frozen 2x trend + month-end rebalancing sleeve in its idle cash (pre-registered, no tuning)\n")
    print(f"sleeve: K={K}, thr={THR:.0%}, exit X={X}; costs {COST:.2%}/side; 2x leg SSO (2 x SPY - {FEE:.1%}/yr before 2006-06)\n")
    print("| segment | trend only (ret / CAGR / Sharpe / maxDD / trades) | trend + sleeve | SPY B&H |")
    print("|---|---|---|---|")
    for k, s in seg.items():
        cells = [fmt(perf(res[v][0].loc[s], res[v][1].loc[s])) for v in ["trend", "combo"]]
        q = perf(spy.loc[s], one)
        print(f"| {k} {s[0]:%Y-%m}..{s[-1]:%Y-%m} | {cells[0]} | {cells[1]} | {q['cagr']:+.1%} CAGR / {q['sharpe']:.2f} / {q['maxdd']:.1%} |")
    t = seg["test"]
    for v in ["trend", "combo"]:
        h = res[v][2].loc[t]
        print(f"\n{v}: test corr with SPY {res[v][0].loc[t].corr(spy.loc[t]):.2f}; days in 2x {h['LEV'].mean():.0%}, "
              f"SPY {h['SPY'].mean():.0%}, TLT {h['TLT'].mean():.0%}, cash {1 - h.sum(1).mean():.0%}")

    # older unseen data
    o = yf.download(["SPY", "VUSTX", "^IRX"], start="1992-01-01", end="2002-07-31", auto_adjust=True,
                    progress=False, threads=False)["Close"]
    ob = o["^IRX"].ffill() / 100 / 252
    opx = o[["SPY", "VUSTX"]].dropna().rename(columns={"VUSTX": "TLT"})
    ores = build(opx, ob.reindex(opx.index).fillna(0))
    oi = opx.index[opx.index >= "1993-02-01"]
    print("\n## Older-data check (unseen 1993-02..2002-07; 2 x SPY - fee; VUSTX as TLT)\n")
    print("| | ret | CAGR | Sharpe | maxDD | trades |"); print("|---|---|---|---|---|---|")
    for v in ["trend", "combo"]:
        print(f"| {v} | {fmt(perf(ores[v][0].loc[oi], ores[v][1].loc[oi]))} |")
    print(f"| SPY B&H | {fmt(perf(opx['SPY'].pct_change().fillna(0).loc[oi], one))} |")

    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    a, b, c = yr(res["trend"][0].loc[idx]), yr(res["combo"][0].loc[idx]), yr(spy.loc[idx])
    print("\n## Calendar years (2002-07 ->)\n"); print("| year | trend | trend + sleeve | SPY |"); print("|---|---|---|---|")
    for y in a.index:
        print(f"| {y} | {a[y]:+.1%} | {b[y]:+.1%} | {c[y]:+.1%} |")


if __name__ == "__main__":
    main()
