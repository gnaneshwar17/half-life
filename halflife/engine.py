"""Daily walk-forward engine on portfolio weights.

A rule returns a DataFrame of target weights, one row per day, one column per
ticker. Row t may use prices up to and including row t. The engine:

  * holds weights shifted by `delay` days (delay-1 by default, see the paper's
    Appendix A on delay-0 vs delay-1)
  * normalises so that the gross exposure sum(|w|) is 1 on every day with a position
  * charges a linear cost: cost_rate x sum(|w_t - w_{t-1}|)
  * compares against an equal-weight buy-and-hold of the same universe

Per-stock rules (moving averages, RSI) return positions in {-1, 0, +1}, which the
engine turns into equal-weight long and short books. Cross-sectional rules
(momentum, reversal) return decile weights directly.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np
import pandas as pd


@dataclass
class Result:
    net: pd.Series
    gross: pd.Series
    benchmark: pd.Series
    weights: pd.DataFrame
    turnover: pd.Series
    cost_rate: float
    delay: int
    params: dict[str, Any] = field(default_factory=dict)

    @property
    def equity(self) -> pd.Series:
        return (1.0 + self.net.fillna(0.0)).cumprod()


def normalise(w: pd.DataFrame) -> pd.DataFrame:
    g = w.abs().sum(axis=1).replace(0.0, np.nan)
    return w.div(g, axis=0).fillna(0.0)


def run(prices: pd.DataFrame, rule: Callable[..., pd.DataFrame], params: dict[str, Any],
        delay: int = 1, cost_bps: float = 10.0) -> Result:
    prices = prices.sort_index()
    rets = prices.pct_change(fill_method=None)
    alive = prices.notna() & prices.shift(1).notna()

    w = rule(prices, **params).reindex_like(prices).fillna(0.0)
    w = normalise(w)
    w = w.shift(delay).fillna(0.0)
    w = w.where(alive, 0.0)
    w = normalise(w)                      # re-normalise after dropping dead names

    dw = (w - w.shift(1).fillna(0.0)).abs().sum(axis=1)
    cost_rate = cost_bps / 1e4
    gross = (w * rets.fillna(0.0)).sum(axis=1)
    net = gross - cost_rate * dw
    bench = rets.where(alive).mean(axis=1).fillna(0.0)

    active = w.abs().sum(axis=1) > 0
    first = active.idxmax() if active.any() else prices.index[0]
    sl = slice(first, None)
    return Result(net=net.loc[sl], gross=gross.loc[sl], benchmark=bench.loc[sl],
                  weights=w.loc[sl], turnover=dw.loc[sl], cost_rate=cost_rate,
                  delay=delay, params=dict(params))
