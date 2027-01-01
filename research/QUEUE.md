# Research queue (next ideas to test, in order)

Each daily run takes the top 3 untested ideas, tests them per `PROTOCOL.md`, then moves them to "Done" with the
verdict and log date. Each run also looks for 1–2 new well-documented ideas (see PROTOCOL step 2) and adds them here
with a source, ranked by fit with the user's goals: short holds (about 1 hour to 10 days), liquid ETFs or large
caps, $500 account, low correlation with the S&P 500, published evidence.

Do not add variants of exhausted families (see PROTOCOL step 2).

## Up next

| # | Idea | Market | Hold | Evidence / source | Why it fits | Tier |
|---|---|---|---|---|---|---|
| 3 | Post-earnings announcement drift: buy large caps after a big positive surprise, hold ~10 days (needs earnings-surprise history; skip if unavailable) | S&P 100 stocks | ~10 days | Bernard & Thomas 1989; still reported in large caps after 2000 (Chordia et al. 2009, weaker) | Stock-specific, short hold | normal |
| 4 | Treasury auction cycle: hold TLT/IEF from the day after a 10y/30y auction for ~5 days; avoid the days before | TLT, IEF | ~5 days | Lou, Yan & Zhang 2013 (Treasury yields rise before auctions, fall after) | Bonds, near-zero SPY correlation | normal |
| 5 | Earnings announcement premium: buy large caps ~5 days before their scheduled report, sell the day after | S&P 100 stocks | ~5 days | Frazzini & Lamont 2007; Barber, De George, Lehavy & Trueman 2013 | Known calendar, short hold | normal |
| 8 | Insider-buying clusters: buy large caps after 2+ insiders buy in the open market within 10 days, hold 10 days | S&P 100 stocks | ~10 days | Lakonishok & Lee 2001; Cohen, Malloy & Pomorski 2012 | Stock-specific, public data (Alpha Vantage INSIDER_TRANSACTIONS) | normal |
| 24 | Macro-announcement days: hold SPY from the close before each jobs-report Friday to that day's close; else T-bills | SPY | 1 day | Savor & Wilson 2013, JFQA 48(2) (disputed by Ernst, Gilbert & Hrdlicka 2021) | Mostly cash, short hold; ranked last (near exhausted calendar family, dates approximate) | normal |

## Done
(Move ideas here as `idea — verdict (LOG date)`.)
- SVXY only when VIX < VIX3M (queue #1) — REJECTED: test −31.5%, Sharpe −0.52, −39% DD (LOG 2026-12-22)
- IWM/SPY and XLK/QQQ ratio reversion, long the laggard (queue #2) — REJECTED: failed validation; test ≈1.5–1.9%/yr (LOG 2026-12-22)
- Large-cap weekly short-term reversal, S&P 100 (queue #6) — REJECTED: failed validation; −72% train DD; cost-sensitive (LOG 2026-12-22)
- Note 2026-12-22: queue #3 (post-earnings drift) skipped this run: no earnings-surprise history readily available; keep it queued only if a data source is found.
- Large-to-small lead-lag, SPY→IWM (queue #9) — REJECTED: failed validation; test CAGR 5.5% vs SPY 11.3%; event t ≤ 1.7 (LOG 2026-12-23)
- High-volume return premium, S&P 100 (queue #10) — REJECTED: failed validation; no post-signal excess return (t ≈ 0) (LOG 2026-12-23)
- GDX/GLD ratio reversion (queue #7) — REJECTED: validation Sharpe 0.43; test CAGR 12.3% vs SPY 19.7%; unstable across settings (LOG 2026-12-23)
- Note 2026-12-23: queue #4 (Treasury auction cycle) blocked: www.treasurydirect.gov is not allowed by this environment's network settings, so no auction dates. Needs the host allowed, or another dated source.
- Dividend-month premium, short window (queue #11) — REJECTED: validation −6.2% / 0.08; post-2018 premium ≈ 0; returns are mostly the (taxable) dividend (LOG 2026-12-24)
- Stock return seasonality (Heston & Sadka 2008), S&P 100 2005 list — REJECTED: test CAGR 4.7% vs SPY 15.8%; long-short spread negative (LOG 2026-12-24)
- Gold as short-term safe haven after SPY drops ≥2% (Baur & Lucey 2010) — REJECTED: validation 0.29; no event effect (t < 0.7) (LOG 2026-12-24)
- Note 2026-12-24: #3, #5 and #8 need per-stock event data. Alpha Vantage EARNINGS works (MSFT: quarterly dates, estimates and surprises back to 1996), but each symbol's payload is large, so through the MCP connector it is only practical for ~5–10 names per run. Yahoo's earnings calendar (finance.yahoo.com) is blocked here. Options: test on 10 mega-caps only (small sample), or get an Alpha Vantage API key into a script.
- Oil-to-stocks lag (queue #12) — REJECTED: test CAGR 2.9% vs SPY 11.6%; corr 0.82; no lagged predictability (LOG 2026-12-25)
- Industries lead the market (queue #13) — REJECTED: validation 0.44; older 1999–2002 Sharpe −0.20; sign only in test (LOG 2026-12-25)
- Currency time-series momentum, 7 currency ETFs (Moskowitz et al. 2012; Menkhoff et al. 2012) — REJECTED: validation −0.59; test −1.7% (LOG 2026-12-25)
- Month-end stock/bond rebalancing flows (Harvey, Mazzoleni & Melone 2025) — WATCH: test +17.9%, Sharpe 0.60, corr 0.15, 15% exposure; as a sleeve in the 2× trend's cash days REJECTED by the reviewer (same-close fill; next-open test CAGR 11.4% < SPY 12.1%; signal ≈ plain turn-of-month hold) (LOG 2026-12-26)
- Note 2026-12-26: Concretum's SPY intraday momentum (Zarattini, Aziz & Barbon 2024, SSRN 4824172) trades almost daily, so the under-$25k day-trade cap (3 per 5 days) breaks it; a similar last-30-minutes rule was rejected 2026-12-10. Not queued.
- TLT moving-average trend (queue #16, YouTube: Quantified Strategies) — REJECTED: validation 0.31; test −20.3%; the video's 50-day was the worst setting (LOG 2026-12-28)
- SPY with falling-yields filter (queue #17, YouTube: Quantified Strategies) — REJECTED: test CAGR 7.0% vs SPY 17.4%; filter timing not significant (LOG 2026-12-28)
- Flight to quality, IEF after VIX jumps (queue #14) — REJECTED: validation 0.18; Sharpe above T-bills negative in every segment (LOG 2026-12-28)
- Country-ETF long-horizon reversal (queue #15) — REJECTED: validation 0.37; −57% train drop; 30 trades (LOG 2026-12-29)
- Large-cap low volatility, S&P 100 2005 list (Blitz & van Vliet 2007) — WATCH: test 8.5%/yr vs SPY 15.8%; no low-vol premium (long-short negative) (LOG 2026-12-29)
- Month-end FX hedge-rebalancing flows, FXE/UUP (Melvin & Prins 2015) — REJECTED: no train edge; Sharpe above T-bills negative everywhere (LOG 2026-12-29)
- Treasury month-end effect, IEF last 2 days (queue #19; Hartley & Schwarz 2019) — WATCH: test +5.3%/yr, Sharpe above T-bills 0.59 vs SPY 0.46, but fails at 2× costs above T-bills; weak in validation and older data (LOG 2026-12-30)
- Treasury curve carry, IEF+TLT (queue #20; Koijen et al. 2018) — REJECTED: test −4.1%; 22 trades (LOG 2026-12-30)
- Overnight-return persistence, S&P 100 2005 list (queue #18; Lou, Polk & Skouras 2019) — REJECTED: test −11.6% vs SPY +90%; returns ≈ momentum (corr 0.72) (LOG 2026-12-30)
- Note 2026-12-30: no testable ideas left in "Up next" (#3, #4, #5, #8 are data-blocked). The next run's idea search must add at least 3.
- 2× S&P trend + Treasury month-end overlay on cash days (pre-registered) — REJECTED: +0.2 pt/yr over v1 in test, resting on 3 of 16 overlay trades; fails HR2 (LOG 2026-12-31)
- Short-term momentum in high-turnover large caps (Medhat & Schmeling 2022) — REJECTED: test ≈ SPY beta (Sharpe 0.96 vs 0.93); winners-minus-losers t ≈ 0 (LOG 2026-12-31)
- Note 2026-12-31: queue #5 (earnings premium) may be testable after all by using each stock's quarterly volume-spike day as a proxy earnings date (Frazzini & Lamont's "same day four quarters ago" prediction). Try it in a coming run.
- Sector reversal only when VIX is high (queue #21; Nagel 2012) — REJECTED: validation 0.20 above T-bills; effect only in 1999–2015, reversed after (LOG 2027-01-01)
- Large-cap no-news shock reversal (queue #22; Bremer & Sweeney 1991; Savor 2012) — REJECTED: validation 0.41; test 6.7%/yr vs SPY 15.1%; −60% train DD (LOG 2027-01-01)
- Long-only distance pairs in S&P 100 stocks (queue #23; Gatev et al. 2006) — REJECTED: validation −12.5%; long-short spread negative after 2018 (LOG 2027-01-01)
- Note 2027-01-01: "Up next" has 1 testable idea (#24, disputed) plus #5 via the volume-spike proxy; the next run's search must add at least 2.
