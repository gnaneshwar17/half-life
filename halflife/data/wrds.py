"""WRDS / CRSP backend. Runs only on a machine with the user's own WRDS login.

This is the research-grade path:
  * CRSP daily stock file, current "v2" (CIZ) format: crsp.dsf_v2
  * identifying information and filters: crsp.stksecurityinfohist
  * delisting returns are already folded into dlyret in the v2 tape
    (CRSP 2.0, since July 2022), so there is no separate delist merge
  * nothing fetched here is ever written outside the local cache

Table names, column names and the common-stock filters follow Tidy Finance,
"WRDS, CRSP, and Compustat" (Scheuch, Voigt, Weiss, Frey), tidy-finance.org,
chapter read 2026-12-06. Their filters: US-incorporated common stock
(sharetype NS, securitytype EQTY, securitysubtype COM, usincflg Y,
issuertype ACOR or CORP) on NYSE, AMEX or NASDAQ (primaryexch N, A, Q),
regular-way or when-issued trading (conditionaltype RW, NW), actively
traded (tradingstatusflg A), within each permno's secinfostartdt and
secinfoenddt window.

Still not executed in this sandbox (no WRDS access here). Expect to verify
once against your account. If a column name changes, update this docstring.

Alternative: the `tidyfinance` Python package offers
    tf.download_data(domain="WRDS", dataset="crsp_daily", start_date=..., end_date=...)
with the same filters built in. It downloads the full cross-section in
batches, so for a top-N universe the query below is lighter.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import numpy as np
import pandas as pd

from .base import DataSource, SourceMeta

COMMON_STOCK_FILTERS = (
    "ssih.sharetype = 'NS' "
    "AND ssih.securitytype = 'EQTY' "
    "AND ssih.securitysubtype = 'COM' "
    "AND ssih.usincflg = 'Y' "
    "AND ssih.issuertype IN ('ACOR', 'CORP') "
    "AND ssih.primaryexch IN ('N', 'A', 'Q') "
    "AND ssih.conditionaltype IN ('RW', 'NW') "
    "AND ssih.tradingstatusflg = 'A'"
)

JOIN_SSIH = (
    "FROM crsp.dsf_v2 AS dsf "
    "INNER JOIN crsp.stksecurityinfohist AS ssih "
    "ON dsf.permno = ssih.permno "
    "AND ssih.secinfostartdt <= dsf.dlycaldt "
    "AND dsf.dlycaldt <= ssih.secinfoenddt "
)

# top-N common stocks by market cap on the first trading day on or after :asof
UNIVERSE_SQL = (
    "SELECT dsf.permno, dsf.dlycap AS mcap "
    + JOIN_SSIH +
    "WHERE dsf.dlycaldt = (SELECT MIN(dlycaldt) FROM crsp.dsf_v2 WHERE dlycaldt >= %(asof)s) "
    "AND dsf.dlycap IS NOT NULL "
    "AND " + COMMON_STOCK_FILTERS + " "
    "ORDER BY dsf.dlycap DESC LIMIT %(n)s"
)

# daily returns for a batch of permnos. dlyret already includes delisting returns.
PRICES_SQL = (
    "SELECT dsf.permno, dsf.dlycaldt AS date, dsf.dlyret AS ret "
    + JOIN_SSIH +
    "WHERE dsf.permno IN %(permnos)s "
    "AND dsf.dlycaldt BETWEEN %(start)s AND %(end)s "
    "AND " + COMMON_STOCK_FILTERS + " "
    "ORDER BY dsf.permno, dsf.dlycaldt"
)


class WRDSSource(DataSource):
    def __init__(self, username: Optional[str] = None, cache_dir: str = "data_cache", batch_size: int = 100):
        self.username = username
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.batch_size = batch_size
        self.meta = SourceMeta(
            name="wrds/crsp_v2",
            survivorship_free=True,
            delisting_returns=True,
            point_in_time=True,
            redistributable=False,
            notes=("CRSP daily (dsf_v2) total returns, delisting returns included in dlyret. "
                   "Common stocks on NYSE/AMEX/NASDAQ per Tidy Finance filters. "
                   "Licensed: raw rows never leave this machine."),
        )

    def _conn(self):
        import wrds  # optional dependency, user's own login
        return wrds.Connection(wrds_username=self.username)

    def prices(self, universe: dict[str, Any], start: str, end: Optional[str]) -> pd.DataFrame:
        end = end or "2026-12-31"
        n = int(universe.get("n", 500))
        key = f"crsp_v2_{universe.get('named', 'top')}_{n}_{start}_{end}.parquet"
        cache = self.cache_dir / key
        if cache.exists():
            return pd.read_parquet(cache)

        db = self._conn()
        permnos = db.raw_sql(UNIVERSE_SQL, params={"asof": start, "n": n})["permno"].astype(int).tolist()
        if not permnos:
            db.close()
            raise RuntimeError("universe query returned no permnos: check filters and the as-of date")

        frames = []
        for i in range(0, len(permnos), self.batch_size):
            batch = tuple(permnos[i:i + self.batch_size])
            frames.append(db.raw_sql(PRICES_SQL, params={"permnos": batch, "start": start, "end": end}))
        db.close()

        rows = pd.concat(frames, ignore_index=True)
        rows["date"] = pd.to_datetime(rows["date"])
        rows["ret"] = pd.to_numeric(rows["ret"], errors="coerce")
        rows = rows.dropna(subset=["ret"])

        wide = rows.pivot(index="date", columns="permno", values="ret").sort_index()
        idx = (1.0 + wide.fillna(0.0)).cumprod()
        # outside a stock's observed window leave NaN so the engine treats it as absent
        observed = wide.notna()
        inside = observed.cummax(axis=0) & observed[::-1].cummax(axis=0)[::-1]
        idx = idx.where(inside)
        idx.columns = [str(c) for c in idx.columns]
        idx.to_parquet(cache)
        return idx
