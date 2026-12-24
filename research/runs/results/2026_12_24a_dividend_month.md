# H35 Dividend-month premium, short window (predicted ex-dates; S&P 100 as of 2005, H26 universe)

Universe: H26's reconstructed OEX-2005 list (101 names); held universe 68 names with Yahoo data. Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')]. Missing 33 names (see H26 report), incl. BANKRUPT GM, LEH, EK, RSH.

Delisted during sample (price frozen at last close, not entered again): none

Dividend ex-dates loaded: 12512 across 68 names. QUARTERLY PAYERS ONLY (last 4 gaps 50..135 days). Prediction = ex-date 4 back + 364 days.

Prediction accuracy (unique predicted dates, as seen 15-25 trading days ahead, n=5268): actual ex-date within 0 / <=2 / <=5 trading days of predicted: 47% / 85% / 96%

Dates: train 2005-01-03..2018-03-08, val 2018-03-09..2022-07-29, test 2022-08-01..2026-12-24. Cost 0.05%/side on every stock and SHY leg (2x = 0.10%). M=5, max hold 15 days.

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| window [E1,E2] | SPY>200d filter | train | val | train exposure |
|---|---|---|---|---|
| [3,8] | off | +55.7% | +3.4% | 0.26 | -48.7% | 2363 | -22.7% | -5.7% | -0.10 | -55.6% | 807 | 90% |
| [3,8] | on | +22.4% | +1.5% | 0.18 | -32.1% | 1977 | -19.7% | -4.9% | -0.21 | -41.5% | 662 | 75% |
| [5,10] | off | +77.0% | +4.4% | 0.31 | -49.8% | 1966 | -22.2% | -5.6% | -0.09 | -60.1% | 680 | 94% |
| [5,10] | on | +30.4% | +2.0% | 0.21 | -34.9% | 1629 | -32.0% | -8.4% | -0.39 | -50.7% | 555 | 78% |
| [8,15] | off | +306.6% | +11.2% | 0.58 | -44.3% | 1507 | -6.2% | -1.4% | 0.08 | -53.1% | 511 | 98% |
| [8,15] | on | +157.6% | +7.5% | 0.57 | -28.7% | 1268 | -22.6% | -5.7% | -0.21 | -42.3% | 428 | 83% |

## Chosen on train Sharpe: window [8,15], M=5, filter=off; validation passed: False

| segment | strategy total-return (5 bps) | strategy (10 bps) | price-only (5 bps) | SPY B&H | EW hold-all | exposure |
|---|---|---|---|---|---|---|
| train | +306.6% | +11.2% | 0.58 | -44.3% | 1507 | +123.1% | +6.3% | 0.38 | -45.5% | 1507 | -47.3% | -4.7% | -0.09 | -55.4% | 1507 | +195.0% | +8.6% | 0.53 | -55.2% | 1 | +283.2% | +10.7% | 0.61 | -58.1% | 1 | 98% |
| val | -6.2% | -1.4% | 0.08 | -53.1% | 511 | -23.4% | -5.9% | -0.10 | -57.2% | 511 | -54.9% | -16.6% | -0.56 | -66.3% | 511 | +62.3% | +11.7% | 0.62 | -33.7% | 1 | +45.8% | +9.0% | 0.49 | -41.1% | 1 | 99% |
| test | +43.4% | +8.6% | 0.56 | -17.4% | 505 | +17.4% | +3.7% | 0.30 | -18.6% | 505 | -31.0% | -8.1% | -0.40 | -36.8% | 505 | +90.6% | +15.8% | 0.97 | -18.8% | 1 | +70.6% | +12.9% | 0.90 | -16.6% | 1 | 99% |

Test corr of daily returns with SPY: 0.63   (train 0.88)
Total trades (entries, all segments): 2523; exits after an actual ex-date: 91% (rest timed out after 15 days)
Average holding period: 10.9 trading days
Latest positions (name, entry, exit): [('WY', datetime.date(2026, 11, 17), datetime.date(2026, 12, 7)), ('CI', datetime.date(2026, 11, 23), datetime.date(2026, 12, 4)), ('HPQ', datetime.date(2026, 11, 30), datetime.date(2026, 12, 10)), ('WMB', datetime.date(2026, 12, 1), datetime.date(2026, 12, 14)), ('FDX', datetime.date(2026, 12, 3), datetime.date(2026, 12, 24)), ('AIG', datetime.date(2026, 12, 4), datetime.date(2026, 12, 17)), ('MDT', datetime.date(2026, 12, 7), datetime.date(2026, 12, 24)), ('MO', datetime.date(2026, 12, 10), 'open'), ('GE', datetime.date(2026, 12, 14), 'open'), ('USB', datetime.date(2026, 12, 17), 'open'), ('JPM', datetime.date(2026, 12, 24), 'open'), ('CPB', datetime.date(2026, 12, 24), 'open')]

## Calendar-year returns (chosen rule, total-return, 5 bps)

| year | strategy | price-only | SPY | EW-all |
|---|---|---|---|---|
| 2005 | +1.3% | -9.5% | +4.8% | +6.7% |
| 2006 | +16.2% | +1.9% | +15.8% | +22.3% |
| 2007 | +8.7% | -7.6% | +5.1% | +6.5% |
| 2008 | -6.4% | -18.9% | -36.8% | -34.4% |
| 2009 | +40.8% | +19.3% | +26.4% | +46.7% |
| 2010 | +6.8% | -19.6% | +15.1% | +15.6% |
| 2011 | +13.3% | -1.6% | +1.9% | -0.7% |
| 2012 | +16.7% | +1.1% | +16.0% | +16.2% |
| 2013 | +39.4% | +22.0% | +32.3% | +36.2% |
| 2014 | +8.7% | -6.3% | +13.5% | +16.2% |
| 2015 | -18.1% | -29.3% | +1.2% | -4.2% |
| 2016 | +17.3% | -0.2% | +12.0% | +19.1% |
| 2017 | +24.3% | +8.2% | +21.7% | +20.0% |
| 2018 | -28.8% | -38.6% | -4.6% | -11.0% |
| 2019 | +18.7% | +0.4% | +31.2% | +24.7% |
| 2020 | -10.2% | -24.8% | +18.3% | +7.1% |
| 2021 | +15.4% | -2.5% | +28.7% | +26.6% |
| 2022 | +2.9% | -13.9% | -18.2% | -2.5% |
| 2023 | +10.5% | -8.0% | +26.2% | +10.2% |
| 2024 | +17.7% | -0.4% | +24.9% | +14.4% |
| 2025 | +0.9% | -13.4% | +17.7% | +14.4% |
| 2026 | +7.3% | -7.6% | +9.8% | +16.4% |

## Event study (abnormal = stock open(entry)->open(exit) total return minus EW-universe same window)

t-stats: plain, and clustered by calendar month of entry (overlapping events in the same month share market shocks).

**Strategy trades (chosen rule, capped at M=5)**

| segment | events | mean abnormal | median | t (plain) | t (month-clustered) | months | mean raw stock ret |
|---|---|---|---|---|---|---|---|
| all 2005.. | 2518 | +0.113% | +0.098% | 1.17 | 1.19 | 264 | +0.630% |
| train | 1507 | +0.235% | +0.182% | 2.04 | 2.02 | 159 | +0.750% |
| val | 511 | -0.189% | -0.037% | -0.75 | -0.78 | 53 | +0.301% |
| test | 500 | +0.054% | +0.068% | 0.24 | 0.25 | 53 | +0.604% |

**All universe events, window [8,15] (no cap, no filter)**

| segment | events | mean abnormal | median | t (plain) | t (month-clustered) | months | mean raw stock ret |
|---|---|---|---|---|---|---|---|
| all 2005.. | 5251 | +0.089% | +0.120% | 1.12 | 1.16 | 264 | +0.747% |
| train | 3132 | +0.163% | +0.215% | 1.66 | 1.72 | 159 | +0.796% |
| val | 1056 | +0.019% | +0.102% | 0.10 | 0.12 | 53 | +0.622% |
| test | 1063 | -0.060% | -0.085% | -0.31 | -0.30 | 53 | +0.728% |

**All universe events, window [3,8] (no cap, no filter)**

| segment | events | mean abnormal | median | t (plain) | t (month-clustered) | months | mean raw stock ret |
|---|---|---|---|---|---|---|---|
| all 2005.. | 5231 | +0.059% | +0.069% | 1.01 | 1.06 | 264 | +0.515% |
| train | 3114 | +0.119% | +0.098% | 1.68 | 1.69 | 159 | +0.516% |
| val | 1048 | +0.003% | +0.103% | 0.02 | 0.03 | 53 | +0.559% |
| test | 1069 | -0.061% | -0.118% | -0.43 | -0.44 | 53 | +0.468% |

**All universe events, window [5,10] (no cap, no filter)**

| segment | events | mean abnormal | median | t (plain) | t (month-clustered) | months | mean raw stock ret |
|---|---|---|---|---|---|---|---|
| all 2005.. | 5239 | +0.025% | +0.029% | 0.39 | 0.43 | 264 | +0.547% |
| train | 3119 | +0.119% | +0.101% | 1.52 | 1.64 | 159 | +0.558% |
| val | 1051 | -0.109% | -0.038% | -0.67 | -0.91 | 53 | +0.574% |
| test | 1069 | -0.116% | -0.108% | -0.74 | -0.73 | 53 | +0.489% |

## Strict bar (test)

1 val passed & >=30 trades: val ret -6.2%, Sharpe 0.08, trades 2523 -> False
2 Sharpe beats SPY by >=0.10: 0.56 vs 0.97 (-0.41) -> False
3 2x-cost Sharpe beats SPY: 0.30 vs 0.97 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +43.4% vs +90.6%, DD -17.4% vs -18.8% -> False
5 test maxDD within 20%: -17.4% -> True
6 fills: decide at close, trade next open (exit decided at ex-date close, sold next open) -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe>0 & DD within 20%: Sharpe 0.58, DD -44.3% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +8.6% vs +15.8% -> False; 2x cost +3.7% -> False
3 maxDD <=50% test (-17.4%) and train (-44.3%): True; train CAGR beats SPY: +11.2% vs +8.6% -> True
4 fills realistic -> True

## Bias caveats

- Survivorship: universe is a from-memory reconstruction of the 2005 S&P 100; 33 names have no usable Yahoo data, incl. bankrupt GM/LEH/EK/RSH (a dividend-capture rule would have held cutters/failers such as LEH, C, BAC, GE before their 2008-09 cuts), so train results are likely flattered.
- Dividend histories come from today's Yahoo tickers; mapped names (BKR, DXC, AA, BBWI, RTX) may have incomplete or post-merger dividend records, which only removes events (eligibility needs 4 quarterly gaps).
- Prediction uses only past ex-dates, but Yahoo's ex-date list itself is today's record (no announcement dates); cuts/suspensions are handled because no actual ex-date -> 15-day timeout exit.
- TRAIN doubles as the older-data check and is IN-SAMPLE (the window was chosen on it), so rule 7 here is not an unseen test.
- Total-return prices assume dividends are reinvested at the ex-date close and untaxed; the price-only column shows the strategy without dividends (an upper bound on tax drag); in a taxable account most of these dividends would be non-qualified (holding < 61 days) and taxed as income.
- Yahoo auto-adjusted opens are adjusted with the same factor as closes; dividend credit timing at the ex-date open is approximate.
