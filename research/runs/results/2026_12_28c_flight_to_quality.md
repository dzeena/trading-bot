# H43 Flight to quality: Treasuries after a stock-stress day (Connolly, Stivers & Sun 2005; Baele, Bekaert & Inghelbrecht 2010)

cost per side 0.0200%; signal at close t: ^VIX day change >= +v% (SPY-drop OR variant for info only); buy bond at open t+1, hold H days (new signal restarts clock), exit at open; cash = T-bills (^IRX).

Chosen on TRAIN Sharpe (>= 30 train trades): bond = IEF, VIX jump >= 15%, H = 3 days

dates: train 2002-07-30..2017-03-17, val 2017-03-20..2022-02-02, test 2022-02-03..2026-12-28

| segment | strat ret | CAGR | Sharpe | maxDD | trades | exposure |
|---|---|---|---|---|---|---|
| train | +7.1% | +0.5% | 0.23 | -13.0% | 87 | 8% |
| val | +2.5% | +0.5% | 0.18 | -9.0% | 51 | 15% |
| test | +20.1% | +3.8% | 1.39 | -2.8% | 42 | 11% |

Buy & hold per segment (ret / CAGR / Sharpe / maxDD):

| segment | SPY | TLT | IEF |
|---|---|---|---|
| train | +249.3% / +8.9% / 0.54 / -55.2% | +154.1% / +6.6% / 0.53 / -26.6% | +108.2% / +5.1% / 0.76 / -10.4% |
| val | +109.9% / +16.4% / 0.89 / -33.7% | +32.8% / +6.0% / 0.48 / -21.3% | +16.3% / +3.1% / 0.61 / -8.1% |
| test | +72.6% / +11.8% / 0.72 / -22.1% | -32.5% / -7.7% / -0.44 / -38.7% | -5.3% / -1.1% / -0.11 / -18.3% |

Test at 2x costs: +18.1% | +3.5% | 1.26 | -3.0% | 42  (ret | CAGR | Sharpe | maxDD | trades)
Test corr with SPY daily returns: -0.06
Test corr with IEF daily returns: 0.34
Validation pass (ret>0 & Sharpe>0.5): False
Total trades (all segments): 180

Sharpe in EXCESS of T-bills (cash earns ^IRX, so raw Sharpe of a mostly-cash rule is inflated): train -0.32 (SPY 0.48), val -0.17 (SPY 0.83), test -0.09 (SPY 0.49)

## Information only: same 8 combos with the OR SPY <= -2% condition (not used for selection)

| bond | v | H | train Sharpe | train trades | val ret | val Sharpe | test ret | test CAGR | test Sharpe | test maxDD |
|---|---|---|---|---|---|---|---|---|---|---|
| TLT | 15% | 3 | 0.01 | 139 | +2.8% | 0.11 | +2.3% | +0.5% | 0.10 | -14.7% |
| TLT | 15% | 5 | 0.15 | 115 | +0.2% | 0.06 | -6.6% | -1.4% | -0.13 | -25.3% |
| TLT | 25% | 3 | -0.00 | 105 | +10.3% | 0.27 | +2.8% | +0.6% | 0.13 | -12.0% |
| TLT | 25% | 5 | 0.30 | 86 | +11.3% | 0.29 | -8.1% | -1.7% | -0.22 | -23.2% |
| IEF | 15% | 3 | 0.14 | 139 | +4.9% | 0.31 | +16.3% | +3.1% | 0.92 | -5.2% |
| IEF | 15% | 5 | 0.33 | 115 | +4.4% | 0.26 | +15.4% | +3.0% | 0.74 | -8.0% |
| IEF | 25% | 3 | 0.20 | 105 | +8.7% | 0.59 | +15.4% | +3.0% | 1.05 | -4.5% |
| IEF | 25% | 5 | 0.52 | 86 | +9.0% | 0.57 | +11.7% | +2.3% | 0.68 | -7.2% |

## Older-data check (rule 7), UNSEEN 1990-01-02..2002-07-29, PROXY fund NAVs, entry at next close

Proxy for IEF: VFITX (from 1991-10-28); ^GSPC = S&P 500 price index (no dividends) as stock benchmark.

| | ret | CAGR | Sharpe | maxDD | trades | exposure |
|---|---|---|---|---|---|---|
| strategy (VIX only, chosen) | +70.1% | +5.1% | 4.27 | -1.1% | 34 | 4% |
| variant OR S&P <= -2% (info) | +71.4% | +5.1% | 2.70 | -1.2% | 76 | 10% |
| strategy at 2x costs | +67.8% | +4.9% | 4.17 | -1.2% | 34 | |
| S&P 500 price B&H | +130.8% | +8.1% | 0.56 | -47.8% | 1 | |
| VFITX B&H | +118.6% | +7.5% | 1.35 | -11.3% | 1 | |

Older corr with S&P 500 daily returns: -0.04
Older Sharpe in EXCESS of T-bills: strategy 0.53, S&P price 0.29, VFITX 0.56

## Event study (IEF, VIX >= +15%, H = 3): bond H-day return after signals minus unconditional

Main data: open(t+1) -> open(t+1+H). Older: proxy NAV close(t+1) -> close(t+1+H). Overlapping windows, so t-stats are optimistic.

| segment | signals | mean after signal | mean all days | hit rate | t (diff) |
|---|---|---|---|---|---|
| train | 108 | -0.08% | +0.06% | 48% | -1.66 |
| val | 66 | -0.05% | +0.03% | 45% | -0.87 |
| test | 48 | -0.03% | -0.01% | 54% | -0.14 |
| older 1990-2002 (VFITX) | 36 | +0.30% | +0.09% | 64% | 1.92 |

Event study for every grid cell (t-stat of diff, train / val / test / older):

| bond | v | H | train | val | test | older |
|---|---|---|---|---|---|---|
| TLT | 15% | 3 | -2.01 | -1.49 | -0.51 | 1.71 |
| TLT | 15% | 5 | -2.61 | -0.55 | -0.28 | 1.37 |
| TLT | 25% | 3 | -1.00 | -1.06 | -1.59 | 0.67 |
| TLT | 25% | 5 | -0.30 | 0.36 | -1.52 | 0.57 |
| IEF | 15% | 3 | -1.66 | -0.87 | -0.14 | 1.92 |
| IEF | 15% | 5 | -1.96 | -0.11 | 0.16 | 1.51 |
| IEF | 25% | 3 | -0.10 | -0.43 | -1.70 | 1.02 |
| IEF | 25% | 5 | 0.45 | 0.66 | -1.61 | 0.08 |

## Full train grid (train ret | CAGR | Sharpe | maxDD | trades; val Sharpe; test Sharpe for record only)

| bond | v | H | train ret | train CAGR | train Sharpe | train maxDD | train trades | val Sharpe | test Sharpe |
|---|---|---|---|---|---|---|---|---|---|
| TLT | 15% | 3 | -5.4% | -0.4% | -0.07 | -26.7% | 87 | -0.14 | 0.53 |
| TLT | 15% | 5 | -10.5% | -0.8% | -0.11 | -25.6% | 77 | 0.15 | 0.43 |
| TLT | 25% | 3 | +14.1% | +0.9% | 0.36 | -6.4% | 25 | 0.05 | 0.85 |
| TLT | 25% | 5 | +24.4% | +1.5% | 0.49 | -7.8% | 24 | 0.36 | 0.59 |
| IEF | 15% | 3 | +7.1% | +0.5% | 0.23 | -13.0% | 87 | 0.18 | 1.39 |
| IEF | 15% | 5 | +7.0% | +0.5% | 0.19 | -12.0% | 77 | 0.28 | 1.33 |
| IEF | 25% | 3 | +19.9% | +1.3% | 1.07 | -2.4% | 25 | 0.56 | 2.68 |
| IEF | 25% | 5 | +24.8% | +1.5% | 1.07 | -2.7% | 24 | 0.61 | 1.97 |

## Calendar-year returns

| year | strat | SPY | IEF |
|---|---|---|---|
| 2002 | +0.5% | -2.1% | +7.6% |
| 2003 | +1.0% | +28.2% | +5.3% |
| 2004 | +1.3% | +10.7% | +4.1% |
| 2005 | +2.4% | +4.8% | +2.6% |
| 2006 | +3.1% | +15.8% | +2.5% |
| 2007 | +4.8% | +5.1% | +10.4% |
| 2008 | -5.7% | -36.8% | +17.9% |
| 2009 | -4.7% | +26.4% | -6.6% |
| 2010 | +1.5% | +15.1% | +9.4% |
| 2011 | -1.9% | +1.9% | +15.6% |
| 2012 | -0.3% | +16.0% | +3.7% |
| 2013 | +0.5% | +32.3% | -6.1% |
| 2014 | +2.4% | +13.5% | +9.1% |
| 2015 | +1.8% | +1.2% | +1.5% |
| 2016 | +0.7% | +12.0% | +1.0% |
| 2017 | -0.2% | +21.7% | +2.6% |
| 2018 | +2.6% | -4.6% | +1.0% |
| 2019 | +5.3% | +31.2% | +8.0% |
| 2020 | -1.3% | +18.3% | +10.0% |
| 2021 | -3.2% | +28.7% | -3.3% |
| 2022 | +0.9% | -18.2% | -15.2% |
| 2023 | +6.6% | +26.2% | +3.6% |
| 2024 | +2.0% | +24.9% | -0.6% |
| 2025 | +4.3% | +17.7% | +8.0% |
| 2026 | +4.6% | +9.5% | -1.8% |

Notes: the 1990-2002 check is truly unseen but uses mutual-fund NAV proxies with a one-day-late close entry, so it is approximate. The train segment is in-sample.
