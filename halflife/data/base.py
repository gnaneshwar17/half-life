"""The one interface every data backend implements.

A backend returns a wide DataFrame of total-return price indices:
    index   = trading dates (DatetimeIndex, ascending)
    columns = tickers
    values  = adjusted close (dividends and splits folded in) or a return index

It also declares what it can and cannot promise (SourceMeta). The card prints
these flags so a reader knows what the evidence is built on.

Raw vendor data never leaves the machine it was fetched on. Only the card's
aggregates are published.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

import pandas as pd


@dataclass
class SourceMeta:
    name: str
    survivorship_free: bool          # includes securities that later died or delisted
    delisting_returns: bool          # delisting returns folded into the return index
    point_in_time: bool              # fundamentals as-of the date they were public (n/a for pure price)
    redistributable: bool            # may the raw data be published? (vendor terms)
    notes: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


class DataSource:
    meta: SourceMeta

    def prices(self, universe: dict[str, Any], start: str, end: Optional[str]) -> pd.DataFrame:
        raise NotImplementedError


def get_source(name: str, **kwargs) -> DataSource:
    if name == "synthetic":
        from .synthetic import SyntheticSource
        return SyntheticSource(**kwargs)
    if name == "free":
        from .free import FreeSource
        return FreeSource(**kwargs)
    if name == "wrds":
        from .wrds import WRDSSource
        return WRDSSource(**kwargs)
    raise ValueError(f"unknown data source: {name}")
