"""Relative strength index, eqs. (528)-(529), footnote 222 ([Wilder, 1978]).

RSI(t, tau) = v+ / (v+ + v-), where v+ sums the positive daily returns over the
last tau days and v- sums the magnitudes of the negative ones. Scale 0 to 1.

Our words: long when RSI(14) < 0.3 (oversold), short when > 0.7 (overbought),
flat in between. Each stock on its own.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def rsi(prices: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    r = prices.pct_change(fill_method=None)
    up = r.clip(lower=0.0).rolling(window, min_periods=window).sum()
    dn = (-r.clip(upper=0.0)).rolling(window, min_periods=window).sum()
    return up / (up + dn)


def rsi_reversion(prices: pd.DataFrame, window: int = 14, low: float = 0.3, high: float = 0.7) -> pd.DataFrame:
    x = rsi(prices, window)
    pos = pd.DataFrame(0.0, index=prices.index, columns=prices.columns)
    pos = pos.mask(x < low, 1.0).mask(x > high, -1.0)
    return pos.where(x.notna(), 0.0).astype(float)
