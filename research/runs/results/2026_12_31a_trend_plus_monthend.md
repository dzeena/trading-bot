# H50: frozen 2x S&P 200-day trend + H47 Treasury month-end overlay on cash days (pre-registered)

Data 1993-11-12..2026-12-31. Train 1993-11..2013-09, val 2013-09..2020-05, test 2020-05..2026-12.
Overlay bond: VFITX corrected total-return PROXY until 2002-07-30, IEF after (proxy used on 67 held days, IEF on 127).
Trend leg: signal at close t, held from close t+1 (one day late). Costs 5 bps/side SSO, 2 bps/side IEF.

| strategy | segment | CAGR | Sharpe | Sharpe above T-bills | max DD | worst 1-yr | trades (SSO+IEF entries) |
|---|---|---|---|---|---|---|---|
| H50 (trend + month-end IEF) | train | +13.4% | 0.63 | 0.52 | -40.7% | -31.1% | 76+76 |
| H50 (trend + month-end IEF) | val | +10.1% | 0.55 | 0.51 | -28.0% | -25.9% | 16+11 |
| H50 (trend + month-end IEF) | test | +16.2% | 0.72 | 0.61 | -42.0% | -33.8% | 18+16 |
| H50 (trend + month-end IEF) | full | +13.3% | 0.63 | 0.53 | -42.0% | -33.8% | 110+103 |
| Frozen v1 (T-bills when out) | train | +12.6% | 0.60 | 0.49 | -43.0% | -34.4% | 76 |
| Frozen v1 (T-bills when out) | val | +9.9% | 0.54 | 0.50 | -28.9% | -26.2% | 16 |
| Frozen v1 (T-bills when out) | test | +16.0% | 0.72 | 0.60 | -42.1% | -33.8% | 18 |
| Frozen v1 (T-bills when out) | full | +12.7% | 0.61 | 0.51 | -43.0% | -34.4% | 110 |
| SPY buy & hold | train | +8.7% | 0.52 | 0.38 | -55.2% | -47.4% |  |
| SPY buy & hold | val | +10.4% | 0.67 | 0.62 | -33.7% | -18.5% |  |
| SPY buy & hold | test | +16.6% | 0.99 | 0.81 | -24.5% | -19.7% |  |
| SPY buy & hold | full | +10.6% | 0.63 | 0.50 | -55.2% | -47.4% |  |

Test at 2x costs: H50 +15.8% | 0.71 | 0.59 | -42.8% | -34.6%; v1 +15.7% | 0.71 | 0.59 | -42.6% | -34.3% (CAGR | Sharpe | above T-bills | maxDD | worst 1-yr)
Test total return: H50 +170.4%, v1 +167.2%, SPY +176.8%
Test corr with SPY daily: H50 0.74, v1 0.73
Exposure: in SSO 77% of days; IEF overlay 2.3% of days (test 1.9%)

## Overlay episodes (excess of H50 over v1, sum per episode, incl. costs)

| segment | episodes | total added (sum) | mean | hit rate | best 3 share of total |
|---|---|---|---|---|---|
| train | 76 | +15.76% | +0.207% | 63% | 32% |
| val | 11 | +1.38% | +0.125% | 55% | 157% |
| test | 16 | +1.57% | +0.098% | 56% | 234% |
| full | 103 | +18.71% | +0.182% | 61% | 29% |

Test episodes: 2022-01-28 +0.21%, 2022-02-25 +1.09%, 2022-04-28 -0.70%, 2022-05-27 -0.93%, 2022-06-29 +1.54%, 2022-07-28 +0.99%, 2022-08-30 -0.49%, 2022-09-29 -0.77%, 2022-10-28 -1.02%, 2022-11-29 +0.42%, 2022-12-29 +0.02%, 2023-10-30 -0.61%, 2025-03-28 +1.05%, 2025-04-29 +0.45%, 2026-03-30 +0.84%, 2026-11-27 -0.52%

## Calendar-year returns

| year | H50 | v1 | SPY | H50 − v1 |
|---|---|---|---|---|
| 1993 | +0.8% | +0.8% | +1.2% | +0.0% |
| 1994 | -24.3% | -23.2% | +0.4% | -1.1% |
| 1995 | +77.4% | +77.4% | +38.0% | +0.0% |
| 1996 | +30.4% | +29.8% | +22.5% | +0.6% |
| 1997 | +61.0% | +61.0% | +33.5% | +0.0% |
| 1998 | +42.8% | +41.7% | +28.7% | +1.1% |
| 1999 | +13.1% | +12.1% | +20.4% | +1.0% |
| 2000 | -23.4% | -23.5% | -9.7% | +0.1% |
| 2001 | +7.5% | +3.4% | -11.8% | +4.1% |
| 2002 | -4.8% | -6.0% | -21.6% | +1.2% |
| 2003 | +60.9% | +58.3% | +28.2% | +2.5% |
| 2004 | +8.9% | +8.9% | +10.7% | +0.1% |
| 2005 | +5.0% | +5.0% | +4.8% | +0.0% |
| 2006 | +10.4% | +9.7% | +15.8% | +0.8% |
| 2007 | -18.8% | -19.7% | +5.1% | +0.9% |
| 2008 | -0.8% | -3.9% | -36.8% | +3.2% |
| 2009 | +38.9% | +39.5% | +26.4% | -0.5% |
| 2010 | -7.3% | -8.4% | +15.1% | +1.1% |
| 2011 | -10.2% | -10.7% | +1.9% | +0.6% |
| 2012 | +24.5% | +24.5% | +16.0% | +0.0% |
| 2013 | +71.2% | +71.2% | +32.3% | +0.0% |
| 2014 | +17.7% | +17.7% | +13.5% | +0.0% |
| 2015 | -18.8% | -18.9% | +1.2% | +0.1% |
| 2016 | +16.8% | +17.1% | +12.0% | -0.2% |
| 2017 | +44.7% | +44.7% | +21.7% | +0.0% |
| 2018 | -12.6% | -13.1% | -4.6% | +0.5% |
| 2019 | +27.2% | +26.4% | +31.2% | +0.8% |
| 2020 | +32.8% | +32.7% | +18.3% | +0.1% |
| 2021 | +61.3% | +61.3% | +28.7% | +0.0% |
| 2022 | -33.0% | -33.1% | -18.2% | +0.1% |
| 2023 | +18.4% | +19.2% | +26.2% | -0.8% |
| 2024 | +44.7% | +44.7% | +24.9% | +0.0% |
| 2025 | +16.0% | +14.4% | +17.7% | +1.7% |
| 2026 | -16.8% | -17.0% | +7.3% | +0.2% |

## Rule checks for H50 (test segment; older data = train 1993-11..2013, the period before validation)

Higher-risk tier:
- HR1 validation ret>0 & Sharpe>0.5 (+89.1%, 0.55) and >=30 trades (213): PASS
- HR2 test CAGR +16.2% > SPY +16.6%, and at 2x costs +15.8%: FAIL
- HR3 max DD test -42.0% and older -40.7% within 50%, older CAGR +13.4% > SPY +8.7%: PASS
- HR4 realistic fills: trend leg one day late; overlay enters/exits at closes fixed by the calendar (as H47); PASS
Strict bar:
- S1 validation + >=30 trades: PASS
- S2 Sharpe 0.72 >= SPY 0.99 + 0.10: FAIL
- S3 2x costs Sharpe 0.71 > SPY 0.99: FAIL
- S4 return +170.4% >= 80% of SPY +176.8% (96%), or DD half & Sharpe +0.20: PASS
- S5 max DD -42.0% within 20%: FAIL
- S6 realistic fills: PASS (as HR4)
- S7 older data Sharpe 0.63 > 0 and DD -40.7% within 20%: FAIL

## H50 vs frozen v1

- train: CAGR +0.80% pts/yr, Sharpe +0.028, above T-bills +0.028, max DD +2.3% pts
- val: CAGR +0.19% pts/yr, Sharpe +0.008, above T-bills +0.008, max DD +0.8% pts
- test: CAGR +0.21% pts/yr, Sharpe +0.007, above T-bills +0.007, max DD +0.1% pts
- full: CAGR +0.56% pts/yr, Sharpe +0.020, above T-bills +0.020, max DD +1.0% pts
- test overlay episodes: 16

## Notes (added after the run, not script output)

- Data ends 2026-12-31 (complete close, fetched 23:20 UTC), so December 2026 is a complete month. Stderr only had a
  Yahoo crumb rate-limit warning.
- With the window extended to 2026-12-31, the frozen v1 itself now trails SPY in the test (CAGR +16.0% vs +16.6%), i.e.
  v1 would also fail higher-risk rule HR2 on this window (its SPEC reported +16.8% vs +15.5% on data to mid-December;
  2026 is −17.0% for v1 vs +7.3% for SPY).
- The overlay was not untouched in the test: H47's parameters (IEF, K=2, last close) were chosen on 2002–2017 and H47's
  validation/test (2017–2026) cover H50's whole test period.
- Verdict: REJECTED as a v2. The overlay adds +0.21 pts/yr CAGR and +0.007 Sharpe in the test on 16 overlay episodes
  (best 3 = 234% of the net gain, i.e. the other 13 net negative), +0.56 pts/yr over the full history; it fails HR2 and
  the strict bar (Sharpe, 2x costs, drawdown, older-data drawdown).
