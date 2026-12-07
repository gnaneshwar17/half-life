"""Synthetic prices for testing the pipeline, never for evidence.

Geometric Brownian motion per ticker with a slowly switching drift regime, so
trend-following rules have something to bite on. Seeded, so runs reproduce.
"""
from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd

from .base import DataSource, SourceMeta


class SyntheticSource(DataSource):
    def __init__(self, seed: int = 7, regime_len: int = 120):
        self.seed = seed
        self.regime_len = regime_len
        self.meta = SourceMeta(
            name="synthetic",
            survivorship_free=True,
            delisting_returns=True,
            point_in_time=True,
            redistributable=True,
            notes="Simulated GBM with switching drift. For pipeline tests only. Carries no evidence about markets.",
        )

    def prices(self, universe: dict[str, Any], start: str, end: Optional[str]) -> pd.DataFrame:
        n = int(universe.get("n_tickers", 10))
        end = end or "2026-11-30"
        dates = pd.bdate_range(start, end)
        rng = np.random.default_rng(self.seed)
        T = len(dates)
        out = {}
        for i in range(n):
            vol = rng.uniform(0.15, 0.40) / np.sqrt(252)
            n_reg = T // self.regime_len + 1
            drifts = rng.choice([-0.0007, 0.0, 0.0007], size=n_reg, p=[0.35, 0.3, 0.35])
            mu = np.repeat(drifts, self.regime_len)[:T]
            r = mu + vol * rng.standard_normal(T)
            px = 100.0 * np.exp(np.cumsum(r))
            out[f"SYN{i:02d}"] = px
        return pd.DataFrame(out, index=dates)
