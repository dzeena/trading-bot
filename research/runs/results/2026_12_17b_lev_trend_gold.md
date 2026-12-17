# H27: 2x S&P trend with GOLD as the risk-off asset - pre-registered re-test (simulated leverage)

Gold series: GC=F front futures from 2000-08-31, GLD from 2004-11-18. **Yahoo has no gold bullion series before 2000-08** (only gold-miner equity funds such as ^XAU/FKRCX/USERX, not used), so the gold leg earns T-bills before 2000-08; the only clean older gold period is 2000-09-01 -> 2004-11-30 (4.2 years).

Rules fixed in advance (no parameters). Signal at close t, held from close t+1; 5 bps/side per unit traded. Sharpe is on raw daily returns (as in earlier runs).

## (a) Older data - NOT used in any earlier selection involving gold

### CLEAN gold period 2000-09 -> 2004-11

| strategy | result | 2x costs | switches | worst 1-yr | corr SPY |
|---|---|---|---|---|---|
| H27: 2x / GLD | +58% / CAGR +11.3% / Sharpe 0.65 / max DD -17% | +52% / CAGR +10.4% / Sharpe 0.61 / max DD -17% | 36 | -12% | 0.18 |
| frozen 2x / T-bills | +42% / CAGR +8.7% / Sharpe 0.61 / max DD -14% | +40% / CAGR +8.3% / Sharpe 0.58 / max DD -15% | 36 | -8% | 0.39 |
| (c) 2x / GLD-if-gold-trend-up else T-bills | +59% / CAGR +11.7% / Sharpe 0.70 / max DD -15% | +54% / CAGR +10.8% / Sharpe 0.66 / max DD -16% | 39 | -9% | 0.20 |
| SPY buy & hold | -17% / CAGR -4.4% / Sharpe -0.12 / max DD -47% | - | 0 | -33% | 1.00 |

### full older window 1993-11 -> 2004-11 (gold = T-bills before 2000-08)

| strategy | result | 2x costs | switches | worst 1-yr | corr SPY |
|---|---|---|---|---|---|
| H27: 2x / GLD | +510% / CAGR +17.8% / Sharpe 0.74 / max DD -38% | +475% / CAGR +17.2% / Sharpe 0.72 / max DD -39% | 81 | -29% | 0.65 |
| frozen 2x / T-bills | +452% / CAGR +16.7% / Sharpe 0.72 / max DD -36% | +430% / CAGR +16.3% / Sharpe 0.71 / max DD -37% | 81 | -29% | 0.71 |
| (c) 2x / GLD-if-gold-trend-up else T-bills | +518% / CAGR +17.9% / Sharpe 0.75 / max DD -34% | +485% / CAGR +17.3% / Sharpe 0.73 / max DD -35% | 84 | -29% | 0.66 |
| SPY buy & hold | +206% / CAGR +10.6% / Sharpe 0.64 / max DD -48% | - | 0 | -33% | 1.00 |

### pre-gold part 1993-11 -> 2000-08 (GLD version == T-bill version here)

| strategy | result | 2x costs | switches | worst 1-yr | corr SPY |
|---|---|---|---|---|---|
| H27: 2x / GLD | +287% / CAGR +22.0% / Sharpe 0.80 / max DD -34% | +279% / CAGR +21.6% / Sharpe 0.79 / max DD -35% | 45 | -29% | 0.91 |
| frozen 2x / T-bills | +287% / CAGR +22.0% / Sharpe 0.80 / max DD -34% | +279% / CAGR +21.6% / Sharpe 0.79 / max DD -35% | 45 | -29% | 0.91 |
| (c) 2x / GLD-if-gold-trend-up else T-bills | +287% / CAGR +22.0% / Sharpe 0.80 / max DD -34% | +279% / CAGR +21.6% / Sharpe 0.79 / max DD -35% | 45 | -29% | 0.91 |
| SPY buy & hold | +270% / CAGR +21.2% / Sharpe 1.22 / max DD -19% | - | 0 | -1% | 1.00 |

## (b) 2004-12 -> today, 60/20/20 - ALREADY SEEN (yesterday's H24 included GLD on these exact windows; NOT independent evidence)

train ..2018-02, validation 2018-02..2022-07, test 2022-07 -> 2026-12-17

| strategy | train | validation | TEST | TEST 2x costs | test switches | test corr SPY |
|---|---|---|---|---|---|---|
| H27: 2x / GLD | +339% / CAGR +11.8% / Sharpe 0.57 / max DD -47% | +71% / CAGR +13.0% / Sharpe 0.58 / max DD -36% | +111% / CAGR +18.4% / Sharpe 0.80 / max DD -27% | +106% / CAGR +17.8% / Sharpe 0.78 / max DD -28% | 24 | 0.74 |
| frozen 2x / T-bills | +278% / CAGR +10.6% / Sharpe 0.57 / max DD -43% | +70% / CAGR +12.8% / Sharpe 0.59 / max DD -29% | +55% / CAGR +10.4% / Sharpe 0.54 / max DD -26% | +53% / CAGR +10.1% / Sharpe 0.53 / max DD -27% | 24 | 0.71 |
| (c) 2x / GLD-if-gold-trend-up else T-bills | +254% / CAGR +10.0% / Sharpe 0.52 / max DD -45% | +72% / CAGR +13.0% / Sharpe 0.58 / max DD -34% | +93% / CAGR +16.1% / Sharpe 0.73 / max DD -26% | +89% / CAGR +15.6% / Sharpe 0.72 / max DD -27% | 26 | 0.70 |
| SPY buy & hold | +201% / CAGR +8.7% / Sharpe 0.54 / max DD -55% | +52% / CAGR +10.0% / Sharpe 0.55 / max DD -34% | +99% / CAGR +16.9% / Sharpe 1.03 / max DD -19% | - | 0 | 1.00 |

## Whole record and calendar years

- H27: 2x / GLD: 1993-2026 +9551% / CAGR +14.8% / Sharpe 0.66 / max DD -47%; 2004-2026 +1482% / CAGR +13.4% / Sharpe 0.62 / max DD -47%; switches total 218; worst rolling 1-yr -38% (main window -38%)
- frozen 2x / T-bills: 1993-2026 +5392% / CAGR +12.9% / Sharpe 0.62 / max DD -43%; 2004-2026 +895% / CAGR +11.0% / Sharpe 0.56 / max DD -43%; switches total 218; worst rolling 1-yr -34% (main window -34%)
- (c) 2x / GLD-if-gold-trend-up else T-bills: 1993-2026 +7140% / CAGR +13.8% / Sharpe 0.64 / max DD -46%; 2004-2026 +1072% / CAGR +11.8% / Sharpe 0.58 / max DD -46%; switches total 229; worst rolling 1-yr -39% (main window -39%)
- SPY: 1993-2026 +2682% / CAGR +10.6% / Sharpe 0.63 / max DD -55%; 2004-2026 +811% / CAGR +10.6% / Sharpe 0.63 / max DD -55%; worst rolling 1-yr -47%

| year | H27 GLD | T-bills | (c) GLD-trend | SPY |
|---|---|---|---|---|
| 1993 | +1% | +1% | +1% | +1% |
| 1994 | -23% | -23% | -23% | +0% |
| 1995 | +77% | +77% | +77% | +38% |
| 1996 | +30% | +30% | +30% | +22% |
| 1997 | +61% | +61% | +61% | +33% |
| 1998 | +42% | +42% | +42% | +29% |
| 1999 | +12% | +12% | +12% | +20% |
| 2000 | -25% | -24% | -24% | -10% |
| 2001 | +2% | +3% | +4% | -12% |
| 2002 | +10% | -6% | +10% | -22% |
| 2003 | +47% | +58% | +47% | +28% |
| 2004 | +13% | +9% | +11% | +11% |
| 2005 | +1% | +5% | +1% | +5% |
| 2006 | +8% | +10% | +8% | +16% |
| 2007 | -20% | -20% | -20% | +5% |
| 2008 | -4% | -4% | -12% | -37% |
| 2009 | +54% | +39% | +55% | +26% |
| 2010 | -12% | -8% | -12% | +15% |
| 2011 | -10% | -11% | -10% | +2% |
| 2012 | +25% | +25% | +25% | +16% |
| 2013 | +71% | +71% | +71% | +32% |
| 2014 | +19% | +18% | +18% | +13% |
| 2015 | -20% | -19% | -19% | +1% |
| 2016 | +34% | +17% | +17% | +12% |
| 2017 | +45% | +45% | +45% | +22% |
| 2018 | -8% | -13% | -13% | -5% |
| 2019 | +28% | +26% | +28% | +31% |
| 2020 | +43% | +33% | +43% | +18% |
| 2021 | +61% | +61% | +61% | +29% |
| 2022 | -37% | -33% | -38% | -18% |
| 2023 | +27% | +19% | +26% | +26% |
| 2024 | +45% | +45% | +45% | +25% |
| 2025 | +25% | +14% | +25% | +18% |
| 2026 | -6% | -13% | -6% | +6% |

## Bar checks for H27 (2x / GLD)

- validation ret>0 & Sharpe>0.5: PASS (Sharpe 0.58); switches total main 137
- HR2 test CAGR +18.4% vs SPY +16.9% (2x costs +17.8%): PASS [already-seen window]
- HR3 test DD -27%, older DD -38% (clean -17%); older CAGR +17.8% vs SPY +10.6%; clean +11.3% vs SPY -4.4%: PASS
- strict bar: test Sharpe 0.80 vs SPY 1.03 (needs +0.10), DD -27% (needs <=20%): FAIL

Note: simulated 2x leverage ran about 0.7 pt/yr more optimistic than the real SSO over its life (2026_12_16_leveraged_trend.md); subtract roughly that from the risk-on share of returns.
