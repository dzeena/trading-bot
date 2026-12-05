"""
Strategy lab (the DaviddTech process, without the paid tools):
  - many candidate strategies x parameter grids
  - split each market's history 60% TRAIN / 20% VALIDATION / 20% TEST (never touched while choosing)
  - pick parameters on TRAIN, keep only strategies that are also profitable on VALIDATION,
    then report the untouched TEST period honestly vs. buy-and-hold
  - fees + slippage on every position change
    python3 lab.py
"""
import itertools, warnings
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")

MARKETS = {  # symbol: (interval, period, cost per side as fraction, bars per year)
    "BTC-USD": ("1h", "730d", 0.0010, 24 * 365),
    "ETH-USD": ("1h", "730d", 0.0010, 24 * 365),
    "SPY":     ("1d", "max", 0.0002, 252),
    "QQQ":     ("1d", "max", 0.0002, 252),
}


def load(sym, interval, period):
    d = yf.download(sym, interval=interval, period=period, progress=False, auto_adjust=True)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    return d[["Open", "High", "Low", "Close"]].dropna()


def rsi(c, n):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / n).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n).mean()
    return 100 - 100 / (1 + up / dn)


# Each strategy returns a position series in {-1, 0, 1}, decided on bar close, held next bar.
def ema_cross(df, fast, slow, short):
    c = df.Close; s = np.where(c.ewm(span=fast).mean() > c.ewm(span=slow).mean(), 1, -1 if short else 0)
    return pd.Series(s, df.index)

def donchian(df, n, exit_n, short):
    c, h, l = df.Close, df.High, df.Low
    up, dn = h.rolling(n).max().shift(), l.rolling(n).min().shift()
    xu, xd = h.rolling(exit_n).max().shift(), l.rolling(exit_n).min().shift()
    pos = np.zeros(len(c)); p = 0
    for i in range(len(c)):
        if p == 0:
            if c.iloc[i] > up.iloc[i]: p = 1
            elif short and c.iloc[i] < dn.iloc[i]: p = -1
        elif p == 1 and c.iloc[i] < xd.iloc[i]: p = 0
        elif p == -1 and c.iloc[i] > xu.iloc[i]: p = 0
        pos[i] = p
    return pd.Series(pos, df.index)

def rsi_revert(df, n, lo, trend):
    c = df.Close; r = rsi(c, n); ok = c > c.rolling(trend).mean() if trend else True
    pos = np.zeros(len(c)); p = 0
    for i in range(len(c)):
        if p == 0 and r.iloc[i] < lo and (ok if trend == 0 else ok.iloc[i]): p = 1
        elif p == 1 and r.iloc[i] > 55: p = 0
        pos[i] = p
    return pd.Series(pos, df.index)

def macd_trend(df, f, s, sig, trend):
    c = df.Close; m = c.ewm(span=f).mean() - c.ewm(span=s).mean(); x = m - m.ewm(span=sig).mean()
    filt = c > c.rolling(trend).mean()
    return pd.Series(np.where((x > 0) & filt, 1, 0), df.index)

def boll_revert(df, n, k):
    c = df.Close; ma, sd = c.rolling(n).mean(), c.rolling(n).std()
    pos = np.zeros(len(c)); p = 0
    for i in range(len(c)):
        if p == 0 and c.iloc[i] < ma.iloc[i] - k * sd.iloc[i]: p = 1
        elif p == 1 and c.iloc[i] > ma.iloc[i]: p = 0
        pos[i] = p
    return pd.Series(pos, df.index)

STRATS = {
    "EMA cross":        (ema_cross,  dict(fast=[10, 20, 50], slow=[100, 200], short=[False, True])),
    "Donchian breakout": (donchian,  dict(n=[20, 55, 100], exit_n=[10, 20], short=[False, True])),
    "RSI pullback":     (rsi_revert, dict(n=[2, 14], lo=[10, 30], trend=[0, 200])),
    "MACD + trend":     (macd_trend, dict(f=[12], s=[26], sig=[9], trend=[100, 200])),
    "Bollinger revert": (boll_revert, dict(n=[20, 50], k=[2.0, 2.5])),
}


def perf(pos, df, cost, bpy):
    ret = df.Close.pct_change().fillna(0)
    held = pos.shift().fillna(0)
    r = held * ret - pos.diff().abs().fillna(0) * cost
    eq = (1 + r).cumprod()
    yrs = len(r) / bpy
    cagr = eq.iloc[-1] ** (1 / yrs) - 1 if yrs > 0 else np.nan
    sharpe = r.mean() / r.std() * np.sqrt(bpy) if r.std() > 0 else 0
    dd = (eq / eq.cummax() - 1).min()
    trades = int((pos.diff().abs() > 0).sum() / 2)
    return dict(ret=eq.iloc[-1] - 1, cagr=cagr, sharpe=sharpe, maxdd=dd, trades=trades, exposure=(held != 0).mean())


def main():
    out = []
    for sym, (iv, per, cost, bpy) in MARKETS.items():
        df = load(sym, iv, per)
        n = len(df); a, b = int(n * .6), int(n * .8)
        seg = {"train": slice(0, a), "val": slice(a, b), "test": slice(b, n)}
        bh = {k: perf(pd.Series(1, df.index[v]), df.iloc[v], 0, bpy) for k, v in seg.items()}
        print(f"\n## {sym} {iv}: {df.index[0]:%Y-%m-%d} -> {df.index[-1]:%Y-%m-%d}  "
              f"(test from {df.index[b]:%Y-%m-%d}) | buy&hold test {bh['test']['ret']:+.1%} sharpe {bh['test']['sharpe']:.2f}")
        for name, (fn, grid) in STRATS.items():
            best = None
            for combo in itertools.product(*grid.values()):
                kw = dict(zip(grid, combo))
                pos = fn(df, **kw)   # indicators use only past data, so compute once on full history
                tr = perf(pos.iloc[seg["train"]], df.iloc[seg["train"]], cost, bpy)
                if tr["trades"] >= 10 and (best is None or tr["sharpe"] > best[1]["sharpe"]):
                    best = (kw, tr, pos)
            if not best: continue
            kw, tr, pos = best
            va = perf(pos.iloc[seg["val"]], df.iloc[seg["val"]], cost, bpy)
            te = perf(pos.iloc[seg["test"]], df.iloc[seg["test"]], cost, bpy)
            passed = va["sharpe"] > 0.5 and va["ret"] > 0
            out.append(dict(market=sym, strategy=name, params=kw, train_sharpe=tr["sharpe"],
                            val_sharpe=va["sharpe"], passed_val=passed, test_ret=te["ret"],
                            test_sharpe=te["sharpe"], test_maxdd=te["maxdd"], test_trades=te["trades"],
                            bh_test_ret=bh["test"]["ret"], bh_test_sharpe=bh["test"]["sharpe"]))
    res = pd.DataFrame(out)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
    fmt = res.copy()
    for c in ["test_ret", "test_maxdd", "bh_test_ret"]: fmt[c] = fmt[c].map("{:+.1%}".format)
    for c in ["train_sharpe", "val_sharpe", "test_sharpe", "bh_test_sharpe"]: fmt[c] = fmt[c].map("{:.2f}".format)
    print("\n" + fmt.to_string(index=False))
    res.to_csv("lab_results.csv", index=False)
    s = res[res.passed_val]
    print(f"\n{len(s)}/{len(res)} strategies passed validation. Of those, beat buy&hold Sharpe on TEST: "
          f"{(s.test_sharpe > s.bh_test_sharpe).sum()}, positive on TEST: {(s.test_ret > 0).sum()}")


if __name__ == "__main__":
    main()
