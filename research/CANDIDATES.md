# Candidate strategies (passed validation AND untouched test)

| Strategy | Market / TF | Test return | Test Sharpe | Max DD | Trades | Added | Status |
|---|---|---|---|---|---|---|---|
| RSI(2) pullback, 200d trend filter | SPY daily | +51.7% | 1.03 | −6.8% | 64 | 2026-12-05 | WATCH (lower return than buy & hold; with next-open fills it fails validation on 2004+, see LOG 2026-12-07) |
| 50/50 RSI(2) SPY + dual momentum (SPY/EFA/IEF), monthly rebalance | SPY/EFA/IEF daily | +39.5% | 0.91 | −8.3% | 99 (test) | 2026-12-07 | FROZEN v1, **below the raised 2026-12-07 bar** (Sharpe +0.02 vs B&H, fails at 2× costs). Not eligible for real money; usable only as a paper-trading plumbing test |
| IWM gap-down fade (buy 09:31 after a ≥1% gap down, sell at the close) | IWM 1-min, day trade | +27.4% | 1.46 | −2.3% | 41 test / 185 total | 2026-12-10 | FROZEN v1, then **FAILED the out-of-sample check** (2026-12-11): on unseen 2000–2017 IWM data +8.8%, Sharpe 0.10, −33% max DD (2008–12). Not eligible for paper or real money |
| 2× S&P 500 (SSO) with 200-day trend filter | SPY signal, SSO daily | CAGR +16.8% (+180%) | 0.75 | −42% | 109 entries (1993–2026) | 2026-12-16 | **FROZEN v1, HIGHER-RISK tier** (beats SPY's return, not its Sharpe). Paper trading approved by the user 2026-12-16. **Caveat (2026-12-16):** on a 2004 → split its test CAGR (10.4%) trails SPY (15.8%), so its edge depends on the window |
