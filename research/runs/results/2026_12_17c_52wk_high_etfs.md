# H28 52-week-high effect across 20 ETFs (2026-12-17c)

Universe (20): XLB XLE XLF XLI XLK XLP XLU XLV XLY EFA EEM EWJ EWG EWU EWC EWA IEF TLT GLD VNQ; cash slot SHY; benchmark SPY. Cost 0.02% per side. Nearness = close / 252-day max close; threshold 0.95.
Ticker first dates: XLB 2000-01, XLE 2000-01, XLF 2000-01, XLI 2000-01, XLK 2000-01, XLP 2000-01, XLU 2000-01, XLV 2000-01, XLY 2000-01, EFA 2001-08, EEM 2003-04, EWJ 2000-01, EWG 2000-01, EWU 2000-01, EWC 2000-01, EWA 2000-01, IEF 2002-07, TLT 2002-07, GLD 2004-11, VNQ 2004-09, SHY 2002-07, SPY 2000-01
Common data start 2004-11-18
Evaluation from 2005-12-01 (first decision 2005-11-30) to 2026-12-17
Segments: train 2005-12-01..2018-07-16, val 2018-07-17..2022-09-28, test 2022-09-29..2026-12-17

## Train grid (all 8 combos)

| rebalance | N | >=0.95 filter | train ret | CAGR | Sharpe | maxDD | trades |
|---|---|---|---|---|---|---|---|
| monthly | 2 | off | +188.0% | +8.8% | 0.73 | -20.8% | 208 |
| monthly | 2 | on | +143.3% | +7.3% | 0.64 | -23.7% | 213 |
| monthly | 3 | off | +206.4% | +9.3% | 0.82 | -18.6% | 275 |
| monthly | 3 | on | +153.2% | +7.7% | 0.71 | -19.5% | 281 |
| weekly | 2 | off | +129.6% | +6.8% | 0.60 | -19.5% | 688 |
| weekly | 2 | on | +119.9% | +6.5% | 0.58 | -17.5% | 699 |
| weekly | 3 | off | +163.2% | +8.0% | 0.73 | -14.9% | 882 |
| weekly | 3 | on | +137.5% | +7.1% | 0.69 | -16.2% | 897 |

## Chosen (best train Sharpe): {'freq': 'monthly', 'N': 3, 'thr': False}  -> validation FAIL

| segment | strat ret | CAGR | Sharpe | maxDD | trades | SPY ret | SPY CAGR | SPY Sharpe | SPY maxDD |
|---|---|---|---|---|---|---|---|---|---|
| train | +206.4% | +9.3% | 0.82 | -18.6% | 275 | +188.7% | +8.8% | 0.53 | -55.2% |
| val | +26.1% | +5.7% | 0.46 | -24.2% | 88 | +42.6% | +8.8% | 0.50 | -33.7% |
| test | +61.4% | +12.1% | 0.90 | -15.4% | 109 | +104.4% | +18.5% | 1.13 | -18.8% |

### Equal-weight all 20 (monthly rebalance, same costs)

| segment | ret | CAGR | Sharpe | maxDD |
|---|---|---|---|---|
| train | +167.7% | +8.1% | 0.54 | -47.7% |
| val | +22.0% | +4.8% | 0.36 | -31.3% |
| test | +75.5% | +14.3% | 1.14 | -11.5% |

Test at doubled costs (4 bps/side): ret +59.0%, CAGR +11.7%, Sharpe 0.88, maxDD -15.6%
Total trades (new entries), all segments: 472
Test correlation of daily returns with SPY: 0.67
Full-period correlation with SPY: 0.47

## Test segment, all 8 combos (info only; choice was made on train)

| rebalance | N | filter | test ret | CAGR | Sharpe | maxDD |
|---|---|---|---|---|---|---|
| monthly | 2 | off | +26.5% | +5.7% | 0.46 | -22.1% |
| monthly | 2 | on | +16.5% | +3.7% | 0.33 | -22.1% |
| monthly | 3 | off | +61.4% | +12.1% | 0.90 | -15.4% |
| monthly | 3 | on | +46.2% | +9.5% | 0.79 | -15.4% |
| weekly | 2 | off | +13.5% | +3.1% | 0.28 | -16.1% |
| weekly | 2 | on | +3.9% | +0.9% | 0.14 | -19.2% |
| weekly | 3 | off | +36.1% | +7.6% | 0.63 | -16.9% |
| weekly | 3 | on | +16.7% | +3.7% | 0.37 | -18.0% |

## Older-data check (train period 2005-12..2018-07, incl. 2008)

Strategy: Sharpe 0.82, maxDD -18.6%, CAGR +9.3%  | SPY: Sharpe 0.53, maxDD -55.2%, CAGR +8.8%
(Note: params were chosen on this period, so it is in-sample, not unseen. ETF data before 2004-11 is not available for the full universe.)

## Calendar-year returns (chosen version, 2 bps) vs SPY and equal-weight

| year | strategy | SPY | EW20 |
|---|---|---|---|
| 2005 | -1.7% | -0.2% | +2.4% |
| 2006 | +19.6% | +15.8% | +19.6% |
| 2007 | +14.3% | +5.1% | +13.2% |
| 2008 | -2.2% | -36.8% | -29.2% |
| 2009 | +7.4% | +26.4% | +29.0% |
| 2010 | +14.2% | +15.1% | +16.4% |
| 2011 | +18.5% | +1.9% | +0.6% |
| 2012 | +7.5% | +16.0% | +14.8% |
| 2013 | +24.3% | +32.3% | +15.6% |
| 2014 | +7.4% | +13.5% | +7.1% |
| 2015 | -5.8% | +1.2% | -3.3% |
| 2016 | +1.4% | +12.0% | +10.5% |
| 2017 | +18.0% | +21.7% | +18.7% |
| 2018 | -10.5% | -4.6% | -8.4% |
| 2019 | +11.7% | +31.2% | +23.7% |
| 2020 | +29.3% | +18.3% | +11.3% |
| 2021 | +22.9% | +28.7% | +17.7% |
| 2022 | -16.9% | -18.2% | -10.7% |
| 2023 | +0.8% | +26.2% | +13.8% |
| 2024 | +17.8% | +24.9% | +10.8% |
| 2025 | +20.6% | +17.7% | +20.5% |
| 2026 | +6.9% | +6.3% | +6.6% |

Current holdings (from latest completed decision): XLP 33%, XLV 33%, XLY 33%
