"""§3.9 Mean reversion (contrarian), monthly form. See also §3.1 footnote 50 on
the short-term reversal that motivates the 1-month skip in momentum.

Our words: at each month end, rank stocks by last month's return. Long the
bottom decile (losers), short the top decile (winners), hold for one month.
"""
from __future__ import annotations

import pandas as pd

from ._monthly import decile_weights, hold_monthly, month_ends


def reversal_1m(prices: pd.DataFrame, decile: float = 0.1) -> pd.DataFrame:
    me = month_ends(prices.index)
    pm = prices.loc[me]
    score = pm / pm.shift(1) - 1.0
    w = decile_weights(score, decile, long_high=False)
    return hold_monthly(w, prices.index)
