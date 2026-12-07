# Research protocol (every automated research run follows this)

Goal: find strategies with a REAL, durable edge, not the best-looking backtest.

## The user's goals (aim research here)
- Venue: **ETFs on Alpaca** (commission-free, fractional shares). Prefer liquid US ETFs
  (SPY, QQQ, IWM, DIA, sector/bond/gold ETFs such as XLK, TLT, GLD). No futures, no crypto for now.
- Starting capital: **about $500**, so strategies must work with fractional shares and few positions.
  Avoid needing more than 3 day trades per 5 days (pattern-day-trader rule under $25k).
- Holding period: **no preference**. Intraday, multi-day or multi-week are all fine; pick whatever the
  evidence supports best. Judge every idea by out-of-sample, after-cost results (holding longer is not a goal in itself).
- Prefer strategies with published evidence and simple rules over complex, heavily tuned ones.
- Success = beats buy-and-hold on risk-adjusted terms (higher Sharpe or similar return with much smaller
  drawdown) on the untouched test period, after costs. Max drawdown tolerance: **20%** (user's choice).
  Strategies whose test-period drawdown exceeds 20% do not qualify; always report the worst drawdown plainly.
- Portfolios of 2–3 uncorrelated qualifying strategies are welcome (diversification).

## Each run
1. `git pull`. Read this file, `research/LOG.md` (latest entries) and `research/CANDIDATES.md`.
2. Pick 1–3 NEW hypotheses not already in the log. Sources, in rough priority:
   - variations of the TJR rules (tjr.py) that a trader would plausibly use, NOT parameter fishing
   - well-documented effects with academic or practitioner evidence (time-series momentum,
     overnight vs intraday returns, opening-range breakout, end-of-month flows, volatility filters,
     mean reversion after large down days, trend filters on crypto)
   - diversification: markets/timeframes not yet tested
   Independent hypotheses may be tested in parallel by subagents (max 3).
3. Test each with the SAME discipline:
   - costs + slippage included; no lookahead (decide on bar close, act next bar)
   - choose parameters on the first 60% of data only; small grids (<= ~20 combos)
   - must pass the next 20% (validation): positive return and Sharpe > 0.5
   - report the final 20% (test) once, honestly; never re-tune after looking at it
   - >= 100 trades in total for intraday ideas, >= 30 for daily
   - compare to buy-and-hold and to the existing best candidate
4. Append a dated entry to `research/LOG.md`: hypothesis, rules, data, results table, verdict
   (REJECTED / WATCH / CANDIDATE), and one line on why.
5. Update `research/CANDIDATES.md` only for strategies that passed validation AND test.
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
