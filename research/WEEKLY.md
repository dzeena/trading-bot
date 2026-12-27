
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

## 2026-12-20

Week to Dec 20. Pushes OK, and no practice-bot or health-check runs failed (14 bot runs, 3 checks). Research missed Fri Dec 18 because the account hit its usage limit.

TESTED (11 ideas): Fed-day and news-morning day trades, vol-managed leverage, leveraged multi-asset trend, ETF momentum rotation, 52-week highs, Dow and S&P 100 stock momentum, 2x S&P with bonds when out: all rejected. 2x S&P with gold when out: WATCH, tracking it forward.

CANDIDATES: no strict-bar pass. New higher-risk tier: froze 2x S&P (SSO) with a 200-day trend filter. Test CAGR +16.8% vs SPY +15.5%, Sharpe 0.75, max DD -42%, 109 entries since 1993. Caveat: from 2004 data it trails SPY.

PRACTICE: switched to this strategy Dec 16 (sold IEF). In cash, $502 = peak, not halted. Week 0% vs SPY +3.5%. SPY is 0.6% below its 200-day line, so expect a buy alert soon.

RECOMMENDATIONS:
1. You: have the daily research task start a fresh session each run, or move it off the busy evening slot, so it stops hitting the usage limit.
2. Research: next from the queue are inverse-VIX (SVXY) when calm, IWM/SPY pairs, and post-earnings drift.
3. Before any real money, give the 2x S&P paper run at least one buy and sell.

## 2026-12-27

Week to Dec 27. Pushes OK. One failed run: the Dec 23 health check (Yahoo gave an empty close, so the bot skipped a day). Fixed Dec 25 with an Alpaca fallback; every run since has passed.

TESTED (14 ideas): SVXY calm-market, ETF pairs, weekly stock reversal, small-cap catch-up, high-volume stocks, gold miners vs gold, dividend timing, stock seasonality, gold after drops, oil signal, energy-leads-market, currency trends, 2x trend + rebalancing: all rejected. Month-end stock/bond rebalancing: WATCH (small edge, mostly cash).

CANDIDATES: none new. Still only the frozen higher-risk 2x S&P trend (test CAGR 16.8%, Sharpe 0.75, max DD -42%).

PRACTICE: bought 7.88 SSO ($502) on Dec 24 when SPY crossed above its 200-day line. Value $502.52, at peak, not halted. Week about 0% (in cash until Dec 24) vs SPY +3.3%.

RECOMMENDATIONS:
1. Your call: 55 ideas tested, none pass the strict bar. Keep daily research, cut to 3x/week, or plan a small live start with 2x S&P after its first paper sell.
2. Optional: an Alpha Vantage API key would unblock the earnings and insider ideas.
3. Research next: bonds after VIX spikes, country-ETF reversal.
