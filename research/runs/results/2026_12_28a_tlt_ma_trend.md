# H41 TLT moving-average trend (bond time-series momentum)

Data: Yahoo daily adjusted, 2003-05-15 .. 2026-12-28 (first 200 days used as SMA warm-up). Segments: train 2003-05..2017-07, val 2017-07..2022-03, test 2022-04..2026-12.
Cash = T-bills via ^IRX/252 daily accrual. Costs 2 bps/side. Decide at close, trade next open.

## Train grid (choice = best train Sharpe)

| N | off | train ret | train CAGR | train Sharpe | train maxDD | TLT entries | val Sharpe | val ret |
|---|---|---|---|---|---|---|---|---|
| 50 | cash | +46.0% | +2.7% | 0.30 | -23.9% | 149 | 0.25 | +10.8% |
| 50 | SHY | +44.0% | +2.6% | 0.29 | -23.3% | 149 | 0.17 | +6.4% |
| 100 | cash | +74.2% | +4.0% | 0.41 | -27.6% | 85 | 0.31 | +15.1% |
| 100 | SHY | +73.3% | +4.0% | 0.41 | -26.7% | 85 | 0.24 | +10.7% |
| 200 | cash | +68.0% | +3.7% | 0.38 | -24.3% | 65 | 0.41 | +23.1% |
| 200 | SHY | +73.7% | +4.0% | 0.40 | -24.3% | 65 | 0.36 | +19.0% |

**Chosen: N = 100, off-asset = cash.**

## Segments (chosen params)

### train 2003-05-15 .. 2017-07-12

| | return | CAGR | Sharpe | max DD | trades (TLT entries) | exposure (in TLT) |
|---|---|---|---|---|---|---|
| Strategy | +74.2% | +4.0% | 0.41 | -27.6% | 85 | 61% |
| TLT buy & hold | +125.6% | +5.9% | 0.49 | -26.6% | 1 | 100% |
| SPY buy & hold (bar's benchmark) | +240.9% | +9.1% | 0.56 | -55.2% | 1 |  |

### val 2017-07-13 .. 2022-03-31

| | return | CAGR | Sharpe | max DD | trades (TLT entries) | exposure (in TLT) |
|---|---|---|---|---|---|---|
| Strategy | +15.1% | +3.0% | 0.31 | -15.7% | 31 | 57% |
| TLT buy & hold | +17.2% | +3.4% | 0.30 | -23.2% | 1 | 100% |
| SPY buy & hold (bar's benchmark) | +101.0% | +15.9% | 0.84 | -33.7% | 1 |  |

### test 2022-04-01 .. 2026-12-28

| | return | CAGR | Sharpe | max DD | trades (TLT entries) | exposure (in TLT) |
|---|---|---|---|---|---|---|
| Strategy | -20.3% | -4.7% | -0.49 | -21.4% | 44 | 38% |
| Strategy, 2x costs | -21.7% | -5.0% | -0.53 | -22.2% | 44 | 38% |
| TLT buy & hold | -27.4% | -6.6% | -0.37 | -34.7% | 1 | 100% |
| SPY buy & hold (bar's benchmark) | +74.3% | +12.5% | 0.76 | -21.3% | 1 |  |

Validation gate (ret > 0 and Sharpe > 0.5): FAIL

Test correlation of daily returns: with SPY -0.05, with TLT +0.58

Total TLT entries (all segments): 160

## Calendar-year returns

| year | strategy | TLT B&H | SPY B&H |
|---|---|---|---|
| 2003 | +1.6% | -4.9% | +18.4% |
| 2004 | +7.2% | +8.7% | +10.7% |
| 2005 | +3.4% | +8.6% | +4.8% |
| 2006 | +4.9% | +0.7% | +15.8% |
| 2007 | +7.9% | +10.3% | +5.1% |
| 2008 | +19.0% | +34.0% | -36.8% |
| 2009 | -24.2% | -21.8% | +26.4% |
| 2010 | +8.9% | +9.0% | +15.1% |
| 2011 | +31.4% | +34.0% | +1.9% |
| 2012 | -8.0% | +2.4% | +16.0% |
| 2013 | -7.1% | -13.4% | +32.3% |
| 2014 | +22.8% | +27.3% | +13.5% |
| 2015 | -12.3% | -1.8% | +1.2% |
| 2016 | +11.1% | +1.2% | +12.0% |
| 2017 | +3.0% | +9.2% | +21.7% |
| 2018 | -1.5% | -1.6% | -4.6% |
| 2019 | +12.0% | +14.1% | +31.2% |
| 2020 | +9.9% | +18.2% | +18.3% |
| 2021 | -1.5% | -4.6% | +28.7% |
| 2022 | -7.8% | -31.2% | -18.2% |
| 2023 | +4.7% | +2.8% | +26.2% |
| 2024 | -9.5% | -8.1% | +24.9% |
| 2025 | -7.5% | +4.2% | +17.7% |
| 2026 | -4.4% | -4.2% | +9.5% |

## Older-data check (unseen): VUSTX proxy, 1986 -> 2002-06

Proxy for TLT: VUSTX (Vanguard Long-Term Treasury fund) NAV close-to-close, one-day-delayed entries; off-asset T-bills (^IRX). N = 100 unchanged. Period 1986-10-13 .. 2002-06-28. This is a PROXY (mutual fund NAV, not the ETF).

| | return | CAGR | Sharpe | max DD | trades (TLT entries) | exposure (in TLT) |
|---|---|---|---|---|---|---|
| Strategy (VUSTX proxy), full | +199.7% | +7.2% | 1.02 | -12.1% | 83 | 71% |
| VUSTX buy & hold, full | +273.4% | +8.7% | 0.96 | -15.4% | 1 | 100% |
| S&P 500 price index ^GSPC (no dividends), full | +320.3% | +9.6% | 0.62 | -36.8% | 1 |  |
| Strategy, 1988-01..2002-06 | +171.3% | +7.1% | 0.99 | -12.1% | 80 | 72% |
| S&P 500 total return ^SP500TR, 1988-01..2002-06 | +449.2% | +12.5% | 0.83 | -35.7% | 1 |  |
| Strategy, 1993-02..2002-06 | +90.5% | +7.1% | 1.01 | -12.1% | 54 | 69% |
| SPY buy & hold, 1993-02..2002-06 | +164.9% | +10.9% | 0.68 | -35.6% | 1 |  |

Older-data corr with S&P 500 (^GSPC daily): +0.09
