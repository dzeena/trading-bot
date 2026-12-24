# H36 Cross-sectional return seasonality (Heston-Sadka) on S&P 100 as of 2005 (reconstructed; H26 universe)

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH. Price data loaded from 2000-01-01 (first close 2000-01-03).

Delisted during sample (sold at last close): none

Dates: train 2005-01-03..2018-03-08, val 2018-03-09..2022-07-29, test 2022-08-01..2026-12-24. Cost 0.05%/side (2x = 0.10%).

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| Y | N | SPY>10m SMA filter | train | val | train months in SHY |
|---|---|---|---|---|---|
| 5 | 5 | off | +27.5% | +1.9% | 0.20 | -70.3% | 724 | +20.9% | +4.4% | 0.29 | -47.0% | 236 | train SHY months 0/159 |
| 5 | 5 | on | +39.5% | +2.6% | 0.23 | -43.3% | 600 | -1.8% | -0.4% | 0.08 | -44.1% | 191 | train SHY months 29/159 |
| 5 | 10 | off | +45.6% | +2.9% | 0.24 | -65.0% | 1344 | -3.4% | -0.8% | 0.10 | -48.3% | 444 | train SHY months 0/159 |
| 5 | 10 | on | +61.4% | +3.7% | 0.31 | -41.2% | 1117 | -13.3% | -3.2% | -0.10 | -38.6% | 361 | train SHY months 29/159 |
| 10 | 5 | off | +932.6% | +19.4% | 0.95 | -36.7% | 503 | +69.0% | +12.7% | 0.55 | -50.0% | 243 | train SHY months 49/159 |
| 10 | 5 | on | +242.6% | +9.8% | 0.68 | -36.3% | 436 | +38.1% | +7.6% | 0.47 | -29.1% | 199 | train SHY months 65/159 |
| 10 | 10 | off | +567.9% | +15.5% | 0.90 | -30.9% | 929 | +44.9% | +8.8% | 0.45 | -44.6% | 453 | train SHY months 49/159 |
| 10 | 10 | on | +185.8% | +8.3% | 0.66 | -31.0% | 805 | +15.4% | +3.3% | 0.28 | -31.3% | 366 | train SHY months 65/159 |

## Chosen on train Sharpe: Y=10, N=5, filter=off; validation passed: True

| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |
|---|---|---|---|---|
| train | +932.6% | +19.4% | 0.95 | -36.7% | 503 | +833.5% | +18.5% | 0.92 | -36.7% | 503 | +195.0% | +8.6% | 0.53 | -55.2% | 1 | +283.2% | +10.7% | 0.61 | -58.1% | 1 |
| val | +69.0% | +12.7% | 0.55 | -50.0% | 243 | +61.0% | +11.5% | 0.51 | -50.1% | 243 | +62.3% | +11.7% | 0.62 | -33.7% | 1 | +45.8% | +9.0% | 0.49 | -41.1% | 1 |
| test | +22.1% | +4.7% | 0.31 | -32.9% | 245 | +16.3% | +3.5% | 0.26 | -33.1% | 245 | +90.6% | +15.8% | 0.97 | -18.8% | 1 | +70.6% | +12.9% | 0.90 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.66   (train 0.59)
Total trades (new name entries, all segments): 991
Test months in SHY: 0 of 53
Current holdings (from last month-end): ['AA', 'BA', 'BMY', 'HAL', 'UIS']

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all |
|---|---|---|---|
| 2005 | +1.6% | +4.8% | +6.7% |
| 2006 | +3.9% | +15.8% | +22.3% |
| 2007 | +7.4% | +5.1% | +6.5% |
| 2008 | +6.6% | -36.8% | -34.4% |
| 2009 | +178.4% | +26.4% | +46.7% |
| 2010 | +19.8% | +15.1% | +15.6% |
| 2011 | -11.7% | +1.9% | -0.7% |
| 2012 | +29.7% | +16.0% | +16.2% |
| 2013 | +49.8% | +32.3% | +36.2% |
| 2014 | +38.6% | +13.5% | +16.2% |
| 2015 | +2.9% | +1.2% | -4.2% |
| 2016 | +10.9% | +12.0% | +19.1% |
| 2017 | -1.7% | +21.7% | +20.0% |
| 2018 | -12.8% | -4.6% | -11.0% |
| 2019 | +33.2% | +31.2% | +24.7% |
| 2020 | +25.2% | +18.3% | +7.1% |
| 2021 | +13.8% | +28.7% | +26.6% |
| 2022 | -3.6% | -18.2% | -2.5% |
| 2023 | +23.8% | +26.2% | +10.2% |
| 2024 | -4.7% | +24.9% | +14.4% |
| 2025 | +10.5% | +17.7% | +14.4% |
| 2026 | -4.6% | +9.8% | +16.4% |

## Long-short diagnostic (information only; top-N minus bottom-N by seasonal score, month-end close to close, no costs, no filter)

| Y | N | segment | months | top avg/mo | bottom avg/mo | L-S avg/mo | t-stat |
|---|---|---|---|---|---|---|---|
| 5 | 5 | all | 264 | +0.57% | +1.84% | -1.27% | -2.95 |
| 5 | 5 | train | 158 | +0.41% | +1.99% | -1.59% | -3.48 |
| 5 | 5 | val | 53 | +0.75% | +1.26% | -0.52% | -0.50 |
| 5 | 5 | test | 53 | +0.86% | +1.94% | -1.08% | -0.82 |
| 5 | 10 | all | 264 | +0.56% | +1.48% | -0.93% | -2.82 |
| 5 | 10 | train | 158 | +0.42% | +1.67% | -1.26% | -3.29 |
| 5 | 10 | val | 53 | +0.28% | +1.21% | -0.94% | -1.29 |
| 5 | 10 | test | 53 | +1.26% | +1.19% | +0.07% | 0.07 |
| 10 | 5 (chosen) | all | 215 | +1.70% | +2.20% | -0.50% | -0.96 |
| 10 | 5 | train | 109 | +2.33% | +2.98% | -0.65% | -0.99 |
| 10 | 5 | val | 53 | +1.41% | +0.58% | +0.83% | 0.87 |
| 10 | 5 | test | 53 | +0.68% | +2.19% | -1.51% | -1.17 |
| 10 | 10 | all | 215 | +1.39% | +1.82% | -0.43% | -1.32 |
| 10 | 10 | train | 109 | +1.78% | +2.12% | -0.34% | -0.84 |
| 10 | 10 | val | 53 | +1.02% | +1.21% | -0.19% | -0.26 |
| 10 | 10 | test | 53 | +0.95% | +1.83% | -0.88% | -1.15 |

## Strict bar (test)

1 val passed & >=30 trades: val ret +69.0%, Sharpe 0.55, trades 991 -> True
2 Sharpe beats SPY by >=0.10: 0.31 vs 0.97 (-0.67) -> False
3 2x-cost Sharpe beats SPY: 0.26 vs 0.97 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +22.1% vs +90.6%, DD -32.9% vs -18.8% -> False
5 test maxDD within 20%: -32.9% -> False
6 fills: decide at month-end close, trade next open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe 0.95, DD -36.7% -> False

## Higher-risk tier

1 val passed & >=30 trades: True
2 test CAGR beats SPY: +4.7% vs +15.8% -> False; 2x cost +3.5% -> False
3 maxDD <=50% test (-32.9%) and train (-36.7%): True; train CAGR beats SPY: +19.4% vs +8.6% -> True
4 fills realistic -> True

## Sensitivity (not used for selection): chosen rule + uncertain extra names ['AAPL', 'GS', 'UNH', 'TGT', 'LOW', 'QCOM', 'COP', 'OXY', 'UPS', 'LLY']

| segment | strategy | SPY |
|---|---|---|
| train | +977.2% | +19.8% | 1.02 | -35.6% | 507 | +195.0% | +8.6% | 0.53 | -55.2% | 1 |
| val | +86.0% | +15.2% | 0.61 | -49.1% | 240 | +62.3% | +11.7% | 0.62 | -33.7% | 1 |
| test | +7.8% | +1.7% | 0.19 | -38.6% | 244 | +90.6% | +15.8% | 0.97 | -18.8% | 1 |

## Bias caveats

- Survivorship: universe is a from-memory reconstruction of the 2005 OEX; 33 names lack usable data, incl. 4 bankruptcies (GM, LEH, EK, RSH) whose wipe-outs are missing -> results flattered. Large caps only, fixed 2005 membership (no additions), so the universe shrinks over time.
- Train doubles as the older-data check but is IN-SAMPLE (parameters chosen on it); there is no unseen pre-2005 trading period (2000-2004 is used only for scores).
- Y=10 has too little history before ~2009 and sits largely in SHY early in train (incl. most of 2008), which flatters its train drawdown/Sharpe; its train result is dominated by 2009 (see calendar years). The long-short diagnostic (top minus bottom by seasonal score) is NEGATIVE for every Y/N over all months, so the long-only gains are market/beta exposure, not the seasonality effect.
- Monthly returns use Yahoo adjusted closes (dividends included); entries at next open, so the month's first overnight gap is not captured (the papers use close-to-close).
