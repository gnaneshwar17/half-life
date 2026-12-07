"""The fade definition, written once.

rolling Sharpe  : annualised Sharpe of net daily returns over a trailing window
worked from     : first date the rolling Sharpe is positive and stays positive for `persist` years
faded on        : first date after that when it is negative and stays negative for `persist` years
half-life       : years between the two
revived on      : first date after the fade when it is positive again for `persist` years (if any)

A fade that has not yet lasted `persist` years is reported as "fading, unconfirmed",
never as a fade. The definition is a choice. METHOD.md says so, and the
sensitivity table shows how the dates move with the window and the cost.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

from .metrics import ANN, rolling_sharpe


@dataclass
class Fade:
    worked_from: Optional[pd.Timestamp]
    faded_on: Optional[pd.Timestamp]
    revived_on: Optional[pd.Timestamp]
    status: str
    half_life_years: Optional[float]
    last_rolling_sharpe: float


def _first_sustained(mask: np.ndarray, start: int, length: int) -> Optional[int]:
    """First index i >= start where mask[i : i+length] is all True and fully observed."""
    n = len(mask)
    if length <= 0 or n - start < length:
        return None
    # run lengths of True ending at each position
    run = np.zeros(n, dtype=int)
    for i in range(n):
        run[i] = run[i - 1] + 1 if (mask[i] and i > 0) else (1 if mask[i] else 0)
    for i in range(start + length - 1, n):
        if run[i] >= length:
            return i - length + 1
    return None


def fade(net: pd.Series, window_years: float = 5.0, persist_years: float = 3.0) -> Fade:
    rs = rolling_sharpe(net, window_years)
    if len(rs) == 0:
        return Fade(None, None, None, "insufficient history", None, float("nan"))
    pos = (rs > 0).to_numpy()
    neg = (rs < 0).to_numpy()
    L = int(persist_years * ANN)
    last = float(rs.iloc[-1])

    i_w = _first_sustained(pos, 0, L)
    if i_w is None:
        tail_neg = neg[-min(len(neg), L):].all()
        return Fade(None, None, None, "never worked" if tail_neg or last <= 0 else "never sustained", None, last)
    worked = rs.index[i_w]

    i_f = _first_sustained(neg, i_w, L)
    if i_f is None:
        if last < 0:
            k = len(neg) - 1
            while k > 0 and neg[k - 1]:
                k -= 1
            return Fade(worked, None, None, f"fading since {rs.index[k].strftime('%Y-%m')}, unconfirmed", None, last)
        return Fade(worked, None, None, "alive", None, last)
    faded = rs.index[i_f]

    i_r = _first_sustained(pos, i_f, L)
    revived = rs.index[i_r] if i_r is not None else None
    status = f"faded {faded.strftime('%Y-%m')}" + (f", revived {revived.strftime('%Y-%m')}" if revived is not None else "")
    return Fade(worked, faded, revived, status, (faded - worked).days / 365.25, last)


def sensitivity(net_by_cost: dict[float, pd.Series], windows=(3.0, 5.0, 7.0)) -> pd.DataFrame:
    """Fade status for every (window, cost) pair. net_by_cost maps cost_bps -> net returns."""
    rows = []
    for c, net in net_by_cost.items():
        for w in windows:
            f = fade(net, w)
            rows.append({"cost_bps": c, "window_years": w, "status": f.status,
                         "worked_from": f.worked_from.strftime("%Y-%m") if f.worked_from is not None else "",
                         "faded_on": f.faded_on.strftime("%Y-%m") if f.faded_on is not None else "",
                         "half_life_years": round(f.half_life_years, 1) if f.half_life_years is not None else ""})
    return pd.DataFrame(rows)
