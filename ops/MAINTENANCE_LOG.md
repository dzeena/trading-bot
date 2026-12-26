# Maintenance log

One entry per weekly maintenance run (see `ops/MAINTAINER.md`), newest last.

## 2026-12-18 (first run)
**Problems found**
- No failed workflow runs in the last 7 days. Practice bot ran twice every weekday (Dec 14–18); its schedules
  fire ~40 min late (14:37 → ~15:20 UTC, 17:13 → ~17:44 UTC), which still leaves the 19:29 health check margin.
  The health check has only had a manual run so far (passed: "wants cash; holds cash"); its first scheduled run is
  tonight.
- Every workflow warns: "Node.js 20 is deprecated" for `actions/checkout@v4` / `setup-python@v5` (and `cache@v4`).
  GitHub forces them onto Node 24 for now; this will eventually stop working.
- `bot/state.json` carries a float leftover `"IEF": -3.06e-07` from the Dec 16 sell (written before commit 0bef400
  added the clean-up). Harmless: worth ~$0, and the health check ignores |qty| < 1e-4. It will be dropped the next
  time the bot books an IEF fill; not edited by hand (bot state is the bot's to write).
- `tests/test_bot_modes.py` passes 8/8 once `yfinance pandas numpy requests` are installed; `bot/health_check.py`
  had no tests.
- Research: LOG entries every weekday Dec 14–17; protocol followed (3 parallel ideas on 16th and 17th,
  STRATEGIES.md rows added). Dec 18 run not in yet at check time (17:06 UTC). QUEUE.md has 9 ideas, healthy.

**Fixed (on main)**
- e0afd20: `tests/test_health_check.py`, 10 offline tests (missing/failed run, stale decision, strategy mismatch,
  rejected/unfilled orders, position mismatch, wrong holdings, halted, float leftovers). 10/10 pass.
- c256675: `health-check.yml` and `research-intraday.yml` moved to Node 24 actions (checkout v5, setup-python v6,
  cache v5).

**Proposed (needs your approval)**
- PR #1 https://github.com/dzeena/trading-bot/pull/1: same Node 24 bump for `practice-bot.yml` and `live-bot.yml`.
  After merging, do one dry run of the practice bot.

**Needs the user**
- Review/merge PR #1 (no urgency; the current versions still run).

**Ideas for next time**
- Root folder holds early-prototype files (`alpaca.py`, `backtest.py`, `lab.py`, `live.py`, `strategy.py`, `tjr.py`,
  `run_tjr*.py`, `lab_results.csv`, `tjr_trades.csv`). Check which are imported by `research/runs/` scripts or
  workflows (`fetch_data.py` is), and move the unused ones to `archive/`.
- Add a cheap CI step that runs both offline test files on every push (would need a new workflow → PR).
- Check that the first scheduled health-check run (Dec 18, 19:29 UTC) went green.

## 2026-12-19
**Problems found**
- **Research missed Friday Dec 18.** The research task fired at 23:19 UTC (6:19 PM ET), but the account had hit its
  5-hour usage limit ("resets 11:50pm UTC"), so the run stopped at once: no LOG entry, no queue tests, no commit.
  This week's research ran Mon–Thu only. The research task also resumes one long-running session, so each run starts
  by re-reading ~385k tokens of old conversation, which adds cost and makes hitting the limit more likely. Other
  scheduled jobs on the account (desk scans, hourly checks, dashboard refresh) share the same limit.
- Everything else is green: practice bot twice a day Dec 14–18, PR #1 merged and the practice bot ran fine on the
  new actions (dry run 17:13 and scheduled 17:43 UTC on Dec 18). First scheduled health check (Dec 18, 20:03 UTC)
  passed. No Node 20 warnings left. Tests 8/8 and 10/10.
- `bot/state.json` still carries the harmless `IEF -3e-07` leftover (no IEF fill since).
- The top-level README described only the Dec 5 prototype.

**Fixed (on main)**
- e0efea7: the daily health-check workflow now also runs both offline test files; a failure on a scheduled run sends
  a high-priority ntfy.
- c7c5ce9: README gets a map of the current project; root files marked as the Dec 5 prototype.

**Proposed**
- None this week (no trading change needed).

**Needs the user** (scheduled tasks are yours to change; I only report)
- Research task "Trading bot daily strategy research": consider (a) starting a fresh session each run instead of
  resuming the same one (much less context per run), and/or (b) moving it away from the busy late-afternoon slot so
  it doesn't land on a used-up 5-hour limit. Optional: have the next run make up Friday's three queue ideas.

**Ideas for next time**
- Move unused prototype files (`backtest.py`, `strategy.py`, `live.py`, `lab.py`, `run_tjr*.py`, `tjr.py`, CSVs) into
  `archive/`, after checking `bot/health_check.py`/`run_bot.py` "strategy"/"live" references are only to `bot/`
  paths (grep matched text, not imports).
- Check that the Dec 21 research run happened and that the Dec 20 weekly recap mentions the missed Friday.
- 2026-12-21 follow-up (user approved "use fresh sessions"): new scheduled task "Trading bot daily strategy
  research (fresh session)" (trig_01Smx2wtLFv1FzZ7yvzZ7PTm), same schedule (weekdays 6:17 PM ET) and prompt, but
  each run starts a new session. The old task (trig_01WVGJQ8WCUTUb1Nc3nH9jpZ) is paused, not deleted. The weekly
  recap still resumes the old long session. Next maintenance run: check that the Dec 21 run produced a LOG entry.
- 2026-12-21 follow-up 2 (user approved): weekly recap also moved to a fresh session each run: new task "Trading bot
  weekly recap (ntfy, fresh session)" (trig_01NYdorDWzSBoA6d8MSPaLBe), same schedule (Sundays 6:43 PM ET) and
  prompt; old task trig_014cwRa64NRhYoGpLj3CTDp2 paused, not deleted. Nothing resumes the old long session now.
- 2026-12-22 (main chat): the fresh-session routines cannot push. A routine started from scratch gets no GitHub write
  access to dzeena/trading-bot, and the app shows no way to add a repository to it. The Dec 21 fresh research run
  tested SVXY (rejected), ETF ratio reversion (rejected) and post-earnings drift (WATCH), but its commit was refused
  (403) and is lost. Reverted: old research task trig_01WVGJQ8WCUTUb1Nc3nH9jpZ and old weekly recap
  trig_014cwRa64NRhYoGpLj3CTDp2 are enabled again; fresh-session trig_01Smx2wtLFv1FzZ7yvzZ7PTm and
  trig_01NYdorDWzSBoA6d8MSPaLBe are paused. Do not switch to fresh sessions again until a routine can be given the
  repository. The next research run repeats the top 3 queue ideas.

## 2026-12-26
**Problems found**
- **My Dec 21 switch to fresh-session routines cost a research run.** Fresh routines get no GitHub write access to
  this repo, so the Dec 21 run's work was refused at push and lost (see the Dec 22 note above; the main chat reverted
  it). The old persistent research and recap tasks are enabled again; the four fresh-session copies are paused.
  Lesson for future runs: before proposing a scheduling change, check that the new setup can push.
- **Dec 23 health check failed, correctly.** Yahoo returned an empty newest close, so the bot skipped acting on the
  Dec 22 close. The alert worked as intended; PR #2 (merged Dec 25) now fills the gap from Alpaca daily bars and
  adds `tests/test_close_fallback.py`. Every bot and health-check run since is green (Dec 24 and 25 included).
- Bot bought 7.88 SSO on Dec 24 (SPY crossed back above its 200-day average). It holds SSO; health check agrees.
- Research ran every weekday Dec 22–26 (15 ideas, none qualified; 2026-12-26 rebalancing-flows WATCH). PROTOCOL now
  also checks the user's YouTube channels. QUEUE "Up next" is down to 6 ideas (from 9): runs test 3 a day and add
  about 2, so it shrinks by ~1 a day. Not dry yet; the research run's own idea search is the right place to refill.
- The `IEF -3e-07` leftover in `bot/state.json` is harmless (ignored by the bot's $1 minimum order, the health check
  and the dashboard). Closing this item: not worth a trading-code PR.
- Tests: 8/8, 10/10, 3/3.

**Fixed (on main)**
- 123306f: the health-check workflow runs every `tests/test_*.py` file instead of a fixed list, so new tests are
  picked up automatically. README test line updated.

**Proposed**
- None.

**Needs the user**
- Nothing.

**Ideas for next time**
- Watch the queue depth; if "Up next" falls below 3, add well-sourced ideas in maintenance.
- First SSO sell will be the first full round trip for `sso_trend200_v1`; check the bot books it cleanly.
