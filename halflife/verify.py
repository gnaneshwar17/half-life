"""Future-perturbation leak test. Scramble every price after date t, recompute the
rule, and demand that rows up to t are unchanged. A rule that fails this looked
into the future and does not get a chart."""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd


def future_perturbation(prices: pd.DataFrame, rule: Callable, params: dict, n_cuts: int = 5, seed: int = 0) -> tuple[bool, int]:
    rng = np.random.default_rng(seed)
    base = rule(prices, **params).reindex_like(prices).fillna(0.0)
    n = len(prices)
    worst = 0
    for c in sorted(rng.integers(int(n * 0.3), int(n * 0.9), size=n_cuts)):
        pert = prices.copy()
        fut = pert.iloc[c + 1:]
        pert.iloc[c + 1:] = fut.values * np.exp(rng.normal(0, 0.05, size=fut.shape).cumsum(axis=0))
        alt = rule(pert, **params).reindex_like(prices).fillna(0.0)
        diff = int((~np.isclose(base.iloc[:c + 1].values, alt.iloc[:c + 1].values)).sum())
        worst = max(worst, diff)
    return worst == 0, worst
