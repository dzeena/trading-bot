"""
H13 Opening-range breakout (ORB), long only, SPY and QQQ, 1-minute Alpaca SIP bars, 2018 ->.

Evidence: Zarattini, Barbon & Aziz (2023/2024), "Can Day Trading Really Be Profitable?" (5-minute ORB on QQQ),
and the long practitioner history of Crabel-style opening-range rules.

Rules (decided on bar close, acted on the NEXT bar's open):
- Opening range = high/low of the first N minutes of the regular session (09:30 ET).
- After the range, the first 1-minute bar that CLOSES above the range high is the signal; buy at the next bar's open.
  No new entries after 15:00 ET. At most one trade per day. Long only (a $500 account cannot short).
- Stop: range low, or range midpoint. If a bar's low touches the stop, exit at the stop (or at the bar's open if it
  gapped through). If the target is also hit in the same bar, assume the stop hit first (conservative).
- Target: none (hold to the close) or 2R (R = entry - stop).
- Otherwise exit at the 15:59 bar's close.
- Full account per trade. PDT cap: at most 3 day trades in any rolling 5 trading days; signals that would break it
  are skipped.
- Costs: 3 bps per side (commission-free, includes slippage); stress test at 6 bps.
- Grid (12 combos): N in {5, 15, 30} x stop in {low, mid} x target in {none, 2R}. Chosen on the first 60% of days
  by Sharpe; validated on the next 20% (needs positive return and Sharpe > 0.5); test = last 20%, reported once.

Usage: python3 research/runs/2026_12_10_orb.py   (needs data/ from fetch_data.py)
Research only: this script never places orders.
"""
import os, sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import fetch_data  # noqa: E402

# Symbols to test: env RESEARCH_SYMBOLS (comma-separated, set by the GitHub workflow), default SPY,QQQ.
# SPY is always loaded as well, for the correlation column.
SYMS = [x for x in os.getenv("RESEARCH_SYMBOLS", "SPY,QQQ").split(",") if x]
COST = 0.0003
GRID = [(n, s, t) for n in (5, 15, 30) for s in ("low", "mid") for t in (None, 2.0)]
LAST_ENTRY_MIN = 15 * 60  # 15:00 ET


def sessions(df):
    """Regular-session bars grouped by day -> dict date -> (minute_of_day, O, H, L, C arrays)."""
    m = df.index.hour * 60 + df.index.minute
    rth = df[(m >= 570) & (m < 960)]
    out = {}
    for d, g in rth.groupby(rth.index.date):
        if len(g) < 300:  # skip half days and broken data
            continue
        mm = (g.index.hour * 60 + g.index.minute).to_numpy()
        out[pd.Timestamp(d)] = (mm, g["Open"].to_numpy(float), g["High"].to_numpy(float),
                                g["Low"].to_numpy(float), g["Close"].to_numpy(float))
    return out


def day_trade(day, n, stop_kind, target_r):
    """Return the gross trade return for one day, or None if no signal."""
    mm, o, h, l, c = day
    rng = mm < 570 + n
    if rng.sum() < max(1, n // 2):
        return None
    hi, lo = h[rng].max(), l[rng].min()
    stop = lo if stop_kind == "low" else (hi + lo) / 2
    idx = np.where(~rng)[0]
    for k, i in enumerate(idx[:-1]):
        if mm[i] >= LAST_ENTRY_MIN:
            return None
        if c[i] > hi:
            j = idx[k + 1]
            entry = o[j]
            if entry <= stop:
                return None
            tgt = entry + target_r * (entry - stop) if target_r else None
            for b in range(j, len(c)):
                if l[b] <= stop:
                    return min(o[b], stop) / entry - 1 if b > j else stop / entry - 1
                if tgt is not None and h[b] >= tgt:
                    return max(o[b], tgt) / entry - 1 if b > j else tgt / entry - 1
            return c[-1] / entry - 1
    return None


def simulate(days, dates, n, s, t, cost):
    """Daily return series over `dates` with the PDT cap; returns (series, number of trades)."""
    rets, trade_days = [], []
    for i, d in enumerate(dates):
        r = 0.0
        recent = sum(1 for x in trade_days if x > i - 5)
        if recent < 3:
            g = day_trade(days[d], n, s, t)
            if g is not None:
                r = (1 + g) * (1 - cost) ** 2 - 1
                trade_days.append(i)
        rets.append(r)
    return pd.Series(rets, index=dates), len(trade_days)


def stats(r):
    eq = (1 + r).cumprod()
    sh = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0.0
    return eq.iloc[-1] - 1, sh, (eq / eq.cummax() - 1).min()


def fmt(x):
    return f"{x[0]*100:+.1f}% / {x[1]:.2f} / {x[2]*100:.1f}%"


def main():
    if "SPY" not in SYMS:
        SYMS.insert(0, "SPY")
    print("# H13 Opening-range breakout (long only, PDT-capped), 1-minute SIP bars\n")
    spy_daily = None
    rows = []
    for sym in SYMS:
        df = fetch_data.load(sym, 2018)
        days = sessions(df)
        dates = sorted(days)
        daily_close = pd.Series({d: days[d][4][-1] for d in dates})
        if sym == "SPY":
            spy_daily = daily_close.pct_change()
        a, b = int(len(dates) * 0.6), int(len(dates) * 0.8)
        tr, va, te = dates[:a], dates[a:b], dates[b:]
        print(f"{sym}: {len(dates)} sessions, train {tr[0].date()}..{tr[-1].date()}, "
              f"validation {va[0].date()}..{va[-1].date()}, test {te[0].date()}..{te[-1].date()}")

        best, best_sh = None, -9
        print(f"\n## {sym} train grid (return / Sharpe / max DD | trades)\n")
        for p in GRID:
            r, k = simulate(days, tr, *p, COST)
            st = stats(r)
            print(f"- N={p[0]} stop={p[1]} target={p[2]}: {fmt(st)} | {k}")
            if st[1] > best_sh:
                best, best_sh = p, st[1]

        rv, kv = simulate(days, va, *best, COST)
        sv = stats(rv)
        passed = sv[0] > 0 and sv[1] > 0.5
        rt, kt = simulate(days, te, *best, COST)
        rt2, _ = simulate(days, te, *best, COST * 2)
        bh = daily_close.loc[te].pct_change().fillna(0)
        corr = rt.corr(spy_daily.reindex(rt.index).fillna(0))
        _, ktr = simulate(days, tr, *best, COST)
        rows.append((sym, best, sv, passed, stats(rt), kt, stats(rt2), stats(bh), corr, ktr + kv + kt))

    print("\n## Results (return / Sharpe / max DD)\n")
    print("| Symbol | Chosen params | Validation | Test | Test trades | Test 2x costs | B&H test | Corr SPY | Total trades |")
    print("|---|---|---|---|---|---|---|---|---|")
    for sym, p, sv, ok, st, kt, st2, sb, corr, tot in rows:
        print(f"| {sym} | N={p[0]} stop={p[1]} tgt={p[2]} | {fmt(sv)} ({'pass' if ok else 'fail'}) | {fmt(st)} | {kt} "
              f"| {fmt(st2)} | {fmt(sb)} | {corr:.2f} | {tot} |")


if __name__ == "__main__":
    main()
