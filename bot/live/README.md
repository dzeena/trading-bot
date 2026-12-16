# Live (real-money) bot

**Off by default.** Nothing trades with real money until ALL of these are true:
1. The user has approved a strategy in a conversation, and its folder name is added to `approved_strategies` in
   `bot/config_live.json`.
2. `"enabled": true` in `bot/config_live.json`.
3. GitHub secrets `APCA_LIVE_API_KEY_ID` and `APCA_LIVE_API_SECRET_KEY` hold **live** Alpaca keys (GitHub → Settings →
   Secrets and variables → Actions). Paper keys won't work there, and live keys are never used by the paper bot.
4. The live Alpaca account is funded with at least the `capital` amount.

Limits: the bot uses at most `capital` dollars (and never more than `HARD_MAX_LIVE_CAPITAL` in `bot/run_bot.py`,
currently $2,000). It only touches positions it opened itself, so anything else in the account is left alone.
The kill switch (post STOP to the ntfy control topic) stops the paper and live bots together.
State and trades are recorded in `bot/live/state.json` and `bot/live/trades.csv`. Workflow: `.github/workflows/live-bot.yml`.
