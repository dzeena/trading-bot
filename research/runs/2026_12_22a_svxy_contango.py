"""Research run 2026-12-22a.
H29 Volatility risk premium with a term-structure filter (Simon & Campasano 2014; Carr & Wu 2009).
Hold SVXY only when the VIX curve is in contango, proxied by ^VIX / ^VIX3M < thr at the close (optionally also
^VIX < its 10-day mean); otherwise cash earning T-bills (^IRX 13-week yield / 252 per day, known at the prior close).
Decide at close(t), trade at open(t+1). Costs 5 bps per side. Grid: thr {1.00, 0.95, 0.90} x extra {none, vix<sma10}
= 6 combos, chosen on TRAIN Sharpe (>= 30 train trades). 60/20/20 date split of SVXY's history (from 2011-10).
NOTE: real SVXY prices from Yahoo. Before 2018-02-28 SVXY was a -1x short-VIX-futures fund; after it, -0.5x.
The Feb 5-6 2018 "Volmageddon" (~-90% overnight) is therefore in the data, in the TRAIN segment.
Usage: python research/runs/2026_12_22a_svxy_contango.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
run, perf, segments, zeros, next_open = base.run, base.perf, base.segments, base.zeros, pv.next_open
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0005
STRESS = {"Feb 2018 (Volmageddon)": ("2018-01-25", "2018-03-09"),
          "Mar 2020 (COVID)": ("2020-02-19", "2020-04-09"),
          "Aug 2024 (yen carry)": ("2024-07-24", "2024-08-16")}


def load():
    d = yf.download(["SVXY", "SPY", "^VIX", "^VIX3M", "^IRX"], start="2011-01-01", auto_adjust=True,
                    progress=False, threads=False)
    O, C = d["Open"], d["Close"]
    idx = C["SVXY"].dropna().index
    idx = idx[idx < pd.Timestamp.now('UTC').tz_localize(None).normalize()]   # drop today's (possibly partial) bar
    O, C = O.reindex(idx), C.reindex(idx)
    C[["^VIX", "^VIX3M", "^IRX"]] = C[["^VIX", "^VIX3M", "^IRX"]].ffill()
    return O, C


def strat(O, C, thr, extra, cost):
    a = ["SVXY"]; idx = C.index
    vix, v3 = C["^VIX"], C["^VIX3M"]
    sig = (vix / v3 < thr)
    if extra == "vix<sma10":
        sig &= vix < vix.rolling(10).mean()
    pos = sig.astype(float).values
    on, iw = next_open(pos, idx, a, "SVXY")
    r, tr = run(O[a], C[a], on, iw, cost)
    # cash earns T-bills: overnight leg and intraday leg each count half a day when flat
    rf = (C["^IRX"].shift(1).fillna(0) / 100 / 252)
    flat = 1 - 0.5 * (on["SVXY"] + iw["SVXY"])
    r = (1 + r) * (1 + flat * rf) - 1
    return r, tr, iw["SVXY"]


def bh(C, sym):
    return C[sym].pct_change().fillna(0)


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C = load(); idx = C.index; seg = segments(idx)
    one = pd.Series([1])
    print(f"# H29 SVXY with VIX/VIX3M contango filter — {idx[0].date()} to {idx[-1].date()}\n")
    print(f"Cost {COST*1e4:.0f} bps/side; decide at close, trade next open; flat = T-bills (^IRX). "
          "Real SVXY prices: -1x VIX-futures fund before 2018-02-28, -0.5x after (Feb 2018 blow-up included).\n")
    print("Segments: " + ", ".join(f"{k} {v[0].date()}–{v[-1].date()}" for k, v in seg.items()) + "\n")
    print("## Grid (return | CAGR | Sharpe | maxDD | trades)\n\n| thr | extra | train | val | test |\n|---|---|---|---|---|")
    rows = []
    for thr in [1.0, 0.95, 0.90]:
        for ex in ["none", "vix<sma10"]:
            r, tr, pos = strat(O, C, thr, ex, COST)
            res = {k: perf(r.loc[ix], tr.loc[ix]) for k, ix in seg.items()}
            rows.append(((thr, ex), res))
            print(f"| {thr} | {ex} | {f(res['train'])} | {f(res['val'])} | {f(res['test'])} |")
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    (thr, ex), res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    passed_val = res["val"]["ret"] > 0 and res["val"]["sharpe"] > 0.5
    r, tr, pos = strat(O, C, thr, ex, COST)
    r2, tr2, _ = strat(O, C, thr, ex, 2 * COST)
    spy, svxy = bh(C, "SPY"), bh(C, "SVXY")
    B = {k: perf(spy.loc[ix], one) for k, ix in seg.items()}
    S = {k: perf(svxy.loc[ix], one) for k, ix in seg.items()}
    t2 = perf(r2.loc[seg["test"]], tr2.loc[seg["test"]])
    print(f"\n## Chosen on train Sharpe: thr={thr}, extra={ex}\n")
    print("| segment | strategy | SPY B&H | SVXY B&H (unfiltered) |\n|---|---|---|---|")
    for k in seg:
        print(f"| {k} | {f(res[k])} | {f(B[k])} | {f(S[k])} |")
    print(f"| test @2x costs | {f(t2)} | | |")
    print(f"\nValidation passed (ret>0, Sharpe>0.5): **{passed_val}**")
    tix = seg["test"]
    corr = r.loc[tix].corr(spy.loc[tix])
    print(f"\nTest correlation of daily returns with SPY: **{corr:.2f}**  "
          f"(full-period {r.corr(spy):.2f}); time in market: test {pos.loc[tix].mean():.0%}, full {pos.mean():.0%}")
    print("\n## Calendar-year returns\n\n| year | strategy | SVXY B&H | SPY |\n|---|---|---|---|")
    for y, g in r.groupby(r.index.year):
        print(f"| {y} | {(1+g).prod()-1:+.1%} | {(1+svxy.loc[g.index]).prod()-1:+.1%} | {(1+spy.loc[g.index]).prod()-1:+.1%} |")
    print("\n## Stress windows (window return / worst single day)\n\n| window | strategy | SVXY B&H | SPY |\n|---|---|---|---|")
    for name, (a, b) in STRESS.items():
        cells = []
        for s in (r, svxy, spy):
            g = s.loc[a:b]
            cells.append(f"{(1+g).prod()-1:+.1%} / worst {g.min():+.1%} ({g.idxmin().date()})")
        print(f"| {name} | " + " | ".join(cells) + " |")
    g = r.loc["2018-02-01":"2018-02-09"]
    print("\nStrategy daily returns 2018-02-01..09 (position = held from open that day):\n")
    print("| date | VIX | VIX3M | ratio | pos | strat ret |\n|---|---|---|---|---|---|")
    for d in g.index:
        print(f"| {d.date()} | {C.loc[d,'^VIX']:.2f} | {C.loc[d,'^VIX3M']:.2f} | {C.loc[d,'^VIX']/C.loc[d,'^VIX3M']:.2f} | {pos.loc[d]:.0f} | {g.loc[d]:+.1%} |")
    # bar checks
    T, BT, Tr = res["test"], B["test"], res["train"]
    total_tr = sum(res[k]["trades"] for k in seg)
    strict = [
        ("1 passed validation & >=30 trades", passed_val and total_tr >= 30),
        ("2 test Sharpe >= SPY + 0.10", T["sharpe"] >= BT["sharpe"] + 0.10),
        ("3 2x-cost Sharpe > SPY", t2["sharpe"] > BT["sharpe"]),
        ("4 ret >= 80% SPY, or DD <= half SPY & Sharpe +0.20",
         T["ret"] >= 0.8 * BT["ret"] or (abs(T["maxdd"]) <= 0.5 * abs(BT["maxdd"]) and T["sharpe"] >= BT["sharpe"] + 0.2)),
        ("5 test maxDD within 20%", T["maxdd"] >= -0.20),
        ("6 next-open fills", True),
        ("7 older data (train 2011-) Sharpe>0 & DD within 20%", Tr["sharpe"] > 0 and Tr["maxdd"] >= -0.20)]
    hr = [
        ("1 passed validation & >=30 trades", passed_val and total_tr >= 30),
        ("2 test CAGR > SPY, also at 2x costs", T["cagr"] > BT["cagr"] and t2["cagr"] > BT["cagr"]),
        ("3 maxDD <= 50% test & older (train), older CAGR > SPY",
         T["maxdd"] >= -0.5 and Tr["maxdd"] >= -0.5 and Tr["cagr"] > B["train"]["cagr"]),
        ("4 next-open fills", True)]
    print(f"\nTotal trades (all segments): {total_tr}\n\n## Strict bar\n")
    for n, ok in strict: print(f"- {n}: **{'PASS' if ok else 'FAIL'}**")
    print("\n## Higher-risk tier\n")
    for n, ok in hr: print(f"- {n}: **{'PASS' if ok else 'FAIL'}**")
    print("\nOlder-data check: SVXY only exists from 2011-10, so no unseen pre-sample period exists; the TRAIN segment "
          "(in-sample, includes Feb 2018) is used as the older-data check — weaker than a true out-of-sample check.")
    print("\nGap risk: the filter is read at the close and acted on at the next open, so it cannot protect against an "
          "overnight/after-hours jump such as 5–6 Feb 2018 (VIX futures spiked after the 4pm close; SVXY opened ~-88%). "
          "In this backtest the filter was already flat before 5 Feb 2018 (ratio rose above the threshold on 1-2 Feb), "
          "i.e. the warning came one to two days early; a crash that starts overnight from calm contango would hit in full.")
