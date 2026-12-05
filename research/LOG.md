# Research log (newest at the bottom)

## 2026-12-05: baseline
- TJR rules on ES/NQ, 20 days of 1m data: 3 trades, +4.9R. Too few trades to judge. Ablations:
  removing the 1m continuation step → −4.8R; removing the ES/NQ alignment filter → +2.9R.
- Lab (EMA cross, Donchian, RSI pullback, MACD+trend, Bollinger): BTC/ETH 1h, 0/10 passed validation.
  SPY/QQQ daily, 7/10 passed; all positive on test, none beat buy-and-hold total return,
  all had lower drawdowns. Verdict: WATCH (SPY RSI(2) pullback: +52% test, −7% max DD).

## 2026-12-05: TJR rules on QQQ/SPY, 9 years of 1m data (Alpaca SIP)
- Hypothesis: TJR's rules (tjr.py, unchanged) have an edge; QQQ stands in for NQ, SPY for ES.
- Data: 1m bars with extended hours, 2018-01-02 to 2026-12-04 (2,244 days). Costs: no commission, 0.01/share
  slippage per side. Asia/London levels come from after-hours/pre-market only (ETFs don't trade overnight).
- Results (no tuning; OOS = last 30% of days, from 2024-04-01):

  | | Trades | Win | Payoff | Avg R | Total R | Max DD | PF |
  |---|---|---|---|---|---|---|---|
  | All | 408 | 29% | 2.35 | −0.025 | −10.0 | −51.0 | 0.97 |
  | In-sample 70% | 286 | 27% | 2.27 | −0.111 | −31.7 | −51.0 | 0.85 |
  | OOS 30% | 122 | 34% | 2.50 | +0.178 | +21.7 | −13.1 | 1.26 (t=1.05) |

- Ablations: removing the alignment filter → −69R (the only rule that clearly helps); no 1m continuation → −14R;
  BOS only → −23R; 10:30 cutoff → +5R (noise, not adopted); 11:30 → −28R. 3 of 9 years positive.
- TJR claims 64% wins at about 1.33:1 (about +0.49R/trade). Not reproduced: 29% wins at 2.35:1, about 0R/trade.
- Verdict: **REJECTED** on QQQ/SPY. No edge over 408 trades. A futures test (real overnight sessions) is the only
  open question left. Full report: results/tjr_backtest.md.
