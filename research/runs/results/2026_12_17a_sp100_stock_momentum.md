# H26 S&P 100 (OEX, as of 2005-01-01, reconstructed) stock momentum (12-1), top-N monthly

Reconstructed list: 101 names (100 slots -> at least one wrong). Held universe: 68 names with Yahoo data. Mapped: {'SBC': 'T', 'UTX': 'RTX', 'LTD': 'BBWI', 'BHI': 'BKR', 'CSC': 'DXC'}. Spin-day repairs: [('DD', '2019-06-03'), ('HPQ', '2015-11-02'), ('T', '2022-04-11'), ('MMM', '2024-04-01'), ('GE', '2023-01-04'), ('XRX', '2017-01-03')].

No usable data (33): AVP (acquired/private, no Yahoo history); BDK (acquired/private, no Yahoo history); BNI (acquired/private, no Yahoo history); HET (acquired/private, no Yahoo history); HNZ (acquired/private, no Yahoo history); MAY (acquired/private, no Yahoo history); MER (acquired/private, no Yahoo history); NSM (acquired/private, no Yahoo history); NXTL (acquired/private, no Yahoo history); RTN (acquired/private, no Yahoo history); TOY (acquired/private, no Yahoo history); TWX (acquired/private, no Yahoo history); WYE (acquired/private, no Yahoo history); BLS (acquired/private, no Yahoo history); BUD (acquired/private; Yahoo ticker now a different security); CCU (acquired/private; Yahoo ticker now a different security); DELL (acquired/private; Yahoo ticker now a different security); DOW (acquired/private; Yahoo ticker now a different security); EMC (acquired/private; Yahoo ticker now a different security); EP (acquired/private; Yahoo ticker now a different security); G (acquired/private; Yahoo ticker now a different security); HCA (acquired/private; Yahoo ticker now a different security); S (acquired/private; Yahoo ticker now a different security); T (old AT&T Corp (acq. by SBC 2005); T ticker is SBC's); TYC (Tyco: Yahoo continuation unclear); VIA (old Viacom->CBS->Paramount: no continuous history); LU (Lucent->Alcatel 2006; ticker reused); GM (BANKRUPT, no data); LEH (BANKRUPT, no data); EK (BANKRUPT, no data); RSH (BANKRUPT, no data); BK (survivor, Yahoo returns no data today (glitch)); AES (survivor, Yahoo returns no data today (glitch))

Delisted during sample (sold at last close): none

Dates: train 2005-01-03..2018-03-05, val 2018-03-06..2022-07-25, test 2022-07-26..2026-12-17. Cost 0.05%/side.

## Grid (train / val)  -- ret | CAGR | Sharpe | maxDD | trades

| N | trend filter | train | val |
|---|---|---|---|
| 5 | off | +169.9% | +7.8% | 0.43 | -54.4% | 265 | +34.2% | +6.9% | 0.38 | -31.3% | 89 |
| 5 | on | +264.6% | +10.3% | 0.60 | -41.0% | 237 | +26.5% | +5.5% | 0.36 | -23.3% | 94 |
| 10 | off | +215.6% | +9.1% | 0.52 | -47.6% | 457 | +28.4% | +5.9% | 0.35 | -32.1% | 142 |
| 10 | on | +281.2% | +10.7% | 0.69 | -35.3% | 426 | +9.6% | +2.1% | 0.21 | -23.4% | 153 |
| 20 | off | +211.2% | +9.0% | 0.55 | -46.5% | 701 | +22.1% | +4.7% | 0.31 | -35.9% | 197 |
| 20 | on | +244.1% | +9.8% | 0.71 | -33.9% | 677 | +9.3% | +2.1% | 0.21 | -26.3% | 235 |

## Chosen on train Sharpe: N=20, trend filter=on; validation passed: False

| segment | strategy (5 bps) | strategy (10 bps) | SPY B&H | EW hold-all |
|---|---|---|---|---|
| train | +244.1% | +9.8% | 0.71 | -33.9% | 677 | +231.1% | +9.5% | 0.69 | -34.3% | 677 | +193.0% | +8.5% | 0.53 | -55.2% | 1 | +283.3% | +10.8% | 0.61 | -58.1% | 1 |
| val | +9.3% | +2.1% | 0.21 | -26.3% | 235 | +7.4% | +1.6% | 0.18 | -27.0% | 235 | +56.9% | +10.8% | 0.59 | -33.7% | 1 | +42.3% | +8.4% | 0.46 | -41.1% | 1 |
| test | +29.3% | +6.0% | 0.51 | -12.4% | 266 | +27.1% | +5.6% | 0.48 | -12.5% | 266 | +92.3% | +16.1% | 0.98 | -18.8% | 1 | +66.5% | +12.3% | 0.86 | -16.6% | 1 |

Test corr of daily returns with SPY: 0.58   (train 0.58)
Total trades (new entries, all segments): 1178
Test months in SHY: 10 of 54
Current holdings (from last month-end): ['ALL', 'AMGN', 'ATI', 'BBWI', 'BMY', 'CSCO', 'CVX', 'FDX', 'HAL', 'INTC', 'JNJ', 'KO', 'MO', 'MRK', 'PFE', 'SLB', 'TXN', 'USB', 'WMB', 'XOM']

## Calendar-year returns

| year | strategy | SPY | EW-all |
|---|---|---|---|
| 2005 | +19.7% | +4.8% | +6.7% |
| 2006 | +15.6% | +15.8% | +22.3% |
| 2007 | +12.3% | +5.1% | +6.5% |
| 2008 | +6.6% | -36.8% | -34.4% |
| 2009 | +22.5% | +26.4% | +46.7% |
| 2010 | -3.4% | +15.1% | +15.6% |
| 2011 | -8.1% | +1.9% | -0.7% |
| 2012 | +13.8% | +16.0% | +16.2% |
| 2013 | +34.1% | +32.3% | +36.2% |
| 2014 | +4.3% | +13.5% | +16.2% |
| 2015 | -7.0% | +1.2% | -4.2% |
| 2016 | +0.8% | +12.0% | +19.1% |
| 2017 | +27.2% | +21.7% | +20.0% |
| 2018 | -8.9% | -4.6% | -11.0% |
| 2019 | +0.2% | +31.2% | +24.7% |
| 2020 | +5.7% | +18.3% | +7.1% |
| 2021 | +23.6% | +28.7% | +26.6% |
| 2022 | -9.9% | -18.2% | -2.5% |
| 2023 | -2.4% | +26.2% | +10.2% |
| 2024 | +14.5% | +24.9% | +14.4% |
| 2025 | +17.8% | +17.7% | +14.4% |
| 2026 | +0.5% | +6.3% | +10.8% |

## Strict bar (test)

1 val passed & >=30 trades: False
2 Sharpe beats SPY by >=0.10: -0.48 -> False
3 2x-cost Sharpe beats SPY: 0.48 vs 0.98 -> False
4 return >=80% of SPY or (DD<=half & Sharpe+0.20): +29.3% vs +92.3% -> False
5 test maxDD within 20%: -12.4% -> True
6 fills: decide at month-end close, trade next open -> True
7 older-data (train 2005.., IN-SAMPLE) Sharpe>0 & DD within 20%: Sharpe 0.71, DD -33.9% -> False

## Higher-risk tier

1 val passed & >=30 trades: False
2 test CAGR beats SPY: +6.0% vs +16.1% -> False; 2x cost +5.6% -> False
3 maxDD <=50% test (-12.4%) and train (-33.9%): True; train CAGR beats SPY: +9.8% vs +8.5% -> True
4 fills realistic -> True

## Sensitivity (not used for selection): chosen rule with uncertain extra names ['AAPL', 'GS', 'UNH', 'TGT', 'LOW', 'QCOM', 'COP', 'OXY', 'UPS', 'LLY']

| segment | strategy | SPY |
|---|---|---|
| train | +298.3% | +11.1% | 0.77 | -31.7% | 696 | +193.0% | +8.5% | 0.53 | -55.2% | 1 |
| val | +17.4% | +3.7% | 0.31 | -24.0% | 249 | +56.9% | +10.8% | 0.59 | -33.7% | 1 |
| test | +33.8% | +6.9% | 0.55 | -14.9% | 270 | +92.3% | +16.1% | 0.98 | -18.8% | 1 |
