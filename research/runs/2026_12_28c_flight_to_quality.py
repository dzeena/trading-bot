"""Research run 2026-12-28 (c). H43: flight to quality -- Treasuries after a stock-market stress day.

Effect: on and after days of stock-market stress (VIX jumps, sharp equity falls) investors move into Treasuries,
so bond prices tend to rise over the next few days.
Sources:
  - Connolly, R., Stivers, C. & Sun, L. (2005), "Stock market uncertainty and the stock-bond return relation",
    JFQA 40(1), 161-194 (high/rising VIX -> bonds outperform stocks over the following days).
  - Baele, L., Bekaert, G. & Inghelbrecht, K. (2010), "The determinants of stock and bond return comovements",
    RFS 23(6) (flight-to-quality episodes) .
Rule (long-only): at the close of day t a stress signal fires if ^VIX closed >= v% above its previous close
(variant for information: OR SPY close-to-close <= -2%). Then hold the bond ETF from the open of t+1 for H trading
days (a new signal during a trade restarts the clock); exit at the open. Otherwise cash earning T-bills (^IRX/252).
Grid (chosen on TRAIN Sharpe, >= 30 train trades): bond {TLT, IEF} x v {15%, 25%} x H {3, 5}, SPY condition off = 8.
Data: Yahoo daily adjusted, TLT/IEF from 2002-07-30. Costs 2 bps per side (argv[1] overrides). 60/20/20 date split.
Note: ^VIX settles at 4:15pm ET, 15 minutes after the stock close; the signal could be computed with the 4:00 VIX
quote in practice. Sharpe is computed on raw returns (T-bill income included), same as earlier runs.
Older-data check (rule 7), UNSEEN 1990-01-02..2002-07-29: PROXIES -- VUSTX (Vanguard Long-Term Treasury fund) for
TLT, VFITX (Vanguard Intermediate-Term Treasury fund, from 1991-10-28) for IEF; daily NAVs only, so close-to-close
with entry one day late (decide at close t, buy at NAV close t+1, sell at close H days later); ^VIX from 1990;
^GSPC for the SPY-drop variant and as the stock benchmark (price index, no dividends).
Usage: python research/runs/2026_12_28c_flight_to_quality.py [cost_per_side]
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))
def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m
base = _load("base", "2026_12_05_etf_effects.py"); pv = _load("pv", "2026_12_07_portfolio_voltarget.py")
run, perf, segments, next_open = base.run, base.perf, base.segments, pv.next_open
COST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0002
GRID = [dict(bond=b, v=v, H=h) for b in ["TLT", "IEF"] for v in [0.15, 0.25] for h in [3, 5]]
PROXY = {"TLT": "VUSTX", "IEF": "VFITX"}
SPY_DROP = 0.02


def fmt(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


def load():
    d = yf.download(["SPY", "TLT", "IEF", "^VIX", "^IRX", "^GSPC", "VUSTX", "VFITX"], start="1989-01-01",
                    auto_adjust=True, progress=False, threads=False)
    return {f: d[f] for f in ["Open", "High", "Low", "Close"]}


def signal(vix, spy, v, spy_on):
    s = vix.pct_change() >= v
    if spy_on:
        s = s | (spy.pct_change() <= -SPY_DROP)
    return s.fillna(False).values


def position(sig, H):
    """pos[t] = 1 if, after the close of day t, we want to hold the bond during day t+1."""
    pos = np.zeros(len(sig)); left = 0
    for t in range(len(sig)):
        if sig[t]:
            left = H
        pos[t] = 1.0 if left > 0 else 0.0
        left = max(left - 1, 0)
    return pos


def rf_daily(P, idx):
    return (P["Close"]["^IRX"].reindex(idx).ffill() / 100 / 252).fillna(0)


def strat(P, idx, bond, v, H, cost, spy_on=False):
    sig = signal(P["Close"]["^VIX"].reindex(idx).ffill(), P["Close"]["SPY"].reindex(idx), v, spy_on)
    pos = position(sig, H)
    on, iw = next_open(pos, idx, [bond], bond)
    O = P["Open"][[bond]].loc[idx]; C = P["Close"][[bond]].loc[idx]
    r, tr = run(O, C, on, iw, cost)
    # cash earns T-bills on the part of the day not in the bond (overnight + intraday legs averaged)
    expo = (on[bond] + iw[bond]) / 2
    r = r + (1 - expo) * rf_daily(P, idx)
    return r, tr, iw[bond], pd.Series(sig, index=idx)


def older(P, bond, v, H, cost, spy_on=False):
    """Unseen 1990-01-02..2002-07-29 on fund NAV proxies, close-to-close, entry one day late."""
    f = PROXY[bond]
    g = P["Close"][f].loc["1990-01-02":"2002-07-29"].dropna()
    vix = P["Close"]["^VIX"].reindex(g.index).ffill(); spx = P["Close"]["^GSPC"].reindex(g.index).ffill()
    sig = signal(vix, spx, v, spy_on)
    w = pd.Series(position(sig, H), index=g.index).shift(2).fillna(0)   # bought at close t+1 -> earns from day t+2
    rf = rf_daily(P, g.index)
    r = w * g.pct_change().fillna(0) + (1 - w) * rf - w.diff().abs().fillna(0) * cost
    tr = ((w > 0) & (w.shift(1).fillna(0) == 0)).astype(int)
    return r, tr, spx.pct_change().fillna(0), g.pct_change().fillna(0), w, pd.Series(sig, index=g.index)


def tstat(fwd, sig, ix):
    f = fwd.loc[ix].dropna(); e = f[sig.reindex(f.index).fillna(False).astype(bool)]
    t = (e.mean() - f.mean()) / (e.std() / np.sqrt(len(e))) if len(e) > 1 else np.nan
    return len(e), e.mean(), f.mean(), (e > 0).mean() if len(e) else np.nan, t


def main():
    P = load()
    idx = P["Open"]["TLT"].dropna().index.intersection(P["Open"]["IEF"].dropna().index)
    idx = idx[idx >= "2002-07-30"]; seg = segments(idx)
    one = pd.Series([1])
    rows = []
    for kw in GRID:
        r, tr, _, _ = strat(P, idx, kw["bond"], kw["v"], kw["H"], COST)
        rows.append((kw, {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}))
    cand = [x for x in rows if x[1]["train"]["trades"] >= 30] or rows
    kw, res = max(cand, key=lambda x: x[1]["train"]["sharpe"])
    b, v, H = kw["bond"], kw["v"], kw["H"]
    r, tr, ex, sig = strat(P, idx, b, v, H, COST)
    r2, tr2, _, _ = strat(P, idx, b, v, H, 2 * COST)
    bh = {s: P["Close"][s].loc[idx].pct_change().fillna(0) for s in ["SPY", "TLT", "IEF"]}

    print("# H43 Flight to quality: Treasuries after a stock-stress day (Connolly, Stivers & Sun 2005; "
          "Baele, Bekaert & Inghelbrecht 2010)\n")
    print(f"cost per side {COST:.4%}; signal at close t: ^VIX day change >= +v% (SPY-drop OR variant for info only); "
          "buy bond at open t+1, hold H days (new signal restarts clock), exit at open; cash = T-bills (^IRX).\n")
    print(f"Chosen on TRAIN Sharpe (>= 30 train trades): bond = {b}, VIX jump >= {v:.0%}, H = {H} days\n")
    print(f"dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}\n")
    print("| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure |"); print("|---|---|---|---|---|---|---|")
    for k, s in seg.items():
        print(f"| {k} | {fmt(perf(r.loc[s], tr.loc[s]))} | {ex.loc[s].mean():.0%} |")
    print("\nBuy & hold per segment (ret / CAGR / Sharpe / maxDD):\n")
    print("| segment | SPY | TLT | IEF |"); print("|---|---|---|---|")
    for k, s in seg.items():
        cells = []
        for sym in ["SPY", "TLT", "IEF"]:
            q = perf(bh[sym].loc[s], one)
            cells.append(f"{q['ret']:+.1%} / {q['cagr']:+.1%} / {q['sharpe']:.2f} / {q['maxdd']:.1%}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    t = seg["test"]
    print(f"\nTest at 2x costs: {fmt(perf(r2.loc[t], tr2.loc[t]))}  (ret | CAGR | Sharpe | maxDD | trades)")
    print(f"Test corr with SPY daily returns: {r.loc[t].corr(bh['SPY'].loc[t]):.2f}")
    print(f"Test corr with {b} daily returns: {r.loc[t].corr(bh[b].loc[t]):.2f}")
    vv = res["val"]; print(f"Validation pass (ret>0 & Sharpe>0.5): {vv['ret'] > 0 and vv['sharpe'] > 0.5}")
    print(f"Total trades (all segments): {int(tr.sum())}\n")
    rfm = rf_daily(P, idx)
    xs = lambda x, f: x.sub(f).mean() / x.std() * np.sqrt(252)
    print("Sharpe in EXCESS of T-bills (cash earns ^IRX, so raw Sharpe of a mostly-cash rule is inflated): "
          + ", ".join(f"{k} {xs(r.loc[s], rfm.loc[s]):.2f} (SPY {xs(bh['SPY'].loc[s], rfm.loc[s]):.2f})"
                      for k, s in seg.items()) + "\n")

    print("## Information only: same 8 combos with the OR SPY <= -2% condition (not used for selection)\n")
    print("| bond | v | H | train Sharpe | train trades | val ret | val Sharpe | test ret | test CAGR | test Sharpe | test maxDD |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for g in GRID:
        rr, tt, _, _ = strat(P, idx, g["bond"], g["v"], g["H"], COST, spy_on=True)
        q = {k: perf(rr.loc[s], tt.loc[s]) for k, s in seg.items()}
        print(f"| {g['bond']} | {g['v']:.0%} | {g['H']} | {q['train']['sharpe']:.2f} | {q['train']['trades']} | "
              f"{q['val']['ret']:+.1%} | {q['val']['sharpe']:.2f} | {q['test']['ret']:+.1%} | {q['test']['cagr']:+.1%} | "
              f"{q['test']['sharpe']:.2f} | {q['test']['maxdd']:.1%} |")

    print("\n## Older-data check (rule 7), UNSEEN 1990-01-02..2002-07-29, PROXY fund NAVs, entry at next close\n")
    print(f"Proxy for {b}: {PROXY[b]} (" + ("from 1991-10-28" if b == "IEF" else "from 1990") + "); ^GSPC = S&P 500 price "
          "index (no dividends) as stock benchmark.\n")
    print("| | ret | CAGR | Sharpe | maxDD | trades | exposure |"); print("|---|---|---|---|---|---|---|")
    for lab, spy_on in [("strategy (VIX only, chosen)", False), ("variant OR S&P <= -2% (info)", True)]:
        ro, tro, so, go, wo, sgo = older(P, b, v, H, COST, spy_on)
        print(f"| {lab} | {fmt(perf(ro, tro))} | {wo.mean():.0%} |")
    ro, tro, so, go, wo, sgo = older(P, b, v, H, COST)
    ro2, tro2, *_ = older(P, b, v, H, 2 * COST)
    print(f"| strategy at 2x costs | {fmt(perf(ro2, tro2))} | |")
    print(f"| S&P 500 price B&H | {fmt(perf(so, one))} | |")
    print(f"| {PROXY[b]} B&H | {fmt(perf(go, one))} | |")
    print(f"\nOlder corr with S&P 500 daily returns: {ro.corr(so):.2f}")
    rfo = rf_daily(P, ro.index)
    print(f"Older Sharpe in EXCESS of T-bills: strategy {(ro - rfo).mean() / ro.std() * np.sqrt(252):.2f}, "
          f"S&P price {(so - rfo).mean() / so.std() * np.sqrt(252):.2f}, {PROXY[b]} {(go - rfo).mean() / go.std() * np.sqrt(252):.2f}")

    print(f"\n## Event study ({b}, VIX >= +{v:.0%}, H = {H}): bond H-day return after signals minus unconditional\n")
    print("Main data: open(t+1) -> open(t+1+H). Older: proxy NAV close(t+1) -> close(t+1+H). "
          "Overlapping windows, so t-stats are optimistic.\n")
    print("| segment | signals | mean after signal | mean all days | hit rate | t (diff) |"); print("|---|---|---|---|---|---|")
    o = P["Open"][b].reindex(idx); fwd = o.shift(-1 - H) / o.shift(-1) - 1
    for k, s in seg.items():
        n, m, a, h, tt = tstat(fwd, sig, s)
        print(f"| {k} | {n} | {m:+.2%} | {a:+.2%} | {h:.0%} | {tt:.2f} |")
    g = P["Close"][PROXY[b]].loc["1990-01-02":"2002-07-29"].dropna()
    fo = g.shift(-1 - H) / g.shift(-1) - 1
    n, m, a, h, tt = tstat(fo, sgo, g.index)
    print(f"| older 1990-2002 ({PROXY[b]}) | {n} | {m:+.2%} | {a:+.2%} | {h:.0%} | {tt:.2f} |")
    print("\nEvent study for every grid cell (t-stat of diff, train / val / test / older):\n")
    print("| bond | v | H | train | val | test | older |"); print("|---|---|---|---|---|---|---|")
    for gk in GRID:
        sg = pd.Series(signal(P["Close"]["^VIX"].reindex(idx).ffill(), None, gk["v"], False), index=idx)
        oo = P["Open"][gk["bond"]].reindex(idx); ff = oo.shift(-1 - gk["H"]) / oo.shift(-1) - 1
        cells = [f"{tstat(ff, sg, s)[4]:.2f}" for s in seg.values()]
        gg = P["Close"][PROXY[gk["bond"]]].loc["1990-01-02":"2002-07-29"].dropna()
        so_ = pd.Series(signal(P["Close"]["^VIX"].reindex(gg.index).ffill(), None, gk["v"], False), index=gg.index)
        cells.append(f"{tstat(gg.shift(-1 - gk['H']) / gg.shift(-1) - 1, so_, gg.index)[4]:.2f}")
        print(f"| {gk['bond']} | {gk['v']:.0%} | {gk['H']} | " + " | ".join(cells) + " |")

    print("\n## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe for record only)\n")
    print("| bond | v | H | train ret | train CAGR | train Sharpe | train maxDD | train trades | val Sharpe | test Sharpe |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for gk, rr in rows:
        print(f"| {gk['bond']} | {gk['v']:.0%} | {gk['H']} | {fmt(rr['train'])} | {rr['val']['sharpe']:.2f} | "
              f"{rr['test']['sharpe']:.2f} |")
    yr = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    cy, cs, cb = yr(r), yr(bh["SPY"]), yr(bh[b])
    print(f"\n## Calendar-year returns\n"); print(f"| year | strat | SPY | {b} |"); print("|---|---|---|---|")
    for y in cy.index:
        print(f"| {y} | {cy[y]:+.1%} | {cs[y]:+.1%} | {cb[y]:+.1%} |")
    print("\nNotes: the 1990-2002 check is truly unseen but uses mutual-fund NAV proxies with a one-day-late close "
          "entry, so it is approximate. The train segment is in-sample.")


if __name__ == "__main__":
    main()
