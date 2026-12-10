# Gap-down fade robustness (report only; params fixed: gap 1.0%, exit close, no stop)

## IWM by calendar year (fixed params)

| Year | Return | Trades |
|---|---|---|
| 2018 | +13.1% | 8 |
| 2019 | -0.9% | 6 |
| 2020 | +1.7% | 40 |
| 2021 | +8.6% | 16 |
| 2022 | +1.5% | 37 |
| 2023 | +0.1% | 13 |
| 2024 | +4.7% | 20 |
| 2025 | +20.0% | 29 |
| 2026 | +9.1% | 16 |

## IWM trade stats

- train: 115 trades, win 57%, avg win +1.48%, avg loss -1.40%, worst -3.86%, longest losing streak 6
- validation: 29 trades, win 48%, avg win +0.90%, avg loss -0.44%, worst -1.45%, longest losing streak 5
- test: 41 trades, win 56%, avg win +1.70%, avg loss -0.78%, worst -2.26%, longest losing streak 3
- all: 185 trades, win 55%, avg win +1.45%, avg loss -1.09%, worst -3.86%, longest losing streak 6

## IWM: all 12 grid settings (validation | test), return / Sharpe / max DD

- (0.005, 'close', False): -2.1% / -0.17 / -7.9% | +17.0% / 0.88 / -6.7%
- (0.005, 'close', True): -2.6% / -0.25 / -8.5% | +17.0% / 0.90 / -7.0%
- (0.005, 'fill', False): +1.9% / 0.23 / -6.7% | +8.9% / 0.69 / -5.7%
- (0.005, 'fill', True): -1.8% / -0.19 / -9.4% | +8.8% / 0.71 / -6.0%
- (0.01, 'close', False) <- frozen: +6.1% / 0.97 / -2.9% | +27.4% / 1.46 / -2.3%
- (0.01, 'close', True): +4.6% / 0.73 / -3.8% | +25.9% / 1.38 / -3.3%
- (0.01, 'fill', False): +5.1% / 0.87 / -2.9% | +15.6% / 1.39 / -2.3%
- (0.01, 'fill', True): +3.7% / 0.62 / -3.8% | +14.2% / 1.24 / -3.0%
- (0.015, 'close', False): +3.5% / 0.86 / -0.6% | +3.7% / 0.50 / -3.5%
- (0.015, 'close', True): +3.5% / 0.86 / -0.6% | +2.7% / 0.36 / -3.5%
- (0.015, 'fill', False): +3.5% / 0.86 / -0.6% | +4.7% / 0.59 / -3.5%
- (0.015, 'fill', True): +3.5% / 0.86 / -0.6% | +3.7% / 0.45 / -3.5%

## Same fixed rule on other ETFs (train | validation | test), return / Sharpe / max DD | test trades

- SPY: +2.0% / 0.09 / -16.6% | +2.3% / 0.92 / -1.0% | +7.7% / 0.92 / -2.9% | 25 (B&H test +21.9% / 0.72 / -16.4%)
- QQQ: -3.0% / -0.03 / -20.2% | +0.7% / 0.13 / -4.1% | -1.7% / -0.08 / -11.1% | 51 (B&H test +28.7% / 0.71 / -19.7%)
- DIA: +12.4% / 0.38 / -11.7% | +1.3% / 1.06 / -0.1% | -0.8% / -0.10 / -6.3% | 17 (B&H test +16.9% / 0.63 / -14.1%)
- XLK: -0.9% / 0.03 / -21.1% | -8.3% / -0.84 / -11.0% | -4.5% / -0.18 / -18.4% | 65 (B&H test +39.2% / 0.77 / -26.2%)
- SMH: -15.7% / -0.20 / -31.1% | -16.8% / -0.96 / -20.7% | -14.0% / -0.42 / -28.0% | 90 (B&H test +90.5% / 1.04 / -40.2%)
