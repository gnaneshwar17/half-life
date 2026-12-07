import numpy as np
import pandas as pd

from halflife.engine import run, normalise
from halflife.rules import RULES
from halflife.data import get_source


def _px():
    return get_source("synthetic", seed=5).prices({"n_tickers": 25}, "2008-01-01", "2014-12-31")


def test_gross_exposure_is_one_when_active():
    px = _px()
    res = run(px, RULES["ma200"]["fn"], RULES["ma200"]["params"], cost_bps=0)
    g = res.weights.abs().sum(axis=1)
    assert np.allclose(g[g > 0].values, 1.0)


def test_delay_one_holds_yesterdays_weights():
    px = _px()
    fn, p = RULES["ma_cross"]["fn"], RULES["ma_cross"]["params"]
    res = run(px, fn, p, delay=1, cost_bps=0)
    raw = normalise(fn(px, **p)).shift(1).loc[res.weights.index]
    alive = (px.notna() & px.shift(1).notna()).loc[res.weights.index]
    expected = normalise(raw.where(alive, 0.0))
    assert np.allclose(res.weights.values, expected.values)


def test_costs_equal_rate_times_turnover():
    px = _px()
    fn, p = RULES["momentum"]["fn"], RULES["momentum"]["params"]
    r0 = run(px, fn, p, cost_bps=0)
    r10 = run(px, fn, p, cost_bps=10)
    assert np.allclose((r0.net - r10.net).values, (10 / 1e4 * r10.turnover).values, atol=1e-12)


def test_decile_rules_are_dollar_neutral():
    px = _px()
    for key in ("momentum", "reversal"):
        res = run(px, RULES[key]["fn"], RULES[key]["params"])
        net_exposure = res.weights.sum(axis=1)
        active = res.weights.abs().sum(axis=1) > 0
        assert np.allclose(net_exposure[active].values, 0.0, atol=1e-9)
