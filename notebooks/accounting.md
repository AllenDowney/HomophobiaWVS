---
jupyter:
  jupytext:
    text_representation:
      extension: .md
      format_name: markdown
  kernelspec:
    display_name: Python 3
    language: python
    name: python3
---

# Descriptive accounting of change

Plan, Step 5.

**What is compared.** Consecutive surveys of a country in the same program, restricted to the ages they share: ten-year bands with at least 50 valid answers in both. The change in the 1–4 share among those who answered splits exactly into three terms ([`ivs/accounting.py`](../ivs/accounting.py)):
- **within:** change inside the cohorts in the age range in both surveys. This mixes aging and period.
- **entry:** cohorts entering the range at the young end.
- **exit:** cohorts leaving it at the old end.

Entry plus exit is **replacement**. This is accounting, not mechanism.

**Choices:**
- Pairs across programs are left out, so the house effect doesn't enter ([`planning/duplicate_rule.md`](../planning/duplicate_rule.md)).
- The four odd-scale surveys are left out (`issues.md` #4).
- The ages are clamped to those observed in both surveys (cold review, finding 1).
- The 95% intervals bootstrap respondents within each survey (100 draws). They ignore strata and PSUs, which the files don't have, so they are too narrow by the design effect. Counts of intervals that exclude zero are therefore generous, and with about 190 pairs some would exclude zero by chance.
- The replacement term is negative almost by construction where the young are more accepting at every date. Its sign is not independent evidence of a cohort effect.
- **Sensitivity checks:** DK counted as 1–4 or as 5–10, and the logit scale. Pairs with a share under 10% or over 90% are marked saturated.

The pairs are computed by [`scripts/run_accounting.py`](../scripts/run_accounting.py) into `data/accounting_pairs.csv`.

```python
import sys, os
sys.path.insert(0, ".."); os.chdir("..")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 120)
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#888888"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "font.size": 9})
CHOSEN = ["United States", "Spain", "Japan", "Poland", "Russia", "Peru"]
p = pd.read_csv("data/accounting_pairs.csv")
p["gap"] = p.t1 - p.t0
q = p[~p.saturated]
print(len(p), "pairs in", p.country.nunique(), "countries;", p.saturated.sum(), "saturated; median gap", p.gap.median(), "years")
```

## Across all pairs

```python
tot = q[["change", "within", "entry", "exit", "replacement"]].sum()
summary = pd.DataFrame({
    "within share of change": [tot.within / tot.change,
                               q.within_dk_as_low.sum() / q.change_dk_as_low.sum(),
                               q.within_dk_as_high.sum() / q.change_dk_as_high.sum(),
                               q.logit_within.sum() / q.logit_change.sum()]},
    index=["1-4 among those who answered", "DK counted as 1-4", "DK counted as 5-10",
           "stay-group logit change as a fraction of the total logit change"]).round(2)
print("summed over", len(q), "unsaturated pairs (points):", tot.round(0).to_dict())
print("per year of gap, median: within %.2f, replacement %.2f points" % ((q.within / q.gap).median(), (q.replacement / q.gap).median()))
print("toward acceptance: within in %d of %d pairs, replacement in %d" % ((q.within < 0).sum(), len(q), (q.replacement < 0).sum()))
print("interval excludes 0: within %.0f%%, replacement %.0f%%" % (100 * ((q.within_lo > 0) | (q.within_hi < 0)).mean(), 100 * ((q.replacement_lo > 0) | (q.replacement_hi < 0)).mean()))
summary
```

```python
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
ax = axes[0]
ax.scatter(q.replacement, q.within, s=14, color=BLUE, edgecolor="white", linewidth=0.5)
ax.axhline(0, color=GRAY, lw=0.8); ax.axvline(0, color=GRAY, lw=0.8)
lim = [min(q.within.min(), q.replacement.min()) - 1, max(q.within.max(), q.replacement.max()) + 1]
ax.plot(lim, lim, color=GRAY, lw=0.6, ls="--")
ax.set(xlabel="replacement (entry + exit), points", ylabel="within cohorts, points",
       title=f"Consecutive surveys, {len(q)} pairs: the two parts of change")
ax = axes[1]
ax.scatter(q.t0 + q.gap / 2, q.within / q.gap, s=12, color=BLUE, label="within cohorts", edgecolor="white", linewidth=0.4)
ax.scatter(q.t0 + q.gap / 2, q.replacement / q.gap, s=12, color=ORANGE, label="replacement", edgecolor="white", linewidth=0.4)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set(xlabel="middle year of the pair", ylabel="points per year", title="Per year of the gap")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("figures/accounting_pairs.png", dpi=150)
```

Pairs where people within cohorts became less accepting, with an interval that excludes no change:

```python
rev = q[q.within_lo > 0]
print("unsaturated pairs with cohorts less accepting (interval excludes 0):", len(rev), "in", rev.country.nunique(), "countries;",
      rev.mode_change.sum(), "with a change in the recorded mode")
rev[["country", "program", "t0", "t1", "ages", "P0", "P1", "within", "within_lo", "within_hi", "replacement", "mode0", "mode1"]].round(1)
```

## Mode changes

The recorded mode changes between 59 of the unsaturated pairs. Most are "face to face" (6, WVS waves 1–6 and EVS to 1999) becoming CAPI (1) or PAPI (2), which are interviews either way. The coding changed with the wave, so a mode change is also a change of wave and questionnaire, and the two can't be separated here. A few are moves to mail (4) or web (3).

```python
mc = q.mode_change
print("within share of change: pairs with a mode change %.2f (%d pairs), without %.2f (%d pairs)" %
      (q[mc].within.sum() / q[mc].change.sum(), mc.sum(), q[~mc].within.sum() / q[~mc].change.sum(), (~mc).sum()))
print(q[mc].apply(lambda r: f"{int(r.mode0)}->{int(r.mode1)}", axis=1).value_counts().to_dict())
```

## Hungary with and without EVS 1999

EVS 1999's whole justifiability battery reads less accepting, cause unknown (`issues.md` #6, pdt-evs 6e57dc1).

```python
h = pd.read_csv("data/accounting_hungary_without_evs1999.csv")
pd.concat([p[p.country == "Hungary"].assign(version="all surveys"), h.assign(version="without EVS 1999")])[
    ["version", "program", "t0", "t1", "P0", "P1", "change", "within", "replacement"]].round(1)
```

## The chosen stories

Each bar is one pair of consecutive surveys of one program. Totals sum only the pairs that could be accounted for: a pair is skipped if its surveys share fewer than 3 age bands.

```python
fig, axes = plt.subplots(2, 3, figsize=(13, 7), sharey=True)
for ax, c in zip(axes.flat, CHOSEN):
    g = p[p.country == c].sort_values(["program", "t0"]).reset_index(drop=True)
    x = np.arange(len(g))
    ax.bar(x - 0.2, g.within, width=0.4, color=BLUE, label="within cohorts")
    ax.bar(x + 0.2, g.replacement, width=0.4, color=ORANGE, label="replacement")
    ax.errorbar(x - 0.2, g.within, yerr=[g.within - g.within_lo, g.within_hi - g.within], fmt="none", ecolor="#222222", elinewidth=0.8)
    ax.scatter(x, g.change, color="#222222", marker="D", s=14, zorder=3, label="total change")
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels([f"{a}–\n{b}\n{pr}" for a, b, pr in zip(g.t0, g.t1, g.program)], fontsize=6.5)
    ax.set_title(f"{c} (chosen)"); ax.grid(axis="x", visible=False)
axes[0, 0].set_ylabel("points of the 1–4 share"); axes[1, 0].set_ylabel("points of the 1–4 share")
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, frameon=False, loc="lower center", ncol=3)
fig.suptitle("Change between consecutive surveys: within cohorts and replacement")
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig("figures/accounting_chosen.png", dpi=150)
p[p.country.isin(CHOSEN)].groupby(["country", "program"]).agg(pairs=("change", "size"), first=("t0", "min"), last=("t1", "max"),
    change=("change", "sum"), within=("within", "sum"), replacement=("replacement", "sum")).round(1)
```
