# H53 Large-cap 'no-news' shock reversal (S&P 100 as of 2005, reconstructed; H26 universe)

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs (signals dropped) [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.

Delisted during sample (sold at last close, no new signals): none

Dates: train 2005-01-03..2018-03-12, val 2018-03-13..2022-08-03, test 2022-08-04..2026-12-31. M=5 slots (shared cash pool), volume lookback 50 days, idle cash in T-bills (^IRX). Cost 0.05%/side on stock legs (2x = 0.10%).

## Full train grid, low-volume ('no news') rule -- ret | CAGR | raw Sharpe | maxDD | trades; above T-bills; exposure; val for record

| D | V | H | tr ret | tr CAGR | tr Sh | tr maxDD | tr trades | tr Sh above T-bills | tr expo | val ret | val CAGR | val Sh | val maxDD | val trades | val Sh above T-bills |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6% | 2 | 2 | +10.6% | +0.8% | 0.14 | -58.8% | 373 | 0.08 | 4.5% | -15.1% | -3.7% | -0.13 | -42.8% | 169 | -0.19 |
| 6% | 2 | 5 | +70.0% | +4.1% | 0.28 | -60.0% | 249 | 0.24 | 7.4% | +40.1% | +8.0% | 0.46 | -42.5% | 132 | 0.41 |
| 6% | 3 | 2 | +8.4% | +0.6% | 0.14 | -67.1% | 489 | 0.10 | 5.9% | -22.3% | -5.6% | -0.22 | -43.3% | 230 | -0.27 |
| 6% | 3 | 5 | +23.2% | +1.6% | 0.19 | -73.0% | 336 | 0.15 | 10.0% | +37.0% | +7.4% | 0.41 | -46.8% | 187 | 0.37 |
| 8% | 2 | 2 | +41.7% | +2.7% | 0.24 | -45.6% | 197 | 0.17 | 2.4% | -25.7% | -6.5% | -0.45 | -37.9% | 57 | -0.53 |
| 8% | 2 | 5 | +60.9% | +3.7% | 0.27 | -52.0% | 143 | 0.22 | 4.3% | -9.7% | -2.3% | -0.06 | -29.6% | 40 | -0.13 |
| 8% | 3 | 2 | +26.6% | +1.8% | 0.18 | -53.9% | 256 | 0.13 | 3.1% | -23.8% | -6.0% | -0.38 | -39.2% | 79 | -0.46 |
| 8% | 3 | 5 | +35.9% | +2.4% | 0.21 | -57.8% | 178 | 0.17 | 5.3% | -1.7% | -0.4% | 0.08 | -40.1% | 61 | 0.03 |
| 10% | 2 | 2 | +44.4% | +2.8% | 0.29 | -30.4% | 100 | 0.19 | 1.2% | -19.6% | -4.8% | -0.59 | -23.2% | 24 | -0.72 |
| 10% | 2 | 5 | +60.1% | +3.6% | 0.29 | -42.3% | 83 | 0.22 | 2.5% | -9.7% | -2.3% | -0.09 | -30.8% | 20 | -0.17 |
| 10% | 3 | 2 | +35.8% | +2.4% | 0.22 | -37.4% | 146 | 0.15 | 1.8% | -18.9% | -4.7% | -0.44 | -26.1% | 35 | -0.55 |
| 10% | 3 | 5 | +32.5% | +2.2% | 0.20 | -47.3% | 108 | 0.15 | 3.2% | -7.4% | -1.7% | -0.04 | -32.8% | 29 | -0.11 |

## Chosen on train Sharpe above T-bills: D=6%, V<2x, H=5, M=5; validation passed: raw False, above-T-bills False

| segment | ret | CAGR | raw Sh | maxDD | trades | Sh above T-bills | exposure | 10bps ret | 10bps CAGR | 10bps Sh | 10bps maxDD | 10bps trades | 10bps above T-bills | SPY ret | SPY CAGR | SPY Sh | SPY maxDD | - | SPY above T-bills | EW ret | EW CAGR | EW Sh | EW maxDD | - | EW above T-bills |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| train | +70.0% | +4.1% | 0.28 | -60.0% | 249 | 0.24 | 7.4% | +61.8% | +3.7% | 0.27 | -60.3% | 249 | 0.22 | +199.8% | +8.7% | 0.54 | -55.2% | 1 | 0.47 | +288.2% | +10.8% | 0.61 | -58.1% | 1 | 0.55 |
| val | +40.1% | +8.0% | 0.46 | -42.5% | 132 | 0.41 | 11.9% | +36.4% | +7.3% | 0.43 | -42.7% | 132 | 0.38 | +60.7% | +11.4% | 0.61 | -33.7% | 1 | 0.56 | +43.8% | +8.6% | 0.47 | -41.1% | 1 | 0.43 |
| test | +32.8% | +6.7% | 0.47 | -36.5% | 150 | 0.21 | 13.6% | +28.9% | +5.9% | 0.43 | -37.6% | 150 | 0.17 | +85.2% | +15.1% | 0.93 | -18.8% | 1 | 0.67 | +67.8% | +12.5% | 0.87 | -16.6% | 1 | 0.58 |

train max DD -60.0%: peak 2009-01-06 -> trough 2009-03-06
val max DD -42.5%: peak 2018-08-22 -> trough 2020-03-23
test max DD -36.5%: peak 2024-10-22 -> trough 2026-11-17

Test corr of daily returns with SPY: 0.39   (train 0.48, val 0.55)
Total trades (entries, all segments): 531
Signals (all names, all segments): 931; signal days 466
Per-trade net return (all segments): mean +1.28%, median +0.18%, win rate 51%, worst -50.5% (BAC 2009-01-13), best +112.1%
  train: 249 trades, mean +1.59%, win 49%
  val: 132 trades, mean +1.50%, win 57%
  test: 149 trades, mean +0.56%, win 48%
Latest entries: [('2026-11-24', 'XOM'), ('2026-11-24', 'MO'), ('2026-11-25', 'TXN'), ('2026-11-25', 'INTC'), ('2026-12-04', 'XRX'), ('2026-12-07', 'ORCL'), ('2026-12-17', 'XRX'), ('2026-12-18', 'BBWI')]

## For information: same rule with volume condition REVERSED (V >= Vx avg, 'news' shocks)

| D | V | H | tr ret | tr CAGR | tr Sh | tr maxDD | tr trades | tr Sh above T-bills | val ret | val CAGR | val Sh | val maxDD | val trades | val Sh above T-bills | test ret | test CAGR | test Sh | test maxDD | test trades | test Sh above T-bills |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6% | 2 | 2 | +10.6% | +0.8% | 0.14 | -35.7% | 454 | 0.08 | -24.6% | -6.2% | -0.37 | -40.8% | 196 | -0.44 | +15.9% | +3.4% | 0.46 | -11.2% | 244 | -0.09 |
| 6% | 2 | 5 | +14.1% | +1.0% | 0.15 | -49.0% | 412 | 0.10 | -17.0% | -4.2% | -0.13 | -43.7% | 182 | -0.19 | +1.5% | +0.3% | 0.09 | -17.8% | 227 | -0.26 |
| 6% | 3 | 2 | +38.3% | +2.5% | 0.27 | -16.8% | 295 | 0.17 | -11.2% | -2.7% | -0.37 | -19.3% | 122 | -0.52 | +19.7% | +4.2% | 0.65 | -10.2% | 144 | -0.01 |
| 6% | 3 | 5 | -7.1% | -0.6% | 0.03 | -34.7% | 288 | -0.06 | +2.6% | +0.6% | 0.11 | -27.7% | 119 | 0.04 | +12.1% | +2.6% | 0.31 | -12.0% | 140 | -0.13 |
| 8% | 2 | 2 | +29.4% | +2.0% | 0.19 | -28.3% | 250 | 0.13 | -8.6% | -2.0% | -0.12 | -30.9% | 102 | -0.21 | +11.2% | +2.4% | 0.47 | -14.0% | 133 | -0.33 |
| 8% | 2 | 5 | +14.3% | +1.0% | 0.15 | -48.0% | 232 | 0.10 | +3.9% | +0.9% | 0.14 | -35.5% | 96 | 0.08 | +8.8% | +1.9% | 0.26 | -11.9% | 129 | -0.23 |
| 8% | 3 | 2 | +37.1% | +2.4% | 0.27 | -17.8% | 175 | 0.16 | -5.7% | -1.3% | -0.25 | -14.1% | 71 | -0.47 | +8.6% | +1.9% | 0.42 | -13.3% | 95 | -0.49 |
| 8% | 3 | 5 | -11.2% | -0.9% | -0.02 | -37.1% | 169 | -0.11 | +6.9% | +1.5% | 0.19 | -26.7% | 71 | 0.10 | +8.8% | +1.9% | 0.30 | -11.8% | 92 | -0.30 |
| 10% | 2 | 2 | +31.2% | +2.1% | 0.21 | -26.9% | 166 | 0.13 | -0.4% | -0.1% | 0.03 | -23.8% | 67 | -0.08 | +10.1% | +2.2% | 0.49 | -12.9% | 80 | -0.44 |
| 10% | 2 | 5 | +7.4% | +0.5% | 0.12 | -39.4% | 153 | 0.06 | +12.1% | +2.6% | 0.24 | -35.6% | 64 | 0.18 | +14.4% | +3.1% | 0.44 | -13.2% | 79 | -0.14 |
| 10% | 3 | 2 | +37.0% | +2.4% | 0.29 | -15.5% | 119 | 0.17 | -7.7% | -1.8% | -0.37 | -14.8% | 50 | -0.59 | +10.7% | +2.3% | 0.55 | -11.9% | 64 | -0.45 |
| 10% | 3 | 5 | -7.2% | -0.6% | -0.00 | -35.7% | 114 | -0.11 | +0.4% | +0.1% | 0.06 | -27.6% | 50 | -0.03 | +15.9% | +3.4% | 0.54 | -11.2% | 63 | -0.12 |

## Event study: H-day open-to-open excess return vs equal-weight universe (entry next open)

Date-clustered t: cluster-robust SE with clusters = signal date (events on the same day are not independent; overlapping windows across dates are not corrected). Also the close(t)->open(t+1) gap excess (not capturable by the rule; Cox & Peterson's bounce).

| volume | D | V | H | segment | events | dates | mean excess | naive t | clustered t | gap excess (close->next open) |
|---|---|---|---|---|---|---|---|---|---|---|
| low (no news) | 6% | 2 | 5 | train | 523 | 221 | +1.22% | 1.79 | 1.34 | +0.62% |
| low (no news) | 6% | 2 | 5 | val | 217 | 105 | +1.68% | 2.31 | 1.83 | -0.21% |
| low (no news) | 6% | 2 | 5 | test | 189 | 138 | +0.76% | 0.78 | 0.78 | +0.20% |
| low (no news) | 6% | 3 | 5 | train | 709 | 311 | +1.55% | 2.63 | 1.93 | +0.52% |
| low (no news) | 6% | 3 | 5 | val | 312 | 150 | +1.47% | 2.40 | 1.55 | -0.16% |
| low (no news) | 6% | 3 | 5 | test | 294 | 211 | +0.41% | 0.64 | 0.63 | +0.32% |
| low (no news) | 10% | 3 | 5 | train | 169 | 97 | +4.93% | 2.75 | 2.25 | +1.29% |
| low (no news) | 10% | 3 | 5 | val | 44 | 27 | +5.59% | 2.12 | 1.37 | +0.49% |
| low (no news) | 10% | 3 | 5 | test | 26 | 24 | -1.12% | -0.73 | -0.70 | +0.74% |
| high (news) | 6% | 2 | 5 | train | 498 | 395 | +1.66% | 2.27 | 1.83 | +0.19% |
| high (news) | 6% | 2 | 5 | val | 220 | 168 | +0.85% | 1.19 | 0.72 | +0.01% |
| high (news) | 6% | 2 | 5 | test | 250 | 199 | -0.40% | -1.13 | -1.05 | +0.26% |
| high (news) | 6% | 3 | 5 | train | 312 | 286 | +1.17% | 1.26 | 1.12 | +0.14% |
| high (news) | 6% | 3 | 5 | val | 125 | 111 | +0.73% | 0.81 | 0.73 | +0.05% |
| high (news) | 6% | 3 | 5 | test | 145 | 123 | -0.55% | -1.11 | -1.01 | +0.07% |
| high (news) | 10% | 3 | 5 | train | 128 | 121 | +2.73% | 1.26 | 1.13 | +0.70% |
| high (news) | 10% | 3 | 5 | val | 50 | 48 | +0.47% | 0.27 | 0.27 | +0.31% |
| high (news) | 10% | 3 | 5 | test | 65 | 56 | -0.82% | -0.85 | -0.76 | -0.18% |

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all | T-bills |
|---|---|---|---|---|
| 2005 | +5.7% | +4.8% | +6.7% | +3.2% |
| 2006 | +5.6% | +15.8% | +22.3% | +4.8% |
| 2007 | +3.6% | +5.1% | +6.5% | +4.4% |
| 2008 | +21.2% | -36.8% | -34.4% | +1.3% |
| 2009 | +32.6% | +26.4% | +46.7% | +0.1% |
| 2010 | -2.2% | +15.1% | +15.6% | +0.1% |
| 2011 | +14.4% | +1.9% | -0.7% | +0.0% |
| 2012 | +0.1% | +16.0% | +16.2% | +0.1% |
| 2013 | -1.4% | +32.3% | +36.2% | +0.0% |
| 2014 | -1.1% | +13.5% | +16.2% | +0.0% |
| 2015 | -6.4% | +1.2% | -4.2% | +0.0% |
| 2016 | -12.4% | +12.0% | +19.1% | +0.3% |
| 2017 | +1.7% | +21.7% | +20.0% | +0.9% |
| 2018 | -2.4% | -4.6% | -11.0% | +1.9% |
| 2019 | -0.6% | +31.2% | +24.7% | +2.1% |
| 2020 | +32.7% | +18.3% | +7.1% | +0.3% |
| 2021 | +7.0% | +28.7% | +26.6% | +0.0% |
| 2022 | +17.7% | -18.2% | -2.5% | +2.0% |
| 2023 | +18.6% | +26.2% | +10.2% | +5.1% |
| 2024 | +5.5% | +24.9% | +14.4% | +5.1% |
| 2025 | -8.3% | +17.7% | +14.4% | +4.1% |
| 2026 | +0.3% | +7.3% | +14.5% | +3.8% |

## Strict bar (test) -- mostly-cash rule, so Sharpe rules judged on Sharpe ABOVE T-bills (raw in brackets)

1 val passed & >=30 trades: val ret +40.1%, raw Sharpe 0.46, above T-bills 0.41, trades 531 -> False (raw: False)
2 Sharpe beats SPY by >=0.10: above T-bills 0.21 vs 0.67 (-0.46) -> False (raw 0.47 vs 0.93 -> False)
3 2x-cost Sharpe beats SPY: above T-bills 0.17 vs 0.67 -> False (raw 0.43 vs 0.93 -> False)
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +32.8% vs +85.2%, DD -36.5% vs -18.8% -> False
5 test maxDD within 20%: -36.5% -> False
6 fills: decide at close, trade next open, exit at an open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: above T-bills 0.24 (raw 0.28), DD -60.0% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +6.7% vs +15.1% -> False; 2x cost +5.9% -> False
3 maxDD <=50% test (-36.5%) and train (-60.0%): False; train CAGR beats SPY: +4.1% vs +8.7% -> False
4 fills realistic -> True

## Bias caveats

- SURVIVORSHIP, worst case for this rule: the missing bankrupt names (GM 2009, LEH 2008, EK 2012, RSH 2015) had repeated large one-day drops in their final years -- exactly the shocks this rule buys (many on ordinary, not extreme, volume as they drifted down). Their outcomes (often further collapse to zero) are absent, so train-period results (incl. 2008) are flattered, possibly heavily. Missing acquired names (MER fire sale, WB/Wachovia not in list, Lucent) also drop bad shock outcomes.
- Universe reconstructed from memory (H26); 33 of 101 names missing; today's survivors dominate the test.
- Train doubles as the older-data check, so rule 7 is in-sample, not an unseen-period test; no usable data before 2003 for this universe.
- Volume is a crude 'no news' proxy (Savor used analyst reports / news). Yahoo consolidated volume, split-adjusted; not point-in-time vendor data. The volume on day t is only known at the close, so the rule needs close-of-day volume (fine for a decide-at-close, trade-next-open rule).
- Opens from Yahoo adjusted data; real fills at the opening auction after a shock can be wider than 5 bps.
