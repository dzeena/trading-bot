# H39 Industries lead the market (Hong-Torous-Valkanov 2007) — data 2002-07-30..2026-12-24
cost per side 0.0200%; segments: train 2002-07..2017-03, val 2017-03..2022-02, test 2022-02..2026-12

Sign implemented: XLB/XLE excess return ABOVE threshold -> risk-off (IEF); XLY excess BELOW threshold -> risk-off.

## Train grid (choose on train Sharpe)

| params | train ret | Sharpe | maxDD | trades | months off |
|---|---|---|---|---|---|
| {'ind': 'XLB', 'thr': 0.0} | +145.5% | 0.46 | -42.5% | 91 | 85/175 |
| {'ind': 'XLB', 'thr': 0.02} | +191.2% | 0.51 | -48.6% | 75 | 47/175 |
| {'ind': 'XLE', 'thr': 0.0} | +362.8% | 0.76 | -41.9% | 90 | 86/175 |
| {'ind': 'XLE', 'thr': 0.02} | +321.0% | 0.69 | -41.9% | 83 | 58/175 |
| {'ind': 'AVG', 'thr': 0.0} | +170.4% | 0.54 | -41.9% | 99 | 95/175 |
| {'ind': 'AVG', 'thr': 0.02} | +271.8% | 0.60 | -41.9% | 59 | 43/175 |
| {'ind': 'XLY', 'thr': 0.0} | +171.3% | 0.52 | -43.7% | 82 | 80/175 |
| {'ind': 'XLY', 'thr': -0.02} | +206.2% | 0.52 | -47.2% | 44 | 26/175 |

## Chosen: {'ind': 'XLE', 'thr': 0.0}

| seg | strategy ret / Sharpe / maxDD / trades | CAGR | months risk-off | SPY B&H ret / Sharpe / maxDD | SPY CAGR | 60/40 ret / Sharpe / maxDD | 60/40 CAGR |
|---|---|---|---|---|---|---|---|
| train | +362.8% | 0.76 | -41.9% | 90 | +11.0% | 86/175 | +249.3% / 0.54 / -55.2% | +8.9% | +210.9% / 0.78 / -31.4% | +8.1% |
| val | +35.8% | 0.44 | -33.7% | 29 | +6.5% | 22/59 | +107.9% / 0.88 / -33.7% | +16.2% | +69.4% / 1.05 / -19.1% | +11.4% |
| test | +64.2% | 0.94 | -12.9% | 29 | +10.7% | 29/59 | +74.7% / 0.74 / -22.1% | +12.1% | +39.6% / 0.66 / -18.2% | +7.1% |

Validation gate (ret > 0 and Sharpe > 0.5): FAIL
Test with 2x costs (0.0400%/side): +62.2% | 0.92 | -12.9% | 29 | CAGR +10.4%
Test corr of daily returns with SPY: 0.53
Total trades (all segments): 148

## Calendar-year returns

| year | strategy | SPY | 60/40 |
|---|---|---|---|
| 2002 | +1.7% | -2.1% | +2.3% |
| 2003 | +39.6% | +28.2% | +19.1% |
| 2004 | +13.8% | +10.7% | +8.2% |
| 2005 | -2.5% | +4.8% | +4.1% |
| 2006 | +10.6% | +15.8% | +10.5% |
| 2007 | +13.2% | +5.1% | +7.7% |
| 2008 | -24.5% | -36.8% | -16.7% |
| 2009 | +33.7% | +26.4% | +13.3% |
| 2010 | +23.9% | +15.1% | +13.4% |
| 2011 | +4.0% | +1.9% | +8.3% |
| 2012 | +4.7% | +16.0% | +11.3% |
| 2013 | +27.0% | +32.3% | +15.6% |
| 2014 | +18.8% | +13.5% | +12.0% |
| 2015 | +4.6% | +1.2% | +1.8% |
| 2016 | +3.8% | +12.0% | +7.8% |
| 2017 | +18.2% | +21.7% | +13.8% |
| 2018 | -7.5% | -4.6% | -2.0% |
| 2019 | +18.4% | +31.2% | +21.8% |
| 2020 | +11.1% | +18.3% | +16.9% |
| 2021 | +4.9% | +28.7% | +15.1% |
| 2022 | -8.5% | -18.2% | -16.4% |
| 2023 | +19.5% | +26.2% | +17.0% |
| 2024 | +17.5% | +24.9% | +14.2% |
| 2025 | +20.1% | +17.7% | +14.3% |
| 2026 | +0.8% | +9.8% | +5.3% |

## Predictive regression: next-month SPY return on this month's indicator (OLS, plain t-stat)

Paper's sign: XLB/XLE slope NEGATIVE, XLY slope POSITIVE.

| indicator | seg | slope | t-stat | n months |
|---|---|---|---|---|
| XLB | train | +0.015 | +0.14 | 175 |
| XLB | val | +0.330 | +1.25 | 59 |
| XLB | test | -0.396 | -2.91 | 58 |
| XLE | train | -0.092 | -1.38 | 175 |
| XLE | val | +0.044 | +0.57 | 59 |
| XLE | test | -0.196 | -2.55 | 58 |
| AVG | train | -0.094 | -0.95 | 175 |
| AVG | val | +0.123 | +0.87 | 59 |
| AVG | test | -0.328 | -3.04 | 58 |
| XLY | train | -0.071 | -0.49 | 175 |
| XLY | val | +0.009 | +0.03 | 59 |
| XLY | test | -0.084 | -0.53 | 58 |

## Supplementary pre-IEF period 1999-01..2002-07 (risk-off = cash, chosen params)

strategy -10.7% | -0.20 | -28.8% | 11 | CAGR -3.1%  ||  SPY B&H -24.0% / -0.24 / -46.5% | CAGR -7.4%
