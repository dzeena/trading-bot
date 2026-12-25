# H38 — Oil predicts stocks with a lag (Driesprong, Jacobsen & Maat 2008)

Data: Yahoo daily, 2000-08-23 -> 2026-12-24 (6624 SPY days). train 2000-08-23–2016-06-10, val 2016-06-13–2021-09-15, test 2021-09-16–2026-12-24

CL=F data quality: first 2000-08-23; NaN closes on SPY days after start: 15 (forward-filled); non-positive prices: 2020-04-20 -37.63. Continuous front-month series is not roll-adjusted (roll gaps add noise to the window return). Signal uses the sign of the price difference (valid through the negative print); regression drops windows containing a price <= 0.

Costs 2 bps/side; H = 5; cash earns 0%; IEF variant in cash before IEF exists (2002-07). Decide at close, trade at next open.

## Train grid (chosen on train Sharpe)

| W | L | off | train ret | CAGR | Sharpe | maxDD | SPY entries | exposure |
|---|---|---|---|---|---|---|---|---|
| 5 | 0 | cash | +96.0% | +4.4% | 0.33 | -51.6% | 198 | 76% |
| 5 | 0 | IEF | +120.5% | +5.1% | 0.37 | -51.5% | 198 | 76% |
| 5 | 5 | cash | +43.0% | +2.3% | 0.22 | -52.5% | 198 | 76% |
| 5 | 5 | IEF | +59.0% | +3.0% | 0.25 | -52.6% | 198 | 76% |
| 20 | 0 | cash | +89.0% | +4.1% | 0.32 | -47.8% | 92 | 60% |
| 20 | 0 | IEF | +152.3% | +6.0% | 0.42 | -47.3% | 92 | 60% |
| 20 | 5 | cash | +77.6% | +3.7% | 0.30 | -49.5% | 92 | 60% |
| 20 | 5 | IEF | +156.8% | +6.2% | 0.44 | -50.3% | 92 | 60% |

**Chosen: W=20, L=5, off=IEF**

## Results (ret | CAGR | Sharpe | maxDD | trades)

| segment | strategy | exposure | SPY buy & hold |
|---|---|---|---|
| train | +156.8% | +6.2% | 0.44 | -50.3% | 92 | 60% | +87.4% | +4.1% | 0.30 | -55.2% | 1 |
| val | +51.4% | +8.2% | 0.57 | -33.7% | 26 | 53% | +135.2% | +17.7% | 0.98 | -33.7% | 1 |
| test | +16.4% | +2.9% | 0.27 | -26.6% | 29 | 65% | +77.9% | +11.6% | 0.71 | -24.5% | 1 |
| test, 2x costs | +13.7% | +2.5% | 0.24 | -26.8% | 29 | | |

Total SPY entries (all segments): 147

Validation gate (ret > 0 and Sharpe > 0.5): **PASS**

Test correlation of daily returns with SPY: 0.82

## Robustness: USO instead of CL=F (same params; USO from 2006-04, earlier days = no signal)

| segment | strategy | exposure |
|---|---|---|
| train (from 2006-06-09) | +141.9% | +9.2% | 0.57 | -49.0% | 51 | 64% |
| val (from 2016-06-13) | +53.7% | +8.5% | 0.59 | -33.7% | 25 | 54% |
| test (from 2021-09-16) | +17.9% | +3.2% | 0.28 | -22.2% | 28 | 62% |

## Same rule on EFA instead of SPY (information only; EFA from 2001-08, cash before)

| segment | strategy | exposure | EFA buy & hold |
|---|---|---|---|
| train | +191.0% | +7.6% | 0.48 | -56.7% | 83 | 59% | +112.7% | +5.3% | 0.34 | -61.0% | 1 |
| val | +23.3% | +4.1% | 0.34 | -33.7% | 26 | 53% | +67.3% | +10.3% | 0.64 | -34.2% | 1 |
| test | +16.0% | +2.9% | 0.27 | -28.6% | 29 | 65% | +45.1% | +7.3% | 0.51 | -29.3% | 1 |

## Calendar-year returns (chosen rule vs SPY)

| year | strategy | SPY |
|---|---|---|
| 2000 | -6.5% | -12.5% |
| 2001 | -9.1% | -11.8% |
| 2002 | -0.6% | -21.6% |
| 2003 | +17.6% | +28.2% |
| 2004 | -0.6% | +10.7% |
| 2005 | +8.2% | +4.8% |
| 2006 | +14.0% | +15.8% |
| 2007 | +17.0% | +5.1% |
| 2008 | -20.5% | -36.8% |
| 2009 | +9.2% | +26.4% |
| 2010 | +15.8% | +15.1% |
| 2011 | +31.5% | +1.9% |
| 2012 | -2.2% | +16.0% |
| 2013 | +18.1% | +32.3% |
| 2014 | +10.7% | +13.5% |
| 2015 | +1.3% | +1.2% |
| 2016 | +14.7% | +12.0% |
| 2017 | +9.8% | +21.7% |
| 2018 | -4.0% | -4.6% |
| 2019 | +23.8% | +31.2% |
| 2020 | -0.0% | +18.3% |
| 2021 | +5.2% | +28.7% |
| 2022 | -21.6% | -18.2% |
| 2023 | +21.0% | +26.2% |
| 2024 | +17.1% | +24.9% |
| 2025 | +8.1% | +17.7% |
| 2026 | -1.9% | +9.8% |

## Predictive regression: SPY return close(t)->close(t+5) on oil return over W days ending L days before t

Slope per 1.0 (100%) oil return. NW = Newey-West (4 lags) on overlapping daily obs; NO = OLS on non-overlapping obs (every 5th day).

| oil | W | L | segment | n | slope | t NW | n NO | slope NO | t NO |
|---|---|---|---|---|---|---|---|---|---|
| CL=F | 5 | 0 | train | 3969 | -0.0175 | -1.11 | 794 | -0.0060 | -0.36 |
| CL=F | 5 | 0 | val | 1319 | +0.0188 | +0.63 | 264 | +0.0414 | +1.90 |
| CL=F | 5 | 0 | test | 1320 | -0.0681 | -4.11 | 264 | -0.0551 | -2.37 |
| CL=F | 5 | 5 | train | 3964 | -0.0101 | -0.67 | 793 | +0.0019 | +0.11 |
| CL=F | 5 | 5 | val | 1319 | +0.0162 | +0.78 | 264 | +0.0218 | +0.99 |
| CL=F | 5 | 5 | test | 1320 | +0.0179 | +0.90 | 264 | +0.0033 | +0.14 |
| CL=F | 20 | 0 | train | 3954 | -0.0015 | -0.17 | 791 | +0.0024 | +0.27 |
| CL=F | 20 | 0 | val | 1304 | +0.0066 | +0.56 | 261 | +0.0059 | +0.66 |
| CL=F | 20 | 0 | test | 1320 | -0.0166 | -1.46 | 264 | -0.0172 | -1.35 |
| CL=F | 20 | 5 | train | 3949 | +0.0028 | +0.33 | 790 | -0.0026 | -0.30 |
| CL=F | 20 | 5 | val | 1304 | -0.0028 | -0.25 | 261 | -0.0123 | -1.35 |
| CL=F | 20 | 5 | test | 1320 | +0.0086 | +0.72 | 264 | +0.0070 | +0.55 |
| USO | 5 | 0 | train | 2556 | -0.0204 | -0.83 | 512 | -0.0476 | -1.83 |
| USO | 5 | 0 | val | 1325 | +0.0078 | +0.20 | 265 | +0.0313 | +1.33 |
| USO | 5 | 0 | test | 1320 | -0.0700 | -3.82 | 264 | -0.0561 | -2.21 |
| USO | 5 | 5 | train | 2551 | -0.0036 | -0.15 | 511 | +0.0028 | +0.11 |
| USO | 5 | 5 | val | 1325 | +0.0082 | +0.34 | 265 | -0.0003 | -0.01 |
| USO | 5 | 5 | test | 1320 | +0.0124 | +0.57 | 264 | -0.0009 | -0.04 |
| USO | 20 | 0 | train | 2541 | +0.0017 | +0.14 | 509 | -0.0019 | -0.15 |
| USO | 20 | 0 | val | 1325 | -0.0066 | -0.38 | 265 | -0.0064 | -0.55 |
| USO | 20 | 0 | test | 1320 | -0.0154 | -1.28 | 264 | -0.0169 | -1.26 |
| USO | 20 | 5 | train | 2536 | +0.0120 | +0.99 | 508 | +0.0180 | +1.42 |
| USO | 20 | 5 | val | 1325 | -0.0168 | -1.19 | 265 | -0.0253 | -2.18 |
| USO | 20 | 5 | test | 1320 | +0.0076 | +0.60 | 264 | +0.0074 | +0.55 |
