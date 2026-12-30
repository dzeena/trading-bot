# H47 Treasury month-end effect (Hartley & Schwarz 2019; NY Fed Liberty Street Economics, Sept 2024)

cost per side 0.0200%; hold bond close-to-close over the last K trading days of each month (exit 'last' = month's last close, 'next1' = first close of next month); else T-bills (^IRX).

Chosen on TRAIN Sharpe (>= 30 train trades): bond = IEF, K = 2, exit = last

dates: train 2002-07-30..2017-03-02, val 2017-03-03..2022-01-11, test 2022-01-12..2026-11-30

| segment | ret | CAGR | raw Sharpe | maxDD | trades | Sharpe above T-bills | exposure |
|---|---|---|---|---|---|---|---|
| train | +61.6% | +3.3% | 1.63 | -4.4% | 176 | 1.05 | 10% |
| val | +6.6% | +1.3% | 0.90 | -2.6% | 58 | 0.18 | 9% |
| test | +28.6% | +5.3% | 2.54 | -1.9% | 59 | 0.59 | 10% |

Buy & hold per segment (ret / CAGR / raw Sharpe / maxDD / Sharpe above T-bills):

| segment | SPY | TLT | IEF |
|---|---|---|---|
| train | +249.6% / +9.0% / 0.55 / -55.2% / 0.48 | +154.9% / +6.6% / 0.53 / -26.6% / 0.45 | +107.6% / +5.1% / 0.76 / -10.4% / 0.59 |
| val | +115.4% / +17.1% / 0.92 / -33.7% / 0.87 | +33.4% / +6.1% / 0.49 / -21.3% / 0.42 | +16.9% / +3.3% / 0.63 / -7.8% / 0.43 |
| test | +66.2% / +11.0% / 0.68 / -23.4% / 0.46 | -32.0% / -7.6% / -0.43 / -39.8% / -0.69 | -5.3% / -1.1% / -0.11 / -18.4% / -0.62 |

Test at 2x costs: +25.6% | +4.8% | 2.31 | -2.0% | 59 (ret | CAGR | Sharpe | maxDD | trades); above T-bills 0.36
Test corr with SPY daily returns: 0.04; with IEF: 0.27
Validation pass (ret>0 & Sharpe>0.5): True
Total trades (all segments): 293

## Calendar-year returns (strategy / SPY / bond B&H)

| year | strategy | SPY | IEF | T-bills |
|---|---|---|---|---|
| 2002 | +2.8% | -2.1% | +7.6% | +0.6% |
| 2003 | +3.5% | +28.2% | +5.3% | +1.0% |
| 2004 | +4.3% | +10.7% | +4.1% | +1.4% |
| 2005 | +4.4% | +4.8% | +2.6% | +3.2% |
| 2006 | +5.8% | +15.8% | +2.5% | +4.8% |
| 2007 | +7.8% | +5.1% | +10.4% | +4.4% |
| 2008 | +4.7% | -36.8% | +17.9% | +1.3% |
| 2009 | +2.0% | +26.4% | -6.6% | +0.1% |
| 2010 | +5.2% | +15.1% | +9.4% | +0.1% |
| 2011 | +3.8% | +1.9% | +15.6% | +0.0% |
| 2012 | +3.3% | +16.0% | +3.7% | +0.1% |
| 2013 | -0.4% | +32.3% | -6.1% | +0.0% |
| 2014 | +0.1% | +13.5% | +9.1% | +0.0% |
| 2015 | +1.5% | +1.2% | +1.5% | +0.0% |
| 2016 | +0.7% | +12.0% | +1.0% | +0.3% |
| 2017 | -0.1% | +21.7% | +2.6% | +0.9% |
| 2018 | +2.0% | -4.6% | +1.0% | +1.9% |
| 2019 | +3.4% | +31.2% | +8.0% | +2.1% |
| 2020 | +2.2% | +18.3% | +10.0% | +0.3% |
| 2021 | -1.0% | +28.7% | -3.3% | +0.0% |
| 2022 | +2.7% | -18.2% | -15.2% | +2.0% |
| 2023 | +5.8% | +26.2% | +3.6% | +5.1% |
| 2024 | +8.3% | +24.9% | -0.6% | +5.1% |
| 2025 | +5.7% | +17.7% | +8.0% | +4.1% |
| 2026 | +3.4% | +8.3% | -1.5% | +3.5% |

## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; above T-bills; val/test Sharpe for record)

| bond | K | exit | train ret | CAGR | Sharpe | maxDD | trades | train above T-bills | val Sharpe | val above T-bills | test Sharpe | test above T-bills |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IEF | 1 | last | +38.5% | +2.3% | 1.54 | -2.8% | 176 | 0.73 | 1.56 | 0.54 | 2.79 | 0.08 |
| IEF | 1 | next1 | +27.4% | +1.7% | 0.75 | -4.9% | 176 | 0.22 | 1.02 | 0.35 | 1.72 | 0.16 |
| IEF | 2 | last | +61.6% | +3.3% | 1.63 | -4.4% | 176 | 1.05 | 0.90 | 0.18 | 2.54 | 0.59 |
| IEF | 2 | next1 | +48.6% | +2.8% | 1.04 | -3.9% | 176 | 0.59 | 0.69 | 0.13 | 1.88 | 0.51 |
| IEF | 3 | last | +62.1% | +3.4% | 1.32 | -6.1% | 176 | 0.85 | 1.57 | 1.01 | 2.08 | 0.58 |
| IEF | 3 | next1 | +49.0% | +2.8% | 0.91 | -5.9% | 176 | 0.52 | 1.32 | 0.85 | 1.72 | 0.54 |
| TLT | 1 | last | +71.3% | +3.8% | 1.23 | -5.9% | 176 | 0.84 | 1.02 | 0.62 | 0.88 | -0.40 |
| TLT | 1 | next1 | +47.9% | +2.7% | 0.60 | -9.5% | 176 | 0.34 | 0.56 | 0.30 | 0.77 | 0.02 |
| TLT | 2 | last | +118.2% | +5.5% | 1.32 | -8.7% | 176 | 1.03 | 0.64 | 0.33 | 1.24 | 0.26 |
| TLT | 2 | next1 | +88.4% | +4.4% | 0.82 | -8.3% | 176 | 0.60 | 0.38 | 0.15 | 1.08 | 0.41 |
| TLT | 3 | last | +121.5% | +5.6% | 1.10 | -12.4% | 176 | 0.86 | 1.09 | 0.86 | 0.92 | 0.15 |
| TLT | 3 | next1 | +91.2% | +4.5% | 0.75 | -11.3% | 176 | 0.55 | 0.83 | 0.64 | 0.91 | 0.32 |

## Older-data check (rule 7), UNSEEN 1991-01-02..2002-06-28, PROXY fund NAVs (VFITX for IEF, VUSTX for TLT)

Proxy: Vanguard Treasury mutual-fund NAVs, close-to-close, same calendar rule; total return = raw NAV change + monthly income dividend accrued evenly over the month (these funds accrue daily). Yahoo's dividend-adjusted NAV puts the whole month's dividend on the last trading day, creating a FAKE month-end jump; it is shown only to document the bias. VFITX starts 1991-10-28. ^GSPC = S&P 500 price index (no dividends) as stock benchmark.

| | ret | CAGR | raw Sharpe | maxDD | trades | above T-bills | exposure |
|---|---|---|---|---|---|---|---|
| strategy VFITX (chosen bond) 1991-10..| +64.5% | +4.8% | 2.41 | -4.3% | 129 | 0.17 | 10% |
| strategy VFITX at 2x costs | +56.2% | +4.3% | 2.16 | -4.6% | 129 | -0.08 | |
| VFITX B&H | +114.6% | +7.4% | 1.42 | -11.4% | 1 | 0.57 | |
| S&P 500 price B&H (same dates) | +154.1% | +9.1% | 0.63 | -36.8% | 1 | 0.36 | |
| strategy on Yahoo-adjusted VFITX (BIASED, record only) | +194.3% | +10.6% | 3.80 | -3.6% | 129 | 2.17 | |
| strategy VUSTX (other bond, info) 1991-01..| +97.1% | +6.1% | 2.11 | -4.1% | 138 | 0.53 | 10% |
| strategy VUSTX at 2x costs | +86.6% | +5.6% | 1.94 | -4.5% | 138 | 0.36 | |
| VUSTX B&H | +167.5% | +8.9% | 1.05 | -14.5% | 1 | 0.53 | |
| S&P 500 price B&H (same dates) | +203.2% | +10.1% | 0.69 | -36.8% | 1 | 0.41 | |
| strategy on Yahoo-adjusted VUSTX (BIASED, record only) | +334.2% | +13.6% | 3.23 | -1.5% | 138 | 2.12 | |

Older corr with S&P 500 daily returns (chosen bond): 0.02

## Event study: 2-day bond return over the held window (one per month) vs all other 2-day rolling windows

t = (held mean - other mean) / sqrt(var_held/n_held + var_other*len/n_other) (other windows overlap, so their variance is inflated by the window length).

| bond (data) | segment | months | mean held window | mean other windows | held hit rate | t |
|---|---|---|---|---|---|---|
| IEF | train | 175 | +0.221% | +0.032% | 68% | 4.26 |
| IEF | val | 58 | +0.070% | +0.024% | 55% | 0.76 |
| IEF | test | 59 | +0.171% | -0.015% | 63% | 2.25 |
| VFITX (older proxy) | 1991-2002 | 129 | +0.102% | +0.055% | 57% | 0.85 |
| VFITX Yahoo-adjusted (BIASED) | 1991-2002 | 129 | +0.554% | +0.032% | 88% | 9.47 |
| TLT | train | 175 | +0.396% | +0.041% | 65% | 3.88 |
| TLT | val | 58 | +0.143% | +0.050% | 53% | 0.64 |
| TLT | test | 59 | +0.156% | -0.064% | 56% | 1.41 |
| VUSTX (older proxy) | 1991-2002 | 138 | +0.200% | +0.064% | 59% | 1.85 |
| VUSTX Yahoo-adjusted (BIASED) | 1991-2002 | 138 | +0.776% | +0.035% | 86% | 9.13 |

## Event study, every grid cell (t, train / val / test / older proxy)

| bond | K | exit | train | val | test | older |
|---|---|---|---|---|---|---|
| IEF | 1 | last | 3.73 | 2.04 | 1.27 | 1.20 |
| IEF | 1 | next1 | 1.02 | 1.09 | 1.00 | 0.48 |
| IEF | 2 | last | 4.26 | 0.76 | 2.25 | 0.85 |
| IEF | 2 | next1 | 1.99 | 0.46 | 1.87 | 0.54 |
| IEF | 3 | last | 3.13 | 2.33 | 2.34 | 1.21 |
| IEF | 3 | next1 | 1.52 | 1.82 | 1.84 | 0.82 |
| TLT | 1 | last | 3.64 | 1.58 | -0.19 | 1.75 |
| TLT | 1 | next1 | 1.21 | 0.67 | 0.56 | 0.48 |
| TLT | 2 | last | 3.88 | 0.64 | 1.41 | 1.85 |
| TLT | 2 | next1 | 1.92 | 0.17 | 1.66 | 1.01 |
| TLT | 3 | last | 3.08 | 1.86 | 1.24 | 2.12 |
| TLT | 3 | next1 | 1.61 | 1.27 | 1.40 | 1.28 |

## Bar checks (test segment, benchmark SPY)

- strategy Sharpe 2.54 (above T-bills 0.59) vs SPY 0.68; 2x costs 2.31
- return +28.6% vs SPY +66.2% (43% of SPY); maxDD -1.9% vs SPY -23.4%
- CAGR +5.3% vs SPY +11.0%; 2x costs CAGR +4.8%
- older (VFITX): Sharpe 2.41, maxDD -4.3%, CAGR +4.8% vs S&P price CAGR +9.1%
