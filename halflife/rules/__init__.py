"""The five rules. Each is a pure function:

    rule(prices: DataFrame, **params) -> DataFrame of target weights

Row t may use prices up to and including row t. Nothing after. The engine
applies the execution delay, and tests/test_rules_no_leak.py scrambles the
future and asserts every rule's past rows are unchanged.

Citations are to Kakushadze & Serur (2018), "151 Trading Strategies", SSRN 3247865.
"""
from __future__ import annotations

from .ma200 import price_vs_ma200
from .ma_cross import ma_cross
from .momentum import momentum_12_1
from .reversal import reversal_1m
from .rsi import rsi_reversion

RULES = {
    "ma200": {
        "fn": price_vs_ma200, "params": {"window": 200},
        "name": "Price above its 200-day average", "cite": "§3.11, eq. (319)",
        "plain": "Long a stock when its price is above its own 200-day average, short when below.",
    },
    "ma_cross": {
        "fn": ma_cross, "params": {"fast": 50, "slow": 200},
        "name": "50/200 moving-average cross", "cite": "§3.12, eq. (322)",
        "plain": "Long when the 50-day average is above the 200-day, short when below.",
    },
    "momentum": {
        "fn": momentum_12_1, "params": {"formation": 11, "skip": 1, "decile": 0.1},
        "name": "12-1 month momentum", "cite": "§3.1, eqs. (266)-(267), (272)",
        "plain": "Each month, long the 10% of stocks that rose most over the prior year (skipping the last month), short the 10% that fell most.",
    },
    "reversal": {
        "fn": reversal_1m, "params": {"decile": 0.1},
        "name": "One-month reversal", "cite": "§3.9 and §3.1 fn. 50",
        "plain": "Each month, long last month's 10% biggest losers, short last month's 10% biggest winners.",
    },
    "rsi": {
        "fn": rsi_reversion, "params": {"window": 14, "low": 0.3, "high": 0.7},
        "name": "RSI(14) mean reversion", "cite": "eqs. (528)-(529), fn. 222",
        "plain": "Long a stock when its 14-day RSI is below 0.3 (oversold), short when above 0.7 (overbought), flat otherwise.",
    },
}

__all__ = ["RULES"]
