# Research log (newest at the bottom)

## 2026-12-05: baseline
- TJR rules on ES/NQ, 20 days of 1m data: 3 trades, +4.9R. Too few trades to judge. Ablations:
  removing the 1m continuation step → −4.8R; removing the ES/NQ alignment filter → +2.9R.
- Lab (EMA cross, Donchian, RSI pullback, MACD+trend, Bollinger): BTC/ETH 1h, 0/10 passed validation.
  SPY/QQQ daily, 7/10 passed; all positive on test, none beat buy-and-hold total return,
  all had lower drawdowns. Verdict: WATCH (SPY RSI(2) pullback: +52% test, −7% max DD).

## 2026-12-05: TJR rules on QQQ/SPY, 9 years of 1m data (Alpaca SIP)
- Hypothesis: TJR's rules (tjr.py, unchanged) have an edge; QQQ stands in for NQ, SPY for ES.
- Data: 1m bars with extended hours, 2018-01-02 to 2026-12-04 (2,244 days). Costs: no commission, 0.01/share
  slippage per side. Asia/London levels come from after-hours/pre-market only (ETFs don't trade overnight).
- Results (no tuning; OOS = last 30% of days, from 2024-04-01):

  | | Trades | Win | Payoff | Avg R | Total R | Max DD | PF |
  |---|---|---|---|---|---|---|---|
  | All | 408 | 29% | 2.35 | −0.025 | −10.0 | −51.0 | 0.97 |
  | In-sample 70% | 286 | 27% | 2.27 | −0.111 | −31.7 | −51.0 | 0.85 |
  | OOS 30% | 122 | 34% | 2.50 | +0.178 | +21.7 | −13.1 | 1.26 (t=1.05) |

- Ablations: removing the alignment filter → −69R (the only rule that clearly helps); no 1m continuation → −14R;
  BOS only → −23R; 10:30 cutoff → +5R (noise, not adopted); 11:30 → −28R. 3 of 9 years positive.
- TJR claims 64% wins at about 1.33:1 (about +0.49R/trade). Not reproduced: 29% wins at 2.35:1, about 0R/trade.
- Verdict: **REJECTED** on QQQ/SPY. No edge over 408 trades. A futures test (real overnight sessions) is the only
  open question left. Full report: results/tjr_backtest.md.

## 2026-12-05: overnight drift, turn-of-month, dual momentum (re-tests) + IBS mean reversion (new)
- Note: earlier runs tested the first three but could not push, so their work was lost. These are clean re-tests.
- Data: Yahoo daily OHLC, split/dividend-adjusted, 2000-01 to 2026-12-04 (GEM from 2004-01). Split by date 60/20/20
  (test ≈ 2021-07 → 2026-12; GEM test 2022-05 → 2026-12). Costs: $0 commission + 2 bps per side on every weight
  change; doubled = 4 bps. Signals act at the next open, except calendar rules and the unconditional overnight hold.
  Cash earns 0% (a T-bill yield would add a little to the low-exposure strategies). Params picked on train Sharpe only.
  Script: `research/runs/2026_12_05_etf_effects.py`.
- Hypotheses and grids:
  1. **Overnight-only**: buy at close, sell at next open. Filter ∈ {none, close > 200d SMA, prior day down}. SPY/QQQ/IWM.
  2. **Turn-of-month**: hold from close of the N-th last trading day to close of the M-th day of the next month, N 1–5 × M 1–4.
  3. **Dual momentum (GEM)**: month-end, if SPY's L-month return > SHY's, hold the better of SPY/EFA, else bond.
     L ∈ {3,6,9,12} × bond ∈ {AGG, IEF, TLT}.
  4. **IBS mean reversion (new)**: IBS = (C−L)/(H−L). Enter next open after IBS < thr; exit next open after the exit signal.
     thr ∈ {0.1,0.2,0.3} × exit ∈ {close > prior high, IBS > 0.7, 1 day} × 200d trend filter on/off (18 combos).
- Results (return | Sharpe | max DD | trades). B&H = buy and hold the same ETF (SPY for GEM) over the same period:

  | Strategy (chosen params) | Val | Val pass | Test | Test B&H |
  |---|---|---|---|---|
  | Overnight SPY (down-day) | −11.7% \| −0.18 | no | +17.9% \| 0.43 \| −14.3% \| 627 | +79.0% \| 0.72 \| −24.5% |
  | Overnight QQQ (SMA200) | +27.4% \| 0.46 | no | +19.5% \| 0.39 \| −17.3% \| 1029 | +85.9% \| 0.61 \| −35.1% |
  | Overnight IWM (SMA200) | +42.1% \| 0.79 | yes | +9.0% \| 0.21 \| **−23.4%** \| 849 | +31.6% \| 0.34 \| −31.9% |
  | Turn-of-month SPY (N5, M1) | +45.2% \| 0.88 | yes | +13.2% \| 0.34 \| −11.9% \| 65 | +79.0% \| 0.72 \| −24.5% |
  | Turn-of-month QQQ (N1, M3) | +31.7% \| 0.62 | yes | +10.8% \| 0.27 \| −11.9% \| 65 | +85.9% \| 0.61 \| −35.1% |
  | Turn-of-month IWM (N5, M2) | +20.4% \| 0.36 | no | +28.5% \| 0.48 \| −19.3% \| 64 | +31.6% \| 0.34 \| −31.9% |
  | Dual momentum (L3, IEF) | +54.1% \| 0.78 | yes | +46.7% \| 0.73 \| −15.0% \| 21 | +87.7% \| 0.89 \| −18.8% |
  | IBS SPY (0.1, IBS>0.7) | +26.7% \| 0.48 | no | +41.3% \| 0.68 \| −9.3% \| 111 | +79.0% \| 0.72 \| −24.5% |
  | IBS QQQ (0.3, 1 day) | +113.2% \| 1.16 | yes | +47.8% \| 0.59 \| −19.1% \| 277 | +85.9% \| 0.61 \| −35.1% |
  | IBS IWM (0.2, 1 day) | +1.6% \| 0.08 | no | +9.4% \| 0.21 \| −28.4% \| 224 | +31.6% \| 0.34 \| −31.9% |

- Doubled costs (4 bps/side), test: TOM SPY +10.3% / 0.28; GEM +45.5% / 0.72 / −15.0%; IBS QQQ (same params)
  +32.3% / 0.44 / −19.7%.
- Verdicts:
  - Overnight-only: **REJECTED**. Costs on a daily round trip eat the overnight premium. The one validation pass (IWM)
    collapsed on test (Sharpe 0.21) and broke the 20% drawdown limit.
  - Turn-of-month: **REJECTED**. Positive with low drawdown, but test Sharpe is less than half of buy and hold on SPY and QQQ.
  - Dual momentum: **WATCH**. Passed validation, solid test (Sharpe 0.73, DD −15%), robust to doubled costs, 93 trades
    in total. But it did not beat SPY buy and hold on test (Sharpe 0.89, DD −18.8%). Not a candidate.
  - IBS mean reversion: **REJECTED** as tested. Only QQQ passed validation (3 tickers tried, so some selection luck).
    Its test Sharpe (0.59) is only equal to buy and hold, the drawdown (−19.1%) sits at the limit, and at doubled
    costs it falls to 0.44 with −19.7% DD. Not robust enough.
- No new candidates; nothing frozen. The best existing idea is still RSI(2) pullback on SPY (WATCH).

## 2026-12-07: RSI(2)+dual-momentum portfolio, volatility-targeted SPY (weekly recap recommendation 2)
- Data and method as on 2026-12-05 (Yahoo adjusted daily, 2 bps per side, decide at close, trade at next open), on the
  common 2004-01 → 2026-12 window: train →2017-09, validation →2022-04, test 2022-05→2026-12.
  Script: `research/runs/2026_12_07_portfolio_voltarget.py`.
- **H5 portfolio**: 50/50 (fixed in advance, not tuned) RSI(2) pullback SPY sleeve + GEM sleeve, rebalanced at
  month-end. Sleeve params chosen on train: RSI entry < 20 (of 5/10/20/30) with 200d trend filter and exit > 55;
  GEM 3-month lookback with IEF. Train correlation between the sleeves: 0.40.
- **H6 volatility target**: SPY weight = min(1, target / realized vol), rebalanced only on moves > 0.10. Grid: target
  {10,12,15%} × lookback {20,60} × 200d trend filter (12 combos). Chosen: 15%, 20 days, trend filter on.

  | (return \| Sharpe \| max DD \| trades) | Validation | Test | Test, 2× costs |
  |---|---|---|---|
  | H5 50/50 RSI(2)+GEM | +29.1% \| 0.62 \| −11.6% | +39.5% \| **0.91** \| −8.3% \| 99 | +32.5% \| 0.84 \| −10.2% |
  | H6 vol-target SPY | +40.9% \| 0.69 \| −15.4% | +48.6% \| 0.87 \| −10.7% \| 12 | +48.0% \| 0.86 \| −10.7% |
  | RSI(2) SPY sleeve alone | +6.8% \| 0.21 (fail) | +30.8% \| 0.86 \| −7.2% \| 78 | |
  | SPY buy & hold | +77.8% \| 0.72 \| −33.7% | +87.7% \| 0.89 \| −18.8% | |

- Verdicts:
  - H5: **CANDIDATE, FROZEN v1** (`strategies/frozen/rsi2_gem_portfolio_v1/`). It meets every protocol test, but only
    just: test Sharpe 0.91 vs 0.89, and at 2× costs 0.84, below buy and hold. Drawdown is less than half of buy and
    hold's, but so is the return (CAGR 7.5% vs 14.7%).
  - H6: **WATCH**. Robust to costs and has a much smaller drawdown, but its Sharpe (0.87) does not beat buy and hold.
    It is a good third sleeve to test with H5 next.
  - Side finding: with honest next-open fills, RSI(2) SPY alone **fails validation** on 2004+. The earlier WATCH entry
    (lab.py fills at the same close) is weaker than it looked.

## 2026-12-07: 20/50-day SMA crossover (Ray Fu "beginner" bot), quick check
- Rules as in the video: long when SMA20 > SMA50, flat otherwise; decide at close, hold next day; 5 bps/side.
  Yahoo adjusted daily, 2005 → 2026-12. No tuning (video's parameters). Test = last 20% of days.

  | Symbol | Period | Crossover CAGR / Sharpe / max DD | Buy & hold CAGR / Sharpe / max DD |
  |---|---|---|---|
  | AAPL | all | +18.0% / 0.84 / −41% | +31.0% / 1.01 / −61% |
  | AAPL | test | +7.6% / 0.48 / −29% | +22.1% / 0.87 / −33% |
  | SPY | all | +5.3% / 0.50 / −29% | +10.5% / 0.62 / −55% |
  | SPY | test | +6.5% / 0.61 / −19% | +17.3% / 1.05 / −19% |
  | QQQ | all | +8.1% / 0.60 / −27% | +14.4% / 0.73 / −53% |
  | QQQ | test | +11.0% / 0.75 / −18% | +20.9% / 0.96 / −23% |

- About 50–60 round trips per symbol over 21 years.
- Verdict: **REJECTED**. Roughly half of buy & hold's return everywhere, with lower Sharpe; the drawdown benefit
  disappears in the test period. Consistent with the 2026-12-05 lab result for EMA crossovers.

## 2026-12-07 (daily run): multi-asset trend (GTAA) and 3-sleeve portfolio
- Method as before: Yahoo adjusted daily, 2 bps per side, decide at close and trade at the next open, 60/20/20 date split.
  Judged against the raised qualifying bar. Script: `research/runs/2026_12_07b_gtaa_3sleeve.py`.
- **H7 GTAA (Faber-style trend)**: SPY/EFA/IEF/GLD/VNQ at 1/5 each. At month-end, hold an asset only if it is above its
  L-month SMA, else that fifth goes to cash. Grid L {6,8,10,12} × cash {0%, SHY}. Train picked L=6 with SHY
  (all 8 combos had train Sharpe 0.69–0.88, so the result is not sensitive to L). Window 2005-01 → 2026-12, test 2022-07 →.
- **H8 3-sleeve**: RSI(2) SPY + GEM + vol-target SPY, 1/3 each, monthly rebalance. All parameters fixed from the earlier
  2026-12-07 run, with no new tuning. Window 2004-01 →, test 2022-05 →.

  | (return \| Sharpe \| max DD \| trades) | Validation | Test | Test 2× costs | SPY B&H test |
  |---|---|---|---|---|
  | H7 GTAA | +15.7% \| 0.54 | +44.3% \| 1.12 \| −8.8% \| 37 | +43.6% \| 1.11 \| −8.8% | +101.8% \| 1.06 \| −18.8% |
  | H8 3-sleeve | +32.6% \| 0.66 | +43.2% \| 0.96 \| −7.8% \| 111 | +41.1% \| 0.93 \| −7.9% | +84.8% \| 0.87 \| −18.8% |

- Bar check: both passed validation, beat B&H Sharpe at 2× costs, and kept drawdown under 20%. Both **miss the +0.10 Sharpe
  margin** (H7 +0.06, H8 +0.09). Both also miss rule 4: returns are about half of B&H's, and the drawdown is about half
  but without a +0.20 Sharpe edge.
- Verdicts: **H7 WATCH**, **H8 WATCH**. Not frozen. Both deliver the same thing: about half of SPY's drawdown for about
  half its return, at similar risk-adjusted performance. None of the trend or rotation ideas so far beat SPY by a clear margin.

## 2026-12-08: sector short-term reversal; bond/gold RSI(2) mean reversion (first short-term-focus run)
- Method: Yahoo adjusted daily, 2 bps per side (2× = 4 bps), decide at close and trade at the next open, 60/20/20 by date.
  Benchmark SPY buy and hold. Script: `research/runs/2026_12_08_sector_reversal_tlt_gld.py`.
- **H9 sector reversal**: 9 SPDR sector ETFs. Every H days, buy the k worst over N days, equal weight, hold H days.
  Grid N {3,5,10} × k {1,2} × H {3,5}. Chosen: N=5, k=2, H=3. Data 1999 →, test 2021-05 →.
- **H10 bond/gold mean reversion** (picked for low S&P correlation): RSI(2) < lo → buy; exit when RSI > 55 or after
  10 days. Grid lo {5,10,20} × 200d trend filter. Run on TLT and GLD separately, plus a fixed 50/50 of both sleeves.
  Test 2022-07 →.

  | (return \| Sharpe \| max DD \| trades) | Validation | Test | Test 2× costs | Corr w/ SPY (test) |
  |---|---|---|---|---|
  | H9 sector reversal | +133.7% \| 0.77 \| −48.3% (pass) | +60.9% \| 0.53 \| −21.7% \| 568 | +43.6% \| 0.43 | 0.79 |
  | H10 TLT (lo 20) | +2.9% \| 0.12 (fail) | −7.2% \| −0.15 \| −19.3% \| 95 | −10.6% \| −0.26 | 0.18 |
  | H10 GLD (lo 10, trend) | +8.8% \| 0.34 (fail) | +10.8% \| 0.41 \| −12.4% \| 30 | +9.4% \| 0.37 | 0.11 |
  | H10 50/50 TLT+GLD | +6.1% \| 0.27 (fail) | +1.9% \| 0.11 \| −10.4% \| 125 | −0.6% \| 0.00 | 0.20 |
  | SPY B&H (H9 window / H10 window) | | +87.5% \| 0.75 \| −24.5% / +96.9% \| 1.02 \| −18.8% | | 1 |

- Verdicts:
  - H9: **REJECTED**. It passed validation, but its −48% drawdowns in train and validation are far over the limit. The test
    Sharpe (0.53) is below SPY's, the drawdown (−21.7%) breaks 20%, and the 0.79 correlation means it is mostly the market.
  - H10: **REJECTED**. Uncorrelated with stocks (0.1–0.2) as hoped, but there is no edge. The RSI(2) bounce that works a
    little on SPY doesn't carry over to bonds or gold.
- Takeaway: low correlation alone isn't enough. Next swing ideas should be event- or flow-based (FOMC/CPI days,
  options expiration, index rebalances) rather than more price-pattern mean reversion.
- Practice bot: the first scheduled GitHub run fired today (the 12:13 ET backup slot, 48 min late) and correctly did nothing.

## 2026-12-09: options-expiration week and pre-holiday effect (event/calendar swing ideas)
- The planned intraday run is **blocked**: this environment's Alpaca keys are still rejected (HTTP 401), so the 1-minute
  data can't be downloaded. The GitHub bot's keys are separate and work. Did a swing run instead.
- Method: Yahoo adjusted daily, 2 bps per side, 60/20/20 by date (test ≈ 2021-07 →). Calendar rules are known in
  advance, so entering at the close is allowed. Benchmark: buy and hold of the same ETF.
  Script: `research/runs/2026_12_09_opex_preholiday.py`.
- **H11 opex week** (Stivers & Sun 2013): hold over the week containing the 3rd Friday. Grid entry {prior Fri close,
  Mon close} × exit {opex Fri, next Mon}.
- **H12 pre-holiday** (Ariel 1990): hold the last N days before a US market holiday. Grid N {1,2,3} × exit {pre-holiday
  close, first close after}.

  | (return \| Sharpe \| max DD \| trades) | Validation | Test | Test 2× costs | B&H test | Corr SPY |
  |---|---|---|---|---|---|
  | H11 SPY | +0.0% \| 0.04 (fail) | −16.0% \| −0.37 \| −20.5% \| 65 | | +82.9% \| 0.74 | 0.46 |
  | H11 QQQ | +18.4% \| 0.36 (fail) | −22.4% \| −0.38 \| −25.9% \| 65 | | +90.1% \| 0.63 | 0.44 |
  | H11 IWM | +1.7% \| 0.08 (fail) | −23.5% \| −0.46 \| −26.1% \| 65 | | +32.7% \| 0.35 | 0.34 |
  | H12 SPY (N3, post) | +21.5% \| 0.68 (pass) | +15.7% \| 0.48 \| −7.3% \| 48 | +13.5% \| 0.42 | +82.9% \| 0.74 | 0.35 |
  | H12 QQQ (N3, pre) | +14.4% \| 0.47 (fail) | +31.4% \| 0.72 \| −6.7% \| 52 | +28.7% \| 0.67 | +90.1% \| 0.63 | 0.28 |
  | H12 IWM (N3, post) | +32.4% \| 0.76 (pass) | +13.9% \| 0.35 \| −15.4% \| 48 | +11.7% \| 0.30 | +32.7% \| 0.35 | 0.30 |

- Verdicts:
  - H11 opex week: **REJECTED**. Negative in the test on all three ETFs. The published effect has not held up recently.
  - H12 pre-holiday: **WATCH** (SPY, IWM). It is real-looking and positive, with low correlation (about 0.3) and small
    drawdowns, but it is in the market only about 15% of the time, so its Sharpe can't beat buy and hold. Possibly useful
    later as one piece of a combined calendar strategy that holds nothing on most days. (QQQ looked best on test but
    failed validation, and isn't counted.)
- Next: fix the environment's Alpaca keys so intraday runs can proceed. The swing queue has FOMC-day drift (needs a
  hand-checked list of FOMC dates) and index-rebalance effects.

## 2026-12-10: opening-range breakout (first run of the day-trading focus, on GitHub)
- Ran on the new GitHub workflow `research-intraday.yml` (1-minute Alpaca SIP bars, SPY and QQQ, 2018-01 → 2026-12-09,
  about 2,240 sessions). Script: `research/runs/2026_12_10_orb.py`; full report: `research/runs/results/2026_12_10_orb.md`.
- **H13 ORB, long only**: range = first N minutes; buy the next bar's open after a 1-minute close above the range high
  (no entries after 15:00); stop at range low or midpoint; target none or 2R; else exit at the close. Full account per
  trade, PDT cap (3 day trades per rolling 5 days) built in, 3 bps per side. Grid N {5,15,30} × stop × target = 12.

  | (return / Sharpe / max DD) | Chosen | Validation | Test | Test trades | Test 2× costs | B&H test | Corr SPY |
  |---|---|---|---|---|---|---|---|
  | SPY | N15, stop low, no target | −10.6% / −1.50 / −17.0% (fail) | −21.9% / −2.60 / −22.6% | 242 | −32.4% / −4.08 | +21.9% / 0.72 / −16.4% | 0.03 |
  | QQQ | N5, stop low, no target | −10.6% / −0.99 / −12.3% (fail) | −14.8% / −0.79 / −27.0% | 247 | −26.5% / −1.56 | +28.7% / 0.71 / −19.7% | 0.42 |

- Verdict: **REJECTED**. All 24 train combinations lost money (best −5.5%). About 140 trades a year at 3 bps a side
  costs roughly 8% a year, and the breakout itself has no edge left in long-only form on these ETFs. The published QQQ
  result relies on trading both directions and on leverage, neither of which a $500 account can do.
- Next intraday ideas: last-30-minute momentum (direction set by the first 30 minutes), gap fade after large gaps,
  VWAP reversion. All trade far less often, so costs bite less.

## 2026-12-10 (b): intraday momentum, gap-down fade, VWAP reversion (GitHub run 48578648369)
- Same data, costs (3 bps/side), PDT cap, 60/20/20 split and one-trade-per-day rules as H13. Long only.
  Script: `research/runs/2026_12_10b_intraday_trio.py`; report: `research/runs/results/2026_12_10b_intraday_trio.md`.
- **H14 intraday momentum** (Gao et al. 2018): if prior close → 10:00 return > θ, hold the last 30 minutes.
- **H15 gap-down fade**: buy at 09:31 after a gap down of at least g; exit at gap fill or the close; optional stop.
- **H16 VWAP reversion**: buy the first close at least k below VWAP (10:00–15:00); exit back at VWAP or the close.

  | (return / Sharpe / max DD) | Chosen | Validation | Test | Test trades | Corr SPY | Total trades |
  |---|---|---|---|---|---|---|
  | H14 SPY | θ 0.5%, filter on | −4.4% / −2.76 (fail) | −4.9% / −2.30 / −5.5% | 49 | −0.04 | 251 |
  | H14 QQQ | θ 0.5%, filter on | −7.5% / −3.53 (fail) | −6.7% / −2.39 / −7.2% | 65 | 0.01 | 342 |
  | H15 SPY | gap 1.5%, exit close, stop | +2.4% / 1.20 (pass) | −0.8% / −0.10 / −4.3% | 6 | 0.24 | 49 |
  | H15 QQQ | gap 1.5%, exit close | +3.4% / 0.78 (pass) | −1.5% / −0.11 / −6.9% | 22 | 0.27 | 94 |
  | H16 SPY | k 0.8% | −4.6% / −1.09 (fail) | −7.6% / −0.89 / −10.5% | 35 | 0.21 | 225 |
  | H16 QQQ | k 0.8%, stop | −9.2% / −1.32 (fail) | +0.5% / 0.08 / −5.8% | 77 | 0.16 | 433 |
  | B&H test SPY / QQQ | | | +21.9% / 0.72 / −16.4% · +28.7% / 0.71 / −19.7% | | | |

- Verdicts: **H14 REJECTED** (the published last-half-hour effect is gone after costs on ETFs). **H15 REJECTED**
  (passed validation but slightly negative in test, and under 100 trades in total). **H16 REJECTED**.
- Pattern after 5 day-trading ideas (TJR, ORB, H14–H16): long-only same-day trading on SPY/QQQ with a $500 account
  and the PDT cap shows no edge after costs. The constraints (no shorting, 3 trades per 5 days) remove most of what
  published intraday edges rely on.

### Recommendations / next steps
- Research (doing next, no input needed): two more day-trading families that suit the constraints: (1) FOMC/CPI-day
  intraday drift (few trades, documented effect); (2) the same intraday rules on more volatile liquid ETFs
  (IWM, XLK, SMH, TLT), downloaded via the GitHub workflow. Also a swing combo of the WATCH ideas that are mostly in
  cash (pre-holiday + RSI(2) SPY + gap-down fade held overnight).
- User decision (recommended): if those also fail, rebalance research from 3/4 day trading to half day trading,
  half swing, since swing ideas are the only ones that have produced WATCH results so far.

## 2026-12-10 (c): the same intraday rules on IWM, XLK, SMH, TLT; IWM gap-down fade qualifies (FROZEN v1)
- These are the GitHub runs of H13–H16 on more volatile ETFs, planned as "next" above (reports
  `runs/results/2026_12_10_orb_SPY_IWM_XLK_SMH_TLT.md` and `..._intraday_trio_SPY_IWM_XLK_SMH_TLT.md`). Same rules,
  3 bps/side, PDT cap, 60/20/20 (test 2025-02 → 2026-12-09).
- ORB (H13): all rejected. SMH was the only one positive on train, but it failed validation and lost −33% in test.
  Intraday momentum (H14) and VWAP reversion (H16): all rejected on every ETF.
- **Gap-down fade (H15) on IWM** (chosen: gap ≥ 1.0%, sell at the close, no stop): validation +6.1% / 0.97 / −2.9%;
  **test +27.4% / Sharpe 1.46 / −2.3% max DD, 41 trades** (2× costs: +24.3% / 1.33), against IWM buy and hold at
  +26.9% / 0.73 / −18.6%. Correlation with SPY 0.39. 185 trades in total. XLK passed validation but lost in test (−6.4%);
  SMH and TLT failed validation.
- **Robustness (report only, no re-tuning;** `runs/2026_12_10c_gapfade_iwm_robustness.py`): 8 of 9 years positive.
  All 12 grid neighbours were positive in test (+2.7% to +27.4%). Longest losing streak: 6 trades; worst trade −3.86%.
  But the same fixed rule **doesn't carry over** to other ETFs in test: SPY +7.7% (0.92), QQQ −1.7%, DIA −0.8%,
  XLK −4.5%, SMH −14.0%.
- Verdict: **CANDIDATE, FROZEN v1** (`strategies/frozen/iwm_gap_fade_v1/`). It meets all six rules of the raised bar.
  Main risks: IWM was 1 of 15 combinations tried (selection luck), and the edge is IWM-only and lumpy (2019–2023 were
  roughly flat). Paper trading is the real test.

### Recommendations / next steps
- Research (I'll do next, no input needed): test the gap-down fade on other small-cap and mid-cap ETFs it hasn't seen
  (IJR, VB, MDY, IWN) with the frozen rule unchanged. If it works there too, the "luck" worry shrinks a lot. Also add
  it as a check to the weekly recap.
- **User decision:** paper-trading this needs an **always-on bot**, because GitHub Actions starts jobs up to an hour
  late, too late for a 09:31 entry and a sell at the close. Options: (a) a small cloud server (about $5/month) running
  a new intraday bot against the Alpaca paper account, (b) your own computer during market hours, or (c) wait for the
  cross-ETF check first. I recommend (c), then (a).
- User action: none needed now. This environment's Alpaca keys still return 401 until this session restarts, but
  intraday research runs on GitHub, so nothing is blocked.

## 2026-12-11: out-of-sample check of FROZEN iwm_gap_fade_v1 on unseen 2000–2017 data
- Same fixed rule (gap down ≥ 1.0% → hold open to close), 3 bps/side, PDT cap. Yahoo daily bars, so the entry is the
  09:30 open rather than 09:31. Calibration on 2018–2026 with daily bars: +40.6%, Sharpe 0.53, −22.6% max DD, 176 trades
  (the 1-minute version did better, so daily bars are somewhat pessimistic). Script and report:
  `research/runs/2026_12_11_iwm_gapfade_pre2018.py`, `research/runs/results/2026_12_11_iwm_gapfade_pre2018.md`.

  | IWM (return / Sharpe / max DD) | Strategy | Trades | Buy & hold |
  |---|---|---|---|
  | 2000–2007 | +16.7% / 0.40 / −10.4% | 69 | +81.3% / 0.48 / −38.7% |
  | 2008–2012 | −15.4% / −0.16 / −32.9% | 145 | +21.0% / 0.28 / −54.3% |
  | 2013–2017 | +10.1% / 0.59 / −4.0% | 41 | +88.3% / 0.89 / −25.7% |
  | **All 2000–2017 (unseen)** | **+8.8% / 0.10 / −32.9%** | 255 | +321% / 0.46 / −58.6% |

- Verdict: **FAILED out-of-sample.** Over 18 unseen years it roughly broke even, and in the 2008–2012 high-volatility
  years it fired constantly and fell 33%, past the 20% limit. The 2018–2026 result looks like a good stretch rather than
  a durable edge. The frozen folder stays unchanged (frozen folders are never edited); CANDIDATES.md marks it ineligible.
- Protocol change: an older-data check is now rule 7 of the qualifying bar, so this is caught before freezing.

### Recommendations / next steps
- Research (doing next): FOMC/CPI-day intraday drift; a "mostly in cash" swing combo of the WATCH ideas (pre-holiday +
  RSI(2) SPY). Every candidate now also gets the 2000–2017 check.
- User: nothing needed. No always-on bot is needed while nothing qualifies.

## 2026-12-11 (b): Turnaround Tuesday (same-day) and a "mostly in cash" SPY combo
- Yahoo daily OHLC 2000 → 2026-12, 2 bps per side, 60/20/20 by date (train 2000–2016 also serves as the older-data check).
  Script: `research/runs/2026_12_11b_tuesday_combo.py`.
- **H18 Turnaround Tuesday**: after a down Monday (Monday's close below Friday's by more than m), buy at Tuesday's open and
  sell at Tuesday's close. That is at most 1 day trade a week, so the PDT cap never binds. Grid m {0, 0.5, 1.0}%.
  SPY, QQQ and IWM each reported, with no picking of the best ticker.
- **H17 SPY combo**: hold SPY when either the pre-holiday window (N=3, through the first close after the holiday) or the
  RSI(2) pullback (RSI(2) < 20, above the 200d SMA, exit > 55, next-open fills) is active. Both sets of params are fixed
  from earlier runs, with no new tuning. In cash otherwise (exposure 38%).

  | (return \| Sharpe \| max DD \| trades) | Train 2000–16 (older data) | Validation | Test (2021-07 →) | Test 2× costs | B&H test | Corr SPY |
  |---|---|---|---|---|---|---|
  | H18 SPY (m 1%) | +25.1% \| 0.33 \| −12.7% | +11.9% \| 0.64 (pass) | −4.5% \| −0.49 \| −6.6% \| 21 | −5.3% \| −0.57 | +75.5% \| 0.69 | 0.10 |
  | H18 QQQ (m 0.5%) | +30.9% \| 0.27 \| −16.0% | +27.1% \| 1.08 (pass) | −2.0% \| −0.08 \| −14.4% \| 59 | −4.3% \| −0.19 | +84.2% \| 0.60 | 0.17 |
  | H18 IWM (m 1%) | +22.3% \| 0.23 \| **−22.0%** | +13.5% \| 0.63 (pass) | +7.3% \| 0.47 \| −4.9% \| 38 | +5.7% \| 0.38 | +29.8% \| 0.33 | 0.10 |
  | H17 SPY combo | +73.3% \| 0.40 \| **−27.3%** | +45.7% \| 0.77 (pass) | +35.7% \| 0.69 \| −11.4% \| 114 | +29.6% \| 0.59 | +75.5% \| 0.69 | 0.50 |

- Verdicts:
  - H18 SPY and QQQ: **REJECTED**. They passed validation, then lost in test.
  - H18 IWM: **WATCH**. It beats buy and hold's Sharpe by 0.14 and holds up at 2× costs, but it earns a quarter of buy and
    hold's return without a +0.20 Sharpe edge (rule 4). It also fails the older-data drawdown check (−22% in 2000–2016,
    mostly 2002). Profits are concentrated in crisis years (2008 +20%, 2011 +11%). It is in the market only 3% of days.
  - H17 combo: **WATCH**. Its test Sharpe ties buy and hold (0.69 vs 0.69), and its older-data drawdown (−27%, 2001–02)
    breaks the 20% limit. Combining the two WATCH ideas didn't add up to an edge.
- Pattern: "buy the dip" variants on index ETFs (RSI(2), IBS, gap fade, Turnaround Tuesday) look good in some
  stretches and fail in others, and all of them take their worst losses in long bear markets (2001–02, 2008).

### Recommendations / next steps
- Research (doing next, no input needed): stop testing more dip-buying variants. Next day-trading runs: FOMC-day intraday
  behaviour around 14:00 on the 1-minute data (GitHub). This needs a hand-checked list of FOMC dates; I'll check the dates
  against the data itself, since FOMC days show a large 14:00 volume spike. Also non-equity intraday ideas (GLD/TLT
  around CPI releases) for low correlation.
- User: nothing needed. Nothing qualifies, so no always-on bot is needed yet.

## 2026-12-14: FOMC-day intraday effects (GitHub, 1-minute SIP, 2018 → 2026-12)
- Script `research/runs/2026_12_14_fomc_intraday.py`; report `research/runs/results/2026_12_14_fomc_intraday_SPY_QQQ_IWM_TLT_GLD.md`.
  71 scheduled FOMC statement days from a hand-written list. Date check: median 14:00 volume spike of 5.8× on those days.
  Three days had a weak spike (2020-11-05 was overshadowed by the election, 2024-07-31 and 2026-03-18 were borderline at
  1.4–1.5×), and none were missing, so the list looks right. Costs 3 bps per side, long only, 60/20/20 by date
  (test 2025-03 →). ~8 events a year means fewer than 100 trades, so at best WATCH.
- **H19 pre-announcement drift** (Lucca & Moench 2015): buy at 09:31 (or 12:00), sell at 13:58 before the statement.
- **H20 post-announcement move**: compare 14:29 with 13:59. Either follow an up-move or fade a down-move (threshold
  0 or 0.25%), then buy at 14:30 and sell at the close.
- Results: only 1 of 10 symbol × idea combinations passed validation (H19 TLT, val 0.79), and it lost in test
  (−1.6%). All tests were between −2.3% and +1.2%, with Sharpes far below buy and hold. Across all 71 events, the average
  pre-announcement drift was small and not significant (SPY +0.04%, QQQ +0.08%, IWM +0.14%, t ≤ 1.7). Following the
  post-announcement move lost on stocks (SPY −0.21%/event, IWM −0.33%).
- Verdict: **REJECTED** (H19, H20, all five ETFs). The documented pre-FOMC drift (strong in 1994–2011) has mostly gone
  since 2018, and what remains is too small to survive costs with long-only, same-day trades.

### Recommendations / next steps
- Research (next, no input needed): 9 intraday ideas have now failed on 1-minute ETF data. The next day-trading run tries
  the last untested well-documented family, **overnight-gap continuation on news-heavy days**, using CPI release
  mornings (8:30 ET, monthly). If that fails, I'll write up a frank "day trading under these constraints" summary for
  the weekly recap and suggest moving the mix back toward swing ideas.
- User: nothing needed. Optional: re-enter the Alpaca paper keys in the Default cloud environment (still rejected
  here), so the weekly recap can read the paper account.

## 2026-12-15: gap trading on macro-news mornings (GitHub, 1-minute SIP incl. pre-market, 2018 → 2026-12)
- Script `research/runs/2026_12_15_news_morning_gap.py`; report `research/runs/results/2026_12_15_news_morning_gap_SPY_QQQ_IWM_TLT_GLD.md`.
- News morning = 08:30–08:34 pre-market volume ≥ k × the 08:00–08:29 average. This is known at 08:35, so a live bot
  could use it, and it needs no hand-typed dates. It flagged 54 mornings a year at k=3, including 77% of
  first-Friday (jobs report) mornings, so the detector works.
- **H21**: long only. Either *follow* an up-gap ≥ g or *fade* a down-gap ≥ g: buy at 09:31, sell at the close.
  Grid k {3,5} × mode × g {0.3, 0.6}% = 8. 3 bps per side, PDT cap, 60/20/20 by date (test 2025-03 →).
  Control: the same chosen rule on non-news days.

  | (return / Sharpe / max DD) | Chosen | Validation | Test | Test trades | B&H test | Total trades |
  |---|---|---|---|---|---|---|
  | SPY | k3, follow, 0.6% | +1.5% / 0.37 (fail) | −5.7% / −1.28 / −5.7% | 11 | +19.4% / 0.66 | 75 |
  | QQQ | k5, follow, 0.6% | +2.4% / 0.52 (pass) | −0.5% / −0.18 / −1.7% | 13 | +27.5% / 0.69 | 74 |
  | IWM | k5, fade, 0.3% | +1.5% / 0.28 (fail) | −0.5% / −0.10 / −2.2% | 12 | +26.4% / 0.72 | 85 |
  | TLT | k5, fade, 0.3% | −6.5% / −1.78 (fail) | −1.5% / −0.69 / −2.1% | 15 | −10.0% / −0.48 | 140 |
  | GLD | k5, fade, 0.3% | −3.4% / −0.90 (fail) | −6.1% / −0.93 / −6.1% | 16 | +24.6% / 0.60 | 74 |

- Verdict: **REJECTED** (all five). Only QQQ passed validation, and it lost slightly in test. News mornings don't make
  opening gaps more predictable for long-only same-day trades.

### Day trading under these constraints: where it stands after 10 ideas
- Tested on 1-minute ETF data (2018 → 2026): the TJR rules, opening-range breakout, intraday momentum, gap-down fade,
  VWAP reversion, Fed-day drift and reaction, news-morning gaps, and Turnaround Tuesday, on up to 7 ETFs each.
  **None has a durable edge.** The one that passed the bar (IWM gap fade) failed on 2000–2017 data.
- The likely reasons are structural, not bad luck. The account can't short, can't use leverage, and can make at most
  3 day trades in 5 days. Every round trip costs about 6 bps. The published intraday edges mostly rely on shorting,
  leverage or high frequency, which this setup rules out.

### Recommendations / next steps
- **User decision (recommended):** change the research mix from 3/4 day trading to about **1/4 day trading,
  3/4 swing** (holds of 1–10 days). Swing ideas are the only ones that have produced WATCH results, and they don't
  need an always-on bot. I won't change the protocol's mix without your OK.
- Research (next, no input needed): the next run is a swing idea either way, in line with the current 1-in-4 rule:
  pairs and relative value between related ETFs (IWM vs SPY, XLK vs QQQ), with the 2000–2017 check built in.
- User: optional, as before. Re-enter the Alpaca paper keys in the Default cloud environment so the recap can read the
  paper account.

## 2026-12-16: leveraged index ETF + 200-day trend filter (user asked for more risk and bigger returns)
- Script `research/runs/2026_12_16_leveraged_trend.py`. 2× and 3× daily returns are simulated from SPY/QQQ (L·r −
  (L−1)·T-bill − 0.95%/yr fee), so the test covers 1993 → 2026, including the dot-com crash and 2008. The simulation
  tracks the real ETFs closely: daily correlation 0.996–0.999, and CAGR 0.7–1.5 points/yr above the real SSO, UPRO,
  QLD and TQQQ, so the results are slightly optimistic. Hold while the underlying is above its n-day SMA, else T-bills.
  Trades one full day late, 5 bps per side. Grid L {2,3} × n {100,200}.

  | (CAGR / Sharpe / max DD) | Train | Validation | Test | Test 2× costs |
  |---|---|---|---|---|
  | **2× S&P 500, 200d filter** (chosen) | 1993–2013: +12.7% / 0.61 / −43% | +9.7% / 0.53 / −29% (pass) | 2020-05 →: +16.8% / 0.75 / −42% | +16.5% / 0.74 |
  | 3× S&P 500, 200d filter | +15.8% / 0.58 / −58% | +12.8% / 0.53 / −41% | +22.1% / 0.72 / −57% | |
  | SPY buy & hold | +8.8% / 0.52 / −55% | +10.6% / 0.67 / −34% | +15.5% / 0.93 / −24% | |
  | **2× Nasdaq-100, 200d filter** (chosen) | 1999–2016: +4.8% / 0.31 / −73% | +37.0% / 1.06 / −41% (pass) | 2021-07 →: +14.5% / 0.58 / −44% | +14.3% / 0.58 |
  | QQQ buy & hold | +1.6% / 0.20 / −83% | +26.7% / 1.20 / −29% | +11.5% / 0.58 / −35% | |

- Verdict: **WATCH (higher-risk tier only)**. It does raise long-run returns on the S&P: 12.7% vs 8.8% a year over
  1993–2013, and 16.8% vs 15.5% in test. But that comes from more market exposure, not an edge. The Sharpe is *below*
  buy and hold, drawdowns run −40% to −58%, and there are losing years of −20% to −33% (2000, 2007, 2015, 2022).
  It fails the 20% drawdown limit and the Sharpe rules, so it can't qualify under the current bar. The Nasdaq version
  lost 73% in 2000–02.
- Note for the user: this is the same S&P exposure they already hold long term, just amplified. It is not diversification.

### Recommendations / next steps
- User decision: whether to allow a separate **higher-risk tier** (e.g. a 50% drawdown limit, judged on return rather
  than Sharpe) for a small part of the account. If yes, 2× S&P with a 200-day filter is the best-evidenced option found.
  It runs daily, so the existing GitHub bot can paper-trade it without a new server.
- Research: research mix switched to mostly swing (see PROTOCOL change, 2026-12-16).

## 2026-12-16 (b, c): volatility-managed leverage, leveraged GTAA, and the higher-risk tier
- **Volatility-managed leveraged S&P** (Moreira & Muir 2017; `runs/2026_12_16b_vol_managed_leverage.py`): exposure =
  min(3, target vol / 20-day vol), with an optional 200d filter. Chosen on train: 15% target with the filter, but it
  **failed validation** (Sharpe 0.46). No version beat SPY's test Sharpe (0.68–0.81 vs 0.93). **REJECTED.**
- **Leveraged GTAA** (`runs/2026_12_16c_leveraged_gtaa.py`): the 2026-12-07 trend portfolio at 2× via 2× ETFs, 10 bps
  per side. Test CAGR +10.7%, Sharpe 0.74, −18.7% DD, against SPY's +15.0%, 0.93. Validation Sharpe 0.47, a fail.
  Borrowing and trading costs eat the diversification benefit. **REJECTED.**
- Conclusion: nothing tested beats SPY on a risk-adjusted basis, and leverage only scales risk. For the user's
  "more risk, bigger returns" goal, the simplest sound option is 2× S&P with a 200-day filter. It is now **FROZEN v1
  under a new HIGHER-RISK tier** (PROTOCOL, 2026-12-16): `strategies/frozen/sso_trend200_v1/`. 3× was excluded because
  of its −58% drawdown. The user approved paper trading; the bot was switched (config `sso_trend200_v1`, 50% halt).
  SPY is below its 200-day average today, so the bot sells the IEF and holds cash until SPY recovers above it.

## 2026-12-16 (d, e, f): first 3-in-parallel run — ETF momentum rotation, 2× S&P risk-off asset, Dow stock momentum
Each hypothesis was tested by its own subagent with the standard discipline (Yahoo adjusted daily, next-open or
one-day-late fills, 60/20/20, parameters chosen on train only). Reports are in `research/runs/results/2026_12_16{d,e,f}_*.md`.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H23** momentum rotation, 20 sector/country/bond/gold ETFs, top N monthly (2005 →) | 6-mo lookback, top 2, no abs. filter | −6.3% / 0.02 (fail) | +30.3% / 0.44 / −28.8% (221 trades) | +29.4% / 0.43 | +101.8% / 1.11 / −18.8% | **REJECTED** |
| **H24** 2× S&P 200d trend, risk-off in IEF/TLT/GLD instead of T-bills (2004 →; 1993–2004 with stand-ins as older data) | IEF | CAGR 12.1% / 0.56 (pass) | CAGR 9.5% / 0.50 / −28% | 8.9% / 0.48 | CAGR 15.8% / 0.97 / −19% | **REJECTED** |
| **H25** Dow-30 (2005 list) stock momentum 12-1, top N, SPY 10-mo filter (2005 →) | top 8, filter on | +16.5% / 0.29 (fail) | +32.3% / 0.49 / −19.1% (112 trades) | +29.9% / 0.47 | +86.3% / 0.94 / −18.8% | **REJECTED** |

- H23: it only protects in crashes (2008 +0.3%, 2022 +0.4%) and has trailed SPY in almost every year since 2009. The 12-month
  and absolute-filter variants were worse on train.
- H24: IEF did worse than T-bills in the test because stocks and bonds fell together in 2022 (−41% vs −33%). GLD looked best
  in the test (CAGR 18.1%, Sharpe 0.79) but lost on train, so it is not adopted (choosing it now would be after seeing the
  test). If tried, it must be a pre-registered new hypothesis.
- H25: 29 usable names (old GM has no data, so its 2009 bankruptcy is missing, which flatters the result). Five spin-off days
  were repaired. All six grid combos failed validation. The edge was concentrated in 2005–2017.
- **Side finding on the FROZEN higher-risk strategy `sso_trend200_v1`:** on H24's 2004 → split (test 2022-07 →), its own
  T-bill version earned CAGR 10.4% vs SPY 15.8%, which would **fail** tier rule 2 on that window, although it passed on the
  1993 → split it was frozen on. Its edge over SPY depends on the window. The frozen folder stays unchanged;
  CANDIDATES.md now carries this caveat. The user should weigh it before any real-money decision.

### Recommendations / next steps
- Research (next run, 3 in parallel): (1) stock momentum on a broader point-in-time universe (S&P 100 as of 2005, same
  bias guards); (2) a pre-registered GLD risk-off version of the 2× trend, tested on a fresh split with the 1993–2004
  stand-in data as the older check; (3) the 52-week-high effect on the 20-ETF universe.
- User: nothing needed. No new candidate; the paper bot is unchanged (2× S&P trend, in cash).

## 2026-12-17 (a, b, c): S&P 100 stock momentum, 2× S&P trend with gold risk-off, 52-week-high ETF ranking
Three hypotheses tested in parallel by subagents. Reports are in `research/runs/results/2026_12_17{a,b,c}_*.md`.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H26** stock momentum 12-1, S&P 100 as of 2005 (68 usable names), top N, SPY 10-mo filter | top 20, filter on | +9.3% / 0.21 (fail; all 6 combos ≤ 0.38) | +29.3% / 0.51 / −12.4% (266 trades) | +27.1% / 0.48 | +92.3% / 0.98 / −18.8% | **REJECTED** |
| **H27** 2× S&P 200d trend, risk-off = GLD (pre-registered, no tuning) | — | Sharpe 0.58 (pass) | CAGR +18.4% / 0.80 / −27% (window already seen) | +17.8% | CAGR +16.9% / 1.03 / −19% | **WATCH** |
| **H28** 52-week-high ranking, 20 ETFs, top 3 monthly | monthly, top 3, no filter | +26.1% / 0.46 (fail) | +61.4% / 0.90 / −15.4% (109 trades) | +59.0% / 0.88 | +104.4% / 1.13 / −18.8% | **REJECTED** |

- H26: the member list was reconstructed from memory (sec.gov and web.archive.org are blocked here), and 33 of the 101
  names have no usable Yahoo data, including the GM, Lehman, Kodak and RadioShack bankruptcies. Both biases flatter it,
  and it still fails. Like H25 (Dow 30), simple 12-1 momentum among mega-caps hasn't beaten SPY since about 2010.
  **Large-cap stock momentum family: exhausted.**
- H27: the only clean, never-seen gold data is 2000-09 → 2004-11, where it made CAGR +11.3% / Sharpe 0.65 / −17% vs the
  T-bill version's +8.7% / 0.61 / −14% vs SPY's −4.4% (one bear market, during a gold bull run). Its advantage on
  2022 → 2026 is on a window already looked at when GLD was picked, so it is not untouched-test evidence. The margin
  over SPY there (+1.5 pt/yr) is close to the simulation's known optimism (~0.7 pt/yr). It is **not frozen**. It
  becomes eligible for the higher-risk tier only after ~6–12 months of genuinely new data, tracked forward from today.
- H28: defensive (2008 −2.2% vs −36.8%) but lags in bull markets. In the test even equal-weighting all 20 ETFs beat it.

### Recommendations / next steps
- Research (next run, 3 in parallel), moving to return sources not yet touched:
  (1) **volatility risk premium**: hold the inverse-VIX ETF (SVXY) only when VIX futures are in contango (VIX < VIX3M),
  higher-risk tier, with Feb-2018 and 2020 stress tests; (2) **pairs / relative value**: IWM vs SPY and XLK vs QQQ
  ratio mean reversion (long-only side); (3) **post-earnings drift** on large caps, if an earnings-surprise history is
  obtainable (Alpha Vantage), otherwise skipped.
- Forward-tracking: start a paper-only log of H27 (gold version) next to the frozen T-bill version, so it builds new
  out-of-sample evidence. That's a cheap addition to the weekly recap, with no bot change.
- User: nothing needed.

## 2026-12-22 (a, b, c): SVXY contango filter, ETF pairs reversion, large-cap weekly reversal (queue #1, #2, #6)
Three hypotheses tested in parallel by subagents. Reports are in `research/runs/results/2026_12_22{a,b,c}_*.md`. Queue #3
(post-earnings drift) was skipped because no earnings-surprise history is readily available. No research ran Dec 18–21:
the Dec 18 run hit the account's usage limit, and on Dec 21 the fresh-session research run couldn't push (see
ops/MAINTENANCE_LOG.md).

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H29** SVXY only when VIX/VIX3M < x (real SVXY prices 2011 →, incl. Feb 2018) | x = 0.90, no extra condition | +33.6% / 0.52 (pass) | −31.5% / −0.52 / −39.2% (41 trades) | −34.3% / −0.59 | +66.7% / 1.12 / −18.8% | **REJECTED** |
| **H30** IWM/SPY and XLK/QQQ ratio z-score reversion, long the laggard (2000 →) | N=20, k=1.5, exit at ±0.5 (both) | Sharpe 0.33 / 0.36 / combined 0.49 (fail) | combined +10.4% / 0.21 / −19.1% (174 trades) | Sharpe 0.16 | +74.7% / 0.69 / −24.5% | **REJECTED** |
| **H31** S&P 100 (2005 list) weekly reversal, buy the K worst (2005 →) | K=10, 1 week skipping the last day, no filter | +58.8% / 0.49 (fail) | +40.0% / 0.46 / −25.5% (1,893 trades) | +15.7% / 0.26 (10 bps) | +92.8% / 0.99 / −18.8% | **REJECTED** |

- H29: the contango filter did dodge Feb 2018 (−11% vs SVXY's −90%) and Mar 2020, partly by luck (the ratio had
  already crossed a day or two before). But in 2024–26 it cut the gains without cutting the losses. A close-based filter
  can't protect against an overnight jump. No grid setting had a positive test CAGR.
- H30: the "laggard" leg is long equity about 43% of the time, and the reversion it waits for doesn't pay
  (correlation with SPY 0.62–0.76).
- H31: turnover is very high (about 9,500 entries), so costs decide the result. The train drawdown was −72%. The missing
  bankruptcies (Lehman, GM, Kodak, RadioShack) are exactly what a loser-buying rule would have held. A rough stress
  test drops its train CAGR below SPY's.
- Queue: #1, #2 and #6 moved to Done. Two new documented ideas were added (#10 high-volume return premium, Gervais,
  Kaniel & Mingelgrin 2001; #11 dividend-month premium, Hartzmark & Solomon 2013).

### Recommendations / next steps
- Research (next run): queue #4 Treasury auction cycle (needs auction dates: try TreasuryDirect, else skip), #9
  large-to-small lead-lag (SPY→IWM), #10 high-volume return premium. #5 and #11 need per-stock event dates and come after.
- Honest status: 0 strict-bar strategies after 40+ ideas. The frozen higher-risk 2× S&P trend is still the only usable
  one, with the window caveat. The paper bot is in cash, waiting for SPY to close above its 200-day average.
- User: nothing needed.

## 2026-12-23 (a, b, c): large-to-small lead-lag, high-volume return premium, GDX/GLD ratio reversion (queue #9, #10, #7)
Three hypotheses tested in parallel by subagents. Reports are in `research/runs/results/2026_12_23{a,b,c}_*.md`. Queue #4
(Treasury auction cycle) is blocked because www.treasurydirect.gov isn't allowed by this environment's network settings.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H32** SPY beats IWM by > d → buy IWM for H days (2000 →) | d 0.5%, H 5 | +32.8% / 0.36 (fail) | +32.8% / 0.37 / −29.4% (82 trades) | Sharpe 0.34 | +76.1% / 0.70 / −24.5% | **REJECTED** |
| **H33** high-volume return premium, S&P 100 (2005 list), up day + top-10% own volume, hold 10 days, 5 slots | top 10%, up day, H 10 | +24.4% / 0.33 (fail) | +102.3% / 0.84 / −23.1% (532 trades) | Sharpe 0.62 | +94.3% / 1.00 / −18.8% | **REJECTED** |
| **H34** GDX/GLD ratio z-score reversion, long the laggard (2006 →) | N 60, k 1.5, exit ±0.5 | +31.5% / 0.43 (fail) | +61.1% / 0.76 / −16.9% (42 trades) | Sharpe 0.72 | +109.2% / 1.21 / −18.8% | **REJECTED** |

- H32: it is in IWM 70–84% of the time, so it is mostly just holding IWM. Event study: IWM's catch-up after the signals is
  not significant (t ≤ 1.7, overlapping windows).
- H33: the post-signal 10-day excess return over the equal-weight universe is about 0 (train −0.01%, t −0.07). The good
  test number comes from being 95% long large caps in a bull market, not from volume. This replicates the paper's
  absence in modern large caps.
- H34: low correlation with SPY (0.19), but the train-chosen settings did worst out of sample, and the settings that did
  best in test lost on train. Unstable, so not a usable edge.

### Recommendations / next steps
- Research (next run): queue #5 earnings-announcement premium and #11 dividend-month premium (both need per-stock
  event dates: earnings via Yahoo `get_earnings_dates` / Alpha Vantage, ex-dividend dates via yfinance dividends), and
  #8 insider-buying clusters if Alpha Vantage INSIDER_TRANSACTIONS has enough history. Also add 1–2 new documented ideas.
- Honest status: 46 ideas tested, none passes the strict bar. Only the frozen higher-risk 2× S&P trend (with its window
  caveat) is usable.
- User (optional): allowing www.treasurydirect.gov in the cloud environment's network settings would unblock queue #4.

## 2026-12-24 (a, b, c): dividend-month premium, stock return seasonality, gold safe haven after SPY drops
Three hypotheses tested in parallel by subagents. Reports are in `research/runs/results/2026_12_24{a,b,c}_*.md`. Earnings-based
queue ideas (#3, #5, #8) are on hold: Yahoo's earnings calendar host is blocked here, and Alpha Vantage EARNINGS works but
is only practical for a handful of names per run through the connector (see QUEUE note).

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H35** dividend-month premium: buy 8–15 days before the predicted ex-date, sell after it; S&P 100 (2005 list) | [8,15], no filter | −6.2% / 0.08 (fail) | +43.4% / 0.56 / −17.4% (505 trades) | Sharpe 0.30 | +90.6% / 0.97 / −18.8% | **REJECTED** |
| **H36** same-month return seasonality (Heston & Sadka 2008): top 5 by 10-year same-month average | Y 10, N 5, no filter | +69.0% / 0.55 (pass) | +22.1% / 0.31 / −32.9% (245 trades) | Sharpe 0.26 | +90.6% / 0.97 / −18.8% | **REJECTED** |
| **H37** (new) GLD for 15 days after SPY falls ≥ 2% (Baur & Lucey 2010) | 2%, 15 days | +11.1% / 0.29 (fail) | +24.3% / 0.45 / −23.8% (11 trades) | Sharpe 0.44 | +96.9% / 1.01 / −18.8% | **REJECTED** |

- H35: the predicted ex-dates are accurate (85% within 2 trading days), but the excess return per trade is about 0 after
  2018 (test +0.05%, t 0.25). Price-only, the test is −31%, so the return is mostly the taxable dividend itself.
- H36: the top-minus-bottom seasonality spread is negative in this large-cap universe (Y=5: −1.27%/month, t −2.95).
  The train result rests on 2009, and Y=10 sat in cash through 2008 for lack of history.
- H37: low correlation with SPY (0.20), but no event effect (t −0.44 to 0.64). It just tracks gold's drift.
  Older unseen data (2000–04, gold futures): +3.5%, Sharpe 0.13.
- Queue: #11 moved to Done. New #12 oil-to-stocks lag (Driesprong et al. 2008) and #13 industries lead the market (Hong
  et al. 2007) added.

### Recommendations / next steps
- Research (next run): #12 oil-to-stocks lag, #13 industries-lead, and #5 earnings-announcement premium on ~10 mega-caps
  via Alpha Vantage (small sample, flagged as such).
- Honest status: 49 ideas tested, 0 pass the strict bar. Expected value of further daily runs is now low. The weekly
  recap should put the choice to the user again: keep going, cut frequency, or go live with the higher-risk 2× S&P trend.
- User (optional): an Alpha Vantage API key as a network secret (host www.alphavantage.co) would unblock the earnings
  and insider ideas at scale.

## 2026-12-25 (a, b, c): oil-to-stocks lag, industries lead the market, currency time-series momentum
Three hypotheses tested in parallel by subagents. Reports are in `research/runs/results/2026_12_25{a,b,c}_*.md`.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H38** hold SPY for 5 days when oil's 20-day return (lagged 5 days) < 0, else IEF (Driesprong et al. 2008) | window 20, lag 5, IEF | +51.4% / 0.57 (pass) | +16.4% / 0.27 / −26.6% (29 trades) | Sharpe 0.24 | +77.9% / 0.71 / −24.5% | **REJECTED** |
| **H39** IEF next month when XLE beat SPY last month, else SPY (Hong et al. 2007) | XLE−SPY, threshold 0 | +35.8% / 0.44 (fail) | +64.2% / 0.94 / −12.9% (29 trades) | Sharpe 0.92 | +74.7% / 0.74 / −22.1% | **REJECTED** |
| **H40** (new) currency time-series momentum, 7 currency ETFs incl. UUP (Moskowitz et al. 2012) | L 63, H 21 | −13.8% / −0.59 (fail) | −1.7% / −0.05 / −8.4% (46 trades) | Sharpe −0.13 | +104.5% / 1.24 / −18.8% | **REJECTED** |

- H38: correlation with SPY 0.82. The regressions show no lagged predictability. The only significant setting (window 5,
  lag 0) is significant in test only, during the 2022 inflation shock, with the wrong sign in validation.
- H39: the closest call of the run. It passes strict-bar rules 2–6 in the test, but fails validation (0.44) and the
  older-data check (1999–2002 with cash as risk-off: Sharpe −0.20). The paper's predicted sign shows up only in
  2022–26 (t −2.6 to −3.0) and is reversed in validation, so the signal is unstable, not durable.
- H40: near-zero SPY correlation but no edge. The best train Sharpe was 0.28, and older data (2004–07, spot FX) was
  −0.09. This matches the published fading of currency momentum.
- Queue: #12 and #13 moved to Done. New #14 flight to quality (Connolly, Stivers & Sun 2005) and #15 country-ETF
  long-horizon reversal (Balvers, Wu & Gilliland 2000) added.

### Recommendations / next steps
- Research (next run): #14 flight-to-quality bonds and #15 country reversal (as a long-term sleeve), plus #5
  earnings-announcement premium on ~10 mega-caps via Alpha Vantage if practical.
- Honest status: 52 ideas tested, 0 pass the strict bar. The weekly recap (Dec 27) will put the decision to the user:
  continue daily, cut to 2–3×/week, or go live with the higher-risk 2× S&P trend (paper bot still in cash).
- User: nothing needed.

## 2026-12-26 (a, b, main chat): month-end stock/bond rebalancing flows; 2× trend + rebalancing sleeve
User asked for better sources and a deeper search. Added YouTube channels (Quantified Strategies, Robot Wealth,
Kevin Davey, Alpha Architect) to `research/sources/youtube_channels.json`; named Concretum Group, Robot Wealth,
Quantitativo and new NBER/SSRN papers as written sources in PROTOCOL step 1.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H-a** month-end rebalancing sleeve (Harvey, Mazzoleni & Melone 2025, NBER w33554): 5 days before month end, SPY−TLT MTD > 2% → TLT, < −2% → SPY, else cash; next-open entry | K=5, thr 2%, exit month-end close | +26.9% / 0.68 (pass) | +17.9% / 0.60 / −7.9% (38 trades, exposure 15%, corr 0.15) | +16.1% / 0.55 | +74.7% / 0.74 / −22.1% | **WATCH** (real but small; older 1993–2002 Sharpe 0.93) |
| **H-b** frozen 2× trend + H-a sleeve on its cash days (pre-registered) | — | CAGR 25.4% / 0.99 | reported CAGR 14.6% / 0.71 / −22.4% | 14.3% | CAGR 12.1% / 0.74 | **REJECTED by reviewer** |

- H-a: both sides beat same-length windows in every segment (SPY side t = 2.2 / 2.4 / 1.5). K=5 is the grid edge
  (K=1–3 weak), and the reviewer found the plain calendar hold (SPY in the last 5 days) does as well, so much of
  this may be the turn-of-month effect rather than the rebalancing signal.
- H-b: the 26b script filled at the same close the signal used (close-to-close weights). With next-open fills the
  reviewer measured test CAGR 11.4% / Sharpe 0.59 / −26.9% (below SPY's 12.1%), 9.6% one day late; the sleeve's
  gain rests on 8 test trades, the top 3 giving 99%. Review: `research/reviews/2026-12-26_sso_trend200_rebal.md`.
  Lesson: combination scripts must reuse the next-open fill model (`run`/`next_open`), never close-to-close weights.
- Not frozen. The frozen v1 stays unchanged.

## 2026-12-28 (a, b, c): TLT MA trend and SPY falling-yields filter (user's YouTube channels), flight to quality
**YouTube triage (first full pass of the channels added 2026-12-26: 65 videos, all marked seen).**
- **New and testable, queued at the top and tested today:** Quantified Strategies "TLT 50 Day Moving Average Strategy
  Backtest" (H41) and "What Happens to an S&P 500 Strategy When Bond Yields Fall?" (H42).
- **Already tested (family and LOG date):**
  - RSI, Bollinger, MACD and RSI+Bollinger+ADX (Kevin Davey; Quantified Strategies "RSI, EMA & VWAP"): 2026-12-05 lab,
    2026-12-07 SMA crossover.
  - QQQ pullback, 5-day-low pullback, 12 mean-reversion strategies, Williams %R on Nasdaq stocks: index/stock dip
    buying, an exhausted family (2026-12-05, 2026-12-11, 2026-12-22 weekly reversal).
  - SuperTrend SPY: index trend following (2026-12-07, 2026-12-16).
  - "A simple SPY, GLD and TLT strategy" / dual momentum (Alpha Architect): 2026-12-05 GEM, 2026-12-07 GTAA,
    2026-12-16 rotation.
  - S&P MA with volatility exits (Davey/Kaufman short): 2026-12-16 volatility-managed.
  - "The wealth management rebalance trade" (Robot Wealth): 2026-12-26 rebalancing flows (WATCH).
  - Value/momentum factor ETFs: cross-sectional momentum is exhausted; value is long-term only.
- **Not testable here:** oil backwardation (needs futures curves) and the Gold strategies video (rules not in the
  description).
- **Concept videos, no rules:** Irimi Labs (Kelly, look-ahead bias, market timing), Robot Wealth (overfitting, stops,
  portfolios), Alpha Architect (diversifiers, 7% returns, ETF liquidity), Davey AI videos.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H41** TLT above its N-day SMA, else cash (video: N=50) | N 100, cash | +15.1% / 0.31 (fail) | −20.3% / −0.49 / −21.4% (44 trades) | Sharpe −0.53 | +74.3% / 0.76 / −21.3% | **REJECTED** |
| **H42** SPY only while ^TNX < its N-day SMA, else IEF | N 50, IEF | +86% / 0.81 (pass) | +58.4% / 0.51 / −20.4% (55 SPY entries) | Sharpe 0.47 | +197% / 0.92 / −24.5% | **REJECTED** |
| **H43** IEF for H days after VIX rises ≥ v% (Connolly, Stivers & Sun 2005) | IEF, v 15%, H 3 | +2.5% / 0.18 (fail) | +20.1% / 1.39 raw (−0.09 above T-bills) / −2.8% (42 trades) | Sharpe 1.26 raw | +72.6% / 0.72 / −22.1% | **REJECTED** |

- H41: the video's 50-day setting was the worst of the 6. The rule worked in the 1986–2002 bond bull market (VUSTX
  proxy: Sharpe 1.02) but not since 2003. Uncorrelated with SPY (−0.05), but no edge.
- H42: SPY is positive whether the filter is on or off. The difference is never significant (t 0.6–1.3), so it is "long
  SPY half the time" (correlation 0.73) and trailed SPY in every test year except 2022.
- H43: about 90% in cash, so the raw Sharpe is T-bill interest. The Sharpe above T-bills is negative in every segment.
  The bond rally after VIX jumps existed in 1990–2002 (t 1.9) but not since, consistent with the stock–bond
  relationship changing.
- Queue: #14, #16 and #17 moved to Done. Remaining: #15 country reversal (testable), plus data-blocked #3, #4, #5 and #8.

### Recommendations / next steps
- Research (next run): #15 country-ETF long-horizon reversal and two new ideas from the run's own search. The queue is
  running low on testable ideas; the earnings and insider ideas need data access.
- Honest status: 58 ideas tested, 0 pass the strict bar. The user's decision on research frequency is pending
  (asked in the Dec 27 recap).
- User: nothing needed beyond that decision.

## 2026-12-29 (a, b, c): country-ETF reversal (queue #15), month-end FX hedge flows, large-cap low volatility
No new YouTube videos. Three tests run in parallel by subagents; two came from the run's own idea search, because the
queue's other ideas (#3, #4, #5, #8) are data-blocked. Reports are in `research/runs/results/2026_12_29{a,b,c}_*.md`.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H44** buy the N country ETFs with the worst L-year return, hold to the next rebalance (Balvers, Wu & Gilliland 2000) | L 5y, N 3, annual | +32% / 0.37 (fail) | +83% / 0.81 / −22.6% (6 trades) | Sharpe 0.81 | +71% / 0.70 / −24.5% | **REJECTED** |
| **H45** month-end FX hedge flows: FXE if US beat foreign stocks month-to-date, UUP if not, held to the last day's open (Melvin & Prins 2015) | K 2, thr 0, exit at open | −2.6% / −0.49 (fail) | +12.9% / 2.59 raw (−1.18 above T-bills) / −0.8% | above T-bills −2.06 | +104% / 1.24 / −18.8% | **REJECTED** |
| **H46** large-cap low volatility: 10 lowest 1-year volatility among the S&P 100 (2005 list), monthly (Blitz & van Vliet 2007) | 252d vol, N 10 | +10.3% CAGR / 0.64 (pass) | CAGR 8.5% / 0.71 / −13.2% (42 trades) | Sharpe 0.71 | CAGR 15.8% / 0.97 / −18.8% | **WATCH** |

- H44: the good test rests on ~5 annual decisions after a validation period that lagged SPY badly (+32% vs +125%). It fell
  57–64% in 2008–09. It is also a one-year hold, outside the short-term focus.
- H45: no train edge (best combo Sharpe −0.04). The event's move is ≈0 in every period and wrong-signed in 1990–2007
  (t −1.8). The raw test Sharpe is T-bill interest while it sits in cash 95% of the time.
- H46: defensive, with a test correlation of 0.30, but the low-volatility names earned less, not the same (long-short
  −6 to −8%/yr). It is a sector bet on utilities and staples, and its edge is protection in crashes (2008 −17.5% vs −36.8%).
- Queue: #15 moved to Done. Added #18 overnight-return persistence (Lou, Polk & Skouras 2019), #19 Treasury month-end
  (Hartley & Schwarz 2019; NY Fed 2024) and #20 Treasury curve carry (Koijen et al. 2018).

### Recommendations / next steps
- Research (next run): #18, #19 and #20.
- Honest status: 61 ideas tested, 0 pass the strict bar. The user's decision on research frequency is still pending.
- User: nothing needed beyond that decision.

## 2026-12-30: user decision — research stays daily
- Asked in the Dec 27 recap and after the Dec 28–29 runs. The user chose to **keep daily research for now**. Don't ask
  again in recaps unless something changes (e.g. the queue runs dry or the data-blocked ideas get unblocked).

## 2026-12-30 (a, b, c): Treasury month-end effect, Treasury curve carry, overnight-return persistence (queue #19, #20, #18)
**YouTube:** 2 new Quantified Strategies videos, both marked seen. "3 Overnight Trading Strategies Backtested" (consecutive
down closes, RSI(2), 5-day low on SPY/FXI) is already tested: overnight holding 2026-12-05 and dip buying 2026-12-05/11,
an exhausted family. "GLD Day Trading Strategy" gives no rules in its description, so it is just noted.

| (return / Sharpe / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H47** IEF over the last K trading days of each month, else T-bills (Hartley & Schwarz 2019) | IEF, K 2, exit at last close | +6.6% / 0.90 raw, 0.18 above T-bills (pass on raw) | +28.6% / 2.54 raw, **0.59 above T-bills** / −1.9% (59 trades) | 0.36 above T-bills | +66.2% / 0.68 raw, 0.46 above T-bills | **WATCH** |
| **H48** Treasury curve carry: hold the IEF/TLT with the best carry/duration, else T-bills (Koijen et al. 2018) | carry/dur, IEF+TLT, no trend | +29.4% / 0.56 (pass) | −4.1% / −0.07 / −18.6% (22 trades in total) | −0.08 | +73.8% / 0.73 / −22.1% | **REJECTED** |
| **H49** overnight-return persistence: top 5 S&P 100 (2005 list) names by 12-month close-to-open return, SPY filter (Lou, Polk & Skouras 2019) | L 12, N 5, filter on | +56.5% / 0.54 (pass) | −11.6% / −0.03 / −40.6% (79 trades) | −0.05 | +89.7% / 0.97 / −18.8% | **REJECTED** |

- H47: a real but small effect (about +1%/yr above T-bills). Event t-stats: train 4.3, test 2.3, validation 0.8, corrected
  older data 0.85. On a fair basis (Sharpe above T-bills) it fails rule 3 (0.36 < 0.46 at 2× costs) and rule 4 (+0.13 < +0.20).
  It fails the higher-risk tier on return. Possible later use: a "T-bills plus" overlay on the 2× trend's cash days.
- H48: in practice it just holds IEF. It did well while yields fell (2002–2021) and lost in 2022+. In older data it trails
  simply holding IEF/TLT.
- H49: the returns are mostly momentum (daily correlation 0.72 with the H26 12-1 strategy). The long-short spread reversed in
  test (−1.3%/month). The marginal validation pass after picking from 8 combos fits an overfitting pattern.
- **Data bug found (affects older-data checks that use Vanguard fund proxies):** Yahoo books VFITX/VUSTX's whole monthly
  dividend on the month's last trading day, so adjusted prices jump at month end. H47's older data looked like Sharpe
  3.8 (t 9.5) before the fix. Possibly inflated wherever a rule holds these funds over a month end: **2026-12-26 H-a
  (rebalancing flows, TLT leg, logged older-data Sharpe 0.93; now suspect)**, and to a lesser degree 2026-12-16e,
  12-28a, 12-28c and 12-30b. None of these changes a verdict (H-a stays WATCH at most), but H-a's older-data
  number should not be relied on. PROTOCOL now records the fix, and also that mostly-cash rules are judged on Sharpe above T-bills.
- Queue: #18, #19 and #20 moved to Done. No testable ideas are left in "Up next".

### Recommendations / next steps
- Research (next run): the idea search must refill the queue with at least 3 testable ideas. Ideas worth checking: H47 as a
  pre-registered overlay on the frozen 2× trend's cash days (fills must be next-open per the 2026-12-26 lesson), and
  re-running H-a's older-data check with corrected fund prices.
- Honest status: 64 ideas tested, 0 pass the strict bar.
- User: nothing needed.

## 2026-12-31 (a, b, c): 2× trend + month-end overlay, H-a older-data re-check, short-term momentum (high-turnover large caps)
YouTube: 1 new video (Alpha Architect, tail-hedging ETF pitch), no strategy; marked seen. The queue had no testable ideas,
so tonight was the planned overlay test, a data re-check and a new-idea search. Reports are in
`research/runs/results/2026_12_31{a,b,c}_*.md`.

| (CAGR / Sharpe / max DD) | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|
| **H50** frozen 2× trend + H47 IEF month-end overlay on cash days (pre-registered, next-open/one-day-late trend fills) | 10.1% / 0.55 | 16.2% / 0.72 / −42.0% | 15.8% / 0.71 | 16.6% / 0.99 / −24.5% | **REJECTED** |
| frozen v1 alone, same data | 9.9% / 0.54 | 16.0% / 0.72 / −42.1% | 15.7% / 0.71 | | (reference) |
| **H51** short-term momentum: top 10 last-month winners among the top-1/3 abnormal-turnover S&P 100 names (Medhat & Schmeling 2022) | 13.1% / 0.62 (pass) | 15.8% / 0.96 / −19.9% (437 trades) | 14.6% / 0.90 | 15.1% / 0.93 / −18.8% | **REJECTED** |

- H50: +0.21 pt/yr and +0.007 Sharpe over v1 in test, resting on 16 overlay episodes (3 of them make 234% of the gain).
  The full-history gain is small (+0.56 pt/yr), mostly from 2001–03 and 2008. Not worth a v2. The overlay's test window was
  already seen in H47.
- **Important: the frozen v1 now trails SPY on its own test window** (16.0% vs 16.6% CAGR with data to 2026-12-31; SPEC
  showed 16.8% vs 15.5% with data to mid-December). 2026 was a whipsaw year for it (−17% vs SPY +7%). It no longer meets
  higher-risk rule 2 on current data. CANDIDATES.md is updated. The frozen folder is unchanged and the paper bot keeps
  running it as approved, but it should not get real money unless this recovers.
- H-a re-check (`runs/2026_12_31b_recheck_rebal_olddata.py`): with corrected VUSTX total return, H-a's 1993–2002 result
  goes from Sharpe 0.93 (0.83 above T-bills, CAGR 6.1%) to **0.73 (0.63, CAGR 4.5%)**, with TLT-side event t 2.16
  (was 3.47). **WATCH stands.** The 12-26 entry's "older 1993–2002 Sharpe 0.93" should read 0.73. Of the other runs:
  12-28c's older-data numbers (Sharpe 4.27 raw, t 1.92) are probably inflated, so its "effect existed in 1990–2002"
  remark is unreliable. 12-16e, 12-28a and 12-30b are barely affected. No verdict changes.
- H51: Yahoo has no shares-outstanding history, so abnormal turnover stands in for the paper's turnover. The test result is
  just SPY beta (correlation 0.64, beta 0.65). The winners-minus-losers spread among high-turnover names has t −0.12 / 0.58 / 0.53.
- Queue refilled: #21 VIX-conditioned sector reversal (Nagel 2012), #22 large-cap no-news shock reversal (Bremer &
  Sweeney 1991; Savor 2012), #23 long-only distance pairs in S&P 100 stocks (Gatev et al. 2006), #24 jobs-report days
  (Savor & Wilson 2013, disputed). Note added: #5 may be testable with volume-spike proxy earnings dates.

### Recommendations / next steps
- Research (next run): #21, #22, #23.
- **User (important):** the only usable strategy, the higher-risk 2× S&P trend, no longer beats SPY on its test window
  with data to year end. Holding it on paper is fine, but don't plan a real-money start on it now. Next weekly recap: put
  this to the user plainly.
- Honest status: 66 ideas tested, 0 pass the strict bar, and 0 currently meet the higher-risk tier on current data.

## 2027-01-01 (a, b, c): VIX-conditioned sector reversal, large-cap no-news shock reversal, long-only stock pairs (queue #21–23)
**YouTube:** 2 new Quantified Strategies videos, both from exhausted families, marked seen. "Best Six Months Strategy" is an
index calendar effect (turn of month, pre-holiday and opex were tested 2026-12-05/09; calendar effects are exhausted).
"SPY Third Down Close Overnight Strategy" is dip buying plus an overnight hold (2026-12-05/11, exhausted).

| (return / Sharpe above T-bills / max DD) | Chosen | Validation | Test | Test 2× costs | SPY B&H test | Verdict |
|---|---|---|---|---|---|---|
| **H52** worst sector ETF over 10 days, held a week, only when VIX > 25 (Nagel 2012) | VIX > 25, k 1, 10d | +18.1% / 0.20 (fail) | +27.1% / 0.12 / −22.8% (24 trades) | 0.11 | +88.1% / 0.54 / −24.5% | **REJECTED** |
| **H53** no-news shock reversal: S&P 100 (2005 list) stock ≥ 6% below SPY on < 2× normal volume, hold 5 days (Bremer & Sweeney 1991; Savor 2012) | D 6%, V 2, H 5 | +40.1% / 0.41 (fail) | +32.8% / 0.21 / −36.5% (150 trades) | 0.17 | +85.2% / 0.67 / −18.8% | **REJECTED** |
| **H54** long-only distance pairs: buy the laggard when a same-sector pair's spread > 2.5σ (Gatev et al. 2006) | P 20, k 2.5, same sector | −12.5% / −0.06 (fail) | +26.9% / 0.14 / −17.8% (198 trades) | 0.08 | +85.2% / 0.67 / −18.8% | **REJECTED** |

- H52: the Nagel condition worked in train (high-VIX weeks +0.62% vs other weeks, t 2.07), driven by 2000–02 and 2008–09, then
  reversed in validation and test (t −0.7 to −1.0). Adding VIX to the rejected unconditional sector reversal (2026-12-08)
  helped only in-sample. Sector-reversal family: exhausted.
- H53: no significant reversal after clustering, in any segment but one train cell. Part of any reversal happens overnight,
  before a next-open buy (Cox & Peterson's point). The five slots pile into one crashing sector (banks in 2009, BAC −50%).
  The missing bankruptcies are exactly what this rule buys, so even the flattered train result (−60% DD) overstates it.
- H54: the chosen variant had the worst validation in the grid (train overfitting). The laggard-minus-partner spread was
  +0.66% in train but negative after 2018 (t −1.1 / −1.3), and long-only captured none of it (laggard minus universe ≈ 0 overall).
- Queue: #21–23 moved to Done. Left: #24 jobs-report days (disputed), #5 via volume-spike proxy, and the data-blocked #3, #4, #8.

### Recommendations / next steps
- Research (next run): #5 earnings-announcement premium with volume-spike proxy dates, #24 jobs-report days, and 1–2
  freshly searched ideas.
- Honest status: 69 ideas tested. 0 pass the strict bar, and 0 meet the higher-risk tier on current data. Reversal and pairs
  families in large caps are now exhausted too.
- User: nothing new. The Sunday recap will restate the 2× S&P caveat from 2026-12-31.
