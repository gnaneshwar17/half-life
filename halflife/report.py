"""Charts and the results markdown. Everything here is aggregate: no raw data."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .fade import Fade
from .metrics import rolling_sharpe

DISCLAIMER = ("Evidence, not advice. This repository makes no claim that any rule is or will be profitable. "
              "Nothing here is a recommendation to trade anything. Rules stop working, often abruptly.")


def rule_chart(key: str, meta: dict, res, f: Fade, window_years: float, out: Path, label: str = "") -> None:
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, gridspec_kw={"height_ratios": [1.2, 1]})
    eq = res.equity
    bq = (1.0 + res.benchmark.fillna(0.0)).cumprod()
    a1.plot(eq.index, eq.values, lw=1.3, label="rule, net of costs")
    a1.plot(bq.index, bq.values, lw=1.0, alpha=0.8, label="equal-weight buy and hold")
    a1.set_yscale("log")
    a1.set_title(f"{meta['name']}  ·  {label}".rstrip(" ·"), loc="left")
    a1.legend(frameon=False, fontsize=9)
    a1.grid(alpha=0.25)

    rs = rolling_sharpe(res.net, window_years)
    if len(rs):
        a2.plot(rs.index, rs.values, lw=1.2, color="k")
        a2.fill_between(rs.index, 0, rs.values, where=rs.values >= 0, alpha=0.18, color="C2")
        a2.fill_between(rs.index, 0, rs.values, where=rs.values < 0, alpha=0.18, color="C3")
    a2.axhline(0, color="k", lw=0.6)
    for ts, txt, col in ((f.worked_from, "worked from", "C2"), (f.faded_on, "faded", "C3"), (f.revived_on, "revived", "C0")):
        if ts is not None:
            a2.axvline(ts, color=col, lw=1, ls="--")
            a2.text(ts, a2.get_ylim()[1] * 0.92 if len(rs) else 0, f" {txt} {ts.strftime('%Y-%m')}", color=col, fontsize=9, va="top")
    a2.set_title(f"rolling {window_years:g}-year Sharpe, net  ·  status: {f.status}", loc="left", fontsize=10)
    a2.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def overview_chart(curves: dict[str, pd.Series], window_years: float, out: Path, label: str = "") -> None:
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for name, net in curves.items():
        rs = rolling_sharpe(net, window_years)
        if len(rs):
            ax.plot(rs.index, rs.values, lw=1.2, label=name)
    ax.axhline(0, color="k", lw=0.7)
    ax.set_title(f"Rolling {window_years:g}-year Sharpe of five simple rules, net of costs  {label}".rstrip(), loc="left")
    ax.legend(frameon=False, fontsize=9, ncol=2)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def _p(x):
    return f"{100 * x:.1f}%"


def write_results(out_dir: Path, source_meta, rows: list[dict], sens: dict[str, pd.DataFrame],
                  leak: dict[str, tuple[bool, int]], window_years: float, cost_bps: float, demo_label: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"# Results · {source_meta.name}", ""]
    if demo_label:
        lines += [f"> **{demo_label}**", ""]
    lines += [
        f"Generated {date.today()}. Rolling window {window_years:g} years, persistence 3 years, cost {cost_bps:g} bps per unit turnover, delay 1 day.",
        f"Data: {source_meta.notes}",
        f"Survivorship-free: {'yes' if source_meta.survivorship_free else 'no'}. Delisting returns: {'yes' if source_meta.delisting_returns else 'no'}.",
        "",
        "## Half-life table",
        "",
        "| Rule | Cites | Worked from | Faded on | Half-life | Status | Sharpe (full, net) | Sharpe (buy and hold) | Max drawdown | Leak test |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lk = leak[r["key"]]
        lines.append(f"| {r['name']} | {r['cite']} | {r['worked_from'] or '—'} | {r['faded_on'] or '—'} | "
                     f"{(str(r['half_life']) + ' yrs') if r['half_life'] is not None else '—'} | {r['status']} | "
                     f"{r['sharpe_net']:.2f} | {r['sharpe_benchmark']:.2f} | {_p(r['max_drawdown_net'])} | {'pass' if lk[0] else 'FAIL'} |")
    lines += ["", "![overview](overview.png)", ""]
    for r in rows:
        lines += [f"## {r['name']}", "", f"*{r['plain']}* ({r['cite']})", "", f"![{r['key']}]({r['key']}.png)", "",
                  "Sensitivity of the fade date to the rolling window and the cost assumption:", "",
                  "| Cost (bps) | Window (yrs) | Status | Worked from | Faded on | Half-life |", "|---|---|---|---|---|---|"]
        for _, s in sens[r["key"]].iterrows():
            lines.append(f"| {s.cost_bps:g} | {s.window_years:g} | {s.status} | {s.worked_from or '—'} | {s.faded_on or '—'} | {s.half_life_years or '—'} |")
        lines.append("")
    lines += ["## Disclaimer", "", DISCLAIMER, ""]
    path = out_dir / "RESULTS.md"
    path.write_text("\n".join(lines))
    with open(out_dir / "results.json", "w") as fjson:
        json.dump({"source": source_meta.name, "generated": str(date.today()), "window_years": window_years,
                   "cost_bps": cost_bps, "rows": rows, "demo": demo_label}, fjson, indent=2, default=str)
    return path
