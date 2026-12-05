# Research protocol (every automated research run follows this)

Goal: find strategies with a REAL, durable edge, not the best-looking backtest.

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
6. Commit with a clear message and push to main.

## Hard rules
- NEVER place orders, live or paper, from a research run.
- NEVER edit or remove credentials, environment settings or scheduled tasks.
- Do not change an existing candidate's rules after seeing its test results. A changed version is a
  new hypothesis and must be tested from scratch.
- Report failures as plainly as successes. Most ideas should be REJECTED; that is normal.
- Keep each run focused (about 30–60 minutes of work).
