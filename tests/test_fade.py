import numpy as np
import pandas as pd

from halflife.fade import fade
from halflife.metrics import ANN


def _series(parts):
    """parts: list of (years, daily_mean). Builds a daily return series with fixed vol."""
    rng = np.random.default_rng(0)
    chunks = []
    for yrs, mu in parts:
        n = int(yrs * ANN)
        chunks.append(mu + 0.01 * rng.standard_normal(n))
    r = np.concatenate(chunks)
    idx = pd.bdate_range("1990-01-01", periods=len(r))
    return pd.Series(r, index=idx)


def test_detects_fade_after_good_run():
    # 12 good years, then 10 bad years: should work, then fade, no revival
    r = _series([(12, 0.0012), (10, -0.0012)])
    f = fade(r, window_years=5, persist_years=3)
    assert f.worked_from is not None
    assert f.faded_on is not None and f.faded_on > f.worked_from
    assert f.revived_on is None
    assert f.status.startswith("faded")
    assert 5 < f.half_life_years < 15


def test_alive_when_always_good():
    r = _series([(20, 0.0012)])
    f = fade(r, 5, 3)
    assert f.status == "alive" and f.faded_on is None


def test_never_worked_when_always_bad():
    r = _series([(20, -0.0012)])
    f = fade(r, 5, 3)
    assert f.worked_from is None and f.status.startswith("never")


def test_revival_is_reported():
    r = _series([(10, 0.0012), (8, -0.0012), (10, 0.0012)])
    f = fade(r, 5, 3)
    assert f.faded_on is not None and f.revived_on is not None and f.revived_on > f.faded_on
    assert "revived" in f.status


def test_short_recent_slump_is_unconfirmed_not_faded():
    r = _series([(15, 0.0012), (1.5, -0.0030)])
    f = fade(r, 5, 3)
    assert f.faded_on is None
    assert f.status.startswith("fading") or f.status == "alive"
