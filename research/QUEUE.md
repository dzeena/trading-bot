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
| 7 | Gold miners vs gold ratio mean reversion (long the laggard of GDX/GLD on a 2σ 10-day move) | GDX, GLD | 1–10 days | Pairs/cointegration literature; practitioner evidence | Low SPY correlation | normal |
| 8 | Insider-buying clusters: buy large caps after 2+ insiders buy in the open market within 10 days, hold 10 days | S&P 100 stocks | ~10 days | Lakonishok & Lee 2001; Cohen, Malloy & Pomorski 2012 | Stock-specific, public data (Alpha Vantage INSIDER_TRANSACTIONS) | normal |
| 9 | Large-to-small lead-lag: after SPY beats IWM by > 1% in a day, buy IWM for 1–3 days | SPY, IWM | 1–3 days | Lo & MacKinlay 1990 (large caps lead small caps) | Short hold, simple rule | normal |
| 10 | High-volume return premium: buy S&P 100 stocks whose volume is in the top decile of their own past 50 days on an up day; hold 5–10 days, 3–5 names | S&P 100 stocks | 5–10 days | Gervais, Kaniel & Mingelgrin 2001, "The High-Volume Return Premium", J. Finance 56(3) | Stock-specific attention effect, needs only daily volume | normal |
| 11 | Dividend-month premium, short window: buy large caps whose expected ex-dividend date (same quarter last year) is 5–10 trading days ahead; sell the day after the ex-date | S&P 100 dividend payers | ≤10 days | Hartzmark & Solomon 2013, "The Dividend Month Premium", J. Financial Economics 109(3) | Stock-level event known in advance | normal |

## Done
(Move ideas here as `idea — verdict (LOG date)`.)
- SVXY only when VIX < VIX3M (queue #1) — REJECTED: test −31.5%, Sharpe −0.52, −39% DD (LOG 2026-12-22)
- IWM/SPY and XLK/QQQ ratio reversion, long the laggard (queue #2) — REJECTED: failed validation; test ≈1.5–1.9%/yr (LOG 2026-12-22)
- Large-cap weekly short-term reversal, S&P 100 (queue #6) — REJECTED: failed validation; −72% train DD; cost-sensitive (LOG 2026-12-22)
- Note 2026-12-22: queue #3 (post-earnings drift) skipped this run: no earnings-surprise history readily available; keep it queued only if a data source is found.
