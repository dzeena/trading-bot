"""
Out-of-sample check of the FROZEN iwm_gap_fade_v1 rule on data it never saw (IWM 2000-05 -> 2017-12).
Rule unchanged: if today's open is >= 1.0% below yesterday's close, buy and sell at the close. 3 bps per side,
PDT cap (3 day trades per rolling 5 trading days). Daily Yahoo bars, so the entry is the 09:30 open, not 09:31;
2018+ is also run as a calibration against the frozen 1-minute result. Report only: nothing is tuned here.
Usage: python3 research/runs/2026_12_11_iwm_gapfade_pre2018.py
"""
import numpy as np, pandas as pd, yfinance as yf

COST, GAP = 0.0003, 0.01


def run(df, cost=COST):
    o, c = df["Open"].to_numpy(), df["Close"].to_numpy()
    rets, tdays = np.zeros(len(df)), []
    for i in range(1, len(df)):
        if o[i] / c[i - 1] - 1 <= -GAP and sum(1 for x in tdays if x > i - 5) < 3:
            rets[i] = (c[i] / o[i]) * (1 - cost) ** 2 - 1
            tdays.append(i)
    return pd.Series(rets, index=df.index), len(tdays)


def stats(r):
    eq = (1 + r).cumprod()
    sh = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0
    return f"{(eq.iloc[-1]-1)*100:+.1f}% / {sh:.2f} / {(eq/eq.cummax()-1).min()*100:.1f}%"


raw = yf.download(["IWM", "SPY"], start="2000-01-01", auto_adjust=True, progress=False, threads=False)
for sym in ["IWM", "SPY"]:
    df = pd.DataFrame({k: raw[k][sym] for k in ["Open", "Close"]}).dropna()
    print(f"\n## {sym} (daily bars {df.index[0].date()} -> {df.index[-1].date()})\n")
    print("| Period | Strategy (return / Sharpe / max DD) | Trades | 2x costs | Win rate | Buy & hold |")
    print("|---|---|---|---|---|---|")
    periods = [("2000-2007", "2000", "2007"), ("2008-2012", "2008", "2012"), ("2013-2017", "2013", "2017"),
               ("ALL pre-2018 (unseen)", "2000", "2017"), ("2018-2026 (calibration)", "2018", "2026")]
    for name, a, b in periods:
        d = df.loc[a:b]
        r, k = run(d); r2, _ = run(d, COST * 2)
        wins = (r[r != 0] > 0).mean() * 100 if k else 0
        bh = d["Close"].pct_change().fillna(0)
        print(f"| {name} | {stats(r)} | {k} | {stats(r2)} | {wins:.0f}% | {stats(bh)} |")
    yearly = run(df.loc[:"2017"])[0].groupby(df.loc[:"2017"].index.year).apply(lambda x: (1 + x).prod() - 1)
    print("\nBy year pre-2018: " + ", ".join(f"{y} {v*100:+.1f}%" for y, v in yearly.items()))
