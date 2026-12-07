"""Free data backend. Fetched at runtime by the user, under the provider's terms.

Default provider is Stooq (plain CSV, no key). Optional provider is yfinance
if installed. Neither may be redistributed, so the fetched files live in a
local cache directory that is git-ignored.

Limits a reader must know (printed on the card):
  * no delisted securities, so survivorship bias is present
  * Stooq US equity series are split-adjusted but not dividend-adjusted
  * yfinance with auto_adjust=True is dividend-adjusted
"""
from __future__ import annotations

import io
import os
import urllib.request
from pathlib import Path
from typing import Any, Optional

import pandas as pd

from .base import DataSource, SourceMeta

STOOQ_URL = "https://stooq.com/q/d/l/?s={sym}.us&i=d"


class FreeSource(DataSource):
    def __init__(self, provider: str = "stooq", cache_dir: str = "data_cache"):
        self.provider = provider
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        adj = "split-adjusted only (no dividends)" if provider == "stooq" else "split and dividend adjusted"
        self.meta = SourceMeta(
            name=f"free/{provider}",
            survivorship_free=False,
            delisting_returns=False,
            point_in_time=True,
            redistributable=False,
            notes=f"Fetched at runtime by the user. {adj}. Survivorship bias present: dead tickers are missing.",
        )

    def _fetch_stooq(self, ticker: str) -> pd.Series:
        cache = self.cache_dir / f"stooq_{ticker}.csv"
        if cache.exists():
            df = pd.read_csv(cache, parse_dates=["Date"])
        else:
            url = STOOQ_URL.format(sym=ticker.lower())
            req = urllib.request.Request(url, headers={"User-Agent": "halflife/0.0.1"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                text = resp.read().decode("utf-8")
            if "Date" not in text[:200]:
                raise RuntimeError(f"stooq returned no data for {ticker}: {text[:120]!r}")
            df = pd.read_csv(io.StringIO(text), parse_dates=["Date"])
            df.to_csv(cache, index=False)
        s = df.set_index("Date")["Close"].astype(float).sort_index()
        s.name = ticker
        return s

    def _fetch_yfinance(self, tickers: list[str], start: str, end: Optional[str]) -> pd.DataFrame:
        import yfinance as yf  # optional dependency
        raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
        close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]].rename(columns={"Close": tickers[0]})
        return close

    def prices(self, universe: dict[str, Any], start: str, end: Optional[str]) -> pd.DataFrame:
        tickers = list(universe.get("tickers", []))
        if not tickers:
            raise ValueError("free universe needs a 'tickers' list")
        if self.provider == "yfinance":
            px = self._fetch_yfinance(tickers, start, end)
        else:
            cols = []
            for t in tickers:
                try:
                    cols.append(self._fetch_stooq(t))
                except Exception as e:  # keep going, report on the card
                    print(f"[free] skipping {t}: {e}")
            px = pd.concat(cols, axis=1)
        px = px.loc[start:end] if end else px.loc[start:]
        px = px.dropna(how="all")
        return px
