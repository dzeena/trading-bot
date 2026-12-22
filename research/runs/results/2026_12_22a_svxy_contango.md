# H29 SVXY with VIX/VIX3M contango filter — 2011-10-04 to 2026-12-21

Cost 5 bps/side; decide at close, trade next open; flat = T-bills (^IRX). Real SVXY prices: -1x VIX-futures fund before 2018-02-28, -0.5x after (Feb 2018 blow-up included).

Segments: train 2011-10-04–2020-11-13, val 2020-11-16–2023-11-30, test 2023-12-01–2026-12-21

## Grid (return | CAGR | Sharpe | maxDD | trades)

| thr | extra | train | val | test |
|---|---|---|---|---|
| 1.0 | none | +1880.9% | +38.8% | 0.91 | -55.4% | 63 | +126.6% | +30.9% | 0.97 | -35.9% | 11 | -12.2% | -4.2% | 0.04 | -43.6% | 21 |
| 1.0 | vix<sma10 | +210.2% | +13.2% | 0.54 | -39.5% | 241 | +29.9% | +9.0% | 0.52 | -24.9% | 83 | -30.0% | -11.1% | -0.47 | -36.6% | 78 |
| 0.95 | none | +993.0% | +30.0% | 0.81 | -51.3% | 101 | +59.6% | +16.7% | 0.66 | -34.1% | 32 | -15.8% | -5.5% | -0.10 | -35.9% | 29 |
| 0.95 | vix<sma10 | +111.6% | +8.6% | 0.42 | -41.2% | 239 | +20.0% | +6.2% | 0.40 | -23.8% | 84 | -37.2% | -14.2% | -0.72 | -43.5% | 76 |
| 0.9 | none | +972.2% | +29.8% | 0.92 | -39.3% | 128 | +33.6% | +10.0% | 0.52 | -20.5% | 43 | -31.5% | -11.7% | -0.52 | -39.2% | 41 |
| 0.9 | vix<sma10 | +150.0% | +10.6% | 0.51 | -42.5% | 205 | +7.1% | +2.3% | 0.22 | -22.5% | 72 | -39.5% | -15.2% | -0.95 | -42.5% | 71 |

## Chosen on train Sharpe: thr=0.9, extra=none

| segment | strategy | SPY B&H | SVXY B&H (unfiltered) |
|---|---|---|---|
| train | +972.2% | +29.8% | 0.92 | -39.3% | 128 | +281.8% | +15.8% | 0.96 | -33.7% | 1 | +87.1% | +7.1% | 0.54 | -95.2% | 1 |
| val | +33.6% | +10.0% | 0.52 | -20.5% | 43 | +33.3% | +9.9% | 0.63 | -24.5% | 1 | +148.8% | +35.0% | 1.06 | -29.2% | 1 |
| test | -31.5% | -11.7% | -0.52 | -39.2% | 41 | +66.7% | +18.3% | 1.12 | -18.8% | 1 | +13.5% | +4.3% | 0.31 | -46.4% | 1 |
| test @2x costs | -34.3% | -12.9% | -0.59 | -41.2% | 41 | | |

Validation passed (ret>0, Sharpe>0.5): **True**

Test correlation of daily returns with SPY: **0.42**  (full-period 0.35); time in market: test 60%, full 60%

## Calendar-year returns

| year | strategy | SVXY B&H | SPY |
|---|---|---|---|
| 2011 | +15.2% | +24.2% | +12.4% |
| 2012 | +140.1% | +150.4% | +16.0% |
| 2013 | +22.4% | +106.2% | +32.3% |
| 2014 | -24.9% | -9.4% | +13.5% |
| 2015 | +34.2% | -17.5% | +1.2% |
| 2016 | +65.5% | +80.3% | +12.0% |
| 2017 | +98.0% | +181.8% | +21.7% |
| 2018 | -11.3% | -91.8% | -4.6% |
| 2019 | +1.3% | +54.2% | +31.2% |
| 2020 | +7.1% | -36.5% | +18.3% |
| 2021 | +4.3% | +48.5% | +28.7% |
| 2022 | -4.1% | -4.7% | -18.2% |
| 2023 | +40.2% | +76.2% | +26.2% |
| 2024 | -21.0% | -3.2% | +24.9% |
| 2025 | +0.6% | +10.6% | +17.7% |
| 2026 | -18.3% | +0.4% | +8.5% |

## Stress windows (window return / worst single day)

| window | strategy | SVXY B&H | SPY |
|---|---|---|---|
| Feb 2018 (Volmageddon) | -11.3% / worst -7.4% (2018-01-29) | -89.8% / worst -83.0% (2018-02-06) | -1.5% / worst -4.2% (2018-02-05) |
| Mar 2020 (COVID) | +1.1% / worst -0.0% (2020-03-27) | -51.8% / worst -19.5% (2020-03-16) | -16.9% / worst -10.9% (2020-03-16) |
| Aug 2024 (yen carry) | +0.8% / worst -0.2% (2024-08-16) | -13.2% / worst -21.4% (2024-08-05) | +0.1% / worst -2.9% (2024-08-05) |

Strategy daily returns 2018-02-01..09 (position = held from open that day):

| date | VIX | VIX3M | ratio | pos | strat ret |
|---|---|---|---|---|---|
| 2018-02-01 | 13.47 | 14.72 | 0.92 | 0 | +0.0% |
| 2018-02-02 | 17.31 | 17.03 | 1.02 | 0 | +0.0% |
| 2018-02-05 | 37.32 | 28.13 | 1.33 | 0 | +0.0% |
| 2018-02-06 | 29.98 | 23.75 | 1.26 | 0 | +0.0% |
| 2018-02-07 | 27.73 | 23.03 | 1.20 | 0 | +0.0% |
| 2018-02-08 | 33.46 | 27.33 | 1.22 | 0 | +0.0% |
| 2018-02-09 | 29.06 | 24.92 | 1.17 | 0 | +0.0% |

Total trades (all segments): 212

## Strict bar

- 1 passed validation & >=30 trades: **PASS**
- 2 test Sharpe >= SPY + 0.10: **FAIL**
- 3 2x-cost Sharpe > SPY: **FAIL**
- 4 ret >= 80% SPY, or DD <= half SPY & Sharpe +0.20: **FAIL**
- 5 test maxDD within 20%: **FAIL**
- 6 next-open fills: **PASS**
- 7 older data (train 2011-) Sharpe>0 & DD within 20%: **FAIL**

## Higher-risk tier

- 1 passed validation & >=30 trades: **PASS**
- 2 test CAGR > SPY, also at 2x costs: **FAIL**
- 3 maxDD <= 50% test & older (train), older CAGR > SPY: **PASS**
- 4 next-open fills: **PASS**

Older-data check: SVXY only exists from 2011-10, so no unseen pre-sample period exists; the TRAIN segment (in-sample, includes Feb 2018) is used as the older-data check — weaker than a true out-of-sample check.

Gap risk: the filter is read at the close and acted on at the next open, so it cannot protect against an overnight/after-hours jump such as 5–6 Feb 2018 (VIX futures spiked after the 4pm close; SVXY opened ~-88%). In this backtest the filter was already flat before 5 Feb 2018 (ratio rose above the threshold on 1-2 Feb), i.e. the warning came one to two days early; a crash that starts overnight from calm contango would hit in full.
