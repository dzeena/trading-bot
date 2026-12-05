# Trading bot research (built from the TJR and DaviddTech videos)

**Status: research only. Nothing here is proven profitable enough for real money yet.**

## What's here
| File | What it does |
|---|---|
| `tjr.py` / `run_tjr.py` | TJR's 2026 strategy as exact rules: liquidity sweep → 5m break of structure / inverse FVG → ES+NQ alignment → 1m pullback + 1m break → enter. Stop beyond the pullback; partial profit at the next untaken high/low, then stop to break-even. Done by 11:00 ET. |
| `fetch_data.py` / `run_tjr_etf.py` | Download 1m SPY/QQQ (2018 onward) from Alpaca into `data/` (git-ignored); run the TJR rules + ablations on QQQ/SPY. Report: `results/tjr_backtest.md`. |
| `lab.py` | DaviddTech's process: many strategies, tuned on 60% of history, validated on the next 20%, reported on the final 20% that was never used to choose. |
| `strategy.py` / `backtest.py` / `live.py` | v0, my pre-transcript guess at TJR (superseded). `live.py` is an alert-only scanner. |

## Results (Dec 5 2026)
**TJR rules on QQQ/SPY, 9 years of 1-minute data (2018-2026), 408 trades: no edge.**
29% win rate, 2.35 payoff, −10R total, profit factor 0.97. Out-of-sample (last 30%): +21.7R, but t=1.05 (noise).
TJR's claimed 64% win rate / 1.33 R:R is not reproduced. Verdict REJECTED on ETFs; see `results/tjr_backtest.md`.

**TJR rules on ES/NQ, last 20 trading days of 1-minute data (all Yahoo gives for free):**
3 trades, 2 wins, +4.9R total. Removing his 1m continuation step → 7 trades, −4.8R.
Removing the ES/NQ alignment filter → +2.9R. The filters look useful, but 3 trades is not evidence.
He reports a 64% win rate and about 1.33 reward:risk; that needs 100+ trades to check.

**Strategy lab, untouched test period:**
- BTC & ETH hourly (2 years): **0 of 10 strategies passed validation.** No edge found.
- SPY & QQQ daily (since the 1990s): 7 of 10 passed. All 7 were profitable on the test period,
  but **none beat simply holding the index on total return** (SPY buy & hold +156% since Feb 2020).
  Their benefit is smaller drawdowns. For example, SPY RSI(2) pullback made +52% with a −7% worst drop.

## Next steps
1. Get 1+ year of 1-minute ES & NQ data (e.g. Databento, about $5–30), then run
   `python3 run_tjr.py nq.csv es.csv` (CSV columns: `ts,Open,High,Low,Close`).
2. If TJR's rules hold up over 100+ trades: forward-test on a paper account for 1–3 months.
3. Only then go live, small, with a hard daily loss limit.
