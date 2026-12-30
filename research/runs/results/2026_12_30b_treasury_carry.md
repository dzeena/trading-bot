# H48 Treasury curve carry (KMPV 2018) — 2026-12-30

all-4 universe runs from 2007-02 (IEI listed 2007-01-11); IEF+TLT from 2002-08. Costs 2 bps/side. Decide at month-end close, trade next open. Cash = synthetic T-bills accruing ^IRX.

## Train grid (choose on train Sharpe)

| score | universe | trend | train window | train ret | CAGR | Sharpe | Sharpe>Tbill | maxDD | trades |
|---|---|---|---|---|---|---|---|---|---|
| carry/dur | all4 | off | 2007-02..2019-01 | +30.3% | +2.2% | 0.66 | 0.45 | -6.7% | 16 |
| carry/dur | all4 | on | 2007-02..2019-01 | +24.0% | +1.8% | 0.60 | 0.36 | -6.3% | 42 |
| carry/dur | IEF+TLT | off | 2002-08..2017-03 | +97.1% | +4.7% | 0.71 | 0.54 | -10.4% | 8 |
| carry/dur | IEF+TLT | on | 2002-08..2017-03 | +66.2% | +3.5% | 0.65 | 0.44 | -10.3% | 46 |
| raw | all4 | off | 2007-02..2019-01 | +101.1% | +6.0% | 0.48 | 0.43 | -26.6% | 2 |
| raw | all4 | on | 2007-02..2019-01 | +79.3% | +5.0% | 0.48 | 0.42 | -21.2% | 32 |
| raw | IEF+TLT | off | 2002-08..2017-03 | +146.1% | +6.4% | 0.52 | 0.43 | -26.6% | 7 |
| raw | IEF+TLT | on | 2002-08..2017-03 | +98.9% | +4.8% | 0.49 | 0.38 | -21.2% | 43 |

**Chosen: {'kind': 'carry/dur', 'uni': 'IEF+TLT', 'trend': False}**

## Segments (ret | CAGR | Sharpe | Sharpe above T-bills | maxDD | trades)

| seg | dates | strategy | strategy 2x costs | SPY B&H | EW bond ETFs (daily rebal) |
|---|---|---|---|---|---|
| train | 2002-08..2017-03 | +97.1% | +4.7% | 0.71 | 0.54 | -10.4% | 8 | +96.5% | +4.7% | 0.71 | 0.54 | -10.4% | 8 | +252.8% | +9.0% | 0.55 | 0.49 | -55.2% | 1 | +131.2% | +5.9% | 0.62 | 0.50 | -18.8% | 1 |
| val | 2017-03..2022-02 | +29.4% | +5.4% | 0.56 | 0.46 | -15.7% | 4 | +29.2% | +5.4% | 0.56 | 0.46 | -15.7% | 4 | +108.8% | +16.3% | 0.88 | 0.83 | -33.7% | 1 | +21.7% | +4.1% | 0.47 | 0.36 | -14.7% | 1 |
| test | 2022-02..2026-12 | -4.1% | -0.8% | -0.07 | -0.57 | -18.6% | 10 | -4.5% | -0.9% | -0.08 | -0.58 | -18.6% | 10 | +73.8% | +12.0% | 0.73 | 0.50 | -22.1% | 1 | -18.6% | -4.1% | -0.31 | -0.67 | -29.1% | 1 |

Validation pass (ret>0 and Sharpe>0.5): True
Total trades (entries incl. T-bill switches): 22
Test corr of daily returns with SPY: 0.12

## Months held (month-end decisions) per segment

- train: IEF 165, BILL 7, TLT 3
- val: IEF 48, TLT 11
- test: IEF 23, BILL 23, TLT 13

## Calendar-year returns (strategy / SPY / EW bonds)

| year | strat | SPY | EW bonds |
|---|---|---|---|
| 2002 | +3.0% | +0.3% | +7.6% |
| 2003 | +5.3% | +28.2% | +3.5% |
| 2004 | +4.1% | +10.7% | +6.4% |
| 2005 | +2.6% | +4.8% | +5.6% |
| 2006 | +2.8% | +15.8% | +1.6% |
| 2007 | +8.2% | +5.1% | +10.4% |
| 2008 | +17.9% | -36.8% | +25.8% |
| 2009 | -6.6% | +26.4% | -14.4% |
| 2010 | +9.4% | +15.1% | +9.3% |
| 2011 | +15.6% | +1.9% | +24.8% |
| 2012 | +3.7% | +16.0% | +3.1% |
| 2013 | -6.1% | +32.3% | -9.7% |
| 2014 | +9.1% | +13.5% | +17.9% |
| 2015 | +1.5% | +1.2% | -0.0% |
| 2016 | +1.0% | +12.0% | +1.2% |
| 2017 | +2.6% | +21.7% | +5.9% |
| 2018 | +1.0% | -4.6% | -0.3% |
| 2019 | +12.6% | +31.2% | +11.1% |
| 2020 | +19.5% | +18.3% | +14.3% |
| 2021 | -3.3% | +28.7% | -3.9% |
| 2022 | -10.8% | -18.2% | -23.5% |
| 2023 | +5.1% | +26.2% | +3.3% |
| 2024 | -0.5% | +24.9% | -4.3% |
| 2025 | +3.3% | +17.7% | +6.2% |
| 2026 | -3.7% | +8.2% | -3.4% |

## Older-data check 1991-11..2002-07 (Vanguard NAV proxies; unchanged chosen rule)

Proxies: SHY->VFISX, IEI->VFITX, IEF->VFITX, TLT->VUSTX (NAV, open=close: fills at next day's NAV). SPY benchmark = ^SP500TR. Also shown: every grid variant (not chosen on it).

| variant | ret | CAGR | Sharpe | Sharpe>Tbill | maxDD | trades |
|---|---|---|---|---|---|---|
| carry/dur / all4 / trend off | +80.5% | +5.6% | 1.77 | 0.40 | -6.3% | 11 |
| carry/dur / all4 / trend on | +75.5% | +5.4% | 1.80 | 0.33 | -6.3% | 32 |
| carry/dur / IEF+TLT / trend off **(chosen)** | +91.1% | +6.2% | 1.11 | 0.34 | -11.3% | 9 |
| carry/dur / IEF+TLT / trend on | +97.1% | +6.5% | 1.40 | 0.46 | -8.9% | 32 |
| raw / all4 / trend off | +125.4% | +7.9% | 0.92 | 0.42 | -14.2% | 8 |
| raw / all4 / trend on | +112.3% | +7.3% | 1.11 | 0.45 | -13.4% | 34 |
| raw / IEF+TLT / trend off | +131.5% | +8.1% | 0.93 | 0.44 | -14.3% | 4 |
| raw / IEF+TLT / trend on | +109.5% | +7.1% | 1.08 | 0.43 | -13.4% | 32 |
| S&P 500 TR B&H | +189.9% | +10.4% | 0.69 | 0.43 | -46.2% | 1 |
| EW bond proxies | +136.3% | +8.3% | 1.17 | 0.56 | -12.6% | 1 |

Chosen-rule months held (older): IEF 119, BILL 6, TLT 4
