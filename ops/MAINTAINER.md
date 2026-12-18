# Weekly maintainer (every scheduled maintenance run follows this)

Goal: keep the trading-bot project healthy and improving without the user having to look. Find problems and
worthwhile improvements, fix what is safe to fix, and propose the rest for the user's approval.

## Each run (keep it to about 45 minutes)
1. `git pull` on `main`. Read this file, `ops/MAINTENANCE_LOG.md` (last 3 entries), `research/PROTOCOL.md`,
   `bot/README.md` and the last 7 days of `research/LOG.md` and `research/WEEKLY.md`.
2. **Look for problems** (last 7 days):
   - GitHub Actions runs of every workflow (`gh api repos/dzeena/trading-bot/actions/runs?per_page=100`): failures,
     skipped or missing scheduled runs, slow runs, warnings that will become errors (deprecated actions, Python or
     library changes). Read the logs of failed runs.
   - The practice bot: `bot/state.json`, `bot/logs/trades.csv`, health-check results. Did it act every trading day?
   - Research: did a run happen each weekday (LOG dates, commits)? Did each follow the protocol (3 ideas from
     `research/QUEUE.md`, queue updated, STRATEGIES.md updated, recommendations written)? Repeated errors, wasted
     work, ideas tested twice, a queue that is running dry.
   - Code: run `python3 tests/test_bot_modes.py` and any other tests; look for bugs, duplicated helpers, dead files
     in the repo root, missing tests for the bot or health check.
3. **Look for improvements** that make research faster, cheaper or more reliable, or the bot safer. Prefer small,
   concrete changes with a clear benefit over large rewrites.
4. **Act**, at most 3 changes per run, one commit each, highest value first:
   - **Fix directly on `main`** (after tests pass): docs; research tooling and scripts in `research/` (not the
     protocol's bar); `bot/health_check.py`; `.github/workflows/research-intraday.yml` and `health-check.yml`;
     new tests; repo tidying (moving dead files into `archive/`, never deleting results or logs); grooming
     `research/QUEUE.md` (fix duplicates, re-rank, add well-sourced ideas).
   - **Open a pull request and do not merge it** for anything that can change trading or the standard a strategy
     must meet: `bot/run_bot.py`, `bot/config*.json`, `bot/live/`, `practice-bot.yml`, `live-bot.yml`, the
     success bar, risk limits and freezing rules in `research/PROTOCOL.md`, and `ops/MAINTAINER.md` itself.
     Branch `maint/<date>-<topic>`, create it with `gh api repos/dzeena/trading-bot/pulls`, plain-English
     description of what, why and the risk, with test output.
   - **Only report** (never change): anything in `strategies/frozen/`, credentials, secrets, environment
     settings, scheduled tasks, real-money settings, Alpaca accounts.
5. Append an entry to `ops/MAINTENANCE_LOG.md`: date, problems found, what was fixed (commit), what was proposed
   (PR link), what needs the user, and the top ideas left for next time. Commit and push to `main`.
6. Send one ntfy message (only if something was fixed, proposed or needs the user; otherwise stay silent):
   `curl -s -H "Title: Trading bot maintenance" -H "Priority: default" --data-binary @msg.txt https://ntfy.sh/tb-a912d1dcfddd34b7`
   at most ~600 characters. Use `Priority: high` only if something is broken and needs the user.
7. End with a short plain-English summary.

## Hard rules
- Never place, cancel or change orders; never run the practice or live bot workflows; never enable live trading.
- Never edit `strategies/frozen/`, never force-push, never rewrite history, never delete logs or results.
- Never merge your own pull requests.
- Run the tests before every push; if a fix breaks them, revert it and report instead.
- Don't redo the research agent's work: no strategy testing here; propose research ideas through `QUEUE.md`.
- Report failures plainly. A run that finds nothing to fix is a fine outcome.
