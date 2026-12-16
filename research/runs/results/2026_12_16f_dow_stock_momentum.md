# H25 Dow-2005 point-in-time stock momentum (12-1), top-N monthly

Universe: 29 of 30 Dow members at 2005-01-01 (old GM excluded: no Yahoo data). Mapping: {'T': 'SBC->T', 'RTX': 'UTX->RTX', 'AA': 'AA (stitched old Alcoa/new Alcoa Corp)', 'GM': 'old GM: no data, excluded'}. Spin-day repairs: [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04')].

Dates: train 2005-01-03..2018-03-02, val 2018-03-05..2022-07-22, test 2022-07-25..2026-12-16. Cost 0.05%/side.

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| N | trend filter | train | val |
|---|---|---|---|
| 3 | off | +440.4% | +13.7% | 0.72 | -31.7% | 148 | +44.2% | +8.7% | 0.43 | -35.0% | 49 |
| 3 | on | +341.8% | +12.0% | 0.74 | -35.4% | 141 | +21.2% | +4.5% | 0.31 | -24.3% | 58 |
| 5 | off | +237.3% | +9.7% | 0.58 | -40.2% | 229 | +45.6% | +9.0% | 0.47 | -32.9% | 74 |
| 5 | on | +276.0% | +10.6% | 0.73 | -35.7% | 217 | +18.4% | +3.9% | 0.30 | -18.8% | 81 |
| 8 | off | +301.6% | +11.2% | 0.67 | -41.8% | 306 | +27.8% | +5.8% | 0.36 | -33.4% | 89 |
| 8 | on | +316.7% | +11.5% | 0.84 | -30.3% | 297 | +16.5% | +3.5% | 0.29 | -21.7% | 105 |

## Chosen on train Sharpe: N=8, trend filter=on; validation passed: False

| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |
|---|---|---|---|---|
| train | +316.7% | +11.5% | 0.84 | -30.3% | 297 | +299.8% | +11.1% | 0.82 | -30.7% | 297 | +189.6% | +8.4% | 0.52 | -55.2% | 1 | +249.4% | +10.0% | 0.59 | -59.4% | 1 |
| val | +16.5% | +3.5% | 0.29 | -21.7% | 105 | +14.3% | +3.1% | 0.27 | -22.4% | 105 | +58.5% | +11.1% | 0.60 | -33.7% | 1 | +39.2% | +7.8% | 0.45 | -39.0% | 1 |
| test | +32.3% | +6.6% | 0.49 | -19.1% | 112 | +29.9% | +6.2% | 0.47 | -19.2% | 112 | +86.3% | +15.3% | 0.94 | -18.8% | 1 | +98.4% | +16.9% | 1.16 | -17.4% | 1 |

Test corr of daily returns with SPY: 0.54   (train 0.56)
Total trades (new entries, all segments): 514
Test months in SHY: 10 of 54

## Calendar-year returns

| year | strategy | SPY | EW-30 |
|---|---|---|---|
| 2005 | +6.7% | +4.8% | +4.1% |
| 2006 | +17.8% | +15.8% | +19.5% |
| 2007 | +22.5% | +5.1% | +9.9% |
| 2008 | +6.6% | -36.8% | -36.1% |
| 2009 | +17.8% | +26.4% | +37.0% |
| 2010 | +3.1% | +15.1% | +18.5% |
| 2011 | -12.2% | +1.9% | +1.2% |
| 2012 | +14.7% | +16.0% | +14.0% |
| 2013 | +34.7% | +32.3% | +35.1% |
| 2014 | +19.2% | +13.5% | +13.0% |
| 2015 | -7.3% | +1.2% | -0.1% |
| 2016 | -3.8% | +12.0% | +17.1% |
| 2017 | +48.2% | +21.7% | +23.7% |
| 2018 | -6.0% | -4.6% | -8.5% |
| 2019 | +1.3% | +31.2% | +23.4% |
| 2020 | +3.3% | +18.3% | +5.7% |
| 2021 | +28.1% | +28.7% | +24.6% |
| 2022 | -10.9% | -18.2% | -3.7% |
| 2023 | +2.9% | +26.2% | +12.4% |
| 2024 | +11.4% | +24.9% | +18.5% |
| 2025 | +18.3% | +17.7% | +26.2% |
| 2026 | -0.7% | +2.9% | +11.0% |

## Strict bar (test)

1 val passed & >=30 trades: False
2 Sharpe beats SPY by >=0.10: -0.45 -> False
3 2x-cost Sharpe beats SPY: 0.47 vs 0.94 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): False
5 test maxDD within 20%: -19.1% -> True
6 fills: decide at month-end close, trade next open -> True
7 older-data (train 2005..) Sharpe>0 & DD within 20%: Sharpe 0.84, DD -30.3% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +6.6% vs +15.3% -> False; 2x cost +6.2% -> False
3 maxDD <=50% test (-19.1%) and train (-30.3%): True; train CAGR beats SPY: +11.5% vs +8.4% -> True
4 fills realistic -> True
