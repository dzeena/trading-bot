# Research queue (next ideas to test, in order)

Each daily run takes the top 3 untested ideas, tests them per `PROTOCOL.md`, then moves them to "Done" with the
verdict and log date. Each run also looks for 1–2 new well-documented ideas (see PROTOCOL step 2) and adds them here
with a source, ranked by fit with the user's goals: short holds (about 1 hour to 10 days), liquid ETFs or large
caps, $500 account, low correlation with the S&P 500, published evidence.

Do not add variants of exhausted families (see PROTOCOL step 2).

## Up next

| # | Idea | Market | Hold | Evidence / source | Why it fits | Tier |
|---|---|---|---|---|---|---|
| 1 | Volatility risk premium: hold SVXY only when VIX < VIX3M (futures in contango); cash otherwise. Stress-test Feb 2018 and Mar 2020 | SVXY, VIX, VIX3M | days–weeks | Volatility risk premium (Carr & Wu 2009; Simon & Campasano 2014, VIX futures basis) | Different return source from stock direction | HIGHER-RISK |
| 2 | Ratio mean reversion, long-only side: buy the laggard of IWM/SPY and XLK/QQQ when the 5-day ratio z-score is beyond −2; exit at 0 | IWM, SPY, XLK, QQQ | 1–10 days | Pairs trading (Gatev, Goetzmann & Rouwenhorst 2006) | Short holds, aims at low SPY correlation | normal |
| 3 | Post-earnings announcement drift: buy large caps after a big positive surprise, hold ~10 days (needs earnings-surprise history; skip if unavailable) | S&P 100 stocks | ~10 days | Bernard & Thomas 1989; still reported in large caps after 2000 (Chordia et al. 2009, weaker) | Stock-specific, short hold | normal |
| 4 | Treasury auction cycle: hold TLT/IEF from the day after a 10y/30y auction for ~5 days; avoid the days before | TLT, IEF | ~5 days | Lou, Yan & Zhang 2013 (Treasury yields rise before auctions, fall after) | Bonds, near-zero SPY correlation | normal |
| 5 | Earnings announcement premium: buy large caps ~5 days before their scheduled report, sell the day after | S&P 100 stocks | ~5 days | Frazzini & Lamont 2007; Barber, De George, Lehavy & Trueman 2013 | Known calendar, short hold | normal |
| 6 | Large-cap short-term reversal: each week buy the 5 worst S&P 100 stocks of the past week, hold 1 week | S&P 100 stocks | 1 week | Jegadeesh 1990; Lehmann 1990; works best in liquid large caps (de Groot, Huij & Zhou 2012) | Stock-level, not index dip buying | normal |
| 7 | Gold miners vs gold ratio mean reversion (long the laggard of GDX/GLD on a 2σ 10-day move) | GDX, GLD | 1–10 days | Pairs/cointegration literature; practitioner evidence | Low SPY correlation | normal |
| 8 | Insider-buying clusters: buy large caps after 2+ insiders buy in the open market within 10 days, hold 10 days | S&P 100 stocks | ~10 days | Lakonishok & Lee 2001; Cohen, Malloy & Pomorski 2012 | Stock-specific, public data (Alpha Vantage INSIDER_TRANSACTIONS) | normal |
| 9 | Large-to-small lead-lag: after SPY beats IWM by > 1% in a day, buy IWM for 1–3 days | SPY, IWM | 1–3 days | Lo & MacKinlay 1990 (large caps lead small caps) | Short hold, simple rule | normal |

## Done
(Move ideas here as `idea — verdict (LOG date)`.)
