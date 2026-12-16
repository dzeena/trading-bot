"""FROZEN v1 (HIGHER-RISK TIER): 2x S&P 500 (SSO) with a 200-day trend filter. Do not edit; see SPEC.md.
Input: daily adjusted closes (DataFrame with column SPY), last row = the last COMPLETED session.
Output: target weights of the strategy capital for the next open. Empty dict = all cash.
"""
KIND = "weights"
SIGNAL = "SPY"        # trend measured on the unlevered index ETF
TRADE = "SSO"         # ProShares Ultra S&P 500 (2x daily)
SMA_DAYS = 200


def target_weights(closes):
    c = closes[SIGNAL].dropna()
    if len(c) < SMA_DAYS:
        raise ValueError("need at least 200 daily closes")
    return {TRADE: 1.0} if c.iloc[-1] > c.iloc[-SMA_DAYS:].mean() else {}
