# Candidate strategies (passed validation AND untouched test)

| Strategy | Market / TF | Test return | Test Sharpe | Max DD | Trades | Added | Status |
|---|---|---|---|---|---|---|---|
| RSI(2) pullback, 200d trend filter | SPY daily | +51.7% | 1.03 | −6.8% | 64 | 2026-12-05 | WATCH (lower return than buy & hold; with next-open fills it fails validation on 2004+, see LOG 2026-12-07) |
| 50/50 RSI(2) SPY + dual momentum (SPY/EFA/IEF), monthly rebalance | SPY/EFA/IEF daily | +39.5% | 0.91 | −8.3% | 99 (test) | 2026-12-07 | FROZEN v1, **below the raised 2026-12-07 bar** (Sharpe +0.02 vs B&H, fails at 2× costs). Not eligible for real money; usable only as a paper-trading plumbing test |
| IWM gap-down fade (buy 09:31 after a ≥1% gap down, sell at the close) | IWM 1-min, day trade | +27.4% | 1.46 | −2.3% | 41 test / 185 total | 2026-12-10 | **FROZEN v1**: meets the raised bar. Caveats: 1 of 15 combos tried; doesn't carry over to other ETFs. Needs an always-on bot to paper-trade |
