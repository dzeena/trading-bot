# H23 cross-sectional ETF momentum rotation (2026-12-16d)

Universe (20): XLB XLE XLF XLI XLK XLP XLU XLV XLY EFA EEM EWJ EWG EWU EWC EWA IEF TLT GLD VNQ; cash/hurdle SHY; benchmark SPY. Cost 0.02% per side.
Ticker first dates: XLB 2000-01, XLE 2000-01, XLF 2000-01, XLI 2000-01, XLK 2000-01, XLP 2000-01, XLU 2000-01, XLV 2000-01, XLY 2000-01, EFA 2001-08, EEM 2003-04, EWJ 2000-01, EWG 2000-01, EWU 2000-01, EWC 2000-01, EWA 2000-01, IEF 2002-07, TLT 2002-07, GLD 2004-11, VNQ 2004-09, SHY 2002-07, SPY 2000-01
Common data start 2004-11-18; dropped tickers (start after 2006): none
Evaluation from 2005-12-01 (first decision 2005-11-30) to 2026-12-16
Segments: train 2005-12-01..2018-07-13, val 2018-07-16..2022-09-27, test 2022-09-28..2026-12-16

## Train grid (all 12 combos)

| lookback | N | abs filter | train ret | CAGR | Sharpe | maxDD | trades |
|---|---|---|---|---|---|---|---|
| 6m | 2 | off | +228.1% | +9.9% | 0.61 | -25.8% | 142 |
| 6m | 2 | on | +204.7% | +9.2% | 0.58 | -25.0% | 144 |
| 6m | 3 | off | +201.2% | +9.1% | 0.59 | -43.5% | 172 |
| 6m | 3 | on | +198.8% | +9.1% | 0.60 | -32.5% | 175 |
| 12m | 2 | off | +83.7% | +4.9% | 0.36 | -33.3% | 109 |
| 12m | 2 | on | +83.7% | +4.9% | 0.36 | -33.3% | 109 |
| 12m | 3 | off | +176.7% | +8.4% | 0.56 | -21.9% | 121 |
| 12m | 3 | on | +149.5% | +7.5% | 0.52 | -21.9% | 125 |
| 12-1 | 2 | off | +112.9% | +6.2% | 0.41 | -33.2% | 104 |
| 12-1 | 2 | on | +97.9% | +5.6% | 0.38 | -33.2% | 107 |
| 12-1 | 3 | off | +116.8% | +6.3% | 0.43 | -30.4% | 129 |
| 12-1 | 3 | on | +94.5% | +5.4% | 0.39 | -31.8% | 135 |

## Chosen (best train Sharpe): {'lb': '6m', 'N': 2, 'absf': False}  -> validation FAIL

| segment | strat ret | CAGR | Sharpe | maxDD | trades | SPY ret | SPY CAGR | SPY Sharpe | SPY maxDD |
|---|---|---|---|---|---|---|---|---|---|
| train | +228.1% | +9.9% | 0.61 | -25.8% | 142 | +189.0% | +8.8% | 0.54 | -55.2% |
| val | -6.3% | -1.5% | 0.02 | -29.6% | 43 | +39.7% | +8.3% | 0.47 | -33.7% |
| test | +30.3% | +6.5% | 0.44 | -28.8% | 36 | +101.8% | +18.2% | 1.11 | -18.8% |

Test at doubled costs (4 bps/side): ret +29.4%, CAGR +6.3%, Sharpe 0.43, maxDD -29.0%
Total trades (new entries), all segments: 221
Test correlation of daily returns with SPY: 0.63
Full-period correlation with SPY: 0.50

## Older-data check (train period 2005-12..2018-07, incl. 2008)

Strategy: Sharpe 0.61, maxDD -25.8%, CAGR +9.9%  | SPY: Sharpe 0.54, maxDD -55.2%, CAGR +8.8%
(Note: params were chosen on this period, so it is in-sample, not unseen.)

## Calendar-year returns (chosen version, 2 bps) vs SPY

| year | strategy | SPY |
|---|---|---|
| 2005 | +7.6% | -0.2% |
| 2006 | +18.8% | +15.8% |
| 2007 | +29.9% | +5.1% |
| 2008 | +0.3% | -36.8% |
| 2009 | +19.5% | +26.4% |
| 2010 | -6.2% | +15.1% |
| 2011 | +10.8% | +1.9% |
| 2012 | -0.1% | +16.0% |
| 2013 | +28.6% | +32.3% |
| 2014 | -1.5% | +13.5% |
| 2015 | -13.6% | +1.2% |
| 2016 | +11.2% | +12.0% |
| 2017 | +18.9% | +21.7% |
| 2018 | -3.3% | -4.6% |
| 2019 | -2.0% | +31.2% |
| 2020 | +5.1% | +18.3% |
| 2021 | +14.4% | +28.7% |
| 2022 | +0.4% | -18.2% |
| 2023 | +8.2% | +26.2% |
| 2024 | +18.5% | +24.9% |
| 2025 | +11.3% | +17.7% |
| 2026 | -17.9% | +2.9% |

Current holdings (from latest completed month-end decision): XLE 50%, XLV 50%
