# Research queue (next ideas to test, in order)

Each daily run takes the top 3 untested ideas, tests them per `PROTOCOL.md`, then moves them to "Done" with the
verdict and log date. Each run also looks for 1–2 new well-documented ideas (see PROTOCOL step 2) and adds them here
with a source, ranked by fit with the user's goals: short holds (about 1 hour to 10 days), liquid ETFs or large
caps, $500 account, low correlation with the S&P 500, published evidence.

Do not add variants of exhausted families (see PROTOCOL step 2).

## Up next

| # | Idea | Market | Hold | Evidence / source | Why it fits | Tier |
|---|---|---|---|---|---|---|
| 16 | TLT 50-day moving-average trend: hold TLT when it closes above its 50-day SMA, else cash/SHY (video's standard version; also 100/200-day for robustness) | TLT, SHY | days–weeks | YouTube: Quantified Strategies, "TLT 50 Day Moving Average Strategy Backtest" https://youtu.be/3jJ2wcnhIYE; trend following in bonds (Moskowitz, Ooi & Pedersen 2012) | User's channel (test first); bonds, low SPY correlation | normal |
| 17 | S&P 500 with a falling-yields filter: hold SPY only when the 10-year yield (^TNX) is below its N-day average (or falling over N days), else IEF/cash | SPY, ^TNX, IEF | days–weeks | YouTube: Quantified Strategies, "What Happens to an S&P 500 Strategy When Bond Yields Fall?" https://youtu.be/Prbu37wpVnA | User's channel (test first); macro filter, not tested before | normal |
| 3 | Post-earnings announcement drift: buy large caps after a big positive surprise, hold ~10 days (needs earnings-surprise history; skip if unavailable) | S&P 100 stocks | ~10 days | Bernard & Thomas 1989; still reported in large caps after 2000 (Chordia et al. 2009, weaker) | Stock-specific, short hold | normal |
| 4 | Treasury auction cycle: hold TLT/IEF from the day after a 10y/30y auction for ~5 days; avoid the days before | TLT, IEF | ~5 days | Lou, Yan & Zhang 2013 (Treasury yields rise before auctions, fall after) | Bonds, near-zero SPY correlation | normal |
| 5 | Earnings announcement premium: buy large caps ~5 days before their scheduled report, sell the day after | S&P 100 stocks | ~5 days | Frazzini & Lamont 2007; Barber, De George, Lehavy & Trueman 2013 | Known calendar, short hold | normal |
| 8 | Insider-buying clusters: buy large caps after 2+ insiders buy in the open market within 10 days, hold 10 days | S&P 100 stocks | ~10 days | Lakonishok & Lee 2001; Cohen, Malloy & Pomorski 2012 | Stock-specific, public data (Alpha Vantage INSIDER_TRANSACTIONS) | normal |
| 14 | Flight to quality: hold TLT/IEF for 1–5 days after a day when VIX jumps ≥ 15–20% (or SPY falls hard); cash otherwise | TLT, IEF, ^VIX | 1–5 days | Connolly, Stivers & Sun 2005, "Stock market uncertainty and the stock-bond return relation", JFQA 40(1) | Short hold, low SPY correlation (medium-low priority: gold version failed 2026-12-24) | normal |
| 15 | Long-horizon reversal across country ETFs: each year buy the 3–5 country ETFs furthest below their long-run price relative to the world; hold 12 months | ~16 country ETFs | 1 year | Balvers, Wu & Gilliland 2000, "Mean reversion across national stock markets...", J. Finance 55(2) | Strong evidence; long hold (long-term sleeve only) | normal |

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
