
## 2026-12-06

Week to 2026-12-06. Pushes: OK this week. Earlier runs' work had been lost to failed pushes, so it was redone and pushed.

TESTED: TJR rules on QQQ/SPY (9 yrs of 1m data): REJECTED, no edge over 408 trades. Overnight-only holding: REJECTED, costs eat it. Turn-of-month: REJECTED, Sharpe less than half of buy & hold. IBS mean reversion (new): REJECTED, only QQQ passed and it was fragile at doubled costs. Dual momentum SPY/EFA/IEF: WATCH, test +46.7%, Sharpe 0.73, DD -15%, but SPY buy & hold did better (0.89, -18.8%).

CANDIDATES: none qualified, nothing frozen. Best so far is still RSI(2) pullback on SPY (WATCH): test +51.7%, Sharpe 1.03, DD -6.8%, 64 trades, but less total return than buy & hold.

PRACTICE TRADES: none. Alpaca paper API returned 401 Unauthorized, so the account could not be checked.

RECOMMENDATIONS:
1. You: check the Alpaca paper API keys (they were rejected).
2. Research next: combine RSI(2) SPY + dual momentum as a low-drawdown 2-strategy portfolio; test volatility-targeted SPY.
3. Keep runs daily for now; switch to 3x/week if next week also yields no candidates.

## 2026-12-13

Week to Dec 13. All pushes OK.

TESTED (13 ideas): multi-asset trend and the 3-sleeve portfolio (WATCH); sector reversal and bond/gold dip-buying (rejected); options-expiration week (rejected); pre-holiday (WATCH); day trading on 5 ETFs: breakout, intraday momentum, VWAP reversion (all rejected); gap-down fade (passed on IWM only); Turnaround Tuesday (IWM WATCH, rest rejected).

CANDIDATES: none. The IWM gap-down fade passed the bar (+27% test, Sharpe 1.46, -2% DD, 41 trades) and was frozen, but it then failed on unseen 2000-2017 data (lost 33% in 2008-12). It's not eligible. The bar now includes this older-data check.

PRACTICE TRADES: one buy, $250 IEF on Dec 8 (paper). The bot is at about $502 (+0.4%) while SPY fell about 2.5%. The schedule runs daily on its own.

RECOMMENDATIONS:
1. Research: stop testing dip-buying variants; every one failed in bear markets. Next: Fed-day and CPI-day moves, plus bonds/gold.
2. You: re-enter the Alpaca paper keys in the Default cloud environment. They're still rejected there, so the recap can't read your account. The bot's GitHub keys work.
3. If no candidate appears in 2 more weeks, cut research to 3x/week.
