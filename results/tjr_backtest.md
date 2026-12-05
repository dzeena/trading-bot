# TJR strategy on QQQ/SPY 1-minute data, 2018-2026

Run on 2026-12-05. Code: `fetch_data.py` (data), `tjr.py` (rules), `run_tjr_etf.py` (this report's numbers).
Raw output: `results/tjr_etf_summary.csv`, `results/tjr_etf_by_year.csv`, `results/tjr_etf_trades.csv`.

## Setup
| | |
|---|---|
| Data | Alpaca SIP 1-minute bars, extended hours (04:00-20:00 ET), split-adjusted. 2018-01-02 to 2026-12-04: 2,244 trading days, about 1.8M bars per symbol |
| Markets | **QQQ in place of NQ, SPY in place of ES**. Only minutes where both ETFs traded are used (as in the futures version) |
| Costs | tick 0.01, no commission, 1 tick (0.01/share) slippage on entry and on stop exits. Limit targets fill at the level price |
| Rules | `tjr.py` unchanged in logic: sweep of an untaken liquidity level → 5m BOS/inverse FVG → QQQ/SPY 5m alignment → 1m pullback break + 1m break back → enter; stop beyond pullback (+2 ticks); 50% partial at the first draw ≥1R, stop to break-even, rest at the next draw; entries 09:30-11:00, one trade a day, flat by 15:55 |
| Split | In-sample: the first 70% of days (to 2024-03-28). **Out-of-sample: the last 30% (2024-04-01 onward).** Nothing was tuned on either part: the rules are TJR's as encoded before this data existed |

**Data caveat (Asia/London levels):** ETFs don't trade overnight. The "Asia" range (18:00-00:00 ET) therefore
contains only the previous evening's 18:00-20:00 after-hours bars, and the "London" range (02:00-05:00) only the
04:00-05:00 pre-market. Futures traders watch the full overnight sessions, so these levels are weaker proxies
of what TJR marks. Previous-day RTH levels and 1h/4h swing levels are unaffected.

## Headline result (TJR rules as in the video)
| Period | Trades | Win rate | Avg win | Avg loss | Payoff | Avg R/trade | Total R | Max DD | Profit factor | t-stat |
|---|---|---|---|---|---|---|---|---|---|---|
| All 2018-2026 | 408 | **29%** | +2.40R | −1.02R | **2.35** | −0.025R | **−10.0R** | −51.0R | **0.97** | −0.29 |
| In-sample (70%) | 286 | 27% | +2.33R | −1.03R | 2.27 | −0.111R | −31.7R | −51.0R | 0.85 | −1.14 |
| Out-of-sample (30%) | 122 | 34% | +2.53R | −1.01R | 2.50 | +0.178R | +21.7R | −13.1R | 1.26 | 1.05 |

**Versus TJR's claim (64% win rate, about 1.33 reward:risk, which implies about +0.49R per trade):** not reproduced.
On QQQ/SPY the same rules win less than half as often (29%) with bigger winners (2.35:1), and the two cancel out to
about zero (−0.025R per trade over 408 trades). The out-of-sample period was positive (+21.7R, PF 1.26), but a t-stat
of 1.05 is well within noise, and the in-sample period that came before it was negative (−31.7R).
The whole equity curve is a 9-year random walk around zero with a 51R drawdown.

## Per year (TJR rules)
| Year | Trades | Win rate | Payoff | Avg R | Total R | Max DD (R) | PF |
|---|---|---|---|---|---|---|---|
| 2018 | 52 | 33% | 2.79 | +0.25 | +13.0 | −11.3 | 1.36 |
| 2019 | 46 | 28% | 1.97 | −0.17 | −7.7 | −10.9 | 0.78 |
| 2020 | 36 | 22% | 2.17 | −0.30 | −10.9 | −13.7 | 0.62 |
| 2021 | 51 | 24% | 2.04 | −0.29 | −14.8 | −14.9 | 0.63 |
| 2022 | 46 | 26% | 2.36 | −0.13 | −5.8 | −11.8 | 0.83 |
| 2023 | 41 | 27% | 2.54 | −0.05 | −2.1 | −9.4 | 0.93 |
| 2024 | 47 | 34% | 2.36 | +0.15 | +6.9 | −7.2 | 1.22 |
| 2025 | 45 | 40% | 2.33 | +0.34 | +15.1 | −6.5 | 1.55 |
| 2026 | 44 | 27% | 2.36 | −0.08 | −3.7 | −13.1 | 0.89 |

3 of 9 years positive. No year comes close to a 64% win rate (best: 40% in 2025).

## Rule ablations (each rule switched off on its own)
| Variant | Trades | Win | Payoff | Total R (all) | PF (all) | Total R in-sample | Total R OOS | OOS PF |
|---|---|---|---|---|---|---|---|---|
| **TJR rules (as in video)** | 408 | 29% | 2.35 | −10.0 | 0.97 | −31.7 | +21.7 | 1.26 |
| no QQQ/SPY alignment filter | 522 | 26% | 2.39 | −69.4 | 0.82 | −69.7 | +0.3 | 1.00 |
| no 1m continuation (enter on 5m) | 587 | 37% | 1.60 | −13.5 | 0.96 | −16.6 | +3.1 | 1.03 |
| entries until 10:30 only | 302 | 30% | 2.34 | +5.4 | 1.03 | −7.7 | +13.1 | 1.21 |
| entries until 11:30 | 490 | 28% | 2.40 | −27.5 | 0.92 | −37.9 | +10.4 | 1.10 |
| BOS only (no inverse FVGs) | 232 | 32% | 1.79 | −22.8 | 0.86 | −11.1 | −11.7 | 0.72 |
| always trade QQQ | 376 | 30% | 2.30 | −7.1 | 0.97 | −17.9 | +10.9 | 1.14 |

What the ablations say:
- **The alignment filter is the only rule with a clear, consistent effect:** without it, results are 59R worse overall
  and worse in both periods. It removes bad trades, but what remains still has no edge.
- The 1m continuation step changes the trade shape (fewer, larger winners) but not the expectancy.
- Inverse FVGs help a little: without them, results are worse.
- The 10:30 cutoff looks slightly better, but the difference (+15R over 9 years) is noise, and choosing it after
  seeing this table would be curve-fitting. It is not a recommendation.
- None of the variants has an in-sample period AND an out-of-sample period that are both positive, except the
  10:30 cutoff's OOS. Under the research protocol none qualifies as a candidate.

## Other breakdowns (TJR rules, all years)
- By symbol: SPY 176 trades, +15.4R (+0.09R each); QQQ 232 trades, −25.4R (−0.11R each).
- By side: long 188 trades, +3.6R; short 220 trades, −13.6R.
- Exits: 289 full stops, 72 single target, 18 both targets, 8 partial then break-even, 21 time exits.
- Stop distance: median $0.60/share (10th-90th percentile $0.24-$1.34). With $0.02 total slippage per round trip
  that is about 3% of risk; with zero slippage the total would improve by only about 15R.

## Verdict: REJECTED (on QQQ/SPY)
Over 408 trades and 9 years, the encoded TJR rules have **no measurable edge on QQQ/SPY**: 29% wins, 2.35 payoff,
−0.025R per trade, profit factor 0.97. The claimed 64% win rate at 1.33:1 (+0.49R per trade) would have shown up
as roughly +200R; it is nowhere in this data.

Limits of this test, so it is not over-read:
1. ETFs, not futures. The overnight Asia/London levels are mostly missing (see caveat), and futures trade nearly
   24 hours, so 1h/4h swing levels also differ. A futures test (Databento ES/NQ) would remove this caveat.
2. This is one rule-based reading of a discretionary method. TJR's own trade selection (reading "clean" structure,
   skipping news days) cannot be fully encoded, and a human may filter out many of the losers.
3. Fills are bar-based: a target touched by the high/low counts as filled; when a stop and a target fall in the same
   minute, the stop is assumed (conservative).

## Implementation notes
- `alpaca.py`: fixed a timestamp-parsing bug (the bars call crashed on `tz_convert`) and handled empty responses.
  Connected read-only to the paper account; **no orders were placed.**
- `tjr.py` sped up without changing rules: per-day slices by binary search instead of full-dataset masks, level
  sweeps found with per-block highs/lows, sweeps indexed by bar, and indicators read from numpy arrays and cached
  across ablations. Verified on Jan-Apr 2018 that the new and old code produce **identical trade lists** for the base
  rules and 3 ablations; about 25x faster on 4 months, and the old code's cost grew with the square of the data length.
  The full 9-year run with 7 variants takes about 7 minutes. One edge case changed: a trade still open on the last
  bar of the dataset now exits at that bar's close (previously its exit was not recorded).
- New params `commission_pts` and `names` let the same engine run any pair of instruments (defaults unchanged).
