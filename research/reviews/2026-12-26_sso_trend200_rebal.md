# Review: sso_trend200 + month-end rebalancing sleeve (proposed v2 of sso_trend200_v1), 2026-12-26

**Verdict: FAIL** (claimed tier: HIGHER-RISK. The strict tier fails anyway: test Sharpe 0.71 < SPY 0.74 and max drawdown −22.4% > 20%.)

Reviewed: `research/runs/2026_12_26a_rebalancing_flows.py`, `research/runs/2026_12_26b_trend_plus_rebalancing.py` and their
results in `research/runs/results/`. No LOG entry or frozen folder existed yet. Both scripts were rerun and reproduce the
reports (one grid cell differs by 0.1 pt). Independent checks are in the scratch scripts listed at the end.

## Checks

1. **Lookahead: PROBLEM (fills).** The signal is clean. I randomly scaled all prices after each decision day (30
   signals) and none of the signals changed. Every signal falls on position 5-from-month-end. The MTD base is the
   previous month's final close (26a:44). `cumcount(ascending=False)` (26a:39) needs the month's last trading day, and
   the NYSE calendar provides that in advance. Only unscheduled closures could shift it (e.g. Sandy, Oct 2012, by about
   2 days), which is negligible. The problem is the fill model. 26b:39 (`h = w.shift(1)` on close-to-close returns)
   fills at the **same close** the signal is computed from. That breaks PROTOCOL rule 6 (decide at close, trade at the
   next open). It is also more lenient than the frozen v1, which was tested one full day late. Sleeve entries are made
   right after sharp month-end moves, so the overnight gap after the decision is large and the close fill captures it.
   Examples: 2026-11-20 SPY entry +4.7% cc vs −0.3% from the next open; 2022-10-24 TLT entry +2.9% vs +0.5%. The test
   sleeve excess is +12.1% (sum) with close fills and +3.5% with next-open fills.
2. **Data: OK, with caveats.** Yahoo adjusted data. OHLC is consistent: open/close decomposition matches close-to-close
   to 1e-16 for SPY/TLT/SSO. Before 2006-06 the 2x leg is simulated as 2×SPY − 0.9%/yr. Unlike v1, the T-bill
   financing cost is not subtracted, so the simulation is slightly optimistic for 2002–06 (train only). VUSTX stands in
   for TLT in the older check (close-only). The final partial month (data ends 2026-12-24) is treated as ending on
   Dec 24. It produced no trade, but the live code must use the exchange calendar.
3. **Overfitting: PROBLEM.**
   - K=5 is the edge of the grid. K=1–3 are all weak on train (Sharpe ≤ 0.36), so the choice says "a longer window
     works", not "the rebalancing signal works".
   - The D signal adds nothing over an unconditional calendar hold. With next-open fills, the idle-cash sleeve "always
     hold SPY for the same last-5-day window" beats the D signal on train (CAGR 12.6% vs 11.8%), validation (23.4% vs
     21.0%) and test (13.0% vs 11.4%). This is the turn-of-month effect, a calendar family the LOG lists as exhausted
     (REJECTED 2026-12-05). I am not proposing that variant, because it was seen after the test.
   - Concentration in the combo's test period: 8 sleeve episodes, and the **best 3 give 99% of the sleeve's added
     return**. The best one (2026-11-20, +6.1%) is five weeks old and is mostly the overnight gap from item 1.
   - Train: 39 episodes, best 3 = 82%. Validation: 10 episodes, best 3 = 77%.
   - 2008 alone adds +30.4 pts to the combo (two episodes, Oct–Nov 2008: +11.2% and +19.4%). Without 2008, the train
     CAGR gain falls from +2.9 to +0.8 pts/yr (Sharpe 0.58→0.68 becomes 0.62→0.65). 2008 is not in the test, so it does
     not drive the test headline. It does drive the train/full-history case.
   - Trend family: this is the 4th 2× S&P trend variant (H24 IEF/TLT, H27 GLD, and now this). The 2022 → test window has
     already been inspected for this trend rule (H24/H27, LOG 2026-12-16/17).
4. **Costs and fills: PROBLEM.** 2 bps per side is reasonable for SPY/TLT/SSO, and the cc result survives 2× costs
   (test CAGR 14.3% vs SPY 12.1%). The fill timing is the problem. Close fills are also hard to get for a ~$500
   fractional account, because Alpaca fractional orders are, to my knowledge, day-TIF market/limit only (no MOC/OPG).
   PDT does not apply: there are no same-day round trips.
5. **Recompute: headline numbers reproduced, but they do not hold under realistic fills.**

   | Test 2022-02 → 2026-12 | CAGR | Sharpe | maxDD | trades |
   |---|---|---|---|---|
   | combo, close-to-close (as reported) | +14.6% | 0.71 | −22.4% | 23 |
   | combo, close-to-close, 2× costs | +14.3% | 0.70 | −22.9% | 23 |
   | **combo, next-open entry/exit** | **+11.4%** | 0.59 | −26.9% | 23 |
   | combo, next-open, 2× costs | +11.2% | 0.58 | −27.4% | 23 |
   | combo, next-open entry + month-last-close exit | +11.2% | 0.58 | −26.5% | 23 |
   | combo, one day late (v1's convention) | +9.6% | 0.51 | −33.5% | 23 |
   | trend only, next-open | +10.6% | 0.56 | −27.6% | 15 |
   | SPY buy & hold | +12.1% | 0.74 | −22.1% | — |

   Corr with SPY (test): combo 0.67, trend only 0.65. Sleeve trades (combo, cc counting): train 39, val 10, test 8.
   The sleeve alone (26a) reproduced: test +17.9%, Sharpe 0.60, 38 trades, corr 0.15. 26a uses next-open entry via
   `base.run`, so the sleeve-alone numbers are fill-honest.
6. **Bar (HIGHER-RISK): FAIL.**
   - Rule 1 (validation, ≥30 trades): OK.
   - Rule 2 (test CAGR > SPY, also at 2× costs): OK only with same-close fills. **Fails** with next-open fills
     (11.4% vs 12.1%) and with one-day-late fills (9.6%).
   - Rule 3: OK. Test DD −22 to −34%. Older data 1993–2002 with next-close fills: CAGR 21.7–21.9% vs SPY 9.8%, DD −30
     to −33%.
   - Rule 4 (realistic fills): **Fails** as tested.
   - No frozen v2 folder or strategy.py exists to check.

## What would need to change
- Retest the combination as a new hypothesis with PROTOCOL fills for both legs: decide at close, trade at the next open,
  or one day late as in v1. Report it against SPY on the same window. On my re-implementation it does not beat SPY's
  test CAGR.
- Show that the D signal beats the unconditional month-end calendar hold. Right now it does not, so the "rebalancing
  flows" label is not supported over the exhausted turn-of-month family.
- Treat the test edge as resting on 3 episodes and wait for new data (forward-track like H27) rather than freezing.

Scratch scripts (not part of the repo): `/tmp/claude-0/s/195847572218/scratchpad/rev.py`, `rev2.py`, `dbg.py`, `old.py`.
