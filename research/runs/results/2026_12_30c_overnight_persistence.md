# H49 Overnight-return persistence, long-only top-N monthly (S&P 100 as of 2005, reconstructed; H26 universe)

Source: Lou, Polk & Skouras (2019), 'A tug of war: Overnight versus intraday expected returns', J. Financial Economics 134(1), 192-213.

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.

Delisted during sample (sold at last close): none

Dates: train 2005-01-03..2018-03-09, val 2018-03-12..2022-08-02, test 2022-08-03..2026-12-30. Cost 0.05%/side (2x = 0.10%). Decide at month-end close, trade next open.

## Data check: adjusted vs raw open

- Ex-dividend days found: 5874. Adjusted-minus-raw overnight return on those days: median +0.641%, |99th pct| 2.173%, max 70.222% (should be about the dividend yield -> adjusted opens are consistent with adjusted closes, no spurious gaps).
- Non-ex-dividend days: |adj - raw| 99th pct 0.0001%, max 0.000%.
- Days with |adjusted overnight| > 20% (or open <= 0) excluded from scores, plus spin-off repair days: 88: MRK 2004-09-30, AIG 2008-09-15, AIG 2008-09-16, MS 2008-09-16, AIG 2008-09-17, MS 2008-09-17, AIG 2008-09-19, BAC 2008-09-19, C 2008-09-19, MS 2008-09-19, AIG 2008-09-30, MS 2008-10-10, AIG 2008-10-13, F 2008-10-13, MS 2008-10-13, F 2008-10-14, HAL 2008-10-20, AIG 2008-10-28, AIG 2008-11-10, UIS 2008-11-21, C 2008-11-24, F 2008-11-24, HIG 2008-12-05, F 2008-12-12, C 2009-01-28, ALL 2009-01-29, ROK 2009-02-02, HIG 2009-02-06, C 2009-02-23, HIG 2009-02-23, AIG 2009-02-26, BAC 2009-02-27, C 2009-02-27, AIG 2009-03-02, AIG 2009-03-16, AIG 2009-03-19, C 2009-03-23, HIG 2009-04-08, WFC 2009-04-09, UIS 2009-04-17 ...
- Share of name-days with raw overnight exactly 0 (open == previous close; a sign of stale/filled opens), by year: 2003: 15.6%, 2004: 11.4%, 2005: 10.6%, 2006: 9.7%, 2007: 5.8%, 2008: 2.3%, 2009: 2.3%, 2010: 2.5%, 2011: 1.9%, 2012: 2.8%, 2013: 3.0%, 2014: 3.2%, 2015: 3.3%, 2016: 4.2%, 2017: 5.6%, 2018: 3.1%, 2019: 2.8%, 2020: 1.8%, 2021: 2.5%, 2022: 1.8%, 2023: 2.4%, 2024: 3.1%, 2025: 3.0%, 2026: 2.1%

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| L | N | SPY filter | train | val |
|---|---|---|---|---|
| 6 | 5 | off | +589.8% | +15.8% | 0.59 | -75.0% | 241 | +38.1% | +7.6% | 0.39 | -41.2% | 82 |
| 6 | 5 | on | +375.0% | +12.6% | 0.65 | -39.6% | 229 | +15.7% | +3.4% | 0.26 | -35.1% | 81 |
| 6 | 10 | off | +532.6% | +15.0% | 0.63 | -68.4% | 417 | +34.2% | +6.9% | 0.38 | -38.4% | 169 |
| 6 | 10 | on | +385.6% | +12.7% | 0.76 | -39.2% | 391 | +20.1% | +4.3% | 0.30 | -30.6% | 158 |
| 12 | 5 | off | +1061.2% | +20.5% | 0.71 | -71.4% | 158 | +91.6% | +16.0% | 0.63 | -33.6% | 57 |
| 12 | 5 | on | +643.5% | +16.5% | 0.79 | -52.4% | 162 | +56.5% | +10.7% | 0.54 | -35.5% | 63 |
| 12 | 10 | off | +530.6% | +15.0% | 0.63 | -69.3% | 276 | +71.7% | +13.1% | 0.58 | -32.0% | 101 |
| 12 | 10 | on | +379.5% | +12.6% | 0.74 | -43.0% | 275 | +34.1% | +6.9% | 0.42 | -31.4% | 115 |

## Chosen on train Sharpe: L=12 months, N=5, SPY filter=on; validation passed: True

| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |
|---|---|---|---|---|
| train | +643.5% | +16.5% | 0.79 | -52.4% | 162 | +617.1% | +16.1% | 0.78 | -52.7% | 162 | +200.2% | +8.7% | 0.54 | -55.2% | 1 | +289.6% | +10.9% | 0.61 | -58.1% | 1 |
| val | +56.5% | +10.7% | 0.54 | -35.5% | 63 | +53.8% | +10.3% | 0.52 | -36.0% | 63 | +58.0% | +11.0% | 0.59 | -33.7% | 1 | +42.1% | +8.3% | 0.46 | -41.1% | 1 |
| test | -11.6% | -2.8% | -0.03 | -40.6% | 79 | -13.3% | -3.2% | -0.05 | -41.1% | 79 | +89.7% | +15.7% | 0.97 | -18.8% | 1 | +71.0% | +13.0% | 0.90 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.51   (train 0.48); test beta 0.65
Total trades (new name entries, all segments): 304; test entries 79
Test months in SHY: 9 of 53
Current holdings (from last month-end): ['ATI', 'BKR', 'INTC', 'RTX', 'TXN']

## Intraday mirror (information only): rank by summed intraday (open-to-close) log return

| L | N | SPY filter | train | val | test |
|---|---|---|---|---|---|
| 6 | 5 | off | +169.9% | +7.8% | 0.46 | -56.1% | 352 | +26.0% | +5.4% | 0.33 | -46.6% | 126 | +94.1% | +16.3% | 0.81 | -35.7% | 96 |
| 6 | 5 | on | +207.2% | +8.9% | 0.58 | -29.9% | 309 | +23.5% | +4.9% | 0.35 | -28.1% | 119 | +51.1% | +9.8% | 0.58 | -35.7% | 99 |
| 6 | 10 | off | +157.2% | +7.4% | 0.47 | -57.8% | 556 | +40.8% | +8.1% | 0.44 | -41.8% | 189 | +82.5% | +14.7% | 0.87 | -21.5% | 174 |
| 6 | 10 | on | +233.3% | +9.6% | 0.68 | -25.0% | 500 | +31.9% | +6.5% | 0.47 | -27.1% | 189 | +47.4% | +9.2% | 0.65 | -21.5% | 177 |
| 12 | 5 | off | +210.7% | +9.0% | 0.52 | -52.8% | 234 | -1.2% | -0.3% | 0.12 | -39.2% | 101 | +55.6% | +10.6% | 0.58 | -32.7% | 73 |
| 12 | 5 | on | +217.2% | +9.2% | 0.61 | -31.4% | 211 | -14.9% | -3.6% | -0.12 | -28.7% | 103 | +12.2% | +2.7% | 0.23 | -32.7% | 81 |
| 12 | 10 | off | +276.7% | +10.6% | 0.62 | -42.1% | 384 | +19.7% | +4.2% | 0.29 | -37.9% | 138 | +127.1% | +20.5% | 1.14 | -13.9% | 114 |
| 12 | 10 | on | +249.4% | +10.0% | 0.71 | -32.2% | 374 | +1.3% | +0.3% | 0.10 | -18.7% | 148 | +50.2% | +9.7% | 0.68 | -12.2% | 142 |

## Long-short diagnostic (information only, gross, no filter): top-5 minus bottom-5 by 12-month overnight score, monthly

| segment | top-N CAGR | bottom-N CAGR | L-S mean %/month | months | t-stat |
|---|---|---|---|---|---|
| train | +20.7% | +10.2% | +1.19% | 159 | 1.55 |
| val | +16.3% | -1.3% | +1.37% | 54 | 1.30 |
| test | +0.8% | +17.6% | -1.30% | 53 | -1.23 |
| all | +15.6% | +9.2% | +0.74% | 264 | 1.33 |

## Overlap with plain 12-1 momentum (month-ends 2005..)

- Mean Spearman rank correlation of the 12-month overnight score with 12-1 momentum: 0.27 (median 0.28, 10th-90th pct -0.08..0.59, 264 months)
- Mean share of the top-5 names that are also in the 12-1 momentum top-5: 24% (random would be about 7%)
- Daily-return correlation of the chosen rule with H26 12-1 momentum (same N, filter): all 0.72, test 0.70

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all |
|---|---|---|---|
| 2005 | +37.2% | +4.8% | +6.7% |
| 2006 | +29.6% | +15.8% | +22.3% |
| 2007 | +9.1% | +5.1% | +6.5% |
| 2008 | +6.5% | -36.8% | -34.4% |
| 2009 | +91.5% | +26.4% | +46.7% |
| 2010 | +10.2% | +15.1% | +15.6% |
| 2011 | -33.7% | +1.9% | -0.7% |
| 2012 | +4.5% | +16.0% | +16.2% |
| 2013 | +52.3% | +32.3% | +36.2% |
| 2014 | +0.1% | +13.5% | +16.2% |
| 2015 | -2.1% | +1.2% | -4.2% |
| 2016 | +17.8% | +12.0% | +19.1% |
| 2017 | +29.2% | +21.7% | +20.0% |
| 2018 | -9.6% | -4.6% | -11.0% |
| 2019 | -11.4% | +31.2% | +24.7% |
| 2020 | +54.9% | +18.3% | +7.1% |
| 2021 | +39.7% | +28.7% | +26.6% |
| 2022 | -9.1% | -18.2% | -2.5% |
| 2023 | +8.6% | +26.2% | +10.2% |
| 2024 | +11.5% | +24.9% | +14.4% |
| 2025 | -7.9% | +17.7% | +14.4% |
| 2026 | -14.6% | +8.2% | +15.6% |

## Strict bar (test)

1 val passed & >=30 trades: val ret +56.5%, Sharpe 0.54, trades 304 -> True
2 Sharpe beats SPY by >=0.10: -0.03 vs 0.97 (-0.99) -> False
3 2x-cost Sharpe beats SPY: -0.05 vs 0.97 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): -11.6% vs +89.7%, DD -40.6% vs -18.8% -> False
5 test maxDD within 20%: -40.6% -> False
6 fills: decide at month-end close, trade next open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe 0.79, DD -52.4% -> False

## Higher-risk tier

1 val passed & >=30 trades: True
2 test CAGR beats SPY: -2.8% vs +15.7% -> False; 2x cost -3.2% -> False
3 maxDD <=50% test (-40.6%) and train (-52.4%): False; train CAGR beats SPY: +16.5% vs +8.7% -> True
4 fills realistic -> True

## Bias caveats

- Universe reconstructed from memory (H26, 101 names for 100 slots); ~30 names lack Yahoo data, incl. bankrupt GM, LEH, EK, RSH (survivorship flatters the universe and the EW benchmark).
- Train is in-sample and doubles as the older-data check; there is no unseen pre-2005 period here.
- Yahoo daily opens are consolidated opening prints, not primary-auction prices; older opens can be stale (see the zero-overnight share above). Lou-Polk-Skouras use CRSP opens from 1993 for all US stocks; the effect is strongest in small/illiquid names, and this is a ~70-name mega-cap universe.
- The overnight score shares the past-return component with momentum (see overlap section); any edge may be momentum in disguise, and cross-sectional momentum is an exhausted family here.

## Sensitivity (not used for selection): chosen rule + uncertain extra names ['AAPL', 'GS', 'UNH', 'TGT', 'LOW', 'QCOM', 'COP', 'OXY', 'UPS', 'LLY']

| segment | strategy | SPY |
|---|---|---|
| train | +952.0% | +19.6% | 0.91 | -49.7% | 159 | +200.2% | +8.7% | 0.54 | -55.2% | 1 |
| val | +44.2% | +8.7% | 0.45 | -38.5% | 61 | +58.0% | +11.0% | 0.59 | -33.7% | 1 |
| test | -11.9% | -2.8% | -0.03 | -40.9% | 81 | +89.7% | +15.7% | 0.97 | -18.8% | 1 |
