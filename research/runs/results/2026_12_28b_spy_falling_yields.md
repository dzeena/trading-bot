# H42 — S&P 500 with a falling-yields filter (2026-12-28b)

Source: Quantified Strategies, *What Happens to an S&P 500 Strategy When Bond Yields Fall?* (https://youtu.be/Prbu37wpVnA). Only title/description available; standard version tested.

Data: SPY 1993-01-29 → 2026-12-28 (Yahoo adjusted); ^TNX/^IRX closes ffilled to SPY dates. IEF from 2002-07-30; before that the IEF variant holds CASH (T-bills via ^IRX). Cost 2 bps/side on every weight change (cash leg charged as if trading a T-bill ETF). Decide at close, trade at next open.

Segments: train 1993-01-29→2013-05-30, val 2013-05-31→2020-03-11, test 2020-03-12→2026-12-28

## Train grid (choose on train Sharpe)

| rule | off | train ret | CAGR | Sharpe | maxDD | switches | SPY entries | exposure |
|---|---|---|---|---|---|---|---|---|
| sma N=20 | CASH | +134.4% | +4.3% | 0.35 | -42.3% | 587 | 293 | 54% |
| sma N=20 | IEF | +196.3% | +5.5% | 0.42 | -41.3% | 587 | 293 | 54% |
| sma N=50 | CASH | +253.1% | +6.4% | 0.47 | -43.4% | 357 | 178 | 55% |
| sma N=50 | IEF | +356.2% | +7.8% | 0.54 | -41.7% | 357 | 178 | 55% |
| sma N=200 | CASH | +239.7% | +6.2% | 0.45 | -52.2% | 155 | 77 | 56% |
| sma N=200 | IEF | +352.6% | +7.7% | 0.53 | -49.0% | 155 | 77 | 56% |
| chg N=20 | CASH | +234.8% | +6.1% | 0.47 | -38.7% | 467 | 233 | 55% |
| chg N=20 | IEF | +291.2% | +6.9% | 0.51 | -36.4% | 467 | 233 | 55% |
| chg N=50 | CASH | +250.5% | +6.4% | 0.47 | -43.1% | 315 | 157 | 54% |
| chg N=50 | IEF | +355.4% | +7.7% | 0.54 | -39.1% | 315 | 157 | 54% |

**Chosen on train:** TNX < SMA N=50, off-asset IEF

## Results (chosen rule)

| segment | series | return | CAGR | Sharpe | maxDD | switches | SPY entries | exposure |
|---|---|---|---|---|---|---|---|---|
| train | strategy | +356.2% | +7.8% | 0.54 | -41.7% | 357 | 178 | 55% |
| train | SPY B&H | +448.6% | +8.7% | 0.53 | -55.2% | 1 | 1 | 100% |
| val | strategy | +86.0% | +9.6% | 0.81 | -18.9% | 127 | 64 | 54% |
| val | SPY B&H | +89.1% | +9.9% | 0.74 | -19.3% | 1 | 1 | 100% |
| test | strategy | +58.4% | +7.0% | 0.51 | -20.4% | 111 | 55 | 39% |
| test | SPY B&H | +197.0% | +17.4% | 0.92 | -24.5% | 1 | 1 | 100% |

Test with 2x costs (4 bps/side): return +51.5%, CAGR +6.3%, Sharpe 0.47, maxDD -20.7%

Test correlation of daily returns with SPY: 0.73

Validation gate (ret > 0 and Sharpe > 0.5): PASS
Total SPY entries (round trips) all segments: 297; total position switches: 595

## Older-data check (proxy): ^GSPC price index + ^TNX, 1962-01-02 → 1992-12-31

Close-to-close, one-day-late entry, off-asset = cash earning ^IRX (IEF did not exist), 2 bps/side x2 legs per switch. ^GSPC has NO dividends, which flatters the strategy vs B&H (cash leg earns interest, B&H gets no dividends); a rough sensitivity adds 3.5%/yr dividends on stock days.

| series | return | CAGR | Sharpe | maxDD | SPY entries | exposure |
|---|---|---|---|---|---|---|
| strategy (price only) | +1145.7% | +8.5% | 0.93 | -22.6% | 174 | 45% |
| ^GSPC B&H (price only) | +514.0% | +6.0% | 0.49 | -48.2% | 1 | 100% |
| strategy (+3.5% div approx) | +1928.4% | +10.2% | 1.10 | -21.6% | - | - |
| ^GSPC B&H (+3.5% div approx) | +1713.9% | +9.8% | 0.73 | -45.0% | - | - |

## Calendar-year returns (chosen rule vs SPY)

| year | strategy | SPY | segment |
|---|---|---|---|
| 1993 | +1.6% | +8.7% | train |
| 1994 | +2.2% | +0.4% | train |
| 1995 | +35.0% | +38.0% | train |
| 1996 | +20.3% | +22.5% | train |
| 1997 | +23.1% | +33.5% | train |
| 1998 | +16.2% | +28.7% | train |
| 1999 | +10.4% | +20.4% | train |
| 2000 | +3.9% | -9.7% | train |
| 2001 | -14.1% | -11.8% | train |
| 2002 | -11.7% | -21.6% | train |
| 2003 | +32.9% | +28.2% | train |
| 2004 | +6.8% | +10.7% | train |
| 2005 | +10.7% | +4.8% | train |
| 2006 | +5.8% | +15.8% | train |
| 2007 | +1.0% | +5.1% | train |
| 2008 | -21.2% | -36.8% | train |
| 2009 | +14.7% | +26.4% | train |
| 2010 | +5.1% | +15.1% | train |
| 2011 | +2.8% | +1.9% | train |
| 2012 | +23.3% | +16.0% | train |
| 2013 | +6.5% | +32.3% | train |
| 2014 | +28.1% | +13.5% | val |
| 2015 | +6.2% | +1.2% | val |
| 2016 | +8.0% | +12.0% | val |
| 2017 | +18.9% | +21.7% | val |
| 2018 | +1.6% | -4.6% | val |
| 2019 | +21.5% | +31.2% | val |
| 2020 | +1.2% | +18.3% | val |
| 2021 | +4.4% | +28.7% | test |
| 2022 | -3.4% | -18.2% | test |
| 2023 | +19.0% | +26.2% | test |
| 2024 | +9.7% | +24.9% | test |
| 2025 | +6.6% | +17.7% | test |
| 2026 | -2.9% | +9.5% | test |

## Diagnostic: average next-20-day SPY return (open t+1 → open t+21) by filter state at close t

Newey-West t-stats (lag 19, overlapping windows). 'diff t' = on minus off.

| segment | filter ON mean | t | n | filter OFF mean | t | n | diff | diff t |
|---|---|---|---|---|---|---|---|---|
| train | +0.87% | 2.69 | 2825 | +0.64% | 2.32 | 2247 | +0.22% | 0.60 |
| val | +1.05% | 1.88 | 929 | +0.41% | 1.20 | 778 | +0.64% | 1.01 |
| test | +1.98% | 3.40 | 657 | +1.14% | 2.70 | 1030 | +0.85% | 1.31 |
