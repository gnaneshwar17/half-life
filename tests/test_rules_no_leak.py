"""Every rule must survive the future-perturbation test, and a planted leak must fail it."""
import numpy as np
import pandas as pd
import pytest

from halflife.data import get_source
from halflife.rules import RULES
from halflife.verify import future_perturbation


@pytest.fixture(scope="module")
def prices():
    return get_source("synthetic", seed=3).prices({"n_tickers": 30}, "2005-01-01", "2016-12-31")


@pytest.mark.parametrize("key", list(RULES))
def test_rule_has_no_lookahead(prices, key):
    ok, worst = future_perturbation(prices, RULES[key]["fn"], RULES[key]["params"])
    assert ok, f"{key} changed {worst} past cells when the future was scrambled"


def test_planted_leak_is_caught(prices):
    def peeking(px, **_):
        return np.sign(px.shift(-1) - px).fillna(0.0)
    ok, worst = future_perturbation(prices, peeking, {})
    assert not ok and worst > 0


def test_centred_window_leak_is_caught(prices):
    def centred(px, **_):
        return np.sign(px.rolling(20, center=True, min_periods=1).mean() - px.rolling(60, center=True, min_periods=1).mean()).fillna(0.0)
    ok, _ = future_perturbation(prices, centred, {})
    assert not ok
