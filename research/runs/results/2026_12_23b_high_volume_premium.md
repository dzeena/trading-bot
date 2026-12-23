# H33 High-volume return premium (S&P 100 as of 2005, reconstructed; H26 universe)

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs (signals dropped that day) [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.

Delisted during sample (sold at last close): none

Dates: train 2005-01-03..2018-03-06, val 2018-03-07..2022-07-27, test 2022-07-28..2026-12-23. M=5 slots, volume lookback 50 days. Cost 0.05%/side on stock and SHY legs (2x = 0.10%).

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades ; exposure = avg fraction in stocks

| q | cond | H | train | train expo | val |
|---|---|---|---|---|---|
| top 10% | up | 5 | +26.6% | +1.8% | 0.19 | -61.4% | 3000 | 90% | -52.9% | -15.8% | -0.60 | -62.7% | 973 |
| top 10% | up | 10 | +91.1% | +5.0% | 0.32 | -62.7% | 1586 | 95% | +24.4% | +5.1% | 0.33 | -32.0% | 523 |
| top 10% | any | 5 | -12.5% | -1.0% | 0.11 | -60.9% | 3188 | 96% | -57.4% | -17.7% | -0.52 | -71.8% | 1058 |
| top 10% | any | 10 | +0.2% | +0.0% | 0.14 | -79.2% | 1642 | 98% | -9.2% | -2.2% | 0.05 | -50.9% | 545 |
| top 5% | up | 5 | +77.7% | +4.5% | 0.31 | -46.3% | 2705 | 81% | -10.2% | -2.4% | 0.00 | -46.5% | 862 |
| top 5% | up | 10 | +85.6% | +4.8% | 0.32 | -71.2% | 1526 | 91% | +51.4% | +9.9% | 0.51 | -39.4% | 496 |
| top 5% | any | 5 | -13.3% | -1.1% | 0.09 | -55.8% | 3045 | 91% | -54.9% | -16.6% | -0.48 | -69.9% | 1005 |
| top 5% | any | 10 | -2.1% | -0.2% | 0.13 | -61.6% | 1602 | 96% | -17.4% | -4.3% | -0.02 | -53.7% | 530 |

## Chosen on train Sharpe: q=top 10%, cond=up, H=10, M=5; validation passed: False

| segment | strategy (5 bps) | strategy (10 bps) | exposure | SPY B&H | EW hold-all |
|---|---|---|---|---|---|
| train | +91.1% | +5.0% | 0.32 | -62.7% | 1586 | +1.6% | +0.1% | 0.13 | -65.2% | 1586 | 95% | +193.7% | +8.5% | 0.53 | -55.2% | 1 | +283.6% | +10.8% | 0.61 | -58.1% | 1 |
| val | +24.4% | +5.1% | 0.33 | -32.0% | 523 | +1.1% | +0.2% | 0.13 | -33.8% | 523 | 94% | +58.7% | +11.1% | 0.60 | -33.7% | 1 | +43.6% | +8.6% | 0.47 | -41.1% | 1 |
| test | +102.3% | +17.4% | 0.84 | -23.1% | 532 | +63.8% | +11.9% | 0.62 | -25.0% | 532 | 95% | +94.3% | +16.3% | 1.00 | -18.8% | 1 | +71.1% | +13.0% | 0.90 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.60   (train 0.77, val 0.80)
Total trades (entries, all segments from 2005-01-01): 2641
Signals (all names, all segments): 22642; per day avg 4.10
Latest entries: [('2026-12-04', 'IBM'), ('2026-12-08', 'F'), ('2026-12-10', 'IP'), ('2026-12-15', 'ORCL'), ('2026-12-15', 'CSCO'), ('2026-12-18', 'CI'), ('2026-12-23', 'XRX')]

## Event study: 10-day open-to-open excess return vs equal-weight universe after each signal (chosen q/cond)

Entry next open, exit open H days later. Naive t-stat treats events as independent (they are not: same-day events cluster and windows overlap). Clustered: average excess per signal date, Newey-West t-stat with 10 lags over dates.

| segment | events | mean excess | naive t | dates | date-mean excess | NW t (dates) |
|---|---|---|---|---|---|---|
| train | 13741 | -0.11% | -2.30 | 2866 | -0.01% | -0.07 |
| val | 4208 | -0.01% | -0.07 | 927 | -0.04% | -0.35 |
| test | 4604 | +0.02% | 0.18 | 944 | +0.05% | 0.33 |

All signal variants, TRAIN only, H-day excess (date-clustered mean, NW t):

| q | cond | H | events | date-mean excess | NW t |
|---|---|---|---|---|---|
| top 10% | up | 5 | 13741 | +0.04% | 0.58 |
| top 10% | up | 10 | 13741 | -0.01% | -0.07 |
| top 10% | any | 5 | 28474 | +0.04% | 0.77 |
| top 10% | any | 10 | 28474 | +0.02% | 0.21 |
| top 5% | up | 5 | 8055 | +0.04% | 0.61 |
| top 5% | up | 10 | 8055 | -0.03% | -0.34 |
| top 5% | any | 5 | 16956 | -0.01% | -0.10 |
| top 5% | any | 10 | 16956 | -0.08% | -1.16 |

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all |
|---|---|---|---|
| 2005 | -5.5% | +4.8% | +6.7% |
| 2006 | +19.7% | +15.8% | +22.3% |
| 2007 | -10.6% | +5.1% | +6.5% |
| 2008 | -32.7% | -36.8% | -34.4% |
| 2009 | +69.2% | +26.4% | +46.7% |
| 2010 | -4.1% | +15.1% | +15.6% |
| 2011 | -2.6% | +1.9% | -0.7% |
| 2012 | +19.5% | +16.0% | +16.2% |
| 2013 | +25.7% | +32.3% | +36.2% |
| 2014 | +3.8% | +13.5% | +16.2% |
| 2015 | +1.4% | +1.2% | -4.2% |
| 2016 | +14.2% | +12.0% | +19.1% |
| 2017 | +4.3% | +21.7% | +20.0% |
| 2018 | -18.7% | -4.6% | -11.0% |
| 2019 | +21.3% | +31.2% | +24.7% |
| 2020 | -11.0% | +18.3% | +7.1% |
| 2021 | +34.7% | +28.7% | +26.6% |
| 2022 | +14.3% | -18.2% | -2.5% |
| 2023 | +3.5% | +26.2% | +10.2% |
| 2024 | +22.4% | +24.9% | +14.4% |
| 2025 | +18.6% | +17.7% | +14.4% |
| 2026 | +16.8% | +8.9% | +15.1% |

## Strict bar (test)

1 val passed & >=30 trades: val ret +24.4%, Sharpe 0.33, trades 2641 -> False
2 Sharpe beats SPY by >=0.10: 0.84 vs 1.00 (-0.16) -> False
3 2x-cost Sharpe beats SPY: 0.62 vs 1.00 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +102.3% vs +94.3%, DD -23.1% vs -18.8% -> True
5 test maxDD within 20%: -23.1% -> False
6 fills: decide at close, trade next open, exit at an open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe 0.32, DD -62.7% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +17.4% vs +16.3% -> True; 2x cost +11.9% -> False
3 maxDD <=50% test (-23.1%) and train (-62.7%): False; train CAGR beats SPY: +5.0% vs +8.5% -> False
4 fills realistic -> True

## Bias caveats

- Universe reconstructed from memory (H26); 33 of 101 names missing, incl. bankrupt GM/LEH/EK/RSH whose collapses came with very high volume (often on down days; an 'any'-day rule could have bought them). Missing acquired names lose their (high-volume, positive) takeover days. Net direction unclear, but survivorship flatters a long-only stock rule.
- Train doubles as the older-data check, so rule 7 is in-sample, not an unseen-period test.
- Costs are charged on the SHY legs too (as H31), so each 10-day round trip costs 20 bps on its 20% slot (about 4-5%/yr of drag at 5 bps). Charging only the stock legs would halve that; it would not change the verdict (validation fails, and the event study shows no excess return after signals).
- Volume from Yahoo (consolidated, split-adjusted as far as checked); not point-in-time vendor data.
- Opens from Yahoo adjusted data; real open auction fills may differ. 5 bps/side is optimistic for $500 accounts only in that fractional-share fills may be worse; large caps are liquid.
