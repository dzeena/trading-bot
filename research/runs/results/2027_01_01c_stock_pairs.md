# H54 Distance-method stock pairs, long laggard only (S&P 100 as of 2005, reconstructed; H26 universe)

Universe: 68 held names with Yahoo data (H26; 33 of 101 listed names missing, incl. BANKRUPT GM, LEH, EK, RSH). Mapped {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}; spin-day repairs [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')].

Sectors (GICS ~2005, assigned from memory): Consumer Discretionary: 6; Consumer Staples: 7; Energy: 6; Financials: 10; Health Care: 9; Industrials: 9; Information Technology: 10; Materials: 5; Telecom Services: 2; Utilities: 4

Dates: train 2005-01-03..2018-03-12, val 2018-03-13..2022-08-03, test 2022-08-04..2026-12-31. 44 six-month trading periods. M=5 slots, time stop 20 days, cost 0.05%/side (2x = 0.10%). Cash earns T-bills (^IRX).

## Grid -- ret | CAGR | Sharpe | Sharpe above T-bills | maxDD | trades

| P | k | same sector | train | train expo | val |
|---|---|---|---|---|---|
| 10 | 2.0 | off | +77.4% | +4.4% | 0.41 | 0.32 | -33.9% | 537 | 57% | +18.6% | +4.0% | 0.30 | 0.24 | -27.9% | 177 |
| 10 | 2.0 | on | +65.2% | +3.9% | 0.37 | 0.27 | -38.9% | 452 | 48% | +1.7% | +0.4% | 0.11 | 0.05 | -35.2% | 148 |
| 10 | 2.5 | off | +37.7% | +2.5% | 0.26 | 0.16 | -44.8% | 443 | 48% | +28.4% | +5.9% | 0.42 | 0.36 | -25.5% | 146 |
| 10 | 2.5 | on | +74.2% | +4.3% | 0.43 | 0.32 | -37.9% | 361 | 39% | -8.3% | -2.0% | -0.03 | -0.09 | -31.6% | 124 |
| 20 | 2.0 | off | +121.6% | +6.2% | 0.41 | 0.35 | -59.1% | 781 | 83% | +15.7% | +3.4% | 0.26 | 0.21 | -34.6% | 258 |
| 20 | 2.0 | on | +169.3% | +7.8% | 0.47 | 0.42 | -66.3% | 712 | 75% | +6.9% | +1.5% | 0.18 | 0.14 | -34.4% | 236 |
| 20 | 2.5 | off | +91.5% | +5.1% | 0.35 | 0.29 | -63.0% | 693 | 75% | +37.5% | +7.5% | 0.44 | 0.39 | -32.0% | 232 |
| 20 | 2.5 | on | +256.5% | +10.1% | 0.65 | 0.58 | -47.1% | 587 | 62% | -12.5% | -3.0% | -0.01 | -0.06 | -41.2% | 200 |

## Chosen on train Sharpe above T-bills: P=20, k=2.5, same-sector=on; validation (ret>0 & Sharpe above T-bills>0.5) passed: False

| segment | strategy (5 bps) | strategy (10 bps) | exposure | SPY B&H | EW hold-all |
|---|---|---|---|---|---|
| train | +256.5% | +10.1% | 0.65 | 0.58 | -47.1% | 587 | +217.2% | +9.2% | 0.59 | 0.53 | -47.6% | 587 | 62% | +199.8% | +8.7% | 0.54 | 0.47 | -55.2% | 1 | +288.2% | +10.8% | 0.61 | 0.55 | -58.1% | 1 |
| val | -12.5% | -3.0% | -0.01 | -0.06 | -41.2% | 200 | -15.9% | -3.9% | -0.05 | -0.10 | -42.3% | 200 | 64% | +60.7% | +11.4% | 0.61 | 0.56 | -33.7% | 1 | +43.8% | +8.6% | 0.47 | 0.43 | -41.1% | 1 |
| test | +26.9% | +5.6% | 0.45 | 0.14 | -17.8% | 198 | +22.0% | +4.6% | 0.39 | 0.08 | -18.2% | 198 | 67% | +85.2% | +15.1% | 0.93 | 0.67 | -18.8% | 1 | +67.8% | +12.5% | 0.87 | 0.58 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.63   (train 0.79, val 0.71)
Total trades (entries, all segments): 985
Current period pairs: [('BAC', 'JPM'), ('AXP', 'WFC'), ('ALL', 'HIG'), ('CL', 'PG'), ('AEP', 'ETR'), ('EXC', 'SO'), ('AMGN', 'BMY'), ('GD', 'NSC'), ('CVX', 'XOM'), ('CMCSA', 'DIS'), ('C', 'MS'), ('HPQ', 'MSFT'), ('HD', 'MCD'), ('PEP', 'WMT'), ('BA', 'MMM'), ('GE', 'RTX'), ('JNJ', 'MRK'), ('MDT', 'PFE'), ('CI', 'ABT'), ('KO', 'MO')]

## Per-trade decomposition (chosen rule, executed trades, open-to-open, before costs)

Laggard minus its pair partner = what the paper's long-short pair captures; laggard minus the equal-weight eligible universe = what a long-only laggard captures beyond the market. Naive t-stats (trades treated as independent; same-period trades are correlated).

| segment | trades | avg days | laggard raw | t | laggard - partner (L/S) | t | laggard - EW (long-only excess) | t | win rate raw |
|---|---|---|---|---|---|---|---|---|---|
| train | 587 | 17.7 | +1.28% | 3.81 | +0.66% | 2.27 | +0.30% | 1.23 | 62% |
| val | 200 | 18.2 | -0.12% | -0.22 | -0.52% | -1.06 | -0.78% | -1.64 | 52% |
| test | 195 | 18.6 | +0.71% | 1.35 | -0.65% | -1.32 | -0.14% | -0.30 | 52% |
| all | 982 | 18.0 | +0.88% | 3.46 | +0.16% | 0.71 | -0.01% | -0.04 | 58% |

Same decomposition, TRAIN, every grid variant (robustness, not used for selection):

| P | k | sector | trades | L/S | t | long-only excess | t |
|---|---|---|---|---|---|---|---|
| 10 | 2.0 | off | 537 | +0.31% | 1.19 | +0.03% | 0.13 |
| 10 | 2.0 | on | 452 | +0.45% | 1.77 | +0.16% | 0.69 |
| 10 | 2.5 | off | 443 | -0.05% | -0.16 | +0.12% | 0.52 |
| 10 | 2.5 | on | 361 | +0.41% | 1.38 | +0.03% | 0.11 |
| 20 | 2.0 | off | 781 | -0.08% | -0.30 | -0.05% | -0.26 |
| 20 | 2.0 | on | 712 | +0.28% | 1.12 | +0.19% | 0.77 |
| 20 | 2.5 | off | 693 | -0.20% | -0.67 | -0.00% | -0.00 |
| 20 | 2.5 | on | 587 | +0.66% | 2.27 | +0.30% | 1.23 |

## Calendar-year returns (chosen rule, 5 bps)

| year | strategy | SPY | EW-all | T-bills |
|---|---|---|---|---|
| 2005 | -3.3% | +4.8% | +6.7% | +3.2% |
| 2006 | +30.3% | +15.8% | +22.3% | +4.8% |
| 2007 | +2.6% | +5.1% | +6.5% | +4.4% |
| 2008 | -19.0% | -36.8% | -34.4% | +1.3% |
| 2009 | +35.1% | +26.4% | +46.7% | +0.1% |
| 2010 | +6.7% | +15.1% | +15.6% | +0.1% |
| 2011 | -0.7% | +1.9% | -0.7% | +0.0% |
| 2012 | +11.7% | +16.0% | +16.2% | +0.1% |
| 2013 | +33.9% | +32.3% | +36.2% | +0.0% |
| 2014 | +15.4% | +13.5% | +16.2% | +0.0% |
| 2015 | +0.7% | +1.2% | -4.2% | +0.0% |
| 2016 | +18.3% | +12.0% | +19.1% | +0.3% |
| 2017 | +10.9% | +21.7% | +20.0% | +0.9% |
| 2018 | -13.9% | -4.6% | -11.0% | +1.9% |
| 2019 | +6.7% | +31.2% | +24.7% | +2.1% |
| 2020 | +8.2% | +18.3% | +7.1% | +0.3% |
| 2021 | +2.5% | +28.7% | +26.6% | +0.0% |
| 2022 | -3.3% | -18.2% | -2.5% | +2.0% |
| 2023 | -7.4% | +26.2% | +10.2% | +5.1% |
| 2024 | +6.0% | +24.9% | +14.4% | +5.1% |
| 2025 | +0.1% | +17.7% | +14.4% | +4.1% |
| 2026 | +19.7% | +7.3% | +14.5% | +3.8% |

## Strict bar (test; Sharpe judged above T-bills because the rule is mostly in cash)

1 val passed & >=30 trades: val ret -12.5%, Sharpe above T-bills -0.06, trades 985 -> False
2 Sharpe (above T-bills) beats SPY by >=0.10: 0.14 vs 0.67 (-0.52) -> False   [raw 0.45 vs 0.93]
3 2x-cost Sharpe above T-bills beats SPY: 0.08 vs 0.67 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +26.9% vs +85.2%, DD -17.8% vs -18.8% -> False
5 test maxDD within 20%: -17.8% -> True
6 fills: decide at close, trade next open, exit at an open -> True
7 older-data (train 2005.., IN-SAMPLE, not unseen) Sharpe above T-bills>0 & DD within 20%: 0.58, DD -47.1% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +5.6% vs +15.1% -> False; 2x cost +4.6% -> False
3 maxDD <=50% test (-17.8%) and train (-47.1%): True; train CAGR beats SPY: +10.1% vs +8.7% -> True
4 fills realistic -> True

## Bias caveats

- Universe reconstructed from memory (H26): 33 of 101 names missing, incl. bankrupt GM/LEH/EK/RSH. A laggard-buying rule is exactly the rule that would have bought collapsing names (e.g. LEH vs MS, GM vs F in 2008), so missing bankruptcies flatter a long-only pairs rule more than most. Missing acquired names lose their takeover jumps (some would have been laggards that then jumped). Net: results are likely flattered.
- Fixed 2005 universe: no additions after 2005, so later large caps (AAPL, GOOGL, AMZN, NVDA...) never enter; the universe ages.
- Train doubles as the older-data check, so rule 7 is in-sample, not unseen.
- Sectors assigned from memory (2005 GICS), fixed; a few names changed sectors later (e.g. WY to Real Estate 2016, CMCSA/DIS/T/VZ to Communication Services 2018) -- only matters for the same-sector variant.
- Yahoo adjusted prices; unrepaired spin-offs (beyond H26's list) could create false divergences.
- Per-trade decomposition uses open-to-open returns before costs; the L/S column is what the paper's short leg would add, but shorting is not available/intended here (and borrow costs are ignored).
