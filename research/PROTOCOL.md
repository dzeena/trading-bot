# Research protocol (every automated research run follows this)

Goal: find strategies with a REAL, durable edge, not the best-looking backtest.

## The user's goals (aim research here)
- Venue: **ETFs on Alpaca** (commission-free, fractional shares). Prefer liquid US ETFs
  (SPY, QQQ, IWM, DIA, sector/bond/gold ETFs such as XLK, TLT, GLD). No futures, no crypto for now.
- Starting capital: **about $500**, so strategies must work with fractional shares and few positions.
  Avoid needing more than 3 day trades per 5 days (pattern-day-trader rule under $25k).
- Holding period: **short term** (user's choice, 2026-12-08). Target holds of about 1 hour to about 10 trading days.
  The user already holds a large long-term S&P 500 / stock portfolio elsewhere, so this account is a capped
  short-term satellite. Multi-week/monthly rotation and trend ideas are no longer the focus (many were tested and none
  beat SPY clearly; see LOG).
- Prefer returns with **low correlation to the S&P 500**. Report the test-period correlation of daily returns with SPY
  for every idea. Below 0.5 is a plus; a strategy that is mostly "long SPY in disguise" adds little for this user.
- Intraday ideas must respect the pattern-day-trader rule: at most 3 day trades per rolling 5 trading days.
  Build this cap into the backtest (skip signals that would break it), don't just report it.
- Prefer strategies with published evidence and simple rules over complex, heavily tuned ones.
- Success = beats buy-and-hold on risk-adjusted terms (higher Sharpe or similar return with much smaller
  drawdown) on the untouched test period, after costs. Max drawdown tolerance: **20%** (user's choice).
  Strategies whose test-period drawdown exceeds 20% do not qualify; always report the worst drawdown plainly.
- Portfolios of 2–3 uncorrelated qualifying strategies are welcome (diversification).

## Each run
1. `git pull`. Read this file, `research/LOG.md` (latest entries) and `research/CANDIDATES.md`.
2. Pick 1–3 NEW hypotheses not already in the log. Mix (check recent LOG entries to keep it):
   - **about two-thirds of runs: swing trades held 1–10 days** on liquid ETFs. For example: mean reversion after large
     down days or streaks, short-term reversal across sector ETFs, pre-holiday/FOMC/CPI-day effects, index rebalance
     and options-expiration effects, volatility-regime filters, pairs/relative value between related ETFs
     (e.g. XLK vs QQQ, IWM vs SPY), gap behaviour.
   - **about one run in three: an intraday hypothesis** on the 1-minute SPY/QQQ data (Alpaca SIP, 2018 →), with the
     PDT cap built in. For example: opening-range breakout, gap fade/continuation, VWAP reversion, last-hour momentum,
     or TJR variations a trader would plausibly use (NOT parameter fishing).
   - Prefer well-documented effects with academic or practitioner evidence, and ideas likely to be uncorrelated
     with the S&P 500.
   Independent hypotheses may be tested in parallel by subagents (max 3).
3. Test each with the SAME discipline:
   - costs + slippage included; no lookahead (decide on bar close, act next bar)
   - choose parameters on the first 60% of data only; small grids (<= ~20 combos)
   - must pass the next 20% (validation): positive return and Sharpe > 0.5
   - report the final 20% (test) once, honestly; never re-tune after looking at it
   - >= 100 trades in total for intraday ideas, >= 30 for daily
   - compare to buy-and-hold and to the existing best candidate
   - report the test-period correlation of daily returns with SPY
4. Append a dated entry to `research/LOG.md`: hypothesis, rules, data, results table, verdict
   (REJECTED / WATCH / CANDIDATE), and one line on why.
5. Update `research/CANDIDATES.md` only for strategies that passed validation AND test.
   Also add every tested strategy (any verdict) to `research/STRATEGIES.md` under its holding-period section:
   Day trading (same day), Short-term swing (overnight to ~10 days) or Long term (weeks+).
6. FREEZE any strategy that newly qualifies as a CANDIDATE (see "Freezing" below).
7. Commit with a clear message and push to main.

## Freezing (done automatically when a strategy qualifies)
A strategy qualifies only if ALL of these hold on the untouched TEST period (raised bar, 2026-12-07):
1. It passed validation, and has >= 100 trades (intraday) or >= 30 (daily) in total.
2. Sharpe beats buy-and-hold of its benchmark (SPY unless stated) by at least **0.10**.
3. With doubled costs/slippage it still beats buy-and-hold's Sharpe (by any margin).
4. Either its total return is at least 80% of buy-and-hold's, OR its max drawdown is at most half of
   buy-and-hold's AND its Sharpe beats buy-and-hold by at least 0.20.
5. Max drawdown is within the user's 20% limit.
6. Fills are realistic: decide on a bar's close, trade at the next bar's open (or later).
Anything that passes validation but misses this bar is WATCH, not CANDIDATE, and is not frozen.
To freeze it:
- Create `strategies/frozen/<name>_v<N>/` containing: `strategy.py` (self-contained rules and
  exact parameters, no imports from research code that may change), `SPEC.md` (plain-English rules,
  markets, timeframe, session times, stop/target logic, data used, all backtest/validation/test
  numbers, worst drawdown, longest losing streak) and `CHECKSUM` (sha256 of strategy.py).
- Mark it `FROZEN v<N>` in `research/CANDIDATES.md`.
- A frozen folder is NEVER edited afterwards. Any change = a new hypothesis, tested from scratch,
  and if it qualifies it becomes `v<N+1>` in a new folder.
- Freezing does NOT start trading. Moving a frozen strategy to paper or live trading requires the
  user's explicit approval in a conversation.

## Hard rules
- NEVER place orders, live or paper, from a research run.
- NEVER edit or remove credentials, environment settings or scheduled tasks.
- Do not change an existing candidate's rules after seeing its test results. A changed version is a
  new hypothesis and must be tested from scratch.
- Report failures as plainly as successes. Most ideas should be REJECTED; that is normal.
- Keep each run focused (about 30–60 minutes of work).
