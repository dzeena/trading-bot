"""Research run 2027-01-01 (b) -- H53: large-cap "no-news" shock reversal on the reconstructed S&P 100 (OEX)
universe as of 2005-01-01 (H26 universe).

Evidence: Bremer & Sweeney (1991) "The Reversal of Large Stock-Price Decreases", J. Finance 46(2): large one-day
drops (>= 10%) in big stocks partly reverse over the next days. Savor (2012) "Stock returns after major price
shocks: The impact of information", J. Financial Economics 106(3): shocks WITHOUT information (no analyst report /
news) reverse, shocks WITH information drift. Against: Cox & Peterson (1994, J. Finance 49(1)) find much of the
reversal is bid-ask bounce and it disappears when measured from the day-after open.
"No news" proxy here: volume on the shock day below V x the stock's own 50-day average volume (news days usually
come with huge volume). For information only: the same rule with the volume condition reversed (high-volume shocks),
which Savor predicts should drift (i.e. not reverse).

UNIVERSE / PRICES / VOLUME: reused from research/runs/2026_12_17a_sp100_stock_momentum.py (H26: OEX2005 list,
ticker MAP, NODATA incl. BANKRUPT GM/LEH/EK/RSH, spin-off REPAIRS, delisting rule) and
research/runs/2026_12_23b_high_volume_premium.py (H33: volume download) via importlib. Signals on spin-off repair
days and after a name's data ends are dropped.

RULES: at close t, stock i signals if (r_i,t - r_SPY,t) <= -D (close-to-close, auto-adjusted) AND V_i,t < V x mean
of V_i over t-50..t-1 (>= 40 valid days). Buy signaled names at the next open, each at 1/M of current equity (M = 5
slots, shared cash pool: entry sized at equity/M capped by the cash balance -- the 12-24a fix), largest excess drops
first if more signal than free slots; names already held are skipped. Hold H trading days, sell at the open of day
entry+H. Idle cash earns T-bills (^IRX/252). Costs 5 bps/side on the stock legs (T-bill leg free); 2x = 10 bps.
Grid D {6%,8%,10%} x V {2,3} x H {2,5} = 12; choose on TRAIN Sharpe ABOVE T-bills (mostly-cash rule). Validation
needs ret > 0 and Sharpe > 0.5 (judged above T-bills as well). Test reported once. Segments 60/20/20 of
2005-01-03..today. TRAIN (2005..~2018, incl. 2008) doubles as the older-data check -- IN-SAMPLE, not unseen
(the 2005 universe has no usable history before mid-2003).
Usage: python research/runs/2027_01_01b_shock_reversal.py
"""
import sys, os, importlib.util, numpy as np, pandas as pd, yfinance as yf
here = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(here, fn)); m = importlib.util.module_from_spec(s)
    a = sys.argv; sys.argv = a[:1]; s.loader.exec_module(m); sys.argv = a; return m


h26 = _load("h26", "2026_12_17a_sp100_stock_momentum.py")
h33 = _load("h33", "2026_12_23b_high_volume_premium.py")
perf, segments = h26.perf, h26.segments
START = h26.START
COST = 0.0005
M = 5
LB = 50
GRID_D, GRID_V, GRID_H = [0.06, 0.08, 0.10], [2, 3], [2, 5]


def xs(r, rf):
    e = r - rf
    return e.mean() / e.std() * np.sqrt(252) if e.std() > 0 else np.nan


def signals(C, V, names, dead, D, Vm, high=False):
    Cn = C[names]
    r1 = Cn / Cn.shift(1) - 1
    rs = C["SPY"] / C["SPY"].shift(1) - 1
    exr = r1.sub(rs, axis=0)
    avg = V.rolling(LB, min_periods=40).mean().shift(1)
    vr = V / avg
    sig = (exr <= -D) & vr.notna() & Cn.notna() & Cn.shift(1).notna()
    sig &= (vr >= Vm) if high else (vr < Vm)
    for t, day in h26.REPAIRS:
        if t in sig:
            sig.loc[pd.Timestamp(day), t] = False
    for t, dl in dead.items():
        sig.loc[sig.index >= dl, t] = False
    return sig, exr


def simulate(O, C, names, sig, exr, H, cost, rf):
    idx = C.index; n = len(idx)
    Cn = C[names].ffill().values; On = O[names].values
    On = np.where(np.isnan(On), np.roll(Cn, 1, axis=0), On)
    S, X, RF = sig.values, exr.values, rf.values
    pos = {}  # j -> [value, exit_day, entry_day]
    cash = 1.0; v_prev = 1.0
    ret = np.zeros(n); ent = np.zeros(n); expo = np.zeros(n); trades = []; pend = []
    for t in range(1, n):
        cash *= 1 + RF[t]
        for j, p in pos.items():
            g = On[t, j] / Cn[t - 1, j]; p[0] *= g if np.isfinite(g) else 1.0
        for j in [j for j, p in pos.items() if p[1] == t]:
            d, _, e = pos.pop(j); cash += d * (1 - cost)
            trades.append((idx[e], names[j], d * (1 - cost) / trades_amt.pop((j, e)) - 1))
        if pend:
            Veq = cash + sum(p[0] for p in pos.values())
            for j in pend:
                amt = min(Veq / M, cash)
                if amt <= 1e-12:
                    break
                cash -= amt; pos[j] = [amt * (1 - cost), t + H, t]; trades_amt[(j, t)] = amt; ent[t] += 1
            pend = []
        for j, p in pos.items():
            g = Cn[t, j] / On[t, j]; p[0] *= g if np.isfinite(g) else 1.0
        sv = sum(p[0] for p in pos.values()); eq = cash + sv
        ret[t] = eq / v_prev - 1; v_prev = eq; expo[t] = sv / eq
        if t + 1 < n:
            staying = [j for j, p in pos.items() if p[1] != t + 1]
            free = M - len(staying)
            if free > 0:
                cand = [j for j in np.where(S[t])[0] if j not in staying]
                cand.sort(key=lambda j: X[t, j])
                pend = cand[:free]
    return pd.Series(ret, index=idx), pd.Series(ent, index=idx), pd.Series(expo, index=idx), trades


trades_amt = {}


def cl_t(a, g):
    a = np.asarray(a, float); g = np.asarray(g); N = len(a)
    if N < 2:
        return np.nan, np.nan, np.nan, N, len(set(g))
    m = a.mean(); tp = m / (a.std(ddof=1) / np.sqrt(N))
    u = pd.Series(a - m).groupby(g).sum().values; G = len(u)
    se = np.sqrt((u ** 2).sum() * G / max(G - 1, 1)) / N
    return m, tp, (m / se if se > 0 else np.nan), N, G


def event_excess(O, C, names, sig, H, ix):
    """H-day open-to-open return (entry open t+1, exit open t+1+H) minus the equal-weight universe, per event."""
    Cn = C[names].ffill(); On = O[names].where(O[names].notna(), Cn.shift(1))
    fwd = On.shift(-(1 + H)) / On.shift(-1) - 1
    alive = C[names].notna()
    ewf = fwd.where(alive).mean(axis=1)
    ex = fwd.sub(ewf, axis=0)
    st = sig.loc[ix].stack(); st = st[st]
    e = ex.loc[ix].stack().reindex(st.index).dropna()
    # also close(t)->open(t+1) gap (reversal Cox & Peterson say is mostly bounce)
    gap = (On.shift(-1) / Cn - 1).sub((On.shift(-1) / Cn - 1).where(alive).mean(axis=1), axis=0)
    gp = gap.loc[ix].stack().reindex(st.index).dropna()
    return e, gp


def f(p):
    return f"{p['ret']:+.1%} | {p['cagr']:+.1%} | {p['sharpe']:.2f} | {p['maxdd']:.1%} | {p['trades']}"


if __name__ == "__main__":
    O, C, names, bad, dead = h26.load()
    V = h33.load_volume(names, C.index)
    irx = yf.download("^IRX", start=h26.LOAD_START, auto_adjust=True, progress=False)["Close"]
    irx = irx.iloc[:, 0] if isinstance(irx, pd.DataFrame) else irx
    rf_all = (irx.reindex(C.index).ffill().bfill() / 100 / 252).fillna(0)
    ix = C.loc[START:].index
    seg = segments(ix)
    one = pd.Series([1])
    rf = rf_all.loc[ix]
    spy = C["SPY"].pct_change().fillna(0).loc[ix]
    ew = C[names].pct_change().mean(axis=1).fillna(0).loc[ix]
    print("# H53 Large-cap 'no-news' shock reversal (S&P 100 as of 2005, reconstructed; H26 universe)\n")
    print(f"Universe: H26's reconstructed OEX-2005 list ({len(h26.OEX2005)} names); held universe {len(names)} names "
          f"with Yahoo data. Mapped {h26.MAP}. Spin-day repairs (signals dropped) {h26.REPAIRS}. Missing "
          f"{len(h26.NODATA)} names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.\n")
    if bad:
        print(f"Dropped at load: {bad}\n")
    print(f"Delisted during sample (sold at last close, no new signals): {dead or 'none'}\n")
    print(f"Dates: train {seg['train'][0]:%Y-%m-%d}..{seg['train'][-1]:%Y-%m-%d}, val {seg['val'][0]:%Y-%m-%d}.."
          f"{seg['val'][-1]:%Y-%m-%d}, test {seg['test'][0]:%Y-%m-%d}..{seg['test'][-1]:%Y-%m-%d}. M={M} slots "
          f"(shared cash pool), volume lookback {LB} days, idle cash in T-bills (^IRX). Cost {COST:.2%}/side on "
          f"stock legs (2x = {2*COST:.2%}).\n")
    print("## Full train grid, low-volume ('no news') rule -- ret | CAGR | raw Sharpe | maxDD | trades; "
          "above T-bills; exposure; val for record\n")
    print("| D | V | H | tr ret | tr CAGR | tr Sh | tr maxDD | tr trades | tr Sh above T-bills | tr expo | val ret | "
          "val CAGR | val Sh | val maxDD | val trades | val Sh above T-bills |\n" + "|---" * 16 + "|")
    rows = []
    for D in GRID_D:
        for Vm in GRID_V:
            sig, exr = signals(C, V, names, dead, D, Vm)
            for H in GRID_H:
                r, tr, ex, trades = simulate(O, C, names, sig, exr, H, COST, rf_all)
                r, tr, ex = r.loc[ix], tr.loc[ix], ex.loc[ix]
                p = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                x = {k: xs(r.loc[s], rf.loc[s]) for k, s in seg.items()}
                rows.append(((D, Vm, H), p, x, r, tr, ex, trades, sig, exr))
                print(f"| {D:.0%} | {Vm} | {H} | {f(p['train'])} | {x['train']:.2f} | "
                      f"{ex.loc[seg['train']].mean():.1%} | {f(p['val'])} | {x['val']:.2f} |")
    (D, Vm, H), p, x, r1, tr1, ex1, trades1, sig1, exr1 = max(
        rows, key=lambda z: z[2]["train"] if np.isfinite(z[2]["train"]) else -9)
    passed = p["val"]["ret"] > 0 and p["val"]["sharpe"] > 0.5
    passed_x = p["val"]["ret"] > 0 and x["val"] > 0.5
    r2, tr2, _, _ = simulate(O, C, names, sig1, exr1, H, 2 * COST, rf_all)
    r2, tr2 = r2.loc[ix], tr2.loc[ix]
    p2 = {k: perf(r2.loc[s], tr2.loc[s]) for k, s in seg.items()}
    x2 = {k: xs(r2.loc[s], rf.loc[s]) for k, s in seg.items()}
    bs = {k: perf(spy.loc[s], one) for k, s in seg.items()}
    bx = {k: xs(spy.loc[s], rf.loc[s]) for k, s in seg.items()}
    be = {k: perf(ew.loc[s], one) for k, s in seg.items()}
    bex = {k: xs(ew.loc[s], rf.loc[s]) for k, s in seg.items()}
    print(f"\n## Chosen on train Sharpe above T-bills: D={D:.0%}, V<{Vm}x, H={H}, M={M}; validation passed: raw "
          f"{passed}, above-T-bills {passed_x}\n")
    print("| segment | ret | CAGR | raw Sh | maxDD | trades | Sh above T-bills | exposure | 10bps ret | 10bps CAGR | "
          "10bps Sh | 10bps maxDD | 10bps trades | 10bps above T-bills | SPY ret | SPY CAGR | SPY Sh | SPY maxDD | - | "
          "SPY above T-bills | EW ret | EW CAGR | EW Sh | EW maxDD | - | EW above T-bills |\n" + "|---" * 26 + "|")
    for k, s in seg.items():
        print(f"| {k} | {f(p[k])} | {x[k]:.2f} | {ex1.loc[s].mean():.1%} | {f(p2[k])} | {x2[k]:.2f} | {f(bs[k])} | "
              f"{bx[k]:.2f} | {f(be[k])} | {bex[k]:.2f} |")
    for k, s in seg.items():
        e0 = (1 + r1.loc[s]).cumprod(); d0 = e0 / e0.cummax() - 1; tr_ = d0.idxmin(); pk = e0.loc[:tr_].idxmax()
        print(f"\n{k} max DD {d0.min():.1%}: peak {pk:%Y-%m-%d} -> trough {tr_:%Y-%m-%d}", end="")
    print()
    tt = seg["test"]
    print(f"\nTest corr of daily returns with SPY: {r1.loc[tt].corr(spy.loc[tt]):.2f}   "
          f"(train {r1.loc[seg['train']].corr(spy.loc[seg['train']]):.2f}, val "
          f"{r1.loc[seg['val']].corr(spy.loc[seg['val']]):.2f})")
    ntr = int(tr1.sum())
    print(f"Total trades (entries, all segments): {ntr}")
    nsig = int(sig1.loc[ix].values.sum())
    print(f"Signals (all names, all segments): {nsig}; signal days {int(sig1.loc[ix].any(axis=1).sum())}")
    tl = pd.DataFrame(trades1, columns=["d", "n", "r"])
    if len(tl):
        tl = tl[tl.d >= ix[0]]
        print(f"Per-trade net return (all segments): mean {tl.r.mean():+.2%}, median {tl.r.median():+.2%}, "
              f"win rate {(tl.r > 0).mean():.0%}, worst {tl.r.min():+.1%} ({tl.loc[tl.r.idxmin(), 'n']} "
              f"{tl.loc[tl.r.idxmin(), 'd']:%Y-%m-%d}), best {tl.r.max():+.1%}")
        for k, s in seg.items():
            z = tl[(tl.d >= s[0]) & (tl.d <= s[-1])]
            print(f"  {k}: {len(z)} trades, mean {z.r.mean():+.2%}, win {(z.r > 0).mean():.0%}")
        print(f"Latest entries: {[(f'{d:%Y-%m-%d}', nm) for d, nm in tl[['d', 'n']].values[-8:]]}")

    # ---------- high-volume (reversed) version, for information ----------
    print("\n## For information: same rule with volume condition REVERSED (V >= Vx avg, 'news' shocks)\n")
    print("| D | V | H | " + " | ".join(f"{g} {c}" for g in ["tr", "val", "test"] for c in
          ["ret", "CAGR", "Sh", "maxDD", "trades", "Sh above T-bills"]) + " |\n" + "|---" * 21 + "|")
    hrow = {}
    for D_ in GRID_D:
        for Vm_ in GRID_V:
            sg, er = signals(C, V, names, dead, D_, Vm_, high=True)
            hrow[(D_, Vm_)] = sg
            for H_ in GRID_H:
                r, tr, _, _ = simulate(O, C, names, sg, er, H_, COST, rf_all)
                r, tr = r.loc[ix], tr.loc[ix]
                pp = {k: perf(r.loc[s], tr.loc[s]) for k, s in seg.items()}
                xx = {k: xs(r.loc[s], rf.loc[s]) for k, s in seg.items()}
                print(f"| {D_:.0%} | {Vm_} | {H_} | {f(pp['train'])} | {xx['train']:.2f} | {f(pp['val'])} | "
                      f"{xx['val']:.2f} | {f(pp['test'])} | {xx['test']:.2f} |")

    # ---------- event study ----------
    print(f"\n## Event study: H-day open-to-open excess return vs equal-weight universe (entry next open)\n")
    print("Date-clustered t: cluster-robust SE with clusters = signal date (events on the same day are not "
          "independent; overlapping windows across dates are not corrected). Also the close(t)->open(t+1) gap "
          "excess (not capturable by the rule; Cox & Peterson's bounce).\n")
    print("| volume | D | V | H | segment | events | dates | mean excess | naive t | clustered t | "
          "gap excess (close->next open) |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for lab, high in [("low (no news)", False), ("high (news)", True)]:
        for (D_, Vm_, H_) in [(D, Vm, H), (0.06, 3, 5), (0.10, 3, 5)]:
            sg = hrow[(D_, Vm_)] if high else signals(C, V, names, dead, D_, Vm_)[0]
            for k, s in seg.items():
                e, gp = event_excess(O, C, names, sg, H_, s)
                m, tp, tc, N, G = cl_t(e.values, e.index.get_level_values(0))
                print(f"| {lab} | {D_:.0%} | {Vm_} | {H_} | {k} | {N} | {G} | {m:+.2%} | {tp:.2f} | {tc:.2f} | "
                      f"{gp.mean():+.2%} |")

    print("\n## Calendar-year returns (chosen rule, 5 bps)\n\n| year | strategy | SPY | EW-all | T-bills |\n"
          "|---|---|---|---|---|")
    y = lambda s: (1 + s).groupby(s.index.year).prod() - 1
    ys, yb, ye, yr_ = y(r1), y(spy), y(ew), y(rf)
    for yr in ys.index:
        print(f"| {yr} | {ys[yr]:+.1%} | {yb[yr]:+.1%} | {ye[yr]:+.1%} | {yr_[yr]:+.1%} |")

    T, B, T2 = p["test"], bs["test"], p2["test"]; Tr, Br = p["train"], bs["train"]
    Tx, Bx, T2x, Trx = x["test"], bx["test"], x2["test"], x["train"]
    print("\n## Strict bar (test) -- mostly-cash rule, so Sharpe rules judged on Sharpe ABOVE T-bills (raw in brackets)\n")
    print(f"1 val passed & >=30 trades: val ret {p['val']['ret']:+.1%}, raw Sharpe {p['val']['sharpe']:.2f}, above "
          f"T-bills {x['val']:.2f}, trades {ntr} -> {passed_x and ntr >= 30} (raw: {passed and ntr >= 30})")
    print(f"2 Sharpe beats SPY by >=0.10: above T-bills {Tx:.2f} vs {Bx:.2f} ({Tx - Bx:+.2f}) -> {Tx - Bx >= 0.10} "
          f"(raw {T['sharpe']:.2f} vs {B['sharpe']:.2f} -> {T['sharpe'] - B['sharpe'] >= 0.10})")
    print(f"3 2x-cost Sharpe beats SPY: above T-bills {T2x:.2f} vs {Bx:.2f} -> {T2x > Bx} "
          f"(raw {T2['sharpe']:.2f} vs {B['sharpe']:.2f} -> {T2['sharpe'] > B['sharpe']})")
    c4 = T["ret"] >= 0.8 * B["ret"] or (T["maxdd"] >= B["maxdd"] / 2 and Tx - Bx >= 0.20)
    print(f"4 return >=80% of SPY or (DD<=half & Sharpe+0.20): {T['ret']:+.1%} vs {B['ret']:+.1%}, DD {T['maxdd']:.1%} "
          f"vs {B['maxdd']:.1%} -> {c4}")
    print(f"5 test maxDD within 20%: {T['maxdd']:.1%} -> {T['maxdd'] >= -0.20}")
    print("6 fills: decide at close, trade next open, exit at an open -> True")
    print(f"7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: above T-bills {Trx:.2f} "
          f"(raw {Tr['sharpe']:.2f}), DD {Tr['maxdd']:.1%} -> {Trx > 0 and Tr['maxdd'] >= -0.20}")
    print("\n## Higher-risk tier\n")
    print(f"1 val passed & >=30 trades: {passed_x and ntr >= 30}")
    print(f"2 test CAGR beats SPY: {T['cagr']:+.1%} vs {B['cagr']:+.1%} -> {T['cagr'] > B['cagr']}; "
          f"2x cost {T2['cagr']:+.1%} -> {T2['cagr'] > B['cagr']}")
    print(f"3 maxDD <=50% test ({T['maxdd']:.1%}) and train ({Tr['maxdd']:.1%}): "
          f"{T['maxdd'] >= -0.5 and Tr['maxdd'] >= -0.5}; train CAGR beats SPY: {Tr['cagr']:+.1%} vs "
          f"{Br['cagr']:+.1%} -> {Tr['cagr'] > Br['cagr']}")
    print("4 fills realistic -> True")
    print("\n## Bias caveats\n")
    print("- SURVIVORSHIP, worst case for this rule: the missing bankrupt names (GM 2009, LEH 2008, EK 2012, RSH 2015) "
          "had repeated large one-day drops in their final years -- exactly the shocks this rule buys (many on "
          "ordinary, not extreme, volume as they drifted down). Their outcomes (often further collapse to zero) are "
          "absent, so train-period results (incl. 2008) are flattered, possibly heavily. Missing acquired names "
          "(MER fire sale, WB/Wachovia not in list, Lucent) also drop bad shock outcomes.")
    print("- Universe reconstructed from memory (H26); 33 of 101 names missing; today's survivors dominate the test.")
    print("- Train doubles as the older-data check, so rule 7 is in-sample, not an unseen-period test; no usable data "
          "before 2003 for this universe.")
    print("- Volume is a crude 'no news' proxy (Savor used analyst reports / news). Yahoo consolidated volume, "
          "split-adjusted; not point-in-time vendor data. The volume on day t is only known at the close, so the rule "
          "needs close-of-day volume (fine for a decide-at-close, trade-next-open rule).")
    print("- Opens from Yahoo adjusted data; real fills at the opening auction after a shock can be wider than 5 bps.")
