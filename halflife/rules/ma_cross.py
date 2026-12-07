"""§3.12 Two moving averages, eq. (322).

Our words: long when the fast average is above the slow one, short when below.
Retail convention is 50/200. The paper's worked example is 10/30. Both are run
in the sensitivity table.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def ma_cross(prices: pd.DataFrame, fast: int = 50, slow: int = 200) -> pd.DataFrame:
    if fast >= slow:
        raise ValueError("fast must be shorter than slow")
    f = prices.rolling(fast, min_periods=fast).mean()
    s = prices.rolling(slow, min_periods=slow).mean()
    pos = np.sign(f - s)
    return pos.where(f.notna() & s.notna(), 0.0).astype(float)
