# RSI(2) + dual momentum portfolio — FROZEN v1 (2026-12-07)

**Freezing does not start trading.** Paper or live trading needs the user's explicit approval.

## Rules (daily bars, decide at the close, trade at the next open)
Capital is split into two sleeves of 50%. They are reset to 50/50 at each month-end close and traded at the next open.

1. **RSI(2) sleeve (SPY).** Buy SPY when RSI(2) < 20 and SPY is above its 200-day SMA. Sell when RSI(2) > 55.
   Otherwise this sleeve is in cash. RSI uses Wilder smoothing.
2. **Dual momentum sleeve (GEM).** At each month-end close, compare 3-month total returns.
   If SPY beat SHY, hold whichever of SPY or EFA did better; otherwise hold IEF. The sleeve holds that ETF all month.

There are no stops or targets. Exits are rule-based only. Markets: SPY, EFA, IEF (with SHY used as the hurdle),
all on Alpaca, using fractional shares. Holds last days to months. No day trades are needed, since entry and exit
are never on the same day. At about $500, each sleeve is about $250.

## Data and method
- Yahoo daily OHLC, adjusted for splits and dividends, 2004-01 to 2026-12-04.
- Split 60/20/20 by date: train 2004-01→2017-09, validation →2022-04, test 2022-05→2026-12.
- Costs: $0 commission + 2 bps per side on every weight change, including the monthly rebalance.
- The 50/50 weights were fixed in advance. RSI entry level {5,10,20,30} and GEM lookback/bond
  {3,6,9,12}×{AGG,IEF,TLT} were chosen on train Sharpe only.
- Script: `research/runs/2026_12_07_portfolio_voltarget.py`.

## Results (return | Sharpe | max DD | trades)
| Segment | Portfolio | SPY buy & hold |
|---|---|---|
| Train | +149.0% \| 0.83 \| −12.2% \| 267 | +196.9% \| 0.52 \| −55.2% |
| Validation | +29.1% \| 0.62 \| −11.6% \| 77 | +77.8% \| 0.72 \| −33.7% |
| **Test** | **+39.5% \| 0.91 \| −8.3% \| 99** (CAGR +7.5%) | +87.7% \| 0.89 \| −18.8% (CAGR +14.7%) |
| Test, doubled costs | +32.5% \| 0.84 \| −10.2% \| 67 | |

- Worst drawdown: −12.2% (train). Test: −8.3%. Worst calendar year: 2022, −11.4%.
- Longest losing streak in test: 3 months in a row.
- The two sleeves' daily returns have a correlation of 0.40.

## Honest caveats
- It qualifies under the protocol (passed validation, test Sharpe above buy and hold, drawdown < 20%,
  profitable at doubled costs), but **only just**: test Sharpe is 0.91 vs 0.89. At doubled costs it is 0.84, below buy and hold.
- It earns about **half the return of buy and hold** (CAGR +7.5% vs +14.7% in test). What it offers is a smaller drawdown,
  not more money.
- Most of the strength comes from GEM. With next-open execution, the RSI(2) sleeve on its own **failed validation**
  (Sharpe 0.21) on this window.
