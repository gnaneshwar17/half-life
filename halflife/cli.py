"""halflife run --source {synthetic,free,wrds} [--start 1926-01-01] [--n 500] [--window 5] [--cost 10]

Runs the five rules, the leak test, the fade definition and the sensitivity grid,
and writes results/<source>/RESULTS.md with one chart per rule.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from .data import get_source
from .engine import run as run_backtest
from .fade import fade, sensitivity
from .metrics import summary
from .report import overview_chart, rule_chart, write_results
from .rules import RULES
from .verify import future_perturbation

COST_GRID = (5.0, 10.0, 20.0)
WINDOW_GRID = (3.0, 5.0, 7.0)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="halflife")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--source", default="synthetic", choices=["synthetic", "free", "wrds"])
    r.add_argument("--start", default=None)
    r.add_argument("--end", default=None)
    r.add_argument("--n", type=int, default=500, help="universe size (wrds: top-N by market cap, synthetic: n tickers)")
    r.add_argument("--window", type=float, default=5.0, help="rolling Sharpe window, years")
    r.add_argument("--cost", type=float, default=10.0, help="headline cost, bps per unit turnover")
    r.add_argument("--wrds-user", default=None)
    r.add_argument("--provider", default="stooq", choices=["stooq", "yfinance"])
    r.add_argument("--out", default="results")
    args = p.parse_args(argv)

    src_kwargs = {"username": args.wrds_user} if args.source == "wrds" else ({"provider": args.provider} if args.source == "free" else {})
    src = get_source(args.source, **src_kwargs)
    start = args.start or {"synthetic": "1990-01-01", "free": "2000-01-01", "wrds": "1926-01-01"}[args.source]
    if args.source == "synthetic":
        universe = {"n_tickers": min(args.n, 60)}
    elif args.source == "free":
        universe = {"tickers": ["SPY", "AAPL", "MSFT", "AMZN", "GOOGL", "JPM", "XOM", "JNJ", "PG", "KO", "WMT", "HD", "UNH",
                                "V", "DIS", "BA", "IBM", "GE", "INTC", "CSCO", "PFE", "MRK", "CVX", "CAT", "MCD", "T", "VZ", "NKE", "ORCL", "QCOM"]}
    else:
        universe = {"named": "crsp_top_by_mcap", "n": args.n}

    prices = src.prices(universe, start, args.end)
    print(f"[halflife] {src.meta.name}: {prices.shape[1]} tickers, {prices.index[0].date()} to {prices.index[-1].date()}")
    demo = "Synthetic demonstration: simulated prices, carries no evidence about markets. Replaced by the CRSP run." if args.source == "synthetic" else ""

    out_dir = Path(args.out) / args.source
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, sens, leak, curves = [], {}, {}, {}
    for key, meta in RULES.items():
        fn, params = meta["fn"], meta["params"]
        ok, worst = future_perturbation(prices, fn, params)
        leak[key] = (ok, worst)
        if not ok:
            print(f"[halflife] {key}: LEAK ({worst} cells). No chart.")
            continue
        res = run_backtest(prices, fn, params, delay=1, cost_bps=args.cost)
        f = fade(res.net, args.window)
        m = summary(res)
        rows.append({"key": key, "name": meta["name"], "cite": meta["cite"], "plain": meta["plain"],
                     "worked_from": f.worked_from.strftime("%Y-%m") if f.worked_from is not None else None,
                     "faded_on": f.faded_on.strftime("%Y-%m") if f.faded_on is not None else None,
                     "revived_on": f.revived_on.strftime("%Y-%m") if f.revived_on is not None else None,
                     "half_life": round(f.half_life_years, 1) if f.half_life_years is not None else None,
                     "status": f.status, **m})
        by_cost = {c: run_backtest(prices, fn, params, delay=1, cost_bps=c).net for c in COST_GRID}
        sens[key] = sensitivity(by_cost, WINDOW_GRID)
        curves[meta["name"]] = res.net
        rule_chart(key, meta, res, f, args.window, out_dir / f"{key}.png", label=src.meta.name)
        print(f"[halflife] {key:9s} Sharpe {m['sharpe_net']:5.2f}  bench {m['sharpe_benchmark']:5.2f}  {f.status}")
    overview_chart(curves, args.window, out_dir / "overview.png", label=f"({src.meta.name})")
    path = write_results(out_dir, src.meta, rows, sens, leak, args.window, args.cost, demo)
    pd.DataFrame(rows).to_csv(out_dir / "table.csv", index=False)
    print(f"[halflife] wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
