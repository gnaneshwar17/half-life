"""§3.1 Price momentum, eqs. (266)-(267) and (272).

Our words: at each month end, rank stocks by their return over the prior
`formation` months, skipping the most recent `skip` month (the paper's S = 1,
T = 11, i.e. the 12-1 convention). Long the top decile, short the bottom
decile, equal weight within each, hold for one month.
"""
from __future__ import annotations

import pandas as pd

from ._monthly import decile_weights, hold_monthly, month_ends


def momentum_12_1(prices: pd.DataFrame, formation: int = 11, skip: int = 1, decile: float = 0.1) -> pd.DataFrame:
    me = month_ends(prices.index)
    pm = prices.loc[me]
    # P(S) / P(S + T) - 1 with t = 0 the most recent month end
    score = pm.shift(skip) / pm.shift(skip + formation) - 1.0
    w = decile_weights(score, decile, long_high=True)
    return hold_monthly(w, prices.index)
