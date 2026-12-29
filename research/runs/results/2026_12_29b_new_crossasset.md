# H-29b Month-end FX hedge-rebalancing flows (Melvin & Prins 2015, J. Financial Markets 22)

cost per side 0.0500% (thinner ETFs: 5 bps). Signal at close L-K: D = S&P 500 MTD - avg(DAX, FTSE, Nikkei) local MTD; D > thr -> FXE, D < -thr -> UUP; buy at open L-K+1; exit at open of the last day L ("open") or its close ("close"); cash earns T-bills (^IRX).

Chosen on TRAIN Sharpe (>= 30 train trades): K = 2, thr = 0%, exit = open

dates: train 2007-03-01..2019-01-18, val 2019-01-22..2023-01-05, test 2023-01-06..2026-12-29

| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure | Sharpe above T-bills | SPY above T-bills |
|---|---|---|---|---|---|---|---|---|
| train | -1.2% | -0.1% | -0.04 | -9.7% | 141 | 5% | -0.40 | 0.44 |
| val | -2.6% | -0.7% | -0.49 | -4.2% | 48 | 5% | -1.29 | 0.54 |
| test | +12.9% | +3.1% | 2.59 | -0.8% | 47 | 5% | -1.18 | 0.95 |

Buy & hold per segment (ret / CAGR / Sharpe / maxDD):

| segment | SPY | UUP | FXE |
|---|---|---|---|
| train | +142.6% / +7.7% / 0.48 / -55.2% | +5.1% / +0.4% / 0.09 / -22.2% | -12.2% / -1.1% / -0.06 / -35.4% |
| val | +52.2% / +11.2% / 0.58 / -33.7% | +13.8% / +3.3% / 0.48 / -14.2% | -10.5% / -2.8% / -0.34 / -23.5% |
| test | +104.1% / +19.7% / 1.24 / -18.8% | +21.7% / +5.1% / 0.77 / -10.1% | +6.8% / +1.7% / 0.27 / -11.0% |

Test at 2x costs: +7.7% | +1.9% | 1.50 | -1.0% | 47  (ret | CAGR | Sharpe | maxDD | trades); above T-bills -2.06
Test corr with SPY daily returns: -0.01
Validation pass (ret>0 & Sharpe>0.5): False
Total trades (all segments): 236; FXE signals 130, UUP signals 106

## Event study: dollar move in the window vs the signal (chosen K / exit)

Window return of UUP (open L-K+1 -> exit). Prediction: negative after D > 0, positive after D < 0. 'signed' = UUP window return x (-sign D), i.e. the trade's gross return proxy. One window per month, so t-stats are honest (no overlap).

| segment | months | mean UUP if D>0 | mean UUP if D<0 | signed mean | hit rate | t (signed) | corr(D, UUP win) |
|---|---|---|---|---|---|---|---|
| train | 141 | -0.06% | -0.05% | +0.006% | 51% | 0.11 | -0.04 |
| val | 48 | +0.01% | -0.07% | -0.038% | 44% | -0.80 | 0.07 |
| test | 47 | +0.03% | +0.09% | +0.018% | 55% | 0.40 | -0.00 |
| older 1990-2007 (DXY close L-K+1 -> close L) | 205 | +0.04% | -0.09% | -0.064% | 47% | -1.82 | 0.03 |

## Older-data check (rule 7), UNSEEN 1990-01-02..2007-02-28, PROXY DX-Y.NYB, entry one day late

| | ret | CAGR | Sharpe | maxDD | trades | exposure | Sharpe above T-bills |
|---|---|---|---|---|---|---|---|
| strategy (chosen) | +41.8% | +2.0% | 1.12 | -4.2% | 205 | 5% | -1.18 |
| strategy at 2x costs | +15.6% | +0.8% | 0.45 | -7.0% | 205 | | -1.76 |
| S&P 500 price B&H | +291.1% | +8.1% | 0.58 | -49.1% | 1 | | 0.31 |
| DXY B&H | -11.4% | -0.7% | -0.04 | -33.4% | 1 | | |

Older corr with S&P 500 daily returns: -0.02

## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val ret / Sharpe; test Sharpe for record only)

| K | thr | exit | train ret | train CAGR | train Sharpe | train maxDD | train trades | val ret | val Sharpe | test Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0% | open | -1.2% | -0.1% | -0.04 | -9.7% | 141 | -2.6% | -0.49 | 2.59 |
| 2 | 0% | close | -8.1% | -0.7% | -0.29 | -13.3% | 141 | -7.5% | -1.08 | 2.24 |
| 2 | 1% | open | -1.8% | -0.2% | -0.09 | -8.7% | 96 | +1.1% | 0.26 | 3.99 |
| 2 | 1% | close | -8.7% | -0.8% | -0.38 | -13.5% | 96 | -2.0% | -0.33 | 3.25 |
| 3 | 0% | open | -10.5% | -0.9% | -0.31 | -17.2% | 141 | -0.1% | 0.00 | 2.41 |
| 3 | 0% | close | -20.2% | -1.9% | -0.60 | -24.4% | 141 | -5.6% | -0.57 | 2.29 |
| 3 | 1% | open | -10.8% | -1.0% | -0.40 | -19.5% | 100 | -0.5% | -0.06 | 2.56 |
| 3 | 1% | close | -15.8% | -1.4% | -0.56 | -22.6% | 100 | -4.9% | -0.56 | 2.55 |
| 5 | 0% | open | -2.7% | -0.2% | -0.04 | -21.4% | 141 | -0.2% | -0.00 | 2.12 |
| 5 | 0% | close | -9.6% | -0.8% | -0.19 | -25.7% | 141 | -3.7% | -0.28 | 2.17 |
| 5 | 1% | open | -6.6% | -0.6% | -0.18 | -19.5% | 85 | +5.1% | 0.53 | 2.16 |
| 5 | 1% | close | -11.5% | -1.0% | -0.31 | -22.7% | 85 | +1.8% | 0.18 | 2.03 |

## Calendar-year returns

| year | strat | SPY | UUP |
|---|---|---|---|
| 2007 | +2.9% | +6.0% | -4.3% |
| 2008 | +3.4% | -36.8% | +4.9% |
| 2009 | -3.3% | +26.4% | -6.5% |
| 2010 | -0.0% | +15.1% | -1.6% |
| 2011 | +1.8% | +1.9% | -1.1% |
| 2012 | -3.6% | +16.0% | -2.9% |
| 2013 | -2.4% | +32.3% | -1.3% |
| 2014 | +0.3% | +13.5% | +11.4% |
| 2015 | -0.3% | +1.2% | +7.0% |
| 2016 | -2.2% | +12.0% | +3.2% |
| 2017 | +0.2% | +21.7% | -9.1% |
| 2018 | +2.3% | -4.6% | +7.0% |
| 2019 | +0.7% | +31.2% | +4.1% |
| 2020 | -1.6% | +18.3% | -6.7% |
| 2021 | -0.7% | +28.7% | +5.7% |
| 2022 | -0.9% | -18.2% | +9.5% |
| 2023 | +2.2% | +26.2% | +3.6% |
| 2024 | +4.6% | +24.9% | +13.5% |
| 2025 | +3.5% | +17.7% | -5.0% |
| 2026 | +2.1% | +9.2% | +10.7% |

Notes: cash earns T-bills, so raw Sharpe of this mostly-cash rule is inflated; the 'above T-bills' column is the honest one. The 1990-2007 check is unseen but uses the dollar index (close only, no interest carry, one-day-late entry), so it is approximate. The train segment is in-sample.
