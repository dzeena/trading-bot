# FOMC-day intraday effects (long only), 1-minute SIP bars

## Date check (SPY): 14:00-14:10 volume / 13:00-13:50 avg volume per minute

- 71 dates found; median spike 5.8x; dates without a >1.5x spike: 2020-11-05 (1.3x), 2024-07-31 (1.4x), 2026-03-18 (1.5x); missing from data: none

SPY: 2248 sessions; validation from 2023-05-12, test from 2025-02-28
QQQ: 2241 sessions; validation from 2023-05-16, test from 2025-03-03
IWM: 2235 sessions; validation from 2023-05-15, test from 2025-03-04
TLT: 2234 sessions; validation from 2023-05-15, test from 2025-03-03
GLD: 2232 sessions; validation from 2023-05-12, test from 2025-03-03

## Results (return / Sharpe / max DD)

| Idea | Symbol | Chosen | Train | Validation | Test | Test trades | Test 2x costs | B&H test | Corr SPY | Total trades |
|---|---|---|---|---|---|---|---|---|---|---|
| H19 pre-FOMC drift | SPY | (571,) | +0.0% / 0.01 / -2.1% | -0.3% / -0.27 / -0.7% (fail) | -1.5% / -1.36 / -1.7% | 15 | -2.3% / -1.89 / -2.4% | +18.7% / 0.64 / -16.4% | 0.07 | 71 |
| H19 pre-FOMC drift | QQQ | (571,) | +2.6% / 0.36 / -2.2% | -0.1% / -0.06 / -1.3% (fail) | -1.4% / -0.90 / -2.0% | 15 | -2.3% / -1.36 / -2.6% | +28.8% / 0.71 / -19.7% | 0.05 | 71 |
| H19 pre-FOMC drift | IWM | (571,) | +5.9% / 0.49 / -3.5% | -1.1% / -0.58 / -1.6% (fail) | +1.2% / 0.36 / -1.9% | 15 | +0.3% / 0.09 / -2.2% | +27.5% / 0.74 / -16.3% | 0.00 | 71 |
| H19 pre-FOMC drift | TLT | (571,) | +0.3% / 0.06 / -2.4% | +1.4% / 0.79 / -0.5% (pass) | -1.6% / -1.33 / -1.7% | 15 | -2.5% / -1.82 / -2.6% | -11.7% / -0.58 / -17.0% | 0.01 | 71 |
| H19 pre-FOMC drift | GLD | (571,) | -3.6% / -0.80 / -4.0% | -0.5% / -0.37 / -0.9% (fail) | +1.1% / 0.52 / -1.3% | 15 | +0.2% / 0.11 / -1.7% | +27.8% / 0.66 / -34.8% | -0.09 | 71 |
| H20 post-FOMC move | SPY | ('fade', 0.0025) | -0.3% / -0.03 / -2.3% | -2.2% / -0.64 / -3.1% (fail) | +0.2% / 0.13 / -0.8% | 2 | +0.1% / 0.06 / -0.8% | +18.7% / 0.64 / -16.4% | 0.03 | 15 |
| H20 post-FOMC move | QQQ | ('fade', 0.0) | +2.5% / 0.20 / -4.3% | -3.0% / -0.69 / -4.5% (fail) | +0.1% / 0.04 / -2.3% | 11 | -0.6% / -0.19 / -2.8% | +28.8% / 0.71 / -19.7% | 0.06 | 32 |
| H20 post-FOMC move | IWM | ('fade', 0.0) | +1.9% / 0.18 / -4.3% | -5.9% / -1.16 / -6.9% (fail) | -2.3% / -0.65 / -4.4% | 10 | -2.9% / -0.80 / -4.8% | +27.5% / 0.74 / -16.3% | 0.05 | 34 |
| H20 post-FOMC move | TLT | ('follow', 0.0) | +2.8% / 0.79 / -0.4% | -0.5% / -0.28 / -1.1% (fail) | -2.2% / -1.39 / -2.4% | 7 | -2.6% / -1.51 / -2.8% | -11.7% / -0.58 / -17.0% | 0.05 | 27 |
| H20 post-FOMC move | GLD | ('fade', 0.0) | +4.2% / 0.61 / -2.1% | -0.7% / -0.26 / -1.5% (fail) | -0.1% / -0.01 / -4.0% | 10 | -0.7% / -0.11 / -4.5% | +27.8% / 0.66 / -34.8% | 0.04 | 36 |

## Average return per event, all years (before costs)

- H19 pre-FOMC drift SPY (571,): 71 events, mean +0.036%, win 44%, t-stat 1.05
- H19 pre-FOMC drift SPY (720,): 71 events, mean +0.005%, win 45%, t-stat 0.26
- H19 pre-FOMC drift QQQ (571,): 71 events, mean +0.075%, win 48%, t-stat 1.45
- H19 pre-FOMC drift QQQ (720,): 71 events, mean +0.047%, win 48%, t-stat 1.45
- H19 pre-FOMC drift IWM (571,): 71 events, mean +0.144%, win 59%, t-stat 1.73
- H19 pre-FOMC drift IWM (720,): 71 events, mean +0.052%, win 58%, t-stat 1.45
- H19 pre-FOMC drift TLT (571,): 71 events, mean +0.062%, win 54%, t-stat 1.51
- H19 pre-FOMC drift TLT (720,): 71 events, mean +0.015%, win 46%, t-stat 0.68
- H19 pre-FOMC drift GLD (571,): 71 events, mean +0.018%, win 48%, t-stat 0.48
- H19 pre-FOMC drift GLD (720,): 71 events, mean +0.000%, win 49%, t-stat 0.00
- H20 post-FOMC move SPY ('follow', 0.0): 39 events, mean -0.208%, win 44%, t-stat -1.33
- H20 post-FOMC move SPY ('follow', 0.0025): 14 events, mean -0.495%, win 43%, t-stat -1.65
- H20 post-FOMC move SPY ('fade', 0.0): 32 events, mean -0.070%, win 50%, t-stat -0.43
- H20 post-FOMC move SPY ('fade', 0.0025): 15 events, mean -0.086%, win 47%, t-stat -0.28
- H20 post-FOMC move QQQ ('follow', 0.0): 39 events, mean -0.211%, win 51%, t-stat -1.09
- H20 post-FOMC move QQQ ('follow', 0.0025): 18 events, mean -0.469%, win 39%, t-stat -1.40
- H20 post-FOMC move QQQ ('fade', 0.0): 32 events, mean +0.054%, win 56%, t-stat 0.25
- H20 post-FOMC move QQQ ('fade', 0.0025): 15 events, mean +0.037%, win 47%, t-stat 0.09
- H20 post-FOMC move IWM ('follow', 0.0): 37 events, mean -0.328%, win 43%, t-stat -1.55
- H20 post-FOMC move IWM ('follow', 0.0025): 20 events, mean -0.389%, win 45%, t-stat -1.17
- H20 post-FOMC move IWM ('fade', 0.0): 34 events, mean -0.124%, win 47%, t-stat -0.61
- H20 post-FOMC move IWM ('fade', 0.0025): 18 events, mean -0.252%, win 44%, t-stat -0.80
- H20 post-FOMC move TLT ('follow', 0.0): 27 events, mean +0.064%, win 52%, t-stat 0.73
- H20 post-FOMC move TLT ('follow', 0.0025): 8 events, mean +0.244%, win 75%, t-stat 1.54
- H20 post-FOMC move TLT ('fade', 0.0): 41 events, mean +0.094%, win 56%, t-stat 1.05
- H20 post-FOMC move TLT ('fade', 0.0025): 20 events, mean +0.143%, win 60%, t-stat 0.96
- H20 post-FOMC move GLD ('follow', 0.0): 35 events, mean +0.005%, win 60%, t-stat 0.04
- H20 post-FOMC move GLD ('follow', 0.0025): 17 events, mean -0.152%, win 53%, t-stat -0.78
- H20 post-FOMC move GLD ('fade', 0.0): 36 events, mean +0.156%, win 50%, t-stat 0.98
- H20 post-FOMC move GLD ('fade', 0.0025): 15 events, mean +0.042%, win 47%, t-stat 0.14
