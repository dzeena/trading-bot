"""FROZEN v1: 50/50 portfolio of RSI(2) pullback on SPY + dual momentum (GEM). Do not edit; see SPEC.md.
Self-contained. Input: daily split/dividend-adjusted closes (DataFrame, columns SPY, EFA, SHY, IEF),
last row = today's completed close. Output: target portfolio weights to trade at the NEXT market open.
Capital is held as two sleeves of 50% each, reset to 50/50 at each month-end close (trade at next open).
"""
import numpy as np
import pandas as pd

# ---- exact parameters ----
RSI_N = 2            # RSI length (Wilder smoothing, ewm alpha = 1/n)
RSI_ENTRY = 20       # enter when RSI(2) < 20 ...
TREND_SMA = 200      # ... and SPY close > 200-day SMA
RSI_EXIT = 55        # exit when RSI(2) > 55
GEM_LOOKBACK_M = 3   # momentum lookback, in month-ends
GEM_BOND = "IEF"     # defensive asset
GEM_CASH = "SHY"     # absolute-momentum hurdle
SLEEVE_WEIGHT = 0.5


def rsi(c, n=RSI_N):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n).mean()
    return 100 - 100 / (1 + up / dn)


def rsi_sleeve_in_position(closes):
    """Replays the RSI(2) state machine over history; True = hold SPY in this sleeve."""
    c = closes["SPY"]
    r, sma = rsi(c), c.rolling(TREND_SMA).mean()
    inpos = False
    for i in range(len(c)):
        if not inpos and r.iloc[i] < RSI_ENTRY and c.iloc[i] > sma.iloc[i]:
            inpos = True
        elif inpos and r.iloc[i] > RSI_EXIT:
            inpos = False
    return inpos


def gem_asset(closes):
    """Asset for the GEM sleeve, from the latest COMPLETED month-end close (holds all month)."""
    idx = closes.index
    month_ends = pd.Series(idx, index=idx).groupby(idx.to_period("M")).max()
    # the current month's last row counts as a month-end only if it is the true last trading day,
    # which the caller signals by passing data through that close; otherwise use previous month-ends.
    me = list(month_ends.values)
    if not is_month_end(idx[-1]):
        me = me[:-1]
    d, p = me[-1], me[-1 - GEM_LOOKBACK_M]
    m = closes.loc[d] / closes.loc[p] - 1
    if m["SPY"] > m[GEM_CASH]:
        return "SPY" if m["SPY"] >= m["EFA"] else "EFA"
    return GEM_BOND


def is_month_end(day):
    """True if `day` is the last NYSE trading day of its month (uses pandas business days + US federal holidays
    as an approximation; verify against the exchange calendar when trading)."""
    from pandas.tseries.holiday import USFederalHolidayCalendar
    from pandas.tseries.offsets import CustomBusinessDay
    nxt = pd.Timestamp(day) + CustomBusinessDay(calendar=USFederalHolidayCalendar())
    return nxt.month != pd.Timestamp(day).month


def target_weights(closes):
    """Target weights for the next open, assuming sleeves are at 50/50 (true right after a month-end rebalance;
    between rebalances, apply each sleeve's change to that sleeve's own capital)."""
    w = {a: 0.0 for a in ["SPY", "EFA", GEM_BOND]}
    if rsi_sleeve_in_position(closes):
        w["SPY"] += SLEEVE_WEIGHT
    w[gem_asset(closes)] += SLEEVE_WEIGHT
    return w            # remainder (if any) stays in cash
