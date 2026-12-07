"""Helpers for rules that rebalance at month end and hold for a month."""
from __future__ import annotations

import numpy as np
import pandas as pd


def month_ends(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    s = pd.Series(index, index=index)
    return pd.DatetimeIndex(s.groupby([index.year, index.month]).max().values)


def decile_weights(score: pd.DataFrame, decile: float, long_high: bool) -> pd.DataFrame:
    """Row by row: +1/n on the top decile, -1/n on the bottom decile (or reversed)."""
    out = pd.DataFrame(0.0, index=score.index, columns=score.columns)
    for t, row in score.iterrows():
        r = row.dropna()
        n = len(r)
        k = max(1, int(np.floor(n * decile)))
        if n < 2 * k or n < 10:
            continue
        order = r.sort_values()
        lo, hi = order.index[:k], order.index[-k:]
        longs, shorts = (hi, lo) if long_high else (lo, hi)
        out.loc[t, longs] = 1.0 / k
        out.loc[t, shorts] = -1.0 / k
    return out


def hold_monthly(weights_at_month_end: pd.DataFrame, daily_index: pd.DatetimeIndex) -> pd.DataFrame:
    """Carry each month-end weight forward through the following month (no look-ahead:
    the weight dated at month end m is first held on the day after m by the engine's delay)."""
    return weights_at_month_end.reindex(daily_index).ffill().fillna(0.0)
