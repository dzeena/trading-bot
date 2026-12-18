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
