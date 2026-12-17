"""Research run 2026-12-17 (b): H27 - pre-registered re-test of GLD as the risk-off leg of the higher-risk
2x S&P 500 trend strategy (yesterday, 2026_12_16e, GLD looked best on TEST but was NOT chosen on train, so its test
result is contaminated; this run looks for evidence that was not used for that comparison).

Rule (fixed, nothing to tune):
    2x S&P 500 (simulated: 2*r_SPY - T-bill - 0.95%/yr fee) while SPY closes above its 200-day SMA,
    else 100% gold (GLD; unlevered). Signal at close t, held from close t+1. 5 bps per side per unit of weight traded
    (risk-on <-> gold = 2 sides; to/from T-bill cash = 1 side). T-bills earn ^IRX.
Comparisons: frozen T-bill version (risk-off = T-bills) and SPY buy & hold, same windows.
Robustness (c), information only: gold only while gold's own 10-month trend is up (month-end close > mean of the
    last 10 month-end closes, decided at month-end, applied from the next day's signal), else T-bills.
Gold data: GLD from 2004-11-18; before that GC=F front gold futures (Yahoo, from 2000-08-30). Yahoo has NO gold bullion
    series before 2000-08 (only gold-MINER funds/indices such as ^XAU, FKRCX, USERX, which are equity-like and are NOT
    used), so before 2000-08 the gold leg earns T-bills and the gold version equals the T-bill version there.
Windows:
    (a) older data 1993-11 -> 2004-11 (gold leg = T-bills before 2000-08), and the only CLEAN gold period
        2000-08-31 -> 2004-11-30 reported separately.
    (b) 2004-12 -> today split 60/20/20 (ALREADY SEEN: yesterday's run included GLD on these exact windows).
"""
import sys, os, importlib.util, io, contextlib
import numpy as np, pandas as pd, yfinance as yf

s = importlib.util.spec_from_file_location("lt", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                              "2026_12_16_leveraged_trend.py"))
lt = importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()):
    s.loader.exec_module(lt)
d, rf, perf, f, lev = lt.d, lt.rf, lt.perf, lt.f, lt.lev
COST = 0.0005

x = yf.download(["GLD", "GC=F"], start="1990-01-01", auto_adjust=True, progress=False, threads=False)["Close"]
spy = d["SPY"].dropna()
idx = spy.index
R = spy.pct_change().fillna(0)
rfa = rf.reindex(idx).fillna(0)


def ret(sym):
    s_ = x[sym].dropna()
    return s_.reindex(idx).ffill().pct_change().where(idx.to_series() > s_.index[0])


G = ret("GLD").fillna(ret("GC=F"))                  # real GLD, GC=F before it
gold_ok = G.notna()
GOLD_START = G.index[gold_ok][0]
G = G.fillna(rfa)                                   # before 2000-08: T-bill cash

# gold's own 10-month trend (month-end), NaN before 10 month-ends of gold data exist -> treated as "not up"
glev = (1 + G.where(gold_ok, 0)).cumprod()
per = idx.to_series().dt.to_period("M")
me = per != per.shift(-1)
gm = glev[me & gold_ok]
gup_m = (gm > gm.rolling(10).mean()) & gm.rolling(10).mean().notna()
gold_up = gup_m.reindex(idx).ffill().fillna(False).astype(bool) & gold_ok

sig = (spy > spy.rolling(200).mean()).astype(float)  # decided at close t


def run(kind, cost=COST):
    """kind: 'CASH' (frozen T-bill version), 'GLD', 'GLDTF' (gold only if gold 10m trend up)."""
    if kind == "CASH":
        g = pd.Series(0.0, index=idx)
    elif kind == "GLD":
        g = ((sig == 0) & gold_ok).astype(float)       # no gold data yet -> T-bill cash (1-side cost)
    else:
        g = ((sig == 0) & gold_up).astype(float)
    W = pd.DataFrame({"ON": sig, "G": g}, index=idx)
    W["CASH"] = 1 - W["ON"] - W["G"]
    W = W.shift(2).fillna(0); W.iloc[:2, W.columns.get_loc("CASH")] = 1.0
    out = W["ON"] * lev(R, 2).reindex(idx).fillna(0) + W["G"] * G + W["CASH"] * rfa
    out -= W[["ON", "G"]].diff().abs().sum(axis=1).fillna(0) * cost
    return out.iloc[200:], W.iloc[200:]


def nsw(W, ix):
    w = W.loc[W.index.intersection(ix)]
    return int((w.diff().abs().sum(axis=1) > 0).sum())


def yr1_worst(r):
    eq = (1 + r).cumprod(); v = eq.pct_change(252).dropna()
    return v.min() if len(v) else float("nan")


main = idx[idx >= "2004-12-01"]
a, b = int(len(main) * .6), int(len(main) * .8)
seg = {"train": main[:a], "val": main[a:b], "test": main[b:]}
old = idx[(idx <= "2004-11-30") & (idx >= idx[200])]
clean = old[old > GOLD_START]
pre = old[old <= GOLD_START]
KINDS = ["GLD", "CASH", "GLDTF"]
NAME = {"GLD": "H27: 2x / GLD", "CASH": "frozen 2x / T-bills", "GLDTF": "(c) 2x / GLD-if-gold-trend-up else T-bills",
        "SPY": "SPY buy & hold"}
res = {k: run(k) for k in KINDS}
res2 = {k: run(k, 2 * COST) for k in KINDS}
bh = R


def row(k, ix, two=False):
    if k == "SPY":
        return f(perf(bh.loc[ix]))
    r = (res2 if two else res)[k][0]
    return f(perf(r.loc[ix]))


print("# H27: 2x S&P trend with GOLD as the risk-off asset - pre-registered re-test (simulated leverage)\n")
print(f"Gold series: GC=F front futures from {GOLD_START:%Y-%m-%d}, GLD from 2004-11-18. **Yahoo has no gold "
      "bullion series before 2000-08** (only gold-miner equity funds such as ^XAU/FKRCX/USERX, not used), so the gold "
      f"leg earns T-bills before {GOLD_START:%Y-%m}; the only clean older gold period is "
      f"{clean[0]:%Y-%m-%d} -> {clean[-1]:%Y-%m-%d} ({len(clean)/252:.1f} years).\n")
print("Rules fixed in advance (no parameters). Signal at close t, held from close t+1; 5 bps/side per unit traded. "
      "Sharpe is on raw daily returns (as in earlier runs).\n")

print("## (a) Older data - NOT used in any earlier selection involving gold\n")
for lbl, ix in [(f"CLEAN gold period {clean[0]:%Y-%m} -> {clean[-1]:%Y-%m}", clean),
                (f"full older window {old[0]:%Y-%m} -> {old[-1]:%Y-%m} (gold = T-bills before {GOLD_START:%Y-%m})", old),
                (f"pre-gold part {pre[0]:%Y-%m} -> {pre[-1]:%Y-%m} (GLD version == T-bill version here)", pre)]:
    print(f"### {lbl}\n")
    print("| strategy | result | 2x costs | switches | worst 1-yr | corr SPY |")
    print("|---|---|---|---|---|---|")
    for k in KINDS:
        r, W = res[k]
        print(f"| {NAME[k]} | {row(k, ix)} | {row(k, ix, True)} | {nsw(W, ix)} | {yr1_worst(r.loc[ix]):+.0%} | "
              f"{r.loc[ix].corr(bh.loc[ix]):.2f} |")
    print(f"| SPY buy & hold | {row('SPY', ix)} | - | 0 | {yr1_worst(bh.loc[ix]):+.0%} | 1.00 |\n")

print("## (b) 2004-12 -> today, 60/20/20 - ALREADY SEEN (yesterday's H24 included GLD on these exact windows; "
      "NOT independent evidence)\n")
print(f"train ..{main[a-1]:%Y-%m}, validation {main[a]:%Y-%m}..{main[b-1]:%Y-%m}, test {main[b]:%Y-%m} -> {main[-1]:%Y-%m-%d}\n")
print("| strategy | train | validation | TEST | TEST 2x costs | test switches | test corr SPY |")
print("|---|---|---|---|---|---|---|")
for k in KINDS:
    r, W = res[k]
    print(f"| {NAME[k]} | {row(k, seg['train'])} | {row(k, seg['val'])} | {row(k, seg['test'])} | "
          f"{row(k, seg['test'], True)} | {nsw(W, seg['test'])} | {r.loc[seg['test']].corr(bh.loc[seg['test']]):.2f} |")
print(f"| SPY buy & hold | {row('SPY', seg['train'])} | {row('SPY', seg['val'])} | {row('SPY', seg['test'])} | - | 0 | 1.00 |\n")

print("## Whole record and calendar years\n")
for k in KINDS:
    r, W = res[k]
    print(f"- {NAME[k]}: 1993-2026 {f(perf(r))}; 2004-2026 {f(perf(r.loc[main]))}; switches total {nsw(W, r.index)}; "
          f"worst rolling 1-yr {yr1_worst(r):+.0%} (main window {yr1_worst(r.loc[main]):+.0%})")
print(f"- SPY: 1993-2026 {f(perf(bh.loc[res['GLD'][0].index]))}; 2004-2026 {f(perf(bh.loc[main]))}; "
      f"worst rolling 1-yr {yr1_worst(bh.loc[res['GLD'][0].index]):+.0%}\n")
rr = {k: res[k][0] for k in KINDS}; ix0 = rr["GLD"].index
yrs = {k: (1 + v).groupby(v.index.year).prod() - 1 for k, v in rr.items()}
yrs["SPY"] = (1 + bh.loc[ix0]).groupby(ix0.year).prod() - 1
print("| year | H27 GLD | T-bills | (c) GLD-trend | SPY |")
print("|---|---|---|---|---|")
for y in yrs["GLD"].index:
    print(f"| {y} | {yrs['GLD'][y]:+.0%} | {yrs['CASH'][y]:+.0%} | {yrs['GLDTF'][y]:+.0%} | {yrs['SPY'][y]:+.0%} |")

# bar checks
print("\n## Bar checks for H27 (2x / GLD)\n")
t = perf(res["GLD"][0].loc[seg["test"]]); t2 = perf(res2["GLD"][0].loc[seg["test"]])
sp = perf(bh.loc[seg["test"]]); v = perf(res["GLD"][0].loc[seg["val"]])
oc = perf(res["GLD"][0].loc[clean]); oo = perf(res["GLD"][0].loc[old])
spc = perf(bh.loc[clean]); spo = perf(bh.loc[old])
print(f"- validation ret>0 & Sharpe>0.5: {'PASS' if v['ret'] > 0 and v['sh'] > 0.5 else 'FAIL'} (Sharpe {v['sh']:.2f}); "
      f"switches total main {nsw(res['GLD'][1], main)}")
print(f"- HR2 test CAGR {t['cagr']:+.1%} vs SPY {sp['cagr']:+.1%} (2x costs {t2['cagr']:+.1%}): "
      f"{'PASS' if t['cagr'] > sp['cagr'] and t2['cagr'] > sp['cagr'] else 'FAIL'} [already-seen window]")
print(f"- HR3 test DD {t['dd']:.0%}, older DD {oo['dd']:.0%} (clean {oc['dd']:.0%}); older CAGR {oo['cagr']:+.1%} vs SPY "
      f"{spo['cagr']:+.1%}; clean {oc['cagr']:+.1%} vs SPY {spc['cagr']:+.1%}: "
      f"{'PASS' if max(-t['dd'], -oo['dd']) <= .5 and oo['cagr'] > spo['cagr'] else 'FAIL'}")
print(f"- strict bar: test Sharpe {t['sh']:.2f} vs SPY {sp['sh']:.2f} (needs +0.10), DD {t['dd']:.0%} (needs <=20%): "
      f"{'PASS' if t['sh'] >= sp['sh'] + .1 and t['dd'] >= -.2 else 'FAIL'}")
print("\nNote: simulated 2x leverage ran about 0.7 pt/yr more optimistic than the real SSO over its life "
      "(2026_12_16_leveraged_trend.md); subtract roughly that from the risk-on share of returns.")
