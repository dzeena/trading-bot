# Strategy index, by holding period

Every strategy tested, grouped by how long it holds a position. Results are on the untouched **test** period
(about mid-2021 to now). Over the same windows, SPY buy and hold made about +83% to +97% with a worst drop of
about −19% to −25%. Full details are in [LOG.md](LOG.md). Code is in [runs/](runs/).

Status: ✅ passed the bar · 🧪 frozen for paper practice · 👀 WATCH (works, not good enough) · ❌ rejected

## 1. Day trading (opened and closed the same day)

Accounts under $25,000 get at most 3 day trades per 5 business days, so every intraday test is capped at that.

| Strategy | Market | Test result | Status | Tested | Code |
|---|---|---|---|---|---|
| TJR rules (liquidity sweep + break of structure) | QQQ, SPY 1-min, 9 years | No edge over 408 trades | ❌ | 2026-12-05 | `tjr.py`, `run_tjr_etf.py` (repo root) |
| Opening-range breakout, long only (5/15/30-min range) | SPY, QQQ 1-min, 2018 → | SPY −22%, QQQ −15% in test; all 24 train combos lost | ❌ | 2026-12-10 | `runs/2026_12_10_orb.py` |
| Intraday momentum (last 30 min after a strong first 30 min) | SPY, QQQ 1-min | SPY −5%, QQQ −7% in test | ❌ | 2026-12-10 | `runs/2026_12_10b_intraday_trio.py` |
| Gap-down fade (buy at 09:31 after a gap down) | SPY, QQQ 1-min | Passed validation, slightly negative in test; too few trades | ❌ | 2026-12-10 | `runs/2026_12_10b_intraday_trio.py` |
| **Gap-down fade on IWM** (≥1% gap down, sell at the close) | IWM 1-min | **+27.4%, Sharpe 1.46, −2.3% max drop** (B&H +26.9%, 0.73); 41 test trades | ❌ frozen v1, failed check on 2000–2017 (+8.8%, Sharpe 0.10, −33% max drop) | 2026-12-10 | `runs/2026_12_10b_intraday_trio.py`, `strategies/frozen/iwm_gap_fade_v1/` |
| ORB, intraday momentum, VWAP reversion, gap fade on more ETFs | IWM, XLK, SMH, TLT 1-min | All rejected (only IWM gap fade passed) | ❌ | 2026-12-10 | `runs/results/*_SPY_IWM_XLK_SMH_TLT.md` |
| VWAP reversion (buy well below VWAP, exit at VWAP) | SPY, QQQ 1-min | SPY −8%, QQQ +0.5% in test | ❌ | 2026-12-10 | `runs/2026_12_10b_intraday_trio.py` |
| Turnaround Tuesday (buy Tue open after a down Monday, sell Tue close) | SPY, QQQ, IWM daily, 2000 → | SPY −4.5%, QQQ −2.0%, IWM +7.3% (Sharpe 0.47 vs 0.33) in test; IWM −22% drop in 2000–16 | ❌ SPY/QQQ · 👀 IWM | 2026-12-11 | `runs/2026_12_11b_tuesday_combo.py` |
| FOMC day: pre-announcement drift; post-announcement follow/fade | SPY, QQQ, IWM, TLT, GLD 1-min | All between −2.3% and +1.2% in test; drift ≈ +0.04–0.14% per event, not significant | ❌ | 2026-12-14 | `runs/2026_12_14_fomc_intraday.py` |
| Gap follow/fade on macro-news mornings (08:30 pre-market volume spike) | SPY, QQQ, IWM, TLT, GLD 1-min | All between −6.1% and −0.5% in test; only QQQ passed validation | ❌ | 2026-12-15 | `runs/2026_12_15_news_morning_gap.py` |

## 2. Short-term swing (overnight to about 10 days)

| Strategy | Market | Test result | Status | Tested | Code |
|---|---|---|---|---|---|
| Overnight only (buy close, sell next open) | SPY, QQQ, IWM | Costs eat the gain | ❌ | 2026-12-05 | `runs/2026_12_05_etf_effects.py` |
| IBS mean reversion (buy a close near the day's low) | SPY, QQQ, IWM | Only QQQ passed; likely luck | ❌ | 2026-12-05 | `runs/2026_12_05_etf_effects.py` |
| RSI(2) pullback with 200-day trend filter | SPY | +52%, −7% max drop (fails validation with next-open fills) | 👀 | 2026-12-05 | `runs/2026_12_05_etf_effects.py` |
| Sector short-term reversal | 9 sector ETFs | +61%, but −48% drops earlier | ❌ | 2026-12-08 | `runs/2026_12_08_sector_reversal_tlt_gld.py` |
| RSI(2) dip-buying on bonds and gold | TLT, GLD | No edge | ❌ | 2026-12-08 | `runs/2026_12_08_sector_reversal_tlt_gld.py` |
| Options-expiration week | SPY, QQQ, IWM | Lost money on all three | ❌ | 2026-12-09 | `runs/2026_12_09_opex_preholiday.py` |
| Pre-holiday (last 3 days before a holiday) | SPY, IWM | +16%, −7% max drop; in the market about 15% of days | 👀 | 2026-12-09 | `runs/2026_12_09_opex_preholiday.py` |
| Pre-holiday OR RSI(2) combo, mostly in cash | SPY daily, 2000 → | +35.7%, Sharpe 0.69 (ties B&H), −11% test; −27% drop in 2001–02 | 👀 | 2026-12-11 | `runs/2026_12_11b_tuesday_combo.py` |

## 3. Long term (weeks to months)

| Strategy | Market | Test result | Status | Tested | Code |
|---|---|---|---|---|---|
| Turn of month | SPY, QQQ | Positive, far below buy and hold | ❌ | 2026-12-05 | `runs/2026_12_05_etf_effects.py` |
| Dual momentum (GEM) | SPY/EFA/IEF | Sharpe 0.73, −15% max drop | 👀 | 2026-12-05 | `runs/2026_12_05_etf_effects.py` |
| 20/50-day moving-average crossover | SPY, QQQ, AAPL | About half of buy and hold | ❌ | 2026-12-07 | see LOG 2026-12-07 |
| Volatility-targeted SPY | SPY | +49%, −11% max drop | 👀 | 2026-12-07 | `runs/2026_12_07_portfolio_voltarget.py` |
| 50/50 RSI(2) SPY + dual momentum | SPY/EFA/IEF | +40%, −8% max drop | 🧪 (below the bar) | 2026-12-07 | `strategies/frozen/rsi2_gem_portfolio_v1/` |
| Multi-asset trend (GTAA) | SPY/EFA/IEF/GLD/VNQ | +44%, −9% max drop | 👀 | 2026-12-07 | `runs/2026_12_07b_gtaa_3sleeve.py` |
| 3-sleeve mix (RSI(2) + momentum + vol target) | SPY/EFA/IEF | +43%, −8% max drop | 👀 | 2026-12-07 | `runs/2026_12_07b_gtaa_3sleeve.py` |

## Up next

- Day trading: FOMC/CPI-day intraday drift; the same intraday rules on IWM, XLK, SMH, TLT (run on GitHub).
- Swing: a mostly-cash combo of WATCH ideas (pre-holiday + RSI(2) SPY + overnight gap-down fade).
- Swing: FOMC-day drift, index-rebalance effects.
| 2× / 3× S&P 500 or Nasdaq-100 with 200-day trend filter (simulated leverage) | SPY, QQQ daily, 1993 → | 2× S&P: +16.8%/yr test (SPY +15.5%) but Sharpe 0.75 vs 0.93, −42% max drop; 3×: −57% | 👀 higher-risk only | 2026-12-16 | `runs/2026_12_16_leveraged_trend.py` |
| Momentum rotation across 20 sector/country/bond/gold ETFs (top 2 by 6-month return, monthly) | 20 ETFs daily, 2005 → | +30% test vs SPY +102%; failed validation | ❌ | 2026-12-16 | `runs/2026_12_16d_etf_momentum_rotation.py` |
| 2× S&P 200d trend with bonds/gold instead of cash when out | SPY, IEF/TLT/GLD daily | IEF chosen: CAGR 9.5% test vs SPY 15.8%; worse than the T-bill version | ❌ | 2026-12-16 | `runs/2026_12_16e_lev_trend_riskoff.py` |
| Stock momentum, Dow 30 as of 2005 (top 8 by 12-1, SPY trend filter) | 29 stocks daily, 2005 → | +32% test vs SPY +86%; failed validation | ❌ | 2026-12-16 | `runs/2026_12_16f_dow_stock_momentum.py` |
| Stock momentum, S&P 100 as of 2005 (top 20 by 12-1, SPY trend filter) | 68 stocks daily, 2005 → | +29% test vs SPY +92%; all 6 settings failed validation | ❌ | 2026-12-17 | `runs/2026_12_17a_sp100_stock_momentum.py` |
| 2× S&P 200d trend with gold (not cash) when out | SPY, GLD daily, 1993 → | Clean 2000–04: +11.3%/yr vs T-bill version +8.7%; 2022 → +18.4%/yr (already seen) | 👀 higher-risk, forward-tracking | 2026-12-17 | `runs/2026_12_17b_lev_trend_gold.py` |
| 52-week-high ranking, 20 ETFs (top 3, monthly) | 20 ETFs daily, 2005 → | +61% test vs SPY +104%; failed validation (0.46) | ❌ | 2026-12-17 | `runs/2026_12_17c_52wk_high_etfs.py` |
| Inverse VIX (SVXY) only when VIX < VIX3M (contango) | SVXY daily, 2011 → | −31.5% test vs SPY +67%; dodged Feb 2018 partly by luck | ❌ | 2026-12-22 | `runs/2026_12_22a_svxy_contango.py` |
| IWM/SPY and XLK/QQQ ratio reversion, long the laggard | 4 ETFs daily, 2000 → | ≈1.5–1.9%/yr in test vs SPY ≈11%; failed validation | ❌ | 2026-12-22 | `runs/2026_12_22b_etf_pairs_reversion.py` |
| Large-cap weekly reversal (S&P 100 as of 2005, buy 10 worst) | 68 stocks daily, 2005 → | +40% test vs SPY +93%; −72% train drop; cost-sensitive | ❌ | 2026-12-22 | `runs/2026_12_22c_largecap_weekly_reversal.py` |
| Large-to-small lead-lag (buy IWM after SPY beats it by > 0.5%, hold 5 days) | SPY, IWM daily, 2000 → | +33% test vs SPY +76%; failed validation | ❌ | 2026-12-23 | `runs/2026_12_23a_large_small_leadlag.py` |
| High-volume return premium (S&P 100 as of 2005, up day + top-10% volume, hold 10 days) | 68 stocks daily, 2005 → | +102% test vs SPY +94%, but no volume effect (t ≈ 0); failed validation | ❌ | 2026-12-23 | `runs/2026_12_23b_high_volume_premium.py` |
| Gold miners vs gold ratio reversion (GDX/GLD) | GDX, GLD daily, 2006 → | +61% test vs SPY +109%; validation 0.43; corr 0.19 | ❌ | 2026-12-23 | `runs/2026_12_23c_gdx_gld_reversion.py` |
| Dividend-month premium (buy 8–15 days before the predicted ex-date, sell after it) | 68 S&P 100 stocks, 2005 → | +43% test vs SPY +91%; validation −6%; price-only −31% | ❌ | 2026-12-24 | `runs/2026_12_24a_dividend_month.py` |
| Stock return seasonality (top 5 by same-month past returns) | 68 S&P 100 stocks, 2005 → | +22% test vs SPY +91%; long-short spread negative | ❌ | 2026-12-24 | `runs/2026_12_24b_stock_seasonality.py` |
| Gold for 15 days after SPY falls ≥ 2% (safe haven) | GLD, SPY daily, 2004 → | +24% test vs SPY +97%; validation 0.29; corr 0.20 | ❌ | 2026-12-24 | `runs/2026_12_24c_new_idea.py` |
| Oil-to-stocks lag (hold SPY a week after oil fell, else IEF) | SPY, CL=F daily, 2000 → | +16% test vs SPY +78%; corr 0.82 | ❌ | 2026-12-25 | `runs/2026_12_25a_oil_stocks_lag.py` |
| Industries lead the market (IEF when energy beat SPY last month, else SPY) | SPY, XLE, IEF monthly, 2002 → | Test Sharpe 0.94 vs SPY 0.74, −13% DD, but validation 0.44 and lost in 1999–2002 | ❌ | 2026-12-25 | `runs/2026_12_25b_industries_lead.py` |
| Currency time-series momentum (7 currency ETFs incl. UUP) | FXE/FXY/FXA/FXB/FXC/FXF/UUP, 2007 → | −1.7% test; validation −0.59; corr 0.01 | ❌ | 2026-12-25 | `runs/2026_12_25c_new_idea.py` |
| Month-end stock/bond rebalancing flows (SPY or TLT, last 5 days) | SPY, TLT daily, 2002 → | +17.9% test, Sharpe 0.60, −8% DD, corr 0.15 (15% invested) | 👀 | 2026-12-26 | `runs/2026_12_26a_rebalancing_flows.py` |
| 2× trend + rebalancing sleeve on cash days | SPY, SSO, TLT daily | Reported +14.6%/yr but same-close fills; next-open 11.4%/yr < SPY 12.1% (reviewer FAIL) | ❌ | 2026-12-26 | `runs/2026_12_26b_trend_plus_rebalancing.py` |
| TLT moving-average trend (YouTube: Quantified Strategies) | TLT daily, 2003 → | −20% test; validation 0.31; worked only in 1986–2002 (proxy) | ❌ | 2026-12-28 | `runs/2026_12_28a_tlt_ma_trend.py` |
| SPY only while 10-year yields fall, else IEF (YouTube: Quantified Strategies) | SPY, ^TNX daily, 1993 → | +58% test vs SPY +197%; no significant timing | ❌ | 2026-12-28 | `runs/2026_12_28b_spy_falling_yields.py` |
| Flight to quality: IEF for 3 days after VIX jumps ≥ 15% | IEF, ^VIX daily, 2002 → | +20% test (mostly T-bill interest); validation 0.18 | ❌ | 2026-12-28 | `runs/2026_12_28c_flight_to_quality.py` |
| Country-ETF long-horizon reversal (buy 3 worst 5-year performers yearly) | 18 country ETFs, 2002 → | +83% test vs SPY +71%, but validation 0.37 and −57% in 2008 | ❌ | 2026-12-29 | `runs/2026_12_29a_country_reversal.py` |
| Month-end FX hedge flows (FXE/UUP before the London fix) | FXE, UUP, 2007 → | No edge; Sharpe above T-bills −1.18 in test | ❌ | 2026-12-29 | `runs/2026_12_29b_new_crossasset.py` |
| Large-cap low volatility (10 lowest 1-year volatility, monthly) | 68 S&P 100 stocks, 2005 → | +43% test vs SPY +90%, −13% DD, corr 0.30 | 👀 | 2026-12-29 | `runs/2026_12_29c_new_stocklevel.py` |
| Treasury month-end: IEF over the last 2 trading days of each month, else T-bills | IEF daily, 2002 → | +5.3%/yr test; Sharpe above T-bills 0.59 vs SPY 0.46; corr 0.04 | 👀 | 2026-12-30 | `runs/2026_12_30a_treasury_month_end.py` |
| Treasury curve carry (best carry/duration among IEF/TLT, monthly) | IEF, TLT, yields, 2002 → | −4.1% test; only 22 trades | ❌ | 2026-12-30 | `runs/2026_12_30b_treasury_carry.py` |
| Overnight-return persistence (top 5 by 12-month overnight return, S&P 100 2005 list) | 68 stocks, 2005 → | −11.6% test vs SPY +90%; mostly momentum | ❌ | 2026-12-30 | `runs/2026_12_30c_overnight_persistence.py` |
| 2× S&P trend + Treasury month-end overlay on cash days | SPY/SSO, IEF, 1993 → | +16.2%/yr test vs v1 +16.0%, SPY +16.6% | ❌ | 2026-12-31 | `runs/2026_12_31a_trend_plus_monthend.py` |
| Short-term momentum in high-turnover large caps (S&P 100 2005 list) | 68 stocks, 2005 → | +90% test vs SPY +85% (just beta); no effect (t ≈ 0) | ❌ | 2026-12-31 | `runs/2026_12_31c_new_idea.py` |
| Sector reversal only when VIX > 25 (worst sector over 10 days, hold a week) | 9 sector ETFs, ^VIX, 1999 → | +27% test vs SPY +88%; effect reversed after 2015 | ❌ | 2027-01-01 | `runs/2027_01_01a_vix_sector_reversal.py` |
| Large-cap no-news shock reversal (≥ 6% below SPY on low volume, hold 5 days) | 68 S&P 100 stocks, 2005 → | +33% test vs SPY +85%; −60% train drop | ❌ | 2027-01-01 | `runs/2027_01_01b_shock_reversal.py` |
| Long-only distance pairs (S&P 100 2005 list, same sector) | 68 stocks, 2005 → | +27% test vs SPY +85%; validation −12.5% | ❌ | 2027-01-01 | `runs/2027_01_01c_stock_pairs.py` |
