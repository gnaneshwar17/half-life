<div align="center">

# half-life

**When did the simple stock-trading rules stop working?**

Five rules everyone trades · a century of US stocks, dead ones included · one definition of "faded" · one chart each

[![Tests](https://github.com/gnaneshwar17/half-life/actions/workflows/tests.yml/badge.svg)](https://github.com/gnaneshwar17/half-life/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Evidence, not advice](https://img.shields.io/badge/evidence-not%20advice-lightgrey.svg)](#disclaimer)

</div>

---

## Overview

Retail traders are sold moving-average crosses, RSI, momentum and "buy the losers" as if they were timeless. Academics measure the decay of *factors*, once, in papers. Nobody keeps a public, reproducible record of when the *rules* people actually trade stopped paying after costs.

`half-life` does that for five of them. Each rule is written in twenty lines, cited to the equation it comes from, run on survivorship-free daily data with transaction costs and a one-day execution delay, and summarised by one number: the date its rolling Sharpe went negative and stayed there.

The repository is small on purpose. One engine, five rules, one metric, one definition of "faded", and a sensitivity table that shows how much that definition matters.

## Key results

> **Status: CRSP run pending.** The table below is a synthetic demonstration produced by `halflife run --source synthetic`. It shows the output format and proves the pipeline runs end to end. It carries no evidence about markets. It will be replaced by the run on CRSP daily data (1926 to present) via WRDS.

| Rule | Source | Worked from | Faded on | Half-life | Status |
|---|---|---|---|---|---|
| Price above its 200-day average | §3.11 | — | — | — | *pending CRSP* |
| 50/200 moving-average cross | §3.12 | — | — | — | *pending CRSP* |
| 12-1 month momentum | §3.1 | — | — | — | *pending CRSP* |
| One-month reversal | §3.9 | — | — | — | *pending CRSP* |
| RSI(14) mean reversion | eqs. (528)–(529) | — | — | — | *pending CRSP* |

Synthetic demonstration (pipeline only): [`results/synthetic/RESULTS.md`](results/synthetic/RESULTS.md)

<p align="center"><img src="results/synthetic/overview.png" width="860" alt="Rolling 5-year Sharpe of five rules, synthetic demonstration"></p>

## Quick start

```bash
git clone https://github.com/gnaneshwar17/half-life && cd half-life
pip install -e ".[dev]"
pytest                                   # 16 tests: engine, fade definition, and a leak test on every rule

halflife run --source synthetic          # pipeline demonstration, 8 seconds, no data needed
halflife run --source free               # 30 large US stocks from Stooq, fetched at runtime (survivorship bias present)
halflife run --source wrds --wrds-user YOU --n 500 --start 1926-01-01   # the real run, needs your own WRDS login
```

Output lands in `results/<source>/`: `RESULTS.md`, one chart per rule, `overview.png`, `table.csv`, `results.json`.

## The five rules

| Key | Rule | Plain words | Cited to |
|---|---|---|---|
| `ma200` | Price vs 200-day average | Long above the line, short below | Kakushadze & Serur (2018) §3.11, eq. (319) |
| `ma_cross` | 50/200 cross | Long when the fast average is above the slow | §3.12, eq. (322) |
| `momentum` | 12-1 momentum | Monthly, long the top decile of past-year winners, short the bottom | §3.1, eqs. (266)–(267), (272) |
| `reversal` | One-month reversal | Monthly, long last month's losers, short the winners | §3.9, §3.1 fn. 50 |
| `rsi` | RSI(14) reversion | Long below 0.3, short above 0.7 | eqs. (528)–(529), fn. 222 |

Parameters are the retail conventions or the paper's own defaults. Nothing is tuned to the data. The sensitivity tables run the paper's 10/30 cross alongside 50/200.

## Method in one paragraph

Daily total-return prices. A rule returns target weights using only data up to the current day. The engine holds them with a one-day delay, normalises gross exposure to 1, charges a linear cost per unit of turnover (10 bps headline, 5 and 20 in the sensitivity table), and compares against an equal-weight buy-and-hold of the same universe. The rolling 5-year Sharpe of net returns is computed daily. **Worked from** is the first date it is positive and stays positive for three years. **Faded on** is the first date after that when it is negative and stays negative for three years. **Half-life** is the gap. A slump shorter than three years is reported as *fading, unconfirmed*, never as a fade. A later three-year positive run is reported as *revived*. Full detail, including every choice we made and why, is in [METHOD.md](METHOD.md).

## Verification

Every rule passes a future-perturbation test before it gets a chart: prices after a random date are scrambled, the rule is recomputed, and every row up to that date must be unchanged. Two deliberately leaky rules are kept in the test suite to prove the test catches what it should. See [`tests/test_rules_no_leak.py`](tests/test_rules_no_leak.py).

## Limitations

We would rather you read these than discover them.

- **"Faded" is a definition, not a fact.** A 3-year window moves the dates relative to a 5-year window. We publish three windows and three cost levels for every rule and name the headline choice.
- **Costs set the date.** At 5 bps a rule dies later than at 20 bps. Daily-rebalanced rules (RSI, the 200-day line) are the most sensitive. The sensitivity table makes this visible rather than hiding it.
- **Five rules, US common stocks only.** Chosen before any result was seen, from a published catalogue, for being what retail traders actually use. A different five would give a different page.
- **Equal weight, top 500 by market cap, long-short.** Retail trades long-only. The long-only variants are a planned addition, not a current result.
- **The history needs licensed data.** CRSP via WRDS is not redistributable. We publish code and aggregates. Anyone with WRDS access reproduces every number with one command. Free-data runs use only surviving tickers and say so on the page.
- **Updates after the licence lapses** use free data, which reintroduces survivorship bias for new months only. The results page records which backend produced which period.
- **One reproduction so far.** Until a second person reruns the CRSP command and signs below, treat the numbers as one author's work.

## Roadmap

- [ ] CRSP run, 1926 to present, top 500 by market cap
- [ ] Long-only variants of all five rules
- [ ] Second independent reproduction (volunteer with WRDS access wanted)
- [ ] Monthly re-run on free data with a dated changelog
- [ ] Five more rules from the same catalogue

## Reproductions

| Date | Who | Backend | Command | Match |
|---|---|---|---|---|
| — | — | — | — | — |

## Citation

If this repository is useful in your work, please cite it and the catalogue the rules come from.

```bibtex
@software{halflife2026,
  author = {Umapathy, Gnaneshwar},
  title  = {half-life: when did the simple stock-trading rules stop working?},
  year   = {2026},
  url    = {https://github.com/gnaneshwar17/half-life}
}
@article{kakushadze2018,
  author  = {Kakushadze, Zura and Serur, Juan Andr{\'e}s},
  title   = {151 Trading Strategies},
  journal = {SSRN Electronic Journal},
  year    = {2018},
  note    = {SSRN 3247865}
}
```

## Acknowledgements

The rules are drawn from Kakushadze and Serur's *151 Trading Strategies*, which the authors made freely available. Their text and figures are not reproduced here. The CRSP query follows the conventions in *Tidy Finance* (Scheuch, Voigt, Weiss, Frey). This project is independent of all of them.

## Disclaimer

Evidence, not advice. This repository makes no claim that any rule is or will be profitable. Nothing here is a recommendation to trade anything. Rules stop working, often abruptly, and past performance does not predict future results.

## License

MIT. See [LICENSE](LICENSE).
