# Low-volatility / low-beta anomaly, long-only (S&P 100 as of 2005, reconstructed; H26 universe)

Sources: Blitz & van Vliet 2007 (JPM, SSRN 980865); Baker, Bradley & Wurgler 2011 (FAJ); Frazzini & Pedersen 2014 (JFE); Baltussen, Blitz & van Vliet 2020 (JPM, 'The Volatility Effect Revisited').

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.

Delisted during sample (sold at last close): none

Dates: train 2005-01-03..2018-03-09, val 2018-03-12..2022-08-01, test 2022-08-02..2026-12-29. Cost 0.05%/side (2x = 0.10%). Rebalance monthly: decide at month-end close, trade next open.

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| measure | N | train | val |
|---|---|---|---|
| vol63 | 5 | +153.4% | +7.3% | 0.61 | -38.1% | 251 | +56.0% | +10.7% | 0.69 | -18.3% | 91 |
| vol63 | 10 | +201.6% | +8.7% | 0.71 | -37.2% | 380 | +56.4% | +10.7% | 0.69 | -27.0% | 142 |
| vol63 | 20 | +218.1% | +9.2% | 0.72 | -37.0% | 507 | +52.3% | +10.1% | 0.63 | -29.9% | 198 |
| vol252 | 5 | +186.6% | +8.3% | 0.67 | -39.2% | 110 | +46.2% | +9.0% | 0.55 | -29.5% | 37 |
| vol252 | 10 | +230.8% | +9.5% | 0.77 | -33.3% | 139 | +53.8% | +10.3% | 0.64 | -30.4% | 45 |
| vol252 | 20 | +244.1% | +9.8% | 0.77 | -32.6% | 183 | +41.5% | +8.2% | 0.53 | -32.3% | 73 |
| beta252 | 5 | +134.9% | +6.7% | 0.54 | -33.7% | 106 | +37.0% | +7.4% | 0.48 | -29.2% | 23 |
| beta252 | 10 | +187.1% | +8.3% | 0.68 | -33.3% | 152 | +55.5% | +10.6% | 0.66 | -29.8% | 37 |
| beta252 | 20 | +205.2% | +8.8% | 0.70 | -36.5% | 195 | +51.1% | +9.9% | 0.64 | -28.5% | 55 |

## Chosen on train Sharpe: measure=vol252, N=10; validation passed: True

| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |
|---|---|---|---|---|
| train | +230.8% | +9.5% | 0.77 | -33.3% | 139 | +226.6% | +9.4% | 0.76 | -33.4% | 139 | +200.2% | +8.7% | 0.54 | -55.2% | 1 | +289.6% | +10.9% | 0.61 | -58.1% | 1 |
| val | +53.8% | +10.3% | 0.64 | -30.4% | 45 | +53.1% | +10.2% | 0.64 | -30.4% | 45 | +59.0% | +11.2% | 0.60 | -33.7% | 1 | +43.5% | +8.6% | 0.47 | -41.1% | 1 |
| test | +43.1% | +8.5% | 0.71 | -13.2% | 42 | +42.5% | +8.4% | 0.71 | -13.2% | 42 | +90.2% | +15.8% | 0.97 | -18.8% | 1 | +71.0% | +13.0% | 0.90 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.30   (train 0.82); test beta to SPY 0.23 (train 0.56)
Total trades (new name entries, all segments): 226; test entries 42
Current holdings (from last month-end): ['AEP', 'ETR', 'EXC', 'HIG', 'JNJ', 'KO', 'MCD', 'PFE', 'PG', 'SO']

## Long-short diagnostic (information only, gross): lowest-10 minus highest-10 by vol252

| segment | low-N CAGR | high-N CAGR | L-S mean %/yr | t-stat | L-S Sharpe |
|---|---|---|---|---|---|
| train | +9.6% | +10.8% | -7.8% | -0.85 | -0.23 |
| val | +10.4% | +10.9% | -6.5% | -0.40 | -0.19 |
| test | +8.6% | +10.8% | -5.8% | -0.39 | -0.19 |

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all |
|---|---|---|---|
| 2005 | +5.9% | +4.8% | +6.7% |
| 2006 | +18.3% | +15.8% | +22.3% |
| 2007 | +7.6% | +5.1% | +6.5% |
| 2008 | -17.5% | -36.8% | -34.4% |
| 2009 | +10.1% | +26.4% | +46.7% |
| 2010 | +12.3% | +15.1% | +15.6% |
| 2011 | +17.0% | +1.9% | -0.7% |
| 2012 | +7.5% | +16.0% | +16.2% |
| 2013 | +26.0% | +32.3% | +36.2% |
| 2014 | +13.0% | +13.5% | +16.2% |
| 2015 | +2.9% | +1.2% | -4.2% |
| 2016 | +13.0% | +12.0% | +19.1% |
| 2017 | +20.8% | +21.7% | +20.0% |
| 2018 | +1.5% | -4.6% | -11.0% |
| 2019 | +26.6% | +31.2% | +24.7% |
| 2020 | +3.3% | +18.3% | +7.1% |
| 2021 | +11.2% | +28.7% | +26.6% |
| 2022 | -0.9% | -18.2% | -2.5% |
| 2023 | -1.9% | +26.2% | +10.2% |
| 2024 | +13.8% | +24.9% | +14.4% |
| 2025 | +12.8% | +17.7% | +14.4% |
| 2026 | +14.4% | +9.2% | +16.8% |

## Strict bar (test)

1 val passed & >=30 trades: val ret +53.8%, Sharpe 0.64, trades 226 -> True
2 Sharpe beats SPY by >=0.10: 0.71 vs 0.97 (-0.26) -> False
3 2x-cost Sharpe beats SPY: 0.71 vs 0.97 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +43.1% vs +90.2%, DD -13.2% vs -18.8% -> False
5 test maxDD within 20%: -13.2% -> True
6 fills: decide at month-end close, trade next open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe 0.77, DD -33.3% -> False

## Higher-risk tier

1 val passed & >=30 trades: True
2 test CAGR beats SPY: +8.5% vs +15.8% -> False; 2x cost +8.4% -> False
3 maxDD <=50% test (-13.2%) and train (-33.3%): True; train CAGR beats SPY: +9.5% vs +8.7% -> True
4 fills realistic -> True

## Bias caveats

- Universe reconstructed from memory (H26); ~30 names lack Yahoo data, incl. bankrupt GM, LEH, EK, RSH. Low-vol selection rarely holds names before they fail (their vol rises first), so the missing bankruptcies flatter this rule less than loser-buying rules, but survivorship still flatters the universe.
- Train is in-sample and doubles as the older-data check; there is no unseen pre-2005 period here.
- Low-vol is partly a sector bet (utilities, staples, health care) and is rate-sensitive (e.g. 2022).

## Sensitivity (not used for selection): chosen rule + uncertain extra names ['AAPL', 'GS', 'UNH', 'TGT', 'LOW', 'QCOM', 'COP', 'OXY', 'UPS', 'LLY']

| segment | strategy | SPY |
|---|---|---|
| train | +207.6% | +8.9% | 0.73 | -34.2% | 142 | +200.2% | +8.7% | 0.54 | -55.2% | 1 |
| val | +53.8% | +10.3% | 0.64 | -30.4% | 45 | +59.0% | +11.2% | 0.60 | -33.7% | 1 |
| test | +43.1% | +8.5% | 0.71 | -13.2% | 42 | +90.2% | +15.8% | 0.97 | -18.8% | 1 |
