# Results · synthetic

> **Synthetic demonstration: simulated prices, carries no evidence about markets. Replaced by the CRSP run.**

Generated 2026-12-06. Rolling window 5 years, persistence 3 years, cost 10 bps per unit turnover, delay 1 day.
Data: Simulated GBM with switching drift. For pipeline tests only. Carries no evidence about markets.
Survivorship-free: yes. Delisting returns: yes.

## Half-life table

| Rule | Cites | Worked from | Faded on | Half-life | Status | Sharpe (full, net) | Sharpe (buy and hold) | Max drawdown | Leak test |
|---|---|---|---|---|---|---|---|---|---|
| Price above its 200-day average | §3.11, eq. (319) | 1995-08 | — | — | alive | 0.24 | 1.24 | -13.1% | pass |
| 50/200 moving-average cross | §3.12, eq. (322) | 1995-08 | — | — | alive | 0.69 | 1.24 | -8.0% | pass |
| 12-1 month momentum | §3.1, eqs. (266)-(267), (272) | 1995-11 | 2003-06 | 7.5 yrs | faded 2003-06, revived 2013-10 | 0.18 | 1.23 | -41.2% | pass |
| One-month reversal | §3.9 and §3.1 fn. 50 | — | — | — | never worked | -0.52 | 1.22 | -89.4% | pass |
| RSI(14) mean reversion | eqs. (528)-(529), fn. 222 | — | — | — | never worked | -2.38 | 1.22 | -99.9% | pass |

![overview](overview.png)

## Price above its 200-day average

*Long a stock when its price is above its own 200-day average, short when below.* (§3.11, eq. (319))

![ma200](ma200.png)

Sensitivity of the fade date to the rolling window and the cost assumption:

| Cost (bps) | Window (yrs) | Status | Worked from | Faded on | Half-life |
|---|---|---|---|---|---|
| 5 | 3 | alive | 1993-08 | — | — |
| 5 | 5 | alive | 1995-08 | — | — |
| 5 | 7 | alive | 1997-07 | — | — |
| 10 | 3 | fading since 2026-11, unconfirmed | 1996-04 | — | — |
| 10 | 5 | alive | 1995-08 | — | — |
| 10 | 7 | alive | 1997-07 | — | — |
| 20 | 3 | never worked | — | — | — |
| 20 | 5 | never sustained | — | — | — |
| 20 | 7 | never worked | — | — | — |

## 50/200 moving-average cross

*Long when the 50-day average is above the 200-day, short when below.* (§3.12, eq. (322))

![ma_cross](ma_cross.png)

Sensitivity of the fade date to the rolling window and the cost assumption:

| Cost (bps) | Window (yrs) | Status | Worked from | Faded on | Half-life |
|---|---|---|---|---|---|
| 5 | 3 | alive | 1993-08 | — | — |
| 5 | 5 | alive | 1995-08 | — | — |
| 5 | 7 | alive | 1997-07 | — | — |
| 10 | 3 | alive | 1993-08 | — | — |
| 10 | 5 | alive | 1995-08 | — | — |
| 10 | 7 | alive | 1997-07 | — | — |
| 20 | 3 | alive | 1997-04 | — | — |
| 20 | 5 | alive | 1995-08 | — | — |
| 20 | 7 | alive | 1997-07 | — | — |

## 12-1 month momentum

*Each month, long the 10% of stocks that rose most over the prior year (skipping the last month), short the 10% that fell most.* (§3.1, eqs. (266)-(267), (272))

![momentum](momentum.png)

Sensitivity of the fade date to the rolling window and the cost assumption:

| Cost (bps) | Window (yrs) | Status | Worked from | Faded on | Half-life |
|---|---|---|---|---|---|
| 5 | 3 | alive | 1994-06 | — | — |
| 5 | 5 | faded 2003-06, revived 2013-10 | 1995-11 | 2003-06 | 7.6 |
| 5 | 7 | alive | 1997-11 | — | — |
| 10 | 3 | faded 2019-10, revived 2023-05 | 1994-07 | 2019-10 | 25.3 |
| 10 | 5 | faded 2003-06, revived 2013-10 | 1995-11 | 2003-06 | 7.5 |
| 10 | 7 | faded 2004-06, revived 2013-09 | 1997-11 | 2004-06 | 6.6 |
| 20 | 3 | faded 2001-11, revived 2013-09 | 1994-07 | 2001-11 | 7.3 |
| 20 | 5 | faded 2002-05, revived 2013-10 | 1995-11 | 2002-05 | 6.5 |
| 20 | 7 | faded 2003-06, revived 2015-04 | 1997-11 | 2003-06 | 5.6 |

## One-month reversal

*Each month, long last month's 10% biggest losers, short last month's 10% biggest winners.* (§3.9 and §3.1 fn. 50)

![reversal](reversal.png)

Sensitivity of the fade date to the rolling window and the cost assumption:

| Cost (bps) | Window (yrs) | Status | Worked from | Faded on | Half-life |
|---|---|---|---|---|---|
| 5 | 3 | never worked | — | — | — |
| 5 | 5 | never worked | — | — | — |
| 5 | 7 | never worked | — | — | — |
| 10 | 3 | never worked | — | — | — |
| 10 | 5 | never worked | — | — | — |
| 10 | 7 | never worked | — | — | — |
| 20 | 3 | never worked | — | — | — |
| 20 | 5 | never worked | — | — | — |
| 20 | 7 | never worked | — | — | — |

## RSI(14) mean reversion

*Long a stock when its 14-day RSI is below 0.3 (oversold), short when above 0.7 (overbought), flat otherwise.* (eqs. (528)-(529), fn. 222)

![rsi](rsi.png)

Sensitivity of the fade date to the rolling window and the cost assumption:

| Cost (bps) | Window (yrs) | Status | Worked from | Faded on | Half-life |
|---|---|---|---|---|---|
| 5 | 3 | never worked | — | — | — |
| 5 | 5 | never worked | — | — | — |
| 5 | 7 | never worked | — | — | — |
| 10 | 3 | never worked | — | — | — |
| 10 | 5 | never worked | — | — | — |
| 10 | 7 | never worked | — | — | — |
| 20 | 3 | never worked | — | — | — |
| 20 | 5 | never worked | — | — | — |
| 20 | 7 | never worked | — | — | — |

## Disclaimer

Evidence, not advice. This repository makes no claim that any rule is or will be profitable. Nothing here is a recommendation to trade anything. Rules stop working, often abruptly.
