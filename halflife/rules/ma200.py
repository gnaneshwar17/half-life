"""§3.11 Single moving average: price crossing its own moving average, eq. (319).

Our words: long when the close is above its 200-day simple average, short when
below. Each stock on its own. The engine equal-weights the long and short books.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def price_vs_ma200(prices: pd.DataFrame, window: int = 200) -> pd.DataFrame:
    ma = prices.rolling(window, min_periods=window).mean()
    pos = np.sign(prices - ma)
    return pos.where(ma.notna(), 0.0).astype(float)
