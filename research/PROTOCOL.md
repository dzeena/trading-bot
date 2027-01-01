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
1. `git pull`. Read this file, `research/LOG.md` (latest entries), `research/CANDIDATES.md` and `research/QUEUE.md`.
   **Find new ideas (about 10 minutes, every run):** web-search for well-documented short-term strategies that fit
   the user's goals (academic papers, SSRN/NBER summaries, reputable practitioner research such as AQR, Alpha
   Architect, Quantpedia, Concretum Group (Zarattini et al. on SSRN), Robot Wealth, Quantitativo; new NBER/SSRN
   working papers on flows and calendar effects). Add 1–2 that are new (not in LOG, STRATEGIES or QUEUE, and not an exhausted family) to
   `research/QUEUE.md` with their source, in the rank that fits. Prefer evidence from several studies or periods
   over a single backtest.
   **YouTube channels the user follows (every run, ~2 minutes):** run `python3 research/sources/youtube_watch.py`.
   For each new video that names a concrete, testable strategy: if it (or its family) is already in LOG,
   STRATEGIES or QUEUE, note "already tested" with the LOG date; otherwise add it to the **top** of
   `research/QUEUE.md` with the video link as its source (the user asked for these to be tested first).
   Concept videos (no rules) are just noted. Only titles and descriptions are readable from here (no
   transcripts), so test the standard documented version of the named strategy, plus the video's specific
   settings if the title or description gives them. Mention new videos and what you did with them in the
   LOG entry, then run the script again with `--mark`. Channel strategies get no shortcut: same splits, costs,
   bar, reviewer, and the user's approval before any paper trading. To add a channel, append it to
   `research/sources/youtube_channels.json`. A newly added channel lists its ~15 latest videos once; triage them
   in one pass. YouTube sometimes answers the feed with 503 when busy: skip it that run, don't retry in a loop.
2. Take the top **3** untested ideas from `research/QUEUE.md` (skip one only if its data is unavailable; say why
   in the LOG), and when done move them to its "Done" section with verdict and LOG date. Test them **in parallel with 3 subagents** (one each) to
   maximise throughput (user's goal 2026-12-16: land on a strategy as fast as possible; runs stay daily).
   **Search priority (guides what goes into the queue; updated 2026-12-18):** momentum/rotation and the 2× trend
   variants below were tested 2026-12-16/17 (see LOG); favour the queue's new families: volatility premium,
   pairs/relative value, earnings and other event effects in large caps, bond-market calendar effects.
   Original priority (2026-12-16), widest first:
   - **Cross-sectional momentum / rotation across many assets**: rank ~20 sector + country + bond/gold ETFs by
     12-month (skip last month) or 6-month return; hold the top 2–3, rebalance monthly; with/without an absolute
     trend filter. Also dual momentum variants across many ETFs.
   - **Individual stocks** (Alpaca allows fractional shares): stock momentum among large caps, post-earnings-
     announcement drift, 52-week-high effect, short-term reversal in large caps. Beware survivorship bias: a
     current constituent list back-tested into the past flatters results. Say so, prefer data that includes
     delisted names, and require the older-data check.
   - **Higher-risk tier improvements** (2× S&P trend): e.g. switch to bonds/gold instead of cash when below the
     200-day average; combine with a second uncorrelated trend market.
   - Intraday ideas only if new and well documented (10 have failed; see LOG 2026-12-15).
   - Families already exhausted (do not retest variants): index-ETF dip buying (RSI(2), IBS, gap fade, Turnaround
     Tuesday), calendar effects, FOMC/news-day intraday, leveraged multi-asset/vol-managed variants,
     cross-sectional momentum (ETF rotation, large-cap 12-1 momentum, 52-week-high ranking), sector/stock short-term
     reversal (incl. VIX-conditioned and no-news shock versions) and long-only pairs/ratio reversion (ETF and stock).
   - Prefer well-documented effects with academic or practitioner evidence, and ideas likely to be uncorrelated
     with the S&P 500.
3. Test each with the SAME discipline:
   - costs + slippage included; no lookahead (decide on bar close, act next bar)
   - choose parameters on the first 60% of data only; small grids (<= ~20 combos)
   - must pass the next 20% (validation): positive return and Sharpe > 0.5
   - report the final 20% (test) once, honestly; never re-tune after looking at it
   - >= 100 trades in total for intraday ideas, >= 30 for daily
   - compare to buy-and-hold and to the existing best candidate
   - report the test-period correlation of daily returns with SPY
   - if the strategy is in cash most of the time, judge Sharpe rules on Sharpe ABOVE T-bills (raw Sharpe is inflated
     by T-bill interest; see LOG 2026-12-28/29/30)
   - Vanguard fund proxies (VFITX, VUSTX, VFISX …): Yahoo books each month's whole dividend on the last trading
     day, so adjusted prices show a fake month-end jump. Build total return from the unadjusted price plus the
     dividend spread over the month (see `runs/2026_12_30a_treasury_month_end.py`)
4. Append a dated entry to `research/LOG.md`: hypothesis, rules, data, results table, verdict
   (REJECTED / WATCH / CANDIDATE), and one line on why.
5. Update `research/CANDIDATES.md` only for strategies that passed validation AND test.
   Also add every tested strategy (any verdict) to `research/STRATEGIES.md` under its holding-period section:
   Day trading (same day), Short-term swing (overnight to ~10 days) or Long term (weeks+).
6. FREEZE any strategy that newly qualifies as a CANDIDATE (see "Freezing" below), but only after an
   **independent review** passes: run the `strategy-reviewer` subagent (`.claude/agents/strategy-reviewer.md`; if
   that agent type is not available, start a general-purpose subagent with that file's text as its instructions)
   with the strategy name, script, results report and LOG entry. It writes `research/reviews/<date>_<name>.md`.
   PASS -> freeze, and link the review in the LOG and CANDIDATES. FAIL -> do not freeze; log the verdict as
   WATCH or REJECTED with the reviewer's main findings. Never rerun the review until it passes: a fix is a new
   hypothesis. Send the NEW CANDIDATE ntfy alert only after a PASS.
7. Commit with a clear message and push to main.
8. End every LOG entry (and every weekly recap) with **Recommendations / next steps** (user's standing request,
   2026-12-10): say what you will do next, and separately anything the user must decide or do. Do the research-side
   steps yourself without waiting to be asked; only items that need the user (money, keys, approvals) wait for them.

## Running intraday tests on GitHub
The 1-minute data is downloaded on GitHub Actions (the repo's secrets hold working Alpaca keys; this research
environment may not). Workflow: `.github/workflows/research-intraday.yml` (market data only, never orders).
1. Write the script as `research/runs/<date>_<name>.py`. Load data with `fetch_data.load(sym, start_year)` after
   `sys.path.insert(0, <repo root>)`, print a markdown report to stdout, and smoke-test it on synthetic data first.
   Follow `research/runs/2026_12_10_orb.py` as the template (PDT cap, costs, 60/20/20, 2x costs, corr SPY).
2. Commit and push it, then start it:
   `gh api -X POST repos/dzeena/trading-bot/actions/workflows/research-intraday.yml/dispatches -f ref=main
    -f 'inputs[script]=research/runs/<file>.py' -f 'inputs[symbols]=SPY,QQQ' -f 'inputs[start_year]=2018'`
   (use `gh api`, not `gh workflow run`; GraphQL is blocked here).
3. Poll `gh api 'repos/dzeena/trading-bot/actions/runs?per_page=3'` until it completes (first run downloads the
   data, about 10–30 min; later runs reuse the cache). `git pull`; the report is in
   `research/runs/results/<file>.md`. If it failed, read `gh run view <id> --repo dzeena/trading-bot --log-failed`.
4. Write the LOG entry, STRATEGIES.md row and any candidate/freeze from that report as usual.

## Freezing (done automatically when a strategy qualifies)
A strategy qualifies only if ALL of these hold on the untouched TEST period (raised bar, 2026-12-07):
1. It passed validation, and has >= 100 trades (intraday) or >= 30 (daily) in total.
2. Sharpe beats buy-and-hold of its benchmark (SPY unless stated) by at least **0.10**.
3. With doubled costs/slippage it still beats buy-and-hold's Sharpe (by any margin).
4. Either its total return is at least 80% of buy-and-hold's, OR its max drawdown is at most half of
   buy-and-hold's AND its Sharpe beats buy-and-hold by at least 0.20.
5. Max drawdown is within the user's 20% limit.
6. Fills are realistic: decide on a bar's close, trade at the next bar's open (or later).
7. **Older-data check** (added 2026-12-11): where older data exists (e.g. Yahoo daily back to 2000, using the open as
   the entry for intraday rules), the unchanged rule must also have a positive Sharpe and a drawdown within 20% on
   that unseen period. A strategy that fails this is marked FAILED-OOS and is not eligible for paper or real money.
Anything that passes validation but misses this bar is WATCH, not CANDIDATE, and is not frozen.

### Higher-risk tier (user's choice, 2026-12-16)
The user asked for more risk in exchange for bigger returns, for a capped part of the account. A strategy that misses
the strict bar above can still be frozen as **HIGHER-RISK** if ALL of these hold:
1. It passed validation, and has >= 30 trades in total (>= 100 if intraday).
2. Its test CAGR beats SPY buy-and-hold's CAGR, and it still beats it with doubled costs.
3. Its max drawdown is at most **50%** in the test AND in the older-data period, and its older-data CAGR beats SPY's.
4. Fills are realistic (rule 6 above).
Higher-risk strategies are labelled HIGHER-RISK everywhere. They need the user's approval for paper and for real
money, and real money is capped at an amount the user accepts could halve.
To freeze it (only after the independent review in "Each run" step 6 returned PASS):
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
- The only workflow a research run may start is `research-intraday.yml`. Never start `practice-bot.yml`.
- Do not change an existing candidate's rules after seeing its test results. A changed version is a
  new hypothesis and must be tested from scratch.
- Report failures as plainly as successes. Most ideas should be REJECTED; that is normal.
- Keep each run focused (about 30–60 minutes of work).
