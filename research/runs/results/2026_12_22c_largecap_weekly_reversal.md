# H31 Large-cap weekly short-term reversal (S&P 100 as of 2005, reconstructed; H26 universe)

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.

Delisted during sample (sold at last close): none

Dates: train 2005-01-03..2018-03-06, val 2018-03-07..2022-07-27, test 2022-07-28..2026-12-22. Cost 0.05%/side (2x = 0.10%).

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| K | lookback | SPY>200d filter | train | val |
|---|---|---|---|---|
| 5 | 1w | off | +244.5% | +9.9% | 0.45 | -77.1% | 3059 | +40.1% | +8.0% | 0.40 | -72.2% | 1011 |
| 5 | 1w | on | +114.7% | +6.0% | 0.42 | -43.3% | 2472 | +57.3% | +10.9% | 0.57 | -37.8% | 815 |
| 5 | 1w-skip1 | off | +183.7% | +8.2% | 0.40 | -81.5% | 3041 | +30.7% | +6.3% | 0.35 | -71.7% | 1017 |
| 5 | 1w-skip1 | on | +98.8% | +5.4% | 0.38 | -43.2% | 2459 | +68.0% | +12.5% | 0.66 | -33.6% | 817 |
| 10 | 1w | off | +207.3% | +8.9% | 0.44 | -75.0% | 5687 | +39.2% | +7.8% | 0.40 | -64.9% | 1877 |
| 10 | 1w | on | +109.8% | +5.8% | 0.44 | -39.7% | 4611 | +47.8% | +9.3% | 0.57 | -33.7% | 1514 |
| 10 | 1w-skip1 | off | +265.6% | +10.4% | 0.49 | -71.8% | 5711 | +58.8% | +11.1% | 0.49 | -60.5% | 1903 |
| 10 | 1w-skip1 | on | +126.5% | +6.4% | 0.49 | -36.8% | 4619 | +59.1% | +11.2% | 0.67 | -29.6% | 1529 |

## Chosen on train Sharpe: K=10, lookback=1w-skip1, filter=off; validation passed: False

| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |
|---|---|---|---|---|
| train | +265.6% | +10.4% | 0.49 | -71.8% | 5711 | +105.5% | +5.6% | 0.33 | -73.4% | 5711 | +193.7% | +8.5% | 0.53 | -55.2% | 1 | +283.6% | +10.8% | 0.61 | -58.1% | 1 |
| val | +58.8% | +11.1% | 0.49 | -60.5% | 1903 | +31.0% | +6.4% | 0.35 | -62.9% | 1903 | +58.7% | +11.1% | 0.60 | -33.7% | 1 | +43.6% | +8.6% | 0.47 | -41.1% | 1 |
| test | +40.0% | +8.0% | 0.46 | -25.5% | 1893 | +15.7% | +3.4% | 0.26 | -26.6% | 1893 | +92.8% | +16.1% | 0.99 | -18.8% | 1 | +70.3% | +12.9% | 0.90 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.69   (train 0.84)
Total trades (new name entries, all segments): 9507
Test weeks in SHY: 0 of 230
Latest book (entered 2026-12-21): ['BMY', 'BBWI', 'CPB', 'PFE', 'WY', 'BA', 'HD', 'RTX', 'GE', 'GD']

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all |
|---|---|---|---|
| 2005 | +19.9% | +4.8% | +6.7% |
| 2006 | +24.4% | +15.8% | +22.3% |
| 2007 | +16.3% | +5.1% | +6.5% |
| 2008 | -45.0% | -36.8% | -34.4% |
| 2009 | +66.0% | +26.4% | +46.7% |
| 2010 | +34.2% | +15.1% | +15.6% |
| 2011 | -9.7% | +1.9% | -0.7% |
| 2012 | +1.7% | +16.0% | +16.2% |
| 2013 | +34.7% | +32.3% | +36.2% |
| 2014 | +17.7% | +13.5% | +16.2% |
| 2015 | -2.9% | +1.2% | -4.2% |
| 2016 | +13.3% | +12.0% | +19.1% |
| 2017 | +9.8% | +21.7% | +20.0% |
| 2018 | -14.3% | -4.6% | -11.0% |
| 2019 | +17.4% | +31.2% | +24.7% |
| 2020 | +8.6% | +18.3% | +7.1% |
| 2021 | +34.9% | +28.7% | +26.6% |
| 2022 | +1.6% | -18.2% | -2.5% |
| 2023 | +17.4% | +26.2% | +10.2% |
| 2024 | +22.7% | +24.9% | +14.4% |
| 2025 | -1.4% | +17.7% | +14.4% |
| 2026 | +2.4% | +8.0% | +14.6% |

## Strict bar (test)

1 val passed & >=30 trades: val ret +58.8%, Sharpe 0.49, trades 9507 -> False
2 Sharpe beats SPY by >=0.10: 0.46 vs 0.99 (-0.53) -> False
3 2x-cost Sharpe beats SPY: 0.26 vs 0.99 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +40.0% vs +92.8%, DD -25.5% vs -18.8% -> False
5 test maxDD within 20%: -25.5% -> False
6 fills: decide at week's last close, trade next open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe 0.49, DD -71.8% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +8.0% vs +16.1% -> False; 2x cost +3.4% -> False
3 maxDD <=50% test (-25.5%) and train (-71.8%): False; train CAGR beats SPY: +10.4% vs +8.5% -> True
4 fills realistic -> True

## Bankruptcy stress (not used for selection)

Crude adjustment: one extra -1/K (= -10%) portfolio hit on each missing bankruptcy date {'LEH': '2008-09-15', 'GM': '2009-06-01', 'EK': '2012-01-19', 'RSH': '2015-02-05'} (assumes the loser-buyer held each name into its wipe-out; plausible for LEH/GM, which were repeatedly among the weekly worst before failing).

| segment | strategy (5 bps) | stressed | SPY |
|---|---|---|---|
| train | +265.6% | +10.4% | 0.49 | -71.8% | 5711 | +139.8% | +6.9% | 0.37 | -74.6% | 5711 | +193.7% | +8.5% | 0.53 | -55.2% | 1 |
| val | +58.8% | +11.1% | 0.49 | -60.5% | 1903 | +58.8% | +11.1% | 0.49 | -60.5% | 1903 | +58.7% | +11.1% | 0.60 | -33.7% | 1 |
| test | +40.0% | +8.0% | 0.46 | -25.5% | 1893 | +40.0% | +8.0% | 0.46 | -25.5% | 1893 | +92.8% | +16.1% | 0.99 | -18.8% | 1 |

## Sensitivity (not used for selection): chosen rule + uncertain extra names ['AAPL', 'GS', 'UNH', 'TGT', 'LOW', 'QCOM', 'COP', 'OXY', 'UPS', 'LLY']

| segment | strategy | SPY |
|---|---|---|
| train | +232.3% | +9.6% | 0.46 | -74.7% | 5822 | +193.7% | +8.5% | 0.53 | -55.2% | 1 |
| val | +68.9% | +12.7% | 0.53 | -59.2% | 1934 | +58.7% | +11.1% | 0.60 | -33.7% | 1 |
| test | +35.9% | +7.2% | 0.43 | -25.7% | 1927 | +92.8% | +16.1% | 0.99 | -18.8% | 1 |
