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

# Coverage of F118: countries, surveys, ages and cohorts

Plan, Step 2 (board Task 3). One row per survey, then per country, then the country rule.

**Conventions:**
- The unit is the survey, (S001, S025), at its fieldwork year (S020), labeled by program. EVS's flagged duplicate cases are dropped ([`planning/duplicate_rule.md`](../planning/duplicate_rule.md)).
- Sweden 1996 is corrected and flagged (`issues.md` #1). The four surveys with odd scales are flagged (`issues.md` #4).

**What is counted:**
- **Valid:** F118 answered 1–10.
- **Item nonresponse:** DK and no answer.
- **Not asked:** −4, kept separate. So are not applicable (−3) and other missing (−5).

```python
import sys, subprocess, os
sys.path.insert(0, ".."); os.chdir("..")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from pdt import __version__ as pdt_version
from ivs.build import load_ivs, WVS, EVS
from ivs.variants import prepare, FLAGGED
from ivs.labels import site_labels
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
BLUE, ORANGE = "#257de0", "#f47230"
COLOR = {"WVS": BLUE, "EVS": ORANGE}
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "font.size": 9})
head = lambda r: subprocess.run(["git", "-C", r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

FLAGS = dict(FLAGGED)
FLAGS.update({s: "uses only some of the codes 1-10 (issue 4)" for s in ["WVS:4101990", "WVS:3562006", "WVS:8622021", "WVS:3562001"]})
extra = ["S020", "X002", "X003", "mode"]
d, _ = load_ivs(wvs_extra=extra, evs_extra=extra + ["S036"])
d = prepare(d)
dropped = (d.S036 == 1).sum()
d = d[d.S036.ne(1) | d.S036.isna()]
d["program"] = d.S001.map({1: "EVS", 2: "WVS"})
names = pd.read_csv("planning/owid_entities.csv").set_index("S003").owid_entity
modes = site_labels(WVS, "mode")
print("pdt", pdt_version, "| pdt-wvs", head(WVS), "| pdt-evs", head(EVS), "| respondents", len(d), "| S036 dropped", dropped)
```

## One row per survey

```python
def survey_row(g):
    f = g.F118
    valid = g[f.between(1, 10)]
    age = valid.X003.where(valid.X003 > 0).astype(float)
    born = valid.X002.where(valid.X002 > 1880).astype(float)
    m = g["mode"].where(g["mode"] > 0).value_counts()
    return pd.Series({
        "country": names.get(g.S003.iloc[0], g.S003.iloc[0]), "S003": g.S003.iloc[0], "program": g.program.iloc[0],
        "year": int(g.S020.iloc[0]), "wave_year": int(g.wave_year.iloc[0]), "respondents": len(g),
        "valid": len(valid), "dk": int((f == -1).sum()), "no_answer": int((f == -2).sum()),
        "not_asked": int((f == -4).sum()), "inap": int((f == -3).sum()), "other_missing": int((f == -5).sum()),
        "neff": valid.S017.sum() ** 2 / (valid.S017 ** 2).sum() if len(valid) else 0.0,
        "age_p5": age.quantile(0.05), "age_p95": age.quantile(0.95), "age_min": age.min(), "age_max": age.max(),
        "born_min": born.min(), "born_max": born.max(), "born_missing": int(born.isna().sum()),
        "mode": "; ".join(f"{modes.get(int(k), k)} ({v})" for k, v in m.items()) if len(m) else "not recorded",
        "flag": FLAGS.get(g.name, "")})
surveys = d.groupby("survey").apply(survey_row, include_groups=False)
surveys["valid_share"] = 100 * surveys.valid / surveys.respondents
surveys["asked"] = surveys.valid > 0
surveys.to_csv("data/coverage_surveys.csv")
asked = surveys[surveys.asked].copy()
print("surveys:", len(surveys), "| asked F118:", len(asked), "| not asked:", (~surveys.asked).sum(),
      "| countries asked:", asked.S003.nunique())
print("valid share of respondents where asked: median %.1f%%, min %.1f%%" % (asked.valid_share.median(), asked.valid_share.min()))
print("item nonresponse (DK + no answer) where asked: median %.1f%%, max %.1f%%" %
      ((100 * (asked.dk + asked.no_answer) / asked.respondents).median(), (100 * (asked.dk + asked.no_answer) / asked.respondents).max()))
print("partly not asked (some respondents -4 in a survey that asked):", (asked.not_asked > 0).sum())
print("mode:", asked["mode"].str.replace(r" \(\d+\)", "", regex=True).value_counts().head(8).to_dict())
surveys[~surveys.asked][["country", "program", "year", "respondents", "not_asked"]]
```

```python
asked[asked.not_asked > 0][["country", "program", "year", "respondents", "valid", "not_asked"]].sort_values("not_asked", ascending=False).head(15)
```

## One row per country, and the rule

The rule ([`planning/country_rule.md`](../planning/country_rule.md), reviewed):
- at least 4 surveys asking F118, in at least 4 distinct 5-year periods of fieldwork, spanning at least 20 years;
- every consecutive pair of surveys sharing at least 3 ten-year age bands, each with at least 50 valid answers in both surveys.

Surveys with no ages recorded can't enter age or cohort analyses, so they don't count toward the rule; they are listed as `no_ages`.

The 5th–95th percentile ranges are kept as a description, and the earlier percentile rule (a common range of 30 or 40 years) is reported as a sensitivity check.

A survey is flagged **design-capped** if its oldest respondent is 65 or under, and **young** if its 95th percentile is under 60 without a cap.

```python
MIN_BANDS, BAND_FLOOR = 3, 50
vv = d[d.F118.between(1, 10) & (d.X003 >= 15)].assign(band=lambda x: (x.X003 // 10 * 10).astype(int))
nb = vv.groupby(["survey", "band"]).size()
bands = nb[nb >= BAND_FLOOR].reset_index().groupby("survey").band.agg(lambda b: set(b))
asked = asked.assign(bands=asked.index.map(lambda s: bands.get(s, set())),
                     design_cap=asked.age_max <= 65, young=(asked.age_max > 65) & (asked.age_p95 < 60))
region = pd.read_csv("data/owid_never_just_agg_homosexuality.csv").drop_duplicates("entity").set_index("entity").owid_region

def rule(h):
    h = h[h.bands.str.len() > 0].sort_values("year")       # surveys without ages can't enter age or cohort analyses
    if len(h) < 4 or h.year.max() - h.year.min() < 20 or (h.year // 5).nunique() < 4:
        return False
    return all(len(a & b) >= MIN_BANDS for a, b in zip(h.bands, h.bands.iloc[1:]))

def pct_rule(h, overlap):
    return bool(len(h) >= 4 and h.year.max() - h.year.min() >= 20 and h.age_p95.min() - h.age_p5.max() >= overlap)

def country_row(g):
    g = g.sort_values("year")
    w, e = g[g.program == "WVS"], g[g.program == "EVS"]
    ga = g[g.bands.str.len() > 0]
    pairs = [len(a & b) for a, b in zip(ga.bands, ga.bands.iloc[1:])]
    return pd.Series({"country": g.country.iloc[0], "region": region.get(g.country.iloc[0], ""), "surveys": len(g),
                      "WVS": len(w), "EVS": len(e), "periods": (g.year // 5).nunique(),
                      "first": g.year.min(), "last": g.year.max(), "span": g.year.max() - g.year.min(),
                      "min_pair_bands": min(pairs) if pairs else 0,
                      "common_ages_p5_p95": f"{g.age_p5.max():.0f}-{g.age_p95.min():.0f}",
                      "born": f"{g.born_min.min():.0f}-{g.born_max.max():.0f}", "valid": int(g.valid.sum()),
                      "passes": rule(g), "passes_WVS": rule(w), "passes_EVS": rule(e),
                      "pct30": pct_rule(g, 30), "pct40": pct_rule(g, 40),
                      "design_capped": ", ".join(str(y) for y in g[g.design_cap].year),
                      "young": ", ".join(str(y) for y in g[g.young].year),
                      "no_ages": ", ".join(f"{y} {p}" for y, p in zip(g[g.bands.str.len() == 0].year, g[g.bands.str.len() == 0].program)),
                      "flags": "; ".join(sorted({f for f in g.flag if f}))})

countries = asked.groupby("S003").apply(country_row, include_groups=False).sort_values("surveys", ascending=False)
countries["only_combined"] = countries.passes & ~countries.passes_WVS & ~countries.passes_EVS
countries.to_csv("planning/coverage_countries.csv")
sel = countries[countries.passes]
print("countries:", len(countries), "| pass the rule:", len(sel), "| within WVS:", countries.passes_WVS.sum(),
      "| within EVS:", countries.passes_EVS.sum(), "| only with both programs:", sel.only_combined.sum())
print("sensitivity: percentile common range 30 years:", countries.pct30.sum(), "| 40 years:", countries.pct40.sum())
print("surveys design-capped:", asked.design_cap.sum(), "| young:", asked.young.sum())
print("valid answers in passing countries:", int(sel.valid.sum()), "of", int(countries.valid.sum()))
print(pd.DataFrame({"countries asked": countries.region.value_counts(), "pass": sel.region.value_counts()}).fillna(0).astype(int))
sel[["country", "region", "surveys", "WVS", "EVS", "periods", "first", "last", "min_pair_bands", "born",
     "passes_WVS", "passes_EVS", "only_combined", "design_capped", "young", "no_ages", "flags"]]
```

Near misses: countries that fail by one condition.

```python
fail = countries[~countries.passes].copy()
fail["why"] = np.select([fail.surveys < 4, fail.span < 20, fail.periods < 4], ["fewer than 4 surveys", "span under 20 years", "fewer than 4 periods"],
                        "a consecutive pair shares under 3 age bands")
print(fail.why.value_counts().to_dict())
fail[(fail.surveys >= 3) & (fail.span >= 15)][["country", "surveys", "WVS", "EVS", "periods", "first", "last", "span", "min_pair_bands", "why"]]
```

## Figures

```python
order = countries.sort_values(["first", "country"]).index
pos = {c: i for i, c in enumerate(order)}
fig, ax = plt.subplots(figsize=(7.5, 17))
for prog, mk in (("WVS", "o"), ("EVS", "s")):
    s = asked[asked.program == prog]
    ax.scatter(s.year, s.S003.map(pos), s=16, marker=mk, color=COLOR[prog], edgecolor="white", linewidth=0.5,
               label=f"{prog} ({len(s)} surveys)", zorder=3)
passing = set(sel.index)
ax.set_yticks(range(len(order)))
ax.set_yticklabels([("● " if c in passing else "") + countries.loc[c, "country"] for c in order], fontsize=6.5)
ax.set(xlabel="fieldwork year", title="Surveys asking F118, by country (● passes the country rule)", ylim=(-1, len(order)))
ax.invert_yaxis(); ax.legend(frameon=False, loc="lower left")
fig.tight_layout(); fig.savefig("figures/coverage_countries_by_year.png", dpi=150)
```

```python
by_year = asked.groupby(["year", "program"]).agg(countries=("S003", "nunique"), valid=("valid", "sum")).unstack(fill_value=0)
fig, axes = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
for ax, col, lab in ((axes[0], "countries", "countries surveyed"), (axes[1], "valid", "valid answers")):
    bottom = np.zeros(len(by_year))
    for prog in ("WVS", "EVS"):
        vals = by_year[(col, prog)].values
        ax.bar(by_year.index, vals, bottom=bottom, color=COLOR[prog], width=0.8, label=prog, edgecolor="white", linewidth=0.5)
        bottom += vals
    ax.set(ylabel=lab)
axes[0].legend(frameon=False); axes[0].set_title("Countries and valid answers by fieldwork year")
axes[1].set(xlabel="fieldwork year")
fig.tight_layout(); fig.savefig("figures/coverage_by_year.png", dpi=150)
```

```python
fig, ax = plt.subplots(figsize=(6, 3.5))
counts = countries.surveys.value_counts().sort_index()
ax.bar(counts.index, counts.values, color=BLUE, width=0.8, edgecolor="white")
ax.axvline(3.5, color="#888888", lw=0.8, ls="--")
ax.set(xlabel="surveys asking F118 in the country", ylabel="countries", title="Surveys per country (the rule needs 4 or more)",
       xticks=counts.index)
fig.tight_layout(); fig.savefig("figures/coverage_surveys_per_country.png", dpi=150)
```

Age and cohort coverage: respondents with valid F118 by birth decade and fieldwork year, in the countries that pass the rule.

```python
v = d[d.F118.between(1, 10) & d.S003.isin(passing) & (d.X002 > 1880)].copy()
v["decade"] = (v.X002 // 10 * 10).astype(int)
v["period"] = (v.S020 // 5 * 5).astype(int)
tab = v.groupby(["decade", "period"]).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(7, 4.5))
im = ax.imshow(tab.values, aspect="auto", cmap="Blues", origin="lower")
ax.set(xticks=range(len(tab.columns)), xticklabels=[f"{p}-{p + 4}" for p in tab.columns], yticks=range(len(tab.index)),
       yticklabels=[f"{c}s" for c in tab.index], xlabel="fieldwork years", ylabel="birth decade",
       title=f"Valid answers by birth decade and period, {len(passing)} countries that pass the rule")
ax.grid(False); plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
for i in range(tab.shape[0]):
    for j in range(tab.shape[1]):
        val = tab.values[i, j]
        if val:
            ax.text(j, i, f"{val / 1000:.0f}k" if val >= 1000 else str(val), ha="center", va="center", fontsize=6.5,
                    color="white" if val > tab.values.max() * 0.55 else "#222222")
fig.colorbar(im, ax=ax, label="respondents", shrink=0.7)
fig.tight_layout(); fig.savefig("figures/coverage_cohorts.png", dpi=150)
tab
```
