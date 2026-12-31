# Re-check of H-a (2026-12-26 a) older-data result with corrected VUSTX (2026-12-31 b)

Frozen rule: K=5, thr=2%, X=0, cost 0.02%/side; 26a older() fill model (decide close t, buy close t+1); period 1993-02..2002-07; cash earns 0 in the Sharpe column (as 26a), T-bills in the 'Sharpe > T-bill' column.

VUSTX mean daily return on month's last trading day: yahoo-adj +0.674%, corrected +0.127%; other days: yahoo-adj +0.001%, corrected +0.028%

## H-a older-data check, old vs corrected

| VUSTX input | ret | CAGR | Sharpe | Sharpe > T-bill | maxDD | trades | signals (TLT / SPY) |
|---|---|---|---|---|---|---|---|
| yahoo-adj (26a original input) | +75.3% | +6.1% | 0.93 | 0.83 | -12.4% | 73 | 73 (48 / 25) |
| corrected VUSTX total return | +52.4% | +4.5% | 0.73 | 0.63 | -13.0% | 67 | 67 (39 / 28) |

Benchmarks (same period): 
- VUSTX B&H, yahoo-adj (26a original input): +111.9% | +8.2% | 0.94 | maxDD -14.3%
- VUSTX B&H, corrected VUSTX total return: +111.4% | +8.2% | 0.96 | maxDD -14.5%
- SPY B&H: +141.7% | +9.7% | 0.61 | maxDD -46.5%

Signals identical in date and side between the two inputs: 64 of 73 / 67
Days held per trade under the 26a older() fill model: 5 (close t+1 -> close t+1+5; this INCLUDES the month's last day and, because of the extra day of delay, the next month's first day)

## Per-side event check on older data (NEW: 26a computed this only on 2002+ data)

Trade return close(t+1)->close(t+1+H) vs all H-day close-to-close windows; overlapping windows, t optimistic.

| VUSTX input | side | n | mean trade | mean all windows | hit | t |
|---|---|---|---|---|---|---|
| yahoo-adj (26a original input) | SPY | 24 | +0.49% | +0.20% | 54% | 0.47 |
| yahoo-adj (26a original input) | TLT | 48 | +0.87% | +0.17% | 71% | 3.47 |
| corrected VUSTX total return | SPY | 27 | +0.54% | +0.20% | 59% | 0.60 |
| corrected VUSTX total return | TLT | 39 | +0.63% | +0.17% | 69% | 2.16 |

## Return split by side (sum of daily strategy returns, before costs)

| VUSTX input | from TLT days | from SPY days |
|---|---|---|
| yahoo-adj (26a original input) | +41.8% | +19.4% |
| corrected VUSTX total return | +24.6% | +22.1% |

## For the record: 2026-12-26 (b) older-data check (trend + sleeve; close-to-close, already REJECTED)

| VUSTX input | variant | ret | CAGR | Sharpe | maxDD | trades |
|---|---|---|---|---|---|---|
| yahoo-adj (26a original input) | trend | +315.5% | +16.2% | 0.70 | -42.3% | 30 |
| yahoo-adj (26a original input) | combo | +556.2% | +21.9% | 0.87 | -33.3% | 70 |
| corrected VUSTX total return | trend | +315.5% | +16.2% | 0.70 | -42.3% | 30 |
| corrected VUSTX total return | combo | +520.1% | +21.2% | 0.85 | -33.3% | 68 |

## Verdict (written after the run)

- The original 26a older-data numbers are reproduced exactly with the Yahoo-adjusted input (+75.3% / Sharpe 0.93 /
  -12.4% / 73 trades), so the difference below is only the VUSTX correction.
- Corrected: +52.4% / CAGR +4.5% / Sharpe 0.73 (0.63 above T-bills) / max DD -13.0% / 67 trades. About 40% of the
  logged older-data return was the fake month-end dividend jump; the TLT side's contribution falls from +41.8% to +24.6%
  and its event t-stat from 3.47 to 2.16. The SPY side is unchanged in substance (t ~0.5, weak in 1993-2002).
- The corrected TLT side still beats ordinary 5-day windows (VUSTX still gains +0.13%/day on the last trading day vs
  +0.03% on other days after the fix: the genuine Treasury month-end effect from run 2026-12-30a), so the older-data
  check still supports the strategy, more weakly.
- **WATCH stands** (not downgraded), with the older-data figure corrected to Sharpe 0.73 (0.63 above T-bills). Its main
  2002+ results used real TLT/SPY ETF prices and are unaffected. The reviewer's caveat (much of it may be the plain
  turn-of-month / Treasury month-end calendar effect) remains, and the corrected TLT edge overlaps with 30a's effect.
- 26b (H-b) older-data combo: Sharpe 0.87 -> 0.85, CAGR 21.9% -> 21.2%; already REJECTED (fill model), unchanged.

## Other logged runs whose older-data checks used Yahoo-adjusted Vanguard NAVs (not re-run)

- 2026-12-16e (H24, 2x trend with IEF/TLT risk-off; VFITX/VUSTX spliced): holds bonds for weeks-months at a time, so
  most month ends inside a stay are counted once either way; bias only at entry/exit dates; cannot change REJECTED.
- 2026-12-28a (H41, TLT > 100-day SMA; VUSTX 1986-2002): long continuous holds (71% exposure); same reasoning, small
  effect, and the verdict rests on the 2003+ failure; REJECTED unaffected.
- 2026-12-28c (H43, IEF/TLT for 3 days after VIX jumps; VFITX/VUSTX): short holds, so any hold spanning a month end gets
  a whole month of coupon - the older Sharpe (4.27 raw, 0.53 above T-bills) and older event t 1.92 are probably inflated;
  that only flatters an idea already REJECTED on main data, so the verdict cannot change (the "existed in 1990-2002"
  remark in the LOG should be treated as unreliable).
- 2026-12-30b (H48, monthly Treasury carry; VFISX/VFITX/VUSTX): monthly holds filled at the next day's NAV, held through
  month ends almost continuously (IEF proxy 119 of 129 months); bias small; REJECTED unaffected.
