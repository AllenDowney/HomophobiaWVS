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

# The ordinal view of F118

Plan, Step 3: the full 1–10 distributions before any outcome is chosen. This covers:
- mass at 1 and 10;
- heaping;
- shape differences between countries;
- whether changes at different thresholds move together, as one latent dimension would.

The unit is the survey at its fieldwork year, labeled by program, and EVS's flagged duplicate cases are dropped ([`planning/duplicate_rule.md`](../planning/duplicate_rule.md)). Sweden 1996 is corrected (`issues.md` #1) and flagged.

Shares here are of valid answers (1–10). DK and no answer are reported separately.

```python
import sys, subprocess, os
sys.path.insert(0, ".."); os.chdir("..")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from pdt import __version__ as pdt_version
from ivs.build import load_ivs, WVS, EVS
from ivs.variants import prepare, FLAGGED
pd.set_option("display.width", 200)
BLUE, ORANGE = "#257de0", "#f47230"            # categorical slots 1 and 2: WVS, EVS
COLOR = {"WVS": BLUE, "EVS": ORANGE}
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "font.size": 9})
head = lambda r: subprocess.run(["git", "-C", r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

d, _ = load_ivs(wvs_extra=["S020"], evs_extra=["S020", "S036"])
d = prepare(d)
flagged_cases = (d.S036 == 1).sum()
d = d[d.S036.ne(1) | d.S036.isna()]                # duplicate rule: drop EVS's flagged cases
d["program"] = d.S001.map({1: "EVS", 2: "WVS"})
print("pdt", pdt_version, "| pdt-wvs", head(WVS), "| pdt-evs", head(EVS), "| rows", len(d), "| S036 cases dropped", flagged_cases)

# One row per survey: weighted shares of 1..10 among valid answers, and the DK + no answer share
v = d[d.F118.between(1, 10)]
dist = (v.groupby(["survey", "F118"]).S017.sum().unstack(fill_value=0))
dist = dist.div(dist.sum(axis=1), axis=0) * 100
dist.columns = [int(c) for c in dist.columns]
k = d[d.F118.between(1, 10) | d.F118.isin([-1, -2])]
dk = 100 * k.assign(w=k.S017 * k.F118.isin([-1, -2])).groupby("survey").w.sum() / k.groupby("survey").S017.sum()
meta = d.groupby("survey").agg(S003=("S003", "first"), year=("S020", "first"), program=("program", "first"),
                               n_valid=("F118", lambda x: x.between(1, 10).sum()))
surveys = meta.join(dist).join(dk.rename("dk")).query("n_valid >= 100")
surveys["flag"] = surveys.index.map(lambda s: FLAGGED.get(s, ""))
print(len(surveys), "surveys with 100+ valid answers;", (meta.n_valid < 100).sum(), "with fewer (F118 not asked) left out")
surveys.to_csv("data/f118_distributions.csv")
```

## Mass at 1 and 10

```python
print(surveys[[1, 10]].describe().round(1).T)
print("surveys with over half at 1:", (surveys[1] > 50).sum(), "| over half at 10:", (surveys[10] > 50).sum(),
      "| both 1 and 10 above 20%:", ((surveys[1] > 20) & (surveys[10] > 20)).sum())
print("1 and 10 together, median %.0f%% of valid answers" % (surveys[1] + surveys[10]).median())
fig, ax = plt.subplots(figsize=(5.5, 4.5))
for prog in ("WVS", "EVS"):
    s = surveys[surveys.program == prog]
    ax.scatter(s[1], s[10], s=14, color=COLOR[prog], alpha=0.75, edgecolor="white", linewidth=0.5, label=f"{prog} ({len(s)} surveys)")
ax.set(xlabel="% answering 1, never justifiable", ylabel="% answering 10, always justifiable", xlim=(0, 100), ylim=(0, 100),
       title="Most answers sit at one end of the scale")
ax.plot([0, 100], [100, 0], color="#bbbbbb", lw=0.8, ls="--")
ax.legend(frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig("figures/f118_mass_1_10.png", dpi=150)
```

## Heaping

There is no middle on a 1–10 scale, so a heap at 5 is the "middle" answer. The heap index is the share at 5 over the mean of 4 and 6. A survey with more at 6 than at 5 is unusual.

```python
surveys["heap5"] = surveys[5] / ((surveys[4] + surveys[6]) / 2).replace(0, np.nan)
print(surveys.groupby("program").heap5.describe().round(2))
odd = surveys[surveys[6] > surveys[5]]
print("surveys with more at 6 than at 5:", len(odd))
odd[["S003", "year", "program", 4, 5, 6, "heap5", "flag"]].round(1)
```

An empty category between used ones can be a coding or questionnaire difference: a shorter scale, merged codes or a shifted mid-point. These are the surveys where a category from 2 to 9 has no answers but some category on each side of it has at least 1%.

```python
def gaps(row):
    vals = [row[c] for c in range(1, 11)]
    return [c for c in range(2, 10) if vals[c - 1] == 0 and max(vals[:c - 1]) >= 1 and max(vals[c:]) >= 1]
surveys["empty"] = surveys.apply(gaps, axis=1)
holes = surveys[surveys["empty"].str.len() > 0]
print("surveys with an empty inner category:", len(holes))
holes[["S003", "year", "program", "n_valid", "empty"] + list(range(1, 11))].round(1)
```

## Shapes across countries

The latest survey of each of 16 countries, chosen to span the range of the share at 1–4. Each row is one survey's distribution.

```python
latest = surveys.sort_values("year").groupby("S003").tail(1).copy()
latest["low"] = latest[[1, 2, 3, 4]].sum(axis=1)
pick = latest.sort_values("low").iloc[np.linspace(0, len(latest) - 1, 16).round().astype(int)]
names = pd.read_csv("planning/owid_entities.csv").set_index("S003").owid_entity
labels = [f"{names.get(c, c)} {y} ({p})" for c, y, p in zip(pick.S003, pick.year, pick.program)]
fig, ax = plt.subplots(figsize=(7, 5.5))
im = ax.imshow(pick[list(range(1, 11))].values, aspect="auto", cmap="Blues", vmin=0, vmax=80)
ax.set(xticks=range(10), xticklabels=range(1, 11), yticks=range(len(pick)), yticklabels=labels,
       xlabel="F118: 1 never justifiable … 10 always justifiable", title="Distributions of the latest survey, 16 countries")
ax.grid(False)
for i, row in enumerate(pick[list(range(1, 11))].values):
    for j, val in enumerate(row):
        if val >= 10:
            ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=7, color="white" if val > 45 else "#222222")
fig.colorbar(im, ax=ax, label="% of valid answers", shrink=0.7)
fig.tight_layout(); fig.savefig("figures/f118_shapes.png", dpi=150)
pick[["S003", "year", "program", 1, 5, 10, "dk"]].assign(country=[names.get(c, c) for c in pick.S003]).round(0)
```

## Do the thresholds move together?

If one latent attitude shifts and the response scale stays fixed, a change between two surveys moves every cumulative logit, logit P(F118 ≤ k) for k = 1…9, by the same amount: the proportional-odds pattern. This takes consecutive surveys of a country **in the same program**, so the house effect doesn't enter, and computes Δ logit P(≤ k) for each k. Each pair is oriented so its mean Δ is negative, toward acceptance; the shared shift is in the mean, and the profile across k is the test.

```python
eps = 0.5
def cumlogit(row):
    p = np.cumsum([row[c] for c in range(1, 10)]) / 100
    n = row.n_valid
    p = (p * n + eps) / (n + 2 * eps)                    # keep logits finite
    return np.log(p / (1 - p))
pairs = []
for (c, prog), g in surveys.sort_values("year").groupby(["S003", "program"]):
    rows = list(g.iterrows())
    for (s0, a), (s1, b) in zip(rows, rows[1:]):
        delta = cumlogit(b) - cumlogit(a)
        pairs.append({"S003": c, "program": prog, "from": a.year, "to": b.year, "mean": delta.mean(),
                      **{f"k{k}": delta[k - 1] for k in range(1, 10)}, "flag": "; ".join(x for x in (a.flag, b.flag) if x)})
pairs = pd.DataFrame(pairs)
K = [f"k{k}" for k in range(1, 10)]
oriented = pairs[K].mul(-np.sign(pairs["mean"]), axis=0)
big = pairs["mean"].abs() > 0.25
same_sign = (np.sign(pairs[K]).nunique(axis=1) == 1)
print("pairs:", len(pairs), "| with |mean shift| > 0.25 logits:", big.sum())
print("all nine cumulative logits move the same way: %.0f%% of pairs, %.0f%% of the larger shifts" % (100 * same_sign.mean(), 100 * same_sign[big].mean()))
prof = oriented[big]
print("oriented profile, median over larger shifts:", prof.median().round(2).to_dict())
print("ratio of the shift at k=1 to the shift at k=9: median %.2f" % (prof.k1 / prof.k9).median())
fig, ax = plt.subplots(figsize=(6, 4))
for _, r in prof.iterrows():
    ax.plot(range(1, 10), r.values, color="#bbbbbb", lw=0.6, alpha=0.5)
ax.plot(range(1, 10), prof.median().values, color=BLUE, lw=2, marker="o", ms=5, label=f"median of {len(prof)} pairs")
ax.fill_between(range(1, 10), prof.quantile(0.25).values, prof.quantile(0.75).values, color=BLUE, alpha=0.15, lw=0, label="middle half")
ax.axhline(0, color="#888888", lw=0.8)
ax.set(xlabel="cutpoint k: logit P(F118 ≤ k)", ylabel="change between consecutive surveys (logits)", xticks=range(1, 10),
       title="Change between surveys, cutpoint by cutpoint")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("figures/f118_threshold_profile.png", dpi=150)
```
