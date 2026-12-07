# Contributing

Thank you. Three kinds of contribution are especially welcome.

## 1. A reproduction

Run the CRSP command on your own WRDS login, compare `results/wrds/table.csv` with the committed one, and open a pull request that adds one row to the *Reproductions* table in the README. Say whether the numbers matched to two decimals. A mismatch is a finding, not a failure. Open an issue with your `results.json`.

## 2. A rule

A new rule is one file in `halflife/rules/`, a registry entry with a plain-words description and a citation to a published source, and nothing else. It must pass `tests/test_rules_no_leak.py` unchanged. Parameters must be the source's defaults or a stated convention, with the reason written in the docstring. Rules tuned to look good will be declined politely.

## 3. A correction

If a number, a definition, or a citation is wrong, open an issue with the line and the fix. Corrections to METHOD.md get a dated entry in its change log.

## Rules of the house

- No raw vendor data in the repository, ever. `data_cache/` and `results/*/daily_*.csv` are git-ignored for this reason.
- No claim that a rule makes money. The repository reports evidence and its limits.
- Keep it small. If a change needs a new dependency, say why in the pull request.
