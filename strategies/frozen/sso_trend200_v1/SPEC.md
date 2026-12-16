# 2× S&P 500 with a 200-day trend filter — FROZEN v1, HIGHER-RISK TIER (2026-12-16)

**Not a strict-bar strategy.** It qualifies only under the higher-risk tier the user asked for on 2026-12-16 (see
PROTOCOL). It earns more than SPY by taking more S&P risk, not through an edge, and its risk-adjusted return (Sharpe)
is lower than SPY's. Paper trading needs the user's approval, and so does real money.

## Rules (daily; decide at the close, trade at the next open)
- If SPY's last close is **above its 200-day simple moving average**, hold 100% of the strategy capital in **SSO**
  (2× daily S&P 500).
- Otherwise hold **cash**.
- There are no stops or targets. It switches about 3 times a year (109 entries in 1993–2026), and there are no day trades.

## Data and method
- SPY daily, adjusted, 1993 → 2026-12. SSO returns are simulated as 2 × SPY − T-bill − 0.95%/yr fee. Over 2006–2026 the
  real SSO tracked the simulation with 0.996 daily correlation but about **0.7 points a year lower** CAGR, so expect real
  results a little below these.
- Fills are one full day late in the backtest (stricter than the bot's next open). Costs: 5 bps per side. Cash earns T-bills.
- 60/20/20 by date. Grid L {2,3} × SMA {100,200}, chosen on train Sharpe.
  Script: `research/runs/2026_12_16_leveraged_trend.py`.

## Results (CAGR / Sharpe / max drawdown)
| Period | Strategy | SPY buy & hold |
|---|---|---|
| Train 1993-11 → 2013-09 (older-data check) | +12.7% / 0.61 / −43% | +8.8% / 0.52 / −55% |
| Validation → 2020-04 | +9.7% / 0.53 / −29% | +10.6% / 0.67 / −34% |
| **Test 2020-05 → 2026-12** | **+16.8% / 0.75 / −42%** | +15.5% / 0.93 / −24% |
| Test, doubled costs | +16.5% / 0.74 / −43% | |
| Full 1994–2026 | +12.9%/yr, worst 1-year −34%, best +113%, 31% of 1-year windows lose money | +10.5%/yr |

- Losing years include 1994 −23%, 2000 −24%, 2007 −20%, 2015 −19% and 2022 −33%.
- Worst drawdown: −43%. Expect drops of 30–45% to happen.
- Why 2× and not 3×: 3× earned more (+16.4%/yr over 1994–2026) but fell 58%, which breaks the tier's 50% limit.

## Higher-risk tier check
Passed validation ✓ · test CAGR beats SPY (16.8% vs 15.5%) ✓ · still beats SPY at 2× costs ✓ · max drawdown ≤ 50% in
test and in older data (−42%, −43%) ✓ · older-data CAGR beats SPY (12.7% vs 8.8%) ✓ · ≥ 30 trades ✓ · realistic fills ✓.
