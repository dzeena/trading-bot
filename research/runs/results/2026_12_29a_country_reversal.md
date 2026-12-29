# H44 Country long-horizon mean reversion (Balvers-Wu-Gilliland 2000)

Data 1996-03-18 .. 2026-12-28. Cost 0.05% per side on turnover.
First Yahoo date per ETF: EWA 1996-03-18, EWC 1996-03-18, EWD 1996-03-18, EWG 1996-03-18, EWH 1996-03-18, EWI 1996-03-18, EWJ 1996-03-18, EWL 1996-03-18, EWN 1996-03-18, EWP 1996-03-18, EWQ 1996-03-18, EWS 1996-03-18, EWU 1996-03-18, EWW 1996-03-18, EWK 1996-03-18, EWO 1996-03-18, EWM 1996-03-18, EWZ 2000-07-14
EWZ starts 2000-07-14 (not after 2000, so kept; eligible only once it has L years of history). None dropped. EFA (benchmark) starts 2001-08-27.

Segments: train 2002-01-02..2016-12-22, val 2016-12-23..2021-12-21, test 2021-12-22..2026-12-28

## Train grid (choose on train Sharpe)

| L | N | rebalance | train ret | CAGR | Sharpe | maxDD | trades | val Sharpe |
|---|---|---|---|---|---|---|---|---|
| 3 | 3 | annual | +62.1% | +3.3% | 0.25 | -61.9% | 21 | 0.56 |
| 3 | 3 | semi | +52.5% | +2.9% | 0.24 | -63.0% | 30 | 0.63 |
| 3 | 5 | annual | +88.0% | +4.3% | 0.30 | -61.2% | 26 | 0.52 |
| 3 | 5 | semi | +96.3% | +4.6% | 0.31 | -63.9% | 39 | 0.63 |
| 5 | 3 | annual | +232.6% | +8.4% | 0.45 | -57.3% | 20 | 0.37 |
| 5 | 3 | semi | +152.8% | +6.4% | 0.38 | -59.9% | 26 | 0.43 |
| 5 | 5 | annual | +177.6% | +7.1% | 0.41 | -59.9% | 31 | 0.37 |
| 5 | 5 | semi | +173.1% | +6.9% | 0.40 | -60.0% | 36 | 0.41 |

**Chosen on train Sharpe: L=5y, N=3, annual rebalance.** (val Sharpe column shown for information only; not used for selection.)

## Segments (chosen params)

| segment | strategy (ret / CAGR / Sharpe / maxDD / trades) | SPY B&H | EFA B&H | EW countries |
|---|---|---|---|---|
| train | +232.6% / +8.4% / 0.45 / -57.3% / 20 | +164.8% / +6.7% / 0.43 / -55.2% | +112.9% / +5.2% / 0.34 / -61.0% | +194.8% / +7.5% / 0.43 / -61.9% |
| val | +32.1% / +5.7% / 0.37 / -43.2% / 4 | +124.5% / +17.6% / 0.95 / -33.7% | +55.3% / +9.2% / 0.59 / -34.2% | +48.9% / +8.3% / 0.52 / -39.2% |
| test | +83.1% / +12.9% / 0.81 / -22.6% / 6 | +70.5% / +11.3% / 0.70 / -24.5% | +50.0% / +8.5% / 0.57 / -28.7% | +59.6% / +9.8% / 0.65 / -25.8% |
| full 2002+ | +704.3% / +8.7% / 0.49 / -57.3% / 30 | +913.4% / +9.7% / 0.58 / -55.2% | +395.8% / +6.6% / 0.41 / -61.0% | +600.5% / +8.1% / 0.48 / -61.9% |

Validation (ret > 0 and Sharpe > 0.5): FAIL
Total trades (new positions) 2002+: 30

Test with 2x costs (10 bps/side): +82.7% | 0.81 | -22.6% | 6  (CAGR +12.8%)
Test daily-return correlation with SPY: 0.62 (with EFA: 0.75)

## Holdings at each rebalance (chosen params)

- 2001-12-31: EWJ EWM EWS
- 2002-12-31: EWG EWN EWS
- 2003-12-31: EWG EWK EWN
- 2004-12-31: EWG EWJ EWN
- 2005-12-30: EWG EWN EWQ
- 2006-12-29: EWJ EWN EWU
- 2007-12-31: EWJ EWL EWU
- 2008-12-31: EWI EWK EWU
- 2009-12-31: EWI EWJ EWK
- 2010-12-31: EWI EWJ EWK
- 2011-12-30: EWI EWK EWO
- 2012-12-31: EWI EWO EWP
- 2013-12-31: EWI EWJ EWP
- 2014-12-31: EWI EWO EWZ
- 2015-12-31: EWC EWO EWZ
- 2016-12-30: EWM EWW EWZ
- 2017-12-29: EWM EWW EWZ
- 2018-12-31: EWM EWP EWW
- 2019-12-31: EWM EWP EWW
- 2020-12-31: EWP EWU EWW
- 2021-12-31: EWM EWP EWZ
- 2022-12-30: EWG EWM EWP
- 2023-12-29: EWH EWM EWS
- 2024-12-31: EWH EWM EWZ
- 2025-12-31: EWH EWM EWZ

## Calendar-year returns (2002+)

| year | strategy | SPY | EFA | EW countries |
|---|---|---|---|---|
| 2002 | -7.7% | -21.6% | -15.4% | -13.7% |
| 2003 | +44.7% | +28.2% | +40.3% | +49.6% |
| 2004 | +25.3% | +10.7% | +19.0% | +28.4% |
| 2005 | +15.7% | +4.8% | +13.3% | +15.7% |
| 2006 | +33.0% | +15.8% | +25.8% | +33.8% |
| 2007 | +7.2% | +5.1% | +10.0% | +19.4% |
| 2008 | -33.6% | -36.8% | -41.0% | -45.1% |
| 2009 | +34.3% | +26.4% | +27.0% | +46.4% |
| 2010 | +1.8% | +15.1% | +8.2% | +12.9% |
| 2011 | -18.1% | +1.9% | -12.2% | -15.3% |
| 2012 | +26.9% | +16.0% | +18.8% | +21.0% |
| 2013 | +20.4% | +32.3% | +21.4% | +15.0% |
| 2014 | -8.0% | +13.5% | -6.2% | -7.0% |
| 2015 | -10.7% | +1.2% | -1.0% | -7.1% |
| 2016 | +32.3% | +12.0% | +1.4% | +5.4% |
| 2017 | +21.1% | +21.7% | +25.1% | +26.8% |
| 2018 | -7.8% | -4.6% | -13.8% | -13.8% |
| 2019 | +8.8% | +31.2% | +22.0% | +20.5% |
| 2020 | -1.3% | +18.3% | +7.6% | +3.2% |
| 2021 | +11.4% | +28.7% | +11.4% | +11.3% |
| 2022 | +1.4% | -18.2% | -14.4% | -11.6% |
| 2023 | +13.7% | +26.2% | +18.4% | +17.7% |
| 2024 | +14.7% | +24.9% | +3.5% | +1.7% |
| 2025 | +33.6% | +17.7% | +31.5% | +39.3% |
| 2026 | +0.1% | +9.5% | +6.7% | +5.5% |

Years strategy beat SPY: 12/25; beat EW countries: 9/25

## Bar checks (test vs SPY)

- strict1 validation passed & >=30 trades: FAIL
- strict2 Sharpe >= SPY+0.10: PASS
- strict3 2x-cost Sharpe > SPY: PASS
- strict4 ret>=80% SPY or (DD<=half & Sharpe>=+0.20): PASS
- strict5 test maxDD <= 20%: FAIL
- strict6 next-open fills: PASS
- strict7 older-data (train, in-sample) Sharpe>0 & DD<=20%: FAIL
- HR1 validation & >=30 trades: FAIL
- HR2 test CAGR > SPY CAGR, also at 2x costs: PASS
- HR3 DD<=50% test & older; older CAGR > SPY: FAIL
- HR4 next-open fills: PASS

(test: strategy Sharpe 0.81 CAGR +12.9% DD -22.6%; SPY Sharpe 0.70 CAGR +11.3% DD -24.5%; EFA Sharpe 0.57 CAGR +8.5%)

## Notes

- Older-data check: no country-ETF data exists before 1996, so the 2002-2016 TRAIN segment doubles as the older-data check. It is in-sample (parameters were chosen on it), so it is weaker evidence than a truly unseen period.
- 'trades' counts new positions opened (a country kept from one rebalance to the next is not a new trade). An annual N=3 rule opens only ~1-2 new positions a year, so per-segment counts are tiny and the test result rests on ~5 annual decisions.
- Holding period is a full year (long-term sleeve), far outside this account's short-term focus (1 hour to ~10 days). For a $500 account it is mechanically easy (3 fractional ETF buys a year, costs negligible), but the user already holds a large long-term equity portfolio elsewhere, and this sleeve is 0.62 correlated with SPY (0.75 with EFA), with 57-64% drawdowns in 2008-09 for every grid point. It would add international value-tilted equity beta, not a new short-term edge.
- Verdict: REJECTED -- validation failed (val Sharpe 0.37, ret +32.1% vs SPY +124.5%); train max DD -57.3%.
