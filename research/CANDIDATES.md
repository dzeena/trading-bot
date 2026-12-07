# Candidate strategies (passed validation AND untouched test)

| Strategy | Market / TF | Test return | Test Sharpe | Max DD | Trades | Added | Status |
|---|---|---|---|---|---|---|---|
| RSI(2) pullback, 200d trend filter | SPY daily | +51.7% | 1.03 | −6.8% | 64 | 2026-12-05 | WATCH (lower return than buy & hold; with next-open fills it fails validation on 2004+, see LOG 2026-12-07) |
| 50/50 RSI(2) SPY + dual momentum (SPY/EFA/IEF), monthly rebalance | SPY/EFA/IEF daily | +39.5% | 0.91 | −8.3% | 99 (test) | 2026-12-07 | **FROZEN v1** (marginal: B&H Sharpe 0.89; half the return of B&H) |
