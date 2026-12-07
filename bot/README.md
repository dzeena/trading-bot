# Practice trading bot (paper only)

Runs on GitHub Actions every weekday (~9:45 ET in winter, ~10:45 in summer) and trades the frozen strategy in
`config.json` with **$500 of the Alpaca PAPER account**. Real money is not possible in this version.

- **Strategy now:** `rsi2_gem_portfolio_v1`. This is a plumbing test only; it is below the research bar
  for real money. When a strategy qualifies, change `strategy` in `config.json` (and `data_symbols` if needed).
- **Alerts:** every order and error goes to ntfy topic `tb-a912d1dcfddd34b7`.
- **Kill switch:** in the ntfy app, subscribe to the control topic in `config.json` and send `STOP`. At its next run the
  bot sells all its positions and halts. Send `START` to resume. It also halts by itself after a 20% drop from its peak.
- **Records:** `bot/logs/trades.csv` (every order) and `bot/state.json` (what each strategy sleeve holds).
- **Test without trading:** GitHub → Actions → "Practice trading bot (paper)" → Run workflow (dry run is ticked by default).
- **Secrets needed** (GitHub → Settings → Secrets and variables → Actions): `APCA_API_KEY_ID`, `APCA_API_SECRET_KEY`.

Known simplifications (fine for a paper plumbing test): it assumes the bot is the only thing trading this paper
account; prices for decisions come from Yahoo daily closes and the latest IEX trade; month-end detection uses
US federal holidays as an approximation of the exchange calendar.
