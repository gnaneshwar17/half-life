"""Performance metrics on daily returns (252 days per year)."""
from __future__ import annotations

import numpy as np
import pandas as pd

ANN = 252


def sharpe(r: pd.Series) -> float:
    r = r.dropna()
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(ANN)) if len(r) > 1 and sd > 0 else 0.0


def cagr(r: pd.Series) -> float:
    r = r.dropna()
    if len(r) == 0:
        return 0.0
    g = float((1.0 + r).prod())
    yrs = len(r) / ANN
    return g ** (1.0 / yrs) - 1.0 if g > 0 else -1.0


def max_drawdown(r: pd.Series) -> float:
    eq = (1.0 + r.fillna(0.0)).cumprod()
    return float((eq / eq.cummax() - 1.0).min())


def rolling_sharpe(r: pd.Series, years: float) -> pd.Series:
    w = int(years * ANN)
    mu = r.rolling(w).mean()
    sd = r.rolling(w).std(ddof=1)
    return (mu / sd * np.sqrt(ANN)).dropna()


def summary(res) -> dict:
    return {
        "start": str(res.net.index[0].date()),
        "end": str(res.net.index[-1].date()),
        "years": round(len(res.net) / ANN, 1),
        "n_tickers": int(res.weights.shape[1]),
        "sharpe_net": sharpe(res.net),
        "sharpe_gross": sharpe(res.gross),
        "sharpe_benchmark": sharpe(res.benchmark),
        "cagr_net": cagr(res.net),
        "cagr_benchmark": cagr(res.benchmark),
        "max_drawdown_net": max_drawdown(res.net),
        "annual_turnover": float(res.turnover.mean() * ANN),
        "cost_bps": res.cost_rate * 1e4,
    }
