"""FROZEN v1: IWM gap-down fade (day trade, long only). Do not edit; see SPEC.md.
Self-contained rules and exact parameters.

Each trading day:
  1. At the 09:30 ET open, gap = (official 09:30 opening price of IWM) / (previous regular-session close) - 1.
  2. If gap <= -1.0% AND a day trade is allowed under the PDT cap (fewer than 3 day trades in the last 5 trading days,
     counting today's window), BUY IWM with the whole strategy capital at the open of the 09:31 bar (i.e. market order
     placed right after 09:31:00 ET).
  3. SELL everything at the regular-session close (market-on-close order, or a market order in the last minute).
  No stop, no target. At most one trade per day.
"""
SYMBOL = "IWM"
GAP_THRESHOLD = -0.01        # buy only if the open is at least 1.0% below the prior close
ENTRY_TIME_ET = "09:31"      # buy at the 09:31 bar's open
EXIT = "close"               # sell at the regular-session close
STOP = None
TARGET = None
PDT_MAX_DAY_TRADES = 3       # per rolling 5 trading days
PDT_WINDOW_DAYS = 5


def gap(open_0930, prev_close):
    return open_0930 / prev_close - 1


def pdt_allows(day_trade_day_indexes, today_index):
    """day_trade_day_indexes: trading-day indexes (0,1,2,...) on which earlier day trades were made."""
    recent = [i for i in day_trade_day_indexes if i > today_index - PDT_WINDOW_DAYS]
    return len(recent) < PDT_MAX_DAY_TRADES


def should_buy(open_0930, prev_close, day_trade_day_indexes, today_index):
    return gap(open_0930, prev_close) <= GAP_THRESHOLD and pdt_allows(day_trade_day_indexes, today_index)
