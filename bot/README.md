# Practice trading bot (paper only)

Runs on GitHub Actions every weekday (~9:45 ET in winter, ~10:45 in summer) and trades the frozen strategy in
`config.json` with **$500 of the Alpaca PAPER account**. Real money is not possible in this version.

- **Strategy now:** `sso_trend200_v1` (HIGHER-RISK tier, approved for paper by the user on 2026-12-16): hold 2× S&P 500
  (SSO) while SPY is above its 200-day average, otherwise cash. It switches about 3 times a year and can fall 40%+.
  Drawdown halt: 50%. Strategies with `KIND = "weights"` use the generic `main_weights` path; the older
  `rsi2_gem_portfolio_v1` still works through the original sleeve code.
- **Alerts:** every order and error goes to ntfy topic `tb-a912d1dcfddd34b7`.
- **Kill switch:** in the ntfy app, subscribe to the control topic in `config.json` and send `STOP`. At its next run the
  bot sells all its positions and halts. Send `START` to resume. It also halts by itself after a 20% drop from its peak.
- **Records:** `bot/logs/trades.csv` (every order) and `bot/state.json` (what each strategy sleeve holds).
- **Test without trading:** GitHub → Actions → "Practice trading bot (paper)" → Run workflow (dry run is ticked by default).
- **Secrets needed** (GitHub → Settings → Secrets and variables → Actions): `APCA_API_KEY_ID`, `APCA_API_SECRET_KEY`.

Known simplifications (fine for a paper plumbing test): it assumes the bot is the only thing trading this paper
account; prices for decisions come from Yahoo daily closes and the latest IEX trade; month-end detection uses
US federal holidays as an approximation of the exchange calendar.

## Live (real-money) mode
Built 2026-12-16, **off by default**. See `bot/live/README.md` for the four things that must all be true before it
trades (user approval + `approved_strategies`, `enabled: true`, live-key secrets, a funded live account). It runs
from `.github/workflows/live-bot.yml` with `BOT_MODE=live`, uses at most `capital` (hard ceiling $2,000 in code),
and only touches positions it opened. Offline tests: `python3 tests/test_bot_modes.py`.

## Daily health check
`bot/health_check.py` runs on GitHub Actions (`.github/workflows/health-check.yml`) weekdays at about 2:29 PM ET,
after the bot's two runs. It is read-only and checks that the bot ran, acted on the last close, had no rejected or
unfilled orders, that the paper account matches `bot/state.json`, and that it holds what the frozen strategy wants.
Silent when all is well; any problem sends one high-priority ntfy alert and marks the run red.
Manual run: Actions → "Practice bot health check" → Run workflow (dry run prints only).
