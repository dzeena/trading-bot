"""Research run 2026-12-16 (e): H24 - higher-risk tier improvement. The frozen higher-risk strategy is
"2x S&P 500 (simulated, SSO-like) while SPY closes above its 200-day SMA, else T-bills". H24 replaces the T-bill
risk-off leg with an asset that tends to rise when stocks fall, held UNLEVERED.

Pre-registered variants (risk-on leg L = 2 only; chosen on TRAIN Sharpe):
    risk-off in {T-bills (baseline), IEF, TLT, GLD, BEST(IEF,GLD)}
    BEST(IEF,GLD) = whichever of IEF / GLD has the higher trailing 63-day (3-month) total return, re-checked on the
    day the trend signal turns risk-off and at every month-end close while risk-off (otherwise held).
3x risk-on leg is reported for information only (not used for selection).
Rules / simulation (same as 2026_12_16_leveraged_trend.py, functions imported from it):
    - leveraged daily return r_L = L*r_SPY - (L-1)*T-bill - 0.95%/yr fee
    - signal and risk-off choice decided at close t, held from close t+1 (one full day late)
    - costs 5 bps per side on every traded unit of weight (risk-on <-> asset switch = 2 sides; to/from T-bills = 1 side;
      IEF <-> GLD swap = 2 sides); T-bills are cash earning ^IRX
    - Yahoo daily auto-adjusted closes (total return)
Main test: 2004-12 -> today (all ETFs exist), split 60/20/20 by date.
Older-data check (rule 7): 1993-01 -> 2004-11 (never used for selection), with proxies:
    IEF <- VFITX (Vanguard Intermediate-Term Treasury fund) ; TLT <- VUSTX (Vanguard Long-Term Treasury fund);
    GLD <- GC=F front gold futures from 2000-08, T-bill cash before that (no gold data on Yahoo before 2000-08).
Pass "2x" cost multiplier via argv[1] is not used; 2x costs are reported inside.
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
MAIN_START, OLD_END = "2004-12-01", "2004-11-30"

x = yf.download(["IEF", "TLT", "GLD", "VFITX", "VUSTX", "GC=F"], start="1990-01-01", auto_adjust=True,
                progress=False, threads=False)["Close"]
spy = d["SPY"].dropna()
R = spy.pct_change().fillna(0)
idx_all = spy.index
rfa = rf.reindex(idx_all).fillna(0)


def ret(sym):
    return x[sym].reindex(idx_all).ffill().pct_change()


# risk-off asset returns: real ETF where it exists, proxy before (proxy only matters for the 1993-2004 check)
def spliced(real, proxy_list):
    out = ret(real)
    for p in proxy_list:
        out = out.fillna(ret(p))
    return out


A = pd.DataFrame({
    "IEF": spliced("IEF", ["VFITX"]),
    "TLT": spliced("TLT", ["VUSTX"]),
    "GLD": spliced("GLD", ["GC=F"]),
}, index=idx_all)
gld_is_cash = A["GLD"].isna()                       # before 2000-08: GLD leg is T-bill cash (proxy)
A["GLD"] = A["GLD"].fillna(rfa)
A["IEF"] = A["IEF"].fillna(rfa); A["TLT"] = A["TLT"].fillna(rfa)
A["CASH"] = rfa
level = (1 + A).cumprod()
mom63 = level / level.shift(63) - 1

sig = (spy > spy.rolling(200).mean()).astype(float)  # 1 = risk-on, decided at close t
month_end = pd.Series(idx_all.to_series().dt.to_period("M").shift(-1) != idx_all.to_series().dt.to_period("M"),
                      index=idx_all)


def riskoff_choice(kind):
    if kind in ("CASH", "IEF", "TLT", "GLD"):
        return pd.Series(kind, index=idx_all)
    best = np.where(mom63["GLD"] > mom63["IEF"], "GLD", "IEF")
    best = pd.Series(best, index=idx_all).where(mom63["GLD"].notna() & mom63["IEF"].notna(), "IEF")
    turn_off = (sig == 0) & (sig.shift(1) == 1)
    check = turn_off | (month_end & (sig == 0)) | (pd.Series(np.arange(len(idx_all)) == 0, index=idx_all))
    return best.where(check).ffill()


def run(kind, L=2, cost=COST):
    ch = riskoff_choice(kind)
    W = pd.DataFrame(0.0, index=idx_all, columns=["ON", "IEF", "TLT", "GLD", "CASH"])
    W["ON"] = sig
    for a in ("IEF", "TLT", "GLD", "CASH"):
        W[a] = ((sig == 0) & (ch == a)).astype(float)
    W = W.shift(2).fillna(0); W.iloc[:2, W.columns.get_loc("CASH")] = 1.0   # held from close t+1
    out = W["ON"] * lev(R, L).reindex(idx_all).fillna(0)
    for a in ("IEF", "TLT", "GLD", "CASH"):
        out += W[a] * A[a]
    tw = W[["ON", "IEF", "TLT", "GLD"]].diff().abs().sum(axis=1).fillna(0)   # cash leg trades free
    out -= tw * cost
    switches = int((W.diff().abs().sum(axis=1) > 0).sum())
    return out.iloc[200:], W.iloc[200:], switches


def nsw(W, ix):
    w = W.loc[ix]
    return int((w.diff().abs().sum(axis=1) > 0).sum())


VARS = ["CASH", "IEF", "TLT", "GLD", "BEST"]
NAME = {"CASH": "T-bills (baseline)", "IEF": "IEF", "TLT": "TLT", "GLD": "GLD", "BEST": "better of IEF/GLD (3m mom)"}
main = idx_all[idx_all >= MAIN_START]
a, b = int(len(main) * .6), int(len(main) * .8)
seg = {"train": main[:a], "val": main[a:b], "test": main[b:]}
old = idx_all[(idx_all <= OLD_END) & (idx_all >= idx_all[200])]
bh = R.copy()


def yr1_worst(r):
    eq = (1 + r).cumprod(); return eq.pct_change(252).dropna().min()


print("# H24: 2x S&P trend with an asset (bonds / gold) instead of T-bills when risk-off (simulated leverage)\n")
print(f"Main window {main[0]:%Y-%m-%d} -> {main[-1]:%Y-%m-%d}: train ..{main[a-1]:%Y-%m}, "
      f"validation {main[a]:%Y-%m}..{main[b-1]:%Y-%m}, test {main[b]:%Y-%m} ->. "
      f"Older-data check {old[0]:%Y-%m}..{old[-1]:%Y-%m} (proxies: VFITX for IEF, VUSTX for TLT, GC=F gold futures "
      f"from 2000-08 for GLD, T-bill cash for the GLD leg before {A.index[~gld_is_cash][0]:%Y-%m}).\n")
print("Costs 5 bps/side per unit of weight traded; signal at close t, held from close t+1.\n")
res = {}
for L in (2, 3):
    print(f"\n## Risk-on leg {L}x {'(selection set)' if L == 2 else '(information only, not selectable)'}\n")
    print("| risk-off | train | validation | TEST | older 1993-2004 | switches main |")
    print("|---|---|---|---|---|---|")
    for k in VARS:
        r, W, sw = run(k, L); res[(k, L)] = (r, W)
        print(f"| {NAME[k]} | " + " | ".join(f(perf(r.loc[ix])) for ix in (seg['train'], seg['val'], seg['test'], old))
              + f" | {nsw(W, main)} |")
print("| SPY buy & hold | " + " | ".join(f(perf(bh.loc[ix])) for ix in (seg['train'], seg['val'], seg['test'], old))
      + " | 0 |")

best = max(VARS, key=lambda k: perf(res[(k, 2)][0].loc[seg["train"]])["sh"])
print(f"\n## Chosen on TRAIN Sharpe (2x only): **{NAME[best]}**\n")
spy_test = perf(bh.loc[seg["test"]]); spy_old = perf(bh.loc[old])
for k in dict.fromkeys([best, "CASH"]):
    r, W = res[(k, 2)]
    r2, _, _ = run(k, 2, 2 * COST)
    tr, v, t, t2, o = (perf(r.loc[seg["train"]]), perf(r.loc[seg["val"]]), perf(r.loc[seg["test"]]),
                       perf(r2.loc[seg["test"]]), perf(r.loc[old]))
    corr = r.loc[seg["test"]].corr(bh.loc[seg["test"]])
    print(f"### {NAME[k]}{' (chosen)' if k == best else ' (baseline)'}\n")
    print(f"- train: {f(tr)}; switches {nsw(W, seg['train'])}")
    print(f"- validation: {f(v)}; switches {nsw(W, seg['val'])} -> {'PASS' if v['ret'] > 0 and v['sh'] > 0.5 else 'FAIL'} (ret>0, Sharpe>0.5)")
    print(f"- TEST: {f(t)}; switches {nsw(W, seg['test'])}")
    print(f"- TEST at 2x costs: {f(t2)}")
    print(f"- SPY B&H: train {f(perf(bh.loc[seg['train']]))}; val {f(perf(bh.loc[seg['val']]))}; test {f(spy_test)}")
    print(f"- test corr of daily returns with SPY: {corr:.2f}")
    print(f"- older-data 1993-2004 (proxied): {f(o)}; SPY {f(spy_old)}")
    print(f"- worst rolling 1-year return: main window {yr1_worst(r.loc[main]):+.0%}, incl. older {yr1_worst(r):+.0%}")
    print(f"- total switches main window {nsw(W, main)}, 1993-2026 {nsw(W, r.index)}")
    yr = (1 + r).groupby(r.index.year).prod() - 1; yb = (1 + bh.loc[r.index]).groupby(r.index.year).prod() - 1
    print("- calendar years (strategy / SPY): " + ", ".join(f"{y} {yr[y]:+.0%}/{yb[y]:+.0%}" for y in yr.index))
    print()

print("Note: simulated 2x leverage ran about 0.7 pt/yr more optimistic than the real SSO over its life "
      "(see 2026_12_16_leveraged_trend.md); subtract roughly that from the risk-on share of returns.")
