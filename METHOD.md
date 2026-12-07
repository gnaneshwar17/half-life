# Method

Every choice below was fixed before any result was seen. If a choice changes, this file changes with it, with a dated note at the bottom.

## 1. Data

| Backend | What | Survivorship-free | Delisting returns | Redistributable | Use |
|---|---|---|---|---|---|
| `wrds` | CRSP daily (`crsp.dsf_v2` + `crsp.stksecurityinfohist`), US common stock on NYSE/AMEX/NASDAQ, top-N by market cap on the start date | yes | yes (in `dlyret`) | no | the headline results |
| `free` | Stooq daily closes for a fixed list of 30 large US stocks | no | no | no | a smoke test, and monthly updates after the licence lapses |
| `synthetic` | simulated GBM with switching drift | n/a | n/a | yes | pipeline tests only |

Universe for the headline run: the 500 largest common stocks by market cap on the first trading day of the sample, held fixed. A stock that dies stays in the sample through its delisting return, then drops out. This is a simple, transparent universe. It understates turnover in the investable set, and we note that as a limitation rather than fix it with a rolling universe in this version.

Prices are total-return indices built from CRSP returns, so dividends and splits are folded in.

## 2. Execution

- Signal computed from data up to and including day *t*. Position held on day *t+1* (delay-1).
- Weights normalised so that gross exposure is 1 whenever any position is held.
- Cost: linear, `cost_rate × Σ|Δw|`, i.e. per unit of turnover. Headline 10 bps, sensitivity at 5 and 20. This is the normalisation used in the catalogue's Appendix A.
- Benchmark: equal-weight buy-and-hold of the same universe, same dates.
- No leverage, no borrowing cost on shorts, no market impact. All three flatter the rules. All three are stated here.

## 3. The five rules

| Key | Definition | Parameters | Rebalance |
|---|---|---|---|
| `ma200` | sign(close − SMA₂₀₀) | 200 | daily |
| `ma_cross` | sign(SMA₅₀ − SMA₂₀₀) | 50/200 (also 10/30 in sensitivity) | daily |
| `momentum` | rank by P(t−1)/P(t−12) − 1 at month end, long top decile, short bottom decile, equal weight | 11-month formation, 1-month skip, decile 10% | monthly |
| `reversal` | rank by last month's return at month end, long bottom decile, short top decile | decile 10% | monthly |
| `rsi` | RSI = Σ positive returns / Σ |returns| over 14 days, long < 0.3, short > 0.7, flat between | 14, 0.3, 0.7 | daily |

Per-stock rules produce positions in {−1, 0, +1} that the engine turns into equal-weight long and short books. Decile rules produce dollar-neutral weights directly.

## 4. The fade definition

Let *S(t)* be the annualised Sharpe of net daily returns over the trailing *W* years (headline *W* = 5, also 3 and 7). Let *P* = 3 years.

- **Worked from**: the first *t* such that *S* > 0 on every day in [*t*, *t+P*].
- **Faded on**: the first *t* after *worked from* such that *S* < 0 on every day in [*t*, *t+P*].
- **Half-life**: *faded on* − *worked from*, in years.
- **Revived on**: the first *t* after *faded on* such that *S* > 0 on every day in [*t*, *t+P*].
- A negative run at the end of the sample shorter than *P* is **fading, unconfirmed**.
- A rule with no sustained positive run is **never worked** (or **never sustained** if it is positive at the end).

The persistence requirement *P* exists so that one bad year is not called a death. It also means a rule can only be declared faded three years after the fact. That lag is the price of not crying wolf.

## 5. Verification

Before a rule gets a chart it passes the future-perturbation test (`halflife/verify.py`): prices after a random cut date are replaced by noise, the rule is recomputed, and every row up to the cut must be identical. Five cuts per rule. Two deliberately leaky rules live in the test suite as positive controls.

## 6. What we do not do

- No parameter tuning. Parameters are retail conventions or the catalogue's defaults.
- No selection after the fact. The five rules were listed in this file before the first run.
- No claim of profitability, in either direction.

## Change log

- 2026-12-06: method fixed. No results yet on CRSP.
