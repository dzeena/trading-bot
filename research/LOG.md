# Research log (newest at the bottom)

## 2026-12-05: baseline
- TJR rules on ES/NQ, 20 days of 1m data: 3 trades, +4.9R. Too few trades to judge. Ablations:
  removing the 1m continuation step → −4.8R; removing the ES/NQ alignment filter → +2.9R.
- Lab (EMA cross, Donchian, RSI pullback, MACD+trend, Bollinger): BTC/ETH 1h, 0/10 passed validation.
  SPY/QQQ daily, 7/10 passed; all positive on test, none beat buy-and-hold total return,
  all had lower drawdowns. Verdict: WATCH (SPY RSI(2) pullback: +52% test, −7% max DD).
