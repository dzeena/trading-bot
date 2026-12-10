# IWM gap-down fade — FROZEN v1 (2026-12-10)

**Freezing does not start trading.** Paper or live trading needs the user's explicit approval. This strategy also
needs an always-on bot (see "Execution"), because the current GitHub practice bot can't trade at 09:31 or at the close.

## Rules (day trade, long only, one trade a day at most)
1. At the 09:30 ET open, compare IWM's opening price with the previous regular-session close.
2. If IWM opened **at least 1.0% lower**, buy IWM with the full strategy capital at **09:31 ET**. Skip if that would be
   a 4th day trade within 5 trading days, because of the pattern-day-trader rule under $25k.
3. Sell everything at **the close** the same day. There is no stop and no target.

Market: IWM (Russell 2000 ETF) on Alpaca, using fractional shares. Holds about 6.5 hours. Trades about 20 times a year,
on 0–5 days a month depending on how volatile the market is.

## Data and method
- Alpaca SIP 1-minute bars, regular session, 2018-01-02 → 2026-12-09 (2,233 sessions). Costs: 3 bps per side.
  PDT cap built in. 60/20/20 split by date: train → 2023-05-10, validation → 2025-02-27, test 2025-02-28 → 2026-12-09.
- Grid (12): gap {0.5, 1.0, 1.5}% × exit {close, gap fill} × stop {off, one gap below entry}, chosen on train Sharpe.
- Scripts: `research/runs/2026_12_10b_intraday_trio.py` (selection, validation, test) and
  `research/runs/2026_12_10c_gapfade_iwm_robustness.py` (report-only checks). Reports are in `research/runs/results/`.

## Results (return | Sharpe | max DD)
| Segment | Strategy | IWM buy & hold |
|---|---|---|
| Train (2018-01 → 2023-05) | +27.6% \| 0.57 \| −15.5% \| 115 trades | |
| Validation | +6.1% \| 0.97 \| −2.9% \| 29 trades | |
| **Test** | **+27.4% \| 1.46 \| −2.3% \| 41 trades** | +26.9% \| 0.73 \| −18.6% |
| Test, doubled costs | +24.3% \| 1.33 \| −2.6% | |

- The bar is met. Test Sharpe is 1.46 vs 0.73 (+0.73), and it still beats buy and hold at 2× costs. Return is 102% of buy
  and hold's. Drawdown is −2.3%, within the 20% limit. There are 185 trades in total (at least 100 needed). Fills are realistic.
- Worst drawdown in any segment: −15.5% (train, 2018–2023). Worst single trade: −3.86%. Longest losing streak: 6 trades.
- Win rate is 55%, with an average win of +1.45% and an average loss of −1.09%. Correlation with SPY in test: 0.39.
- By year: 2018 +13.1%, 2019 −0.9%, 2020 +1.7%, 2021 +8.6%, 2022 +1.5%, 2023 +0.1%, 2024 +4.7%, 2025 +20.0%,
  2026 +9.1% (to Dec 9).

## Honest caveats
- **Multiple testing.** IWM was 1 of 15 symbol × idea combinations tried that day (3 ideas × 5 ETFs), so some of this may
  be luck. Paper trading is the real test.
- **It doesn't carry over to other ETFs.** The same fixed rule in test: SPY +7.7% (Sharpe 0.92), QQQ −1.7%, DIA −0.8%,
  XLK −4.5%, SMH −14.0%. The edge, if real, is specific to small caps.
- **It is lumpy.** Most of the profit came in 2018, 2025 and 2026. 2019–2023 were roughly flat (−1% to +9% a year).
- **Supportive.** All 12 nearby settings made money in test (+2.7% to +27.4%), and 8 of 9 calendar years were positive.

## Execution
GitHub Actions can start jobs up to an hour late, so it can't place an order at 09:31 or at the close. To paper-trade
this, the bot needs an always-on runner (a small cloud server or the user's computer) watching Alpaca's live feed.
That is a build step that needs the user's approval.
