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

# Exploratory analysis: 55 countries

Plan, Step 4. The countries are the 55 the rule selects ([`planning/country_rule.md`](../planning/country_rule.md)).

**Conventions:**
- **Outcome:** the share answering 1–4, "never or rarely justified", among those who answered ([`planning/outcome_choice.md`](../planning/outcome_choice.md)). The companions are the 1–4 / 5–6 / 7–10 split and the DK share.
- **Unit:** the survey at its fieldwork year, labeled WVS (blue) or EVS (orange) ([`planning/duplicate_rule.md`](../planning/duplicate_rule.md)).
- **Intervals:** 95%, from the Kish effective N. They are too narrow by the design effect, which the files can't describe.
- **Flags:** Sweden 1996 (corrected) and Hungary EVS 1999 (issue 6) are marked ×. The four odd-scale surveys are drawn hollow.
- **Self-administered surveys,** where 20% or more answered by web or mail, are marked ▲. Their mode differs from an interview.

**Stories for the blog series, chosen by the author (blue) and not by a rule:**

| Country | Why |
|---|---|
| United States | Requested |
| Spain | Fast change; 10 surveys from both programs |
| Japan | Fast change; one program |
| Poland | Post-communist; steady decline |
| Russia | Post-communist; slow change |
| Peru | A reversal after 2012 |

```python
import sys, subprocess, os
sys.path.insert(0, ".."); os.chdir("..")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from pdt import __version__ as pdt_version
from ivs.build import WVS, EVS
from ivs.explore import analysis_frame, trajectories, share, by, ODD_SCALE
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 120)
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#888888"
COLOR = {"WVS": BLUE, "EVS": ORANGE}
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "font.size": 9})
head = lambda r: subprocess.run(["git", "-C", r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
CHOSEN = ["United States", "Spain", "Japan", "Poland", "Russia", "Peru"]

d = analysis_frame()
print("pdt", pdt_version, "| pdt-wvs", head(WVS), "| pdt-evs", head(EVS), "| respondents", len(d), "| countries", d.country.nunique())
t = trajectories(d)
selfadm = d.groupby("survey")["mode"].apply(lambda m: m.isin([3, 4, 7]).mean())
t["self_admin"] = t.survey.map(selfadm) >= 0.2
t["odd"] = t.survey.isin(ODD_SCALE)
for col, (lo, hi) in {"mid": (5, 6), "high": (7, 10)}.items():
    x = d.assign(v=np.where(d.valid, d.F118.between(lo, hi).fillna(False), np.nan)).rename(columns={"v": col})
    t = t.merge(by(x, ["survey"], col)[["survey", "p"]].rename(columns={"p": col}), on="survey")
t.to_csv("data/trajectories.csv", index=False)
print("surveys:", len(t), "| self-administered:", t.self_admin.sum(), "| flagged:", (t.flag != "").sum())
```

OWID's version of each survey (DK counted as not 1–4), next to ours, for reference ([outcome_choice.md](../planning/outcome_choice.md), finding 6):

```python
t.assign(diff=t.owid - t.low)[["country", "year", "program", "low", "owid", "diff", "dk"]].sort_values("diff").round(1).head(8)
```

## Every country

Sorted by the change per decade, from a fit of the survey shares on year, with a program term where both programs surveyed the country.

```python
rows = []
for c, g in t.groupby("country"):
    X = np.column_stack([np.ones(len(g)), g.year - 2000] + ([g.program.eq("EVS").astype(float)] if g.program.nunique() > 1 else []))
    b = np.linalg.lstsq(X, g.low, rcond=None)[0]
    rows.append({"country": c, "per_decade": 10 * b[1], "house_EVS": b[2] if len(b) > 2 else np.nan,
                 "first": g.low.iloc[0], "last": g.low.iloc[-1]})
trend = pd.DataFrame(rows).set_index("country").sort_values("per_decade")
trend.to_csv("data/country_trends.csv")
print("change per decade, points: median %.1f; falling in %d of %d countries; rising in %d" %
      (trend.per_decade.median(), (trend.per_decade < -1).sum(), len(trend), (trend.per_decade > 1).sum()))
print("EVS minus WVS, within countries both programs survey: median %.1f points (%d countries)" %
      (trend.house_EVS.median(), trend.house_EVS.notna().sum()))

fig, axes = plt.subplots(8, 7, figsize=(14, 17), sharex=True, sharey=True)
for ax, (c, r) in zip(axes.flat, trend.iterrows()):
    g = t[t.country == c]
    for prog in ("WVS", "EVS"):
        s = g[g.program == prog]
        ax.errorbar(s.year, s.low, yerr=1.96 * s.low_se, fmt="none", ecolor=COLOR[prog], elinewidth=1, alpha=0.6)
        ax.scatter(s.year, s.low, s=18, color=[("white" if o else COLOR[prog]) for o in s.odd], edgecolor=COLOR[prog], zorder=3)
        ax.plot(s.year, s.low, color=COLOR[prog], lw=1, alpha=0.6)
    fl_ = g[(g.flag != "") & ~g.odd]
    ax.scatter(fl_.year, fl_.low, marker="x", s=40, color="#222222", zorder=4)
    sa = g[g.self_admin]
    ax.scatter(sa.year, np.full(len(sa), 3), marker="^", s=14, color="#444444")
    ax.set_title(("★ " if c in CHOSEN else "") + f"{c} ({r.per_decade:+.0f}/decade)", fontsize=8)
    ax.set_ylim(0, 100); ax.set_xlim(1979, 2024)
for ax in axes.flat[len(trend):]:
    ax.axis("off")
axes[0, 0].legend(handles=[plt.Line2D([], [], color=BLUE, marker="o", label="WVS"), plt.Line2D([], [], color=ORANGE, marker="o", label="EVS"),
                           plt.Line2D([], [], color="#444444", marker="^", lw=0, label="self-administered"),
                           plt.Line2D([], [], color="#222222", marker="x", lw=0, label="flagged survey")], frameon=False, fontsize=7, loc="lower left")
fig.suptitle("% saying homosexuality is never or rarely justified (1–4), among those who answered; ★ chosen stories", y=0.995)
fig.tight_layout(); fig.savefig("figures/explore_all_countries.png", dpi=130)
```

## The chosen stories: the three-way split and DK

```python
fig, axes = plt.subplots(2, 3, figsize=(13, 7), sharey=True)
for ax, c in zip(axes.flat, CHOSEN):
    g = t[t.country == c].reset_index(drop=True)
    x = np.arange(len(g))
    bottom = np.zeros(len(g))
    for col, colr, lab in (("low", "#1757ac", "1–4"), ("mid", "#9dc8f7", "5–6"), ("high", "#f47230", "7–10")):
        ax.bar(x, g[col], bottom=bottom, color=colr, width=0.8, edgecolor="white", linewidth=1, label=lab)
        bottom += g[col]
    ax.plot(x, g.dk, color="#222222", marker="o", ms=4, lw=1, label="DK + no answer (% of all)")
    ax.set_xticks(x); ax.set_xticklabels([f"{y}\n{p}" for y, p in zip(g.year, g.program)], fontsize=7)
    ax.set_title(f"{c} (chosen)"); ax.set_ylim(0, 100); ax.grid(axis="x", visible=False)
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, frameon=False, fontsize=8, loc="lower center", ncol=4)
fig.suptitle("Answers among those who answered: 1–4, 5–6 and 7–10", y=1.0)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig("figures/explore_chosen_split.png", dpi=150)
t[t.country.isin(CHOSEN)][["country", "year", "program", "n", "low", "low_se", "mid", "high", "top", "dk", "self_admin", "flag"]].round(1)
```

## Full distributions of the chosen stories

```python
v = d[d.country.isin(CHOSEN) & d.valid]
dist = v.groupby(["country", "year", "program", "F118"]).S017.sum().unstack(fill_value=0)
dist = 100 * dist.div(dist.sum(axis=1), axis=0)
fig, axes = plt.subplots(1, 6, figsize=(15, 4.5), sharex=True)
for ax, c in zip(axes, CHOSEN):
    m = dist.loc[c]
    ax.imshow(m.values, aspect="auto", cmap="Blues", vmin=0, vmax=80)
    ax.set_yticks(range(len(m))); ax.set_yticklabels([f"{y} {p}" for y, p in m.index], fontsize=7)
    ax.set_xticks(range(10)); ax.set_xticklabels(range(1, 11), fontsize=7); ax.grid(False)
    ax.set_title(f"{c} (chosen)", fontsize=9)
    for i in range(m.shape[0]):
        for j in range(10):
            if m.values[i, j] >= 15:
                ax.text(j, i, f"{m.values[i, j]:.0f}", ha="center", va="center", fontsize=6, color="white" if m.values[i, j] > 45 else "#222222")
fig.suptitle("F118 distributions, % of valid answers (1 never … 10 always justifiable)")
fig.tight_layout(); fig.savefig("figures/explore_chosen_distributions.png", dpi=150)
```

## Attitudes by age within each survey

The age gradient is the change in the 1–4 share per 10 years of age, from a weighted linear fit of `low` on age within the survey (ages 18–79).

```python
def gradient(g):
    g = g[g.valid & g.age.between(18, 79)]
    if len(g) < 100:                                       # surveys with no ages (issue 5)
        return np.nan
    w, x, y = g.S017, g.age / 10, g.low
    xm, ym = (w * x).sum() / w.sum(), (w * y).sum() / w.sum()
    return 100 * (w * (x - xm) * (y - ym)).sum() / (w * (x - xm) ** 2).sum()
grad = d.groupby(["country", "survey", "program", "year"]).apply(gradient, include_groups=False).rename("per_10y").reset_index()
grad = grad.dropna().merge(t[["survey", "low"]], on="survey")
grad.to_csv("data/age_gradients.csv", index=False)
mid = grad[grad.low.between(30, 70)]
print("mid-range surveys (30-70%):", len(mid), mid.assign(decade=mid.year // 10 * 10).groupby("decade").per_10y.agg(["median", "size"]).round(1).to_dict("index"))
# Within countries, so the changing mix of countries by decade doesn't drive it: each country's gradient over time
wc = grad.groupby("country").apply(lambda g: 10 * np.polyfit(g.year, g.per_10y, 1)[0] if len(g) >= 3 else np.nan, include_groups=False).dropna()
print("within countries: change in the gradient per decade, median %.2f; shrinking in %d of %d countries" % (wc.median(), (wc < 0).sum(), len(wc)))
print("age gradient, points per 10 years of age: median %.1f; positive (older less accepting) in %d of %d surveys" %
      (grad.per_10y.median(), (grad.per_10y > 0).sum(), len(grad)))
print(grad.assign(decade=grad.year // 10 * 10).groupby("decade").per_10y.median().round(1).to_dict())
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for prog in ("WVS", "EVS"):
    s = grad[grad.program == prog]
    axes[0].scatter(s.year, s.per_10y, s=10, color=COLOR[prog], alpha=0.7, edgecolor="white", linewidth=0.4, label=prog)
    axes[1].scatter(s.low, s.per_10y, s=10, color=COLOR[prog], alpha=0.7, edgecolor="white", linewidth=0.4, label=prog)
for ax in axes:
    ax.axhline(0, color=GRAY, lw=0.8)
axes[0].set(xlabel="fieldwork year", ylabel="points per 10 years of age", title="Age gradient by survey year")
axes[1].set(xlabel="% saying 1–4 in the survey", title="Age gradient by level: smallest near 0% and 100%")
axes[0].legend(frameon=False)
fig.tight_layout(); fig.savefig("figures/explore_age_gradient.png", dpi=150)
```

## Lexis maps of the chosen stories

The 1–4 share by ten-year age band (rows) and survey (columns), and by birth decade. Cells with fewer than 50 valid answers are blank.

```python
def lexis(g, key):
    x = g[g.valid].assign(band=(g.age // 10 * 10) if key == "age" else (g.cohort // 10 * 10))
    x = x[x.band.notna()]
    cells = x.groupby(["band", "year", "program"]).apply(lambda h: share(h)["p"] if len(h) >= 50 else np.nan, include_groups=False)
    return cells.unstack(["year", "program"]).sort_index(axis=1)
fig, axes = plt.subplots(2, 6, figsize=(18, 8))
for j, c in enumerate(CHOSEN):
    g = d[d.country == c]
    for i, key in enumerate(("age", "cohort")):
        m = lexis(g, key)
        m = m[(m.index >= (15 if key == "age" else 1900)) & (m.index <= (80 if key == "age" else 2000))]
        ax = axes[i, j]
        ax.imshow(m.values, aspect="auto", cmap="Blues", vmin=0, vmax=100, origin="lower")
        ax.set_xticks(range(m.shape[1])); ax.set_xticklabels([f"{y}\n{p[0]}" for y, p in m.columns], fontsize=6)
        ax.set_yticks(range(m.shape[0])); ax.set_yticklabels([f"{int(b)}s" if key == "cohort" else f"{int(b)}" for b in m.index], fontsize=7)
        ax.grid(False)
        for r in range(m.shape[0]):
            for k in range(m.shape[1]):
                val = m.values[r, k]
                if not np.isnan(val):
                    ax.text(k, r, f"{val:.0f}", ha="center", va="center", fontsize=5.5, color="white" if val > 55 else "#222222")
        ax.set_title(f"{c} (chosen): by {'age' if key == 'age' else 'birth decade'}", fontsize=8)
fig.suptitle("% saying 1–4 by age band (top) and birth decade (bottom), by survey (W = WVS, E = EVS)")
fig.tight_layout(); fig.savefig("figures/explore_lexis_chosen.png", dpi=150)
```

## Fixed-age comparisons

The comparison that needs no identifying assumption: the 1–4 share among people of the same age in different years. Ages 25–34 and 55–64, per survey, for every country. Each country's change per decade at each age comes from a fit with a program term.

```python
fixed = []
for name, (lo, hi) in {"25-34": (25, 34), "55-64": (55, 64)}.items():
    x = d[d.valid & d.age.between(lo, hi)]
    s = by(x, ["country", "survey", "program", "year"], "low", min_n=50).assign(ages=name)
    fixed.append(s)
fixed = pd.concat(fixed)
fixed.to_csv("data/fixed_age.csv", index=False)
rows = []
for (c, ages), g in fixed.groupby(["country", "ages"]):
    if len(g) < 3:
        continue
    X = np.column_stack([np.ones(len(g)), g.year - 2000] + ([g.program.eq("EVS").astype(float)] if g.program.nunique() > 1 else []))
    rows.append({"country": c, "ages": ages, "per_decade": 10 * np.linalg.lstsq(X, g.p, rcond=None)[0][1]})
fa = pd.DataFrame(rows).pivot(index="country", columns="ages", values="per_decade").dropna()
# The same on the logit scale, where a floor doesn't compress change (cold review, finding 3)
lrows = []
for (c, ages), g in fixed.groupby(["country", "ages"]):
    if len(g) < 3:
        continue
    pr = g.p.clip(0.5, 99.5) / 100
    X = np.column_stack([np.ones(len(g)), g.year - 2000] + ([g.program.eq("EVS").astype(float)] if g.program.nunique() > 1 else []))
    lrows.append({"country": c, "ages": ages, "per_decade": 10 * np.linalg.lstsq(X, np.log(pr / (1 - pr)), rcond=None)[0][1]})
fl = pd.DataFrame(lrows).pivot(index="country", columns="ages", values="per_decade").dropna()
print("logit scale, median change per decade: ages 25-34 %.2f, ages 55-64 %.2f; faster (more negative) among the young in %d of %d" %
      (fl["25-34"].median(), fl["55-64"].median(), (fl["25-34"] < fl["55-64"]).sum(), len(fl)))
print("countries:", len(fa), "| median change per decade: ages 25-34 %.1f, ages 55-64 %.1f" % (fa["25-34"].median(), fa["55-64"].median()))
print("falling at both ages:", ((fa["25-34"] < -1) & (fa["55-64"] < -1)).sum(), "| faster among the young:", (fa["25-34"] < fa["55-64"]).sum(),
      "| correlation:", round(fa["25-34"].corr(fa["55-64"]), 2))
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1, 1.4]})
ax = axes[0]
ax.scatter(fa["55-64"], fa["25-34"], s=16, color=BLUE, edgecolor="white", linewidth=0.5)
for c in CHOSEN:
    if c in fa.index:
        ax.annotate(c, (fa.loc[c, "55-64"], fa.loc[c, "25-34"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
lim = [min(fa.min().min(), -25) - 1, max(fa.max().max(), 5) + 1]
ax.plot(lim, lim, color=GRAY, lw=0.8, ls="--"); ax.axhline(0, color=GRAY, lw=0.6); ax.axvline(0, color=GRAY, lw=0.6)
ax.set(xlabel="change per decade at ages 55–64", ylabel="change per decade at ages 25–34", title="Change at a fixed age, 55 countries")
ax = axes[1]
for c, colr in zip(CHOSEN, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]):
    for ages, ls in (("25-34", "-"), ("55-64", ":")):
        for prog, mk in (("WVS", "o"), ("EVS", "s")):
            g = fixed[(fixed.country == c) & (fixed.ages == ages) & (fixed.program == prog)].sort_values("year")
            ax.plot(g.year, g.p, ls, color=colr, marker=mk, ms=3.5, lw=1.3,
                    label=c if (ages == "25-34" and prog == "WVS") else None)
ax.set(xlabel="fieldwork year", ylabel="% saying 1–4", ylim=(0, 100),
       title="Chosen stories: ages 25–34 (solid), 55–64 (dotted); ● WVS, ■ EVS")
ax.legend(frameon=False, fontsize=7, ncol=2)
fig.tight_layout(); fig.savefig("figures/explore_fixed_age.png", dpi=150)
fa.join(trend.per_decade.rename("all_ages")).sort_values("all_ages").round(1)
```
