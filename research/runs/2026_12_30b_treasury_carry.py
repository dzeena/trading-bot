"""Research run 2026-12-30 (b). H48 Treasury curve carry (Koijen, Moskowitz, Pedersen & Vrugt 2018, "Carry", JFE 127(2)).

Yields (Yahoo, daily, percent): ^IRX (3m), ^FVX (5y), ^TNX (10y), ^TYX (30y); 2y interpolated linearly in maturity
between ^IRX (0.25y) and ^FVX (5y).
ETF -> (yield point, maturity used, next-shorter point, duration):
  SHY -> 2y interp (m=2,  shorter ^IRX m=0.25, D=1.9)
  IEI -> ^FVX      (m=5,  shorter 2y      m=2,    D=4.5)
  IEF -> ^TNX      (m=10, shorter ^FVX    m=5,    D=7.5)
  TLT -> ^TYX      (m=30, shorter ^TNX    m=10,   D=17)
Carry per year (in yield units, %) = (own yield - ^IRX) + roll-down, roll-down = slope (own - shorter)/(m_own - m_short)
x 1-year roll horizon (as specified in the task; the paper's return-terms roll-down would multiply by duration).
Score = carry / duration  or  raw carry.
Rule (monthly): at the month-end close hold the ETF with the highest score if score > 0, else T-bills; trade next open.
Optional trend filter: the chosen ETF's 3-month (month-end to month-end) price return must be > 0, else T-bills.
T-bills = synthetic asset accruing the prior day's ^IRX/252 (open = previous close; switches into it pay costs too).
Grid (8): score {carry/dur, raw} x universe {all4, IEF+TLT} x trend {off, on}; chosen on TRAIN Sharpe.
all4 runs from 2007-01 (IEI starts 2007-01-11); IEF+TLT from 2002-08.
Older-data check 1991-11..2002-07 with Vanguard NAVs (auto-adjusted for distributions): SHY->VFISX, IEI->VFITX,
IEF->VFITX, TLT->VUSTX. Mutual funds have NAV only (open = close), so a month-end decision fills at the next day's NAV.
SPY benchmark for the older period: ^SP500TR (SPY starts 1993-01).
Usage: python research/runs/2026_12_30b_treasury_carry.py
"""
import sys, os, importlib.util, itertools, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


base = _load("base", "2026_12_05_etf_effects.py")
run, perf, segments = base.run, base.perf, base.segments
COST = 0.0002
ETFS = ["SHY", "IEI", "IEF", "TLT"]
DUR = {"SHY": 1.9, "IEI": 4.5, "IEF": 7.5, "TLT": 17.0}
SPEC = {"SHY": ("Y2", 2, "IRX", 0.25), "IEI": ("FVX", 5, "Y2", 2), "IEF": ("TNX", 10, "FVX", 5),
        "TLT": ("TYX", 30, "TNX", 10)}
PROXY = {"SHY": "VFISX", "IEI": "VFITX", "IEF": "VFITX", "TLT": "VUSTX"}


def dl(t, start="1985-01-01"):
    d = yf.download(t, start=start, auto_adjust=True, progress=False, threads=False)
    return d


def load():
    y = dl(["^IRX", "^FVX", "^TNX", "^TYX"])["Close"]
    y.columns = [c.replace("^", "") for c in y.columns]
    y = y.ffill()
    y["Y2"] = y["IRX"] + (y["FVX"] - y["IRX"]) * (2 - 0.25) / (5 - 0.25)
    px = dl(ETFS + ["SPY"], "2002-01-01")
    mf = dl(["VFISX", "VFITX", "VUSTX", "^SP500TR"], "1991-01-01")
    return y, px, mf


def scores(y, kind):
    s = pd.DataFrame(index=y.index)
    for e, (p, m, q, mq) in SPEC.items():
        carry = (y[p] - y["IRX"]) + (y[p] - y[q]) / (m - mq) * 1.0
        s[e] = carry / DUR[e] if kind == "carry/dur" else carry
    return s


def add_bills(O, C, y, nav=False):
    irx = y["IRX"].reindex(C.index).ffill()
    bc = (1 + irx.shift(1).fillna(0) / 100 / 252).cumprod()
    O = O.copy(); C = C.copy(); C["BILL"] = bc; O["BILL"] = bc if nav else bc.shift(1).fillna(1.0)
    return O, C


def build(O, C, y, universe, kind, trend):
    idx = C.index
    me = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values
    sc = scores(y, kind).reindex(idx).ffill()
    mc = C.loc[me, universe]
    mom3 = mc / mc.shift(3) - 1
    tgt = pd.Series(np.nan, index=idx, dtype=object)
    for i, d in enumerate(me):
        s = sc.loc[d, universe]
        best = s.idxmax()
        pick = best if s[best] > 0 else "BILL"
        if trend and pick != "BILL":
            m = mom3.loc[d, pick]
            if not (m > 0):
                pick = "BILL"
        tgt.loc[d] = pick
    hold = tgt.ffill().shift(1)   # decided at close(t-1), traded at open(t)
    assets = list(C.columns)
    iw = pd.DataFrame(0.0, index=idx, columns=assets)
    for a in assets:
        iw[a] = (hold == a).astype(float)
    on = iw.shift(1).fillna(0)
    return on, iw, tgt.dropna()


def excess_sharpe(r, rf):
    x = r - rf.reindex(r.index).fillna(0)
    return x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else 0.0


def fmtp(p, es=None):
    s = f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f}"
    if es is not None:
        s += f" | {es:.2f}"
    return s + f" | {p['maxdd']:.1%} | {p['trades']}"


def window(px, universe, start, y):
    O = px["Open"][universe].loc[start:].dropna(); C = px["Close"][universe].loc[O.index]
    return add_bills(O, C, y)


if __name__ == "__main__":
    y, px, mf = load()
    rf_all = (y["IRX"].shift(1) / 100 / 252)
    grid = [dict(kind=k, uni=u, trend=t) for k in ["carry/dur", "raw"] for u in ["all4", "IEF+TLT"] for t in [False, True]]
    UNI = {"all4": (ETFS, "2007-02-01"), "IEF+TLT": (["IEF", "TLT"], "2002-08-01")}
    print("# H48 Treasury curve carry (KMPV 2018) — 2026-12-30\n")
    print("all-4 universe runs from 2007-02 (IEI listed 2007-01-11); IEF+TLT from 2002-08. Costs 2 bps/side. "
          "Decide at month-end close, trade next open. Cash = synthetic T-bills accruing ^IRX.\n")
    print("## Train grid (choose on train Sharpe)\n")
    print("| score | universe | trend | train window | train ret | CAGR | Sharpe | Sharpe>Tbill | maxDD | trades |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    rows = []
    for g in grid:
        uni, start = UNI[g["uni"]]
        O, C = window(px, uni, start, y)
        on, iw, tg = build(O, C, y, uni, g["kind"], g["trend"])
        r, tr = run(O, C, on, iw, COST)
        seg = segments(O.index)
        p = perf(r.loc[seg["train"]], tr.loc[seg["train"]])
        es = excess_sharpe(r.loc[seg["train"]], rf_all)
        rows.append((g, p, r, tr, seg, O, C, tg))
        print(f"| {g['kind']} | {g['uni']} | {'on' if g['trend'] else 'off'} | "
              f"{seg['train'][0]:%Y-%m}..{seg['train'][-1]:%Y-%m} | {fmtp(p, es)} |")
    g, _, r, tr, seg, O, C, tg = max(rows, key=lambda x: x[1]["sharpe"])
    uni = UNI[g["uni"]][0]
    print(f"\n**Chosen: {g}**\n")
    spy = px["Close"]["SPY"].reindex(O.index).pct_change().fillna(0)
    ew = px["Close"][uni].reindex(O.index).pct_change().fillna(0).mean(1)
    one = pd.Series([1])
    r2, tr2 = run(O, C, *build(O, C, y, uni, g["kind"], g["trend"])[:2], 2 * COST)
    print("## Segments (ret | CAGR | Sharpe | Sharpe above T-bills | maxDD | trades)\n")
    print("| seg | dates | strategy | strategy 2x costs | SPY B&H | EW bond ETFs (daily rebal) |")
    print("|---|---|---|---|---|---|")
    for k, ix in seg.items():
        print(f"| {k} | {ix[0]:%Y-%m}..{ix[-1]:%Y-%m} | {fmtp(perf(r.loc[ix], tr.loc[ix]), excess_sharpe(r.loc[ix], rf_all))} | "
              f"{fmtp(perf(r2.loc[ix], tr2.loc[ix]), excess_sharpe(r2.loc[ix], rf_all))} | "
              f"{fmtp(perf(spy.loc[ix], one), excess_sharpe(spy.loc[ix], rf_all))} | "
              f"{fmtp(perf(ew.loc[ix], one), excess_sharpe(ew.loc[ix], rf_all))} |")
    v = perf(r.loc[seg["val"]], tr.loc[seg["val"]])
    print(f"\nValidation pass (ret>0 and Sharpe>0.5): {v['ret'] > 0 and v['sharpe'] > 0.5}")
    print(f"Total trades (entries incl. T-bill switches): {int(tr.sum())}")
    print(f"Test corr of daily returns with SPY: {r.loc[seg['test']].corr(spy.loc[seg['test']]):.2f}\n")
    print("## Months held (month-end decisions) per segment\n")
    for k, ix in seg.items():
        t = tg[(tg.index >= ix[0]) & (tg.index <= ix[-1])]
        print(f"- {k}: " + ", ".join(f"{a} {n}" for a, n in t.value_counts().items()))
    print("\n## Calendar-year returns (strategy / SPY / EW bonds)\n")
    print("| year | strat | SPY | EW bonds |\n|---|---|---|---|")
    for yr, grp in r.groupby(r.index.year):
        f = lambda s: (1 + s.loc[grp.index]).prod() - 1
        print(f"| {yr} | {f(r):+.1%} | {f(spy):+.1%} | {f(ew):+.1%} |")

    # ---- older-data check
    print("\n## Older-data check 1991-11..2002-07 (Vanguard NAV proxies; unchanged chosen rule)\n")
    print("Proxies: SHY->VFISX, IEI->VFITX, IEF->VFITX, TLT->VUSTX (NAV, open=close: fills at next day's NAV). "
          "SPY benchmark = ^SP500TR. Also shown: every grid variant (not chosen on it).\n")
    M = mf["Close"].loc["1991-11-01":"2002-07-31"].dropna()
    print("| variant | ret | CAGR | Sharpe | Sharpe>Tbill | maxDD | trades |\n|---|---|---|---|---|---|---|")
    for gg in grid:
        u = UNI[gg["uni"]][0]
        Cm = pd.DataFrame({e: M[PROXY[e]] for e in u}); Om = Cm.copy()
        # open = close: the whole day's return accrues on the overnight leg, held by the OLD position, so a decision
        # at close(t-1) only starts earning after close(t) (fill at the next day's NAV)
        Om, Cm = add_bills(Om, Cm, y, nav=True)
        on, iw, tgo = build(Om, Cm, y, u, gg["kind"], gg["trend"])
        ro, tro = run(Om, Cm, on, iw, COST)
        p = perf(ro, tro); es = excess_sharpe(ro, rf_all)
        mark = " **(chosen)**" if gg == g else ""
        print(f"| {gg['kind']} / {gg['uni']} / trend {'on' if gg['trend'] else 'off'}{mark} | {fmtp(p, es)} |")
        if gg == g:
            ch = (p, tgo, ro)
    spx = M["^SP500TR"].pct_change().fillna(0)
    print(f"| S&P 500 TR B&H | {fmtp(perf(spx, one), excess_sharpe(spx, rf_all))} |")
    ewo = pd.DataFrame({e: M[PROXY[e]] for e in uni}).pct_change().fillna(0).mean(1)
    print(f"| EW bond proxies | {fmtp(perf(ewo, one), excess_sharpe(ewo, rf_all))} |")
    print("\nChosen-rule months held (older): " + ", ".join(f"{a} {n}" for a, n in ch[1].value_counts().items()))
