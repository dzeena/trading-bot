# H24: 2x S&P trend with an asset (bonds / gold) instead of T-bills when risk-off (simulated leverage)

Main window 2004-12-01 -> 2026-12-16: train ..2018-02, validation 2018-02..2022-07, test 2022-07 ->. Older-data check 1993-11..2004-11 (proxies: VFITX for IEF, VUSTX for TLT, GC=F gold futures from 2000-08 for GLD, T-bill cash for the GLD leg before 2000-08).

Costs 5 bps/side per unit of weight traded; signal at close t, held from close t+1.


## Risk-on leg 2x (selection set)

| risk-off | train | validation | TEST | older 1993-2004 | switches main |
|---|---|---|---|---|---|
| T-bills (baseline) | +283% / CAGR +10.7% / Sharpe 0.57 / max DD -43% | +68% / CAGR +12.5% / Sharpe 0.58 / max DD -29% | +55% / CAGR +10.4% / Sharpe 0.54 / max DD -26% | +452% / CAGR +16.7% / Sharpe 0.72 / max DD -36% | 137 |
| IEF | +309% / CAGR +11.3% / Sharpe 0.59 / max DD -40% | +65% / CAGR +12.1% / Sharpe 0.56 / max DD -33% | +49% / CAGR +9.5% / Sharpe 0.50 / max DD -28% | +580% / CAGR +19.0% / Sharpe 0.79 / max DD -35% | 137 |
| TLT | +293% / CAGR +10.9% / Sharpe 0.56 / max DD -43% | +49% / CAGR +9.5% / Sharpe 0.46 / max DD -39% | +37% / CAGR +7.4% / Sharpe 0.41 / max DD -33% | +598% / CAGR +19.2% / Sharpe 0.79 / max DD -35% | 137 |
| GLD | +344% / CAGR +12.0% / Sharpe 0.57 / max DD -47% | +69% / CAGR +12.6% / Sharpe 0.57 / max DD -36% | +108% / CAGR +18.1% / Sharpe 0.79 / max DD -27% | +497% / CAGR +17.6% / Sharpe 0.73 / max DD -38% | 137 |
| better of IEF/GLD (3m mom) | +195% / CAGR +8.5% / Sharpe 0.46 / max DD -50% | +63% / CAGR +11.7% / Sharpe 0.54 / max DD -34% | +100% / CAGR +17.0% / Sharpe 0.76 / max DD -27% | +539% / CAGR +18.3% / Sharpe 0.76 / max DD -36% | 147 |

## Risk-on leg 3x (information only, not selectable)

| risk-off | train | validation | TEST | older 1993-2004 | switches main |
|---|---|---|---|---|---|
| T-bills (baseline) | +482% / CAGR +14.3% / Sharpe 0.57 / max DD -58% | +93% / CAGR +16.1% / Sharpe 0.58 / max DD -41% | +63% / CAGR +11.8% / Sharpe 0.49 / max DD -38% | +732% / CAGR +21.1% / Sharpe 0.69 / max DD -54% | 137 |
| IEF | +522% / CAGR +14.8% / Sharpe 0.58 / max DD -55% | +90% / CAGR +15.7% / Sharpe 0.57 / max DD -43% | +57% / CAGR +10.8% / Sharpe 0.47 / max DD -39% | +926% / CAGR +23.5% / Sharpe 0.73 / max DD -52% | 137 |
| TLT | +498% / CAGR +14.5% / Sharpe 0.57 / max DD -57% | +72% / CAGR +13.1% / Sharpe 0.51 / max DD -48% | +44% / CAGR +8.7% / Sharpe 0.41 / max DD -42% | +952% / CAGR +23.7% / Sharpe 0.74 / max DD -51% | 137 |
| GLD | +575% / CAGR +15.6% / Sharpe 0.59 / max DD -59% | +94% / CAGR +16.3% / Sharpe 0.58 / max DD -46% | +120% / CAGR +19.5% / Sharpe 0.67 / max DD -39% | +799% / CAGR +22.0% / Sharpe 0.70 / max DD -54% | 137 |
| better of IEF/GLD (3m mom) | +348% / CAGR +12.0% / Sharpe 0.50 / max DD -64% | +87% / CAGR +15.3% / Sharpe 0.56 / max DD -44% | +111% / CAGR +18.5% / Sharpe 0.65 / max DD -39% | +864% / CAGR +22.8% / Sharpe 0.72 / max DD -55% | 147 |
| SPY buy & hold | +203% / CAGR +8.8% / Sharpe 0.54 / max DD -55% | +52% / CAGR +10.0% / Sharpe 0.56 / max DD -34% | +91% / CAGR +15.8% / Sharpe 0.97 / max DD -19% | +206% / CAGR +10.6% / Sharpe 0.64 / max DD -48% | 0 |

## Chosen on TRAIN Sharpe (2x only): **IEF**

### IEF (chosen)

- train: +309% / CAGR +11.3% / Sharpe 0.59 / max DD -40%; switches 84
- validation: +65% / CAGR +12.1% / Sharpe 0.56 / max DD -33%; switches 29 -> PASS (ret>0, Sharpe>0.5)
- TEST: +49% / CAGR +9.5% / Sharpe 0.50 / max DD -28%; switches 24
- TEST at 2x costs: +45% / CAGR +8.9% / Sharpe 0.48 / max DD -29%
- SPY B&H: train +203% / CAGR +8.8% / Sharpe 0.54 / max DD -55%; val +52% / CAGR +10.0% / Sharpe 0.56 / max DD -34%; test +91% / CAGR +15.8% / Sharpe 0.97 / max DD -19%
- test corr of daily returns with SPY: 0.72
- older-data 1993-2004 (proxied): +580% / CAGR +19.0% / Sharpe 0.79 / max DD -35%; SPY +206% / CAGR +10.6% / Sharpe 0.64 / max DD -48%
- worst rolling 1-year return: main window -41%, incl. older -41%
- total switches main window 137, 1993-2026 218
- calendar years (strategy / SPY): 1993 +1%/+1%, 1994 -24%/+0%, 1995 +77%/+38%, 1996 +31%/+22%, 1997 +61%/+33%, 1998 +45%/+29%, 1999 +12%/+20%, 2000 -20%/-10%, 2001 +8%/-12%, 2002 +5%/-22%, 2003 +57%/+28%, 2004 +9%/+11%, 2005 +4%/+5%, 2006 +8%/+16%, 2007 -19%/+5%, 2008 +11%/-37%, 2009 +29%/+26%, 2010 -10%/+15%, 2011 -9%/+2%, 2012 +24%/+16%, 2013 +71%/+32%, 2014 +17%/+13%, 2015 -19%/+1%, 2016 +19%/+12%, 2017 +45%/+22%, 2018 -12%/-5%, 2019 +25%/+31%, 2020 +37%/+18%, 2021 +61%/+29%, 2022 -41%/-18%, 2023 +25%/+26%, 2024 +45%/+25%, 2025 +13%/+18%, 2026 -13%/+3%

### T-bills (baseline) (baseline)

- train: +283% / CAGR +10.7% / Sharpe 0.57 / max DD -43%; switches 84
- validation: +68% / CAGR +12.5% / Sharpe 0.58 / max DD -29%; switches 29 -> PASS (ret>0, Sharpe>0.5)
- TEST: +55% / CAGR +10.4% / Sharpe 0.54 / max DD -26%; switches 24
- TEST at 2x costs: +53% / CAGR +10.1% / Sharpe 0.53 / max DD -27%
- SPY B&H: train +203% / CAGR +8.8% / Sharpe 0.54 / max DD -55%; val +52% / CAGR +10.0% / Sharpe 0.56 / max DD -34%; test +91% / CAGR +15.8% / Sharpe 0.97 / max DD -19%
- test corr of daily returns with SPY: 0.71
- older-data 1993-2004 (proxied): +452% / CAGR +16.7% / Sharpe 0.72 / max DD -36%; SPY +206% / CAGR +10.6% / Sharpe 0.64 / max DD -48%
- worst rolling 1-year return: main window -34%, incl. older -34%
- total switches main window 137, 1993-2026 218
- calendar years (strategy / SPY): 1993 +1%/+1%, 1994 -23%/+0%, 1995 +77%/+38%, 1996 +30%/+22%, 1997 +61%/+33%, 1998 +42%/+29%, 1999 +12%/+20%, 2000 -24%/-10%, 2001 +3%/-12%, 2002 -6%/-22%, 2003 +58%/+28%, 2004 +9%/+11%, 2005 +5%/+5%, 2006 +10%/+16%, 2007 -20%/+5%, 2008 -4%/-37%, 2009 +39%/+26%, 2010 -8%/+15%, 2011 -11%/+2%, 2012 +25%/+16%, 2013 +71%/+32%, 2014 +18%/+13%, 2015 -19%/+1%, 2016 +17%/+12%, 2017 +45%/+22%, 2018 -13%/-5%, 2019 +26%/+31%, 2020 +33%/+18%, 2021 +61%/+29%, 2022 -33%/-18%, 2023 +19%/+26%, 2024 +45%/+25%, 2025 +14%/+18%, 2026 -13%/+3%

Note: simulated 2x leverage ran about 0.7 pt/yr more optimistic than the real SSO over its life (see 2026_12_16_leveraged_trend.md); subtract roughly that from the risk-on share of returns.
