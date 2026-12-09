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

# One choice at a time: how much each changes OWID's picture

Plan, Step 3. The baseline is OWID's indicator as reproduced in [`owid_reproduction.ipynb`](owid_reproduction.ipynb), with Sweden 1996 corrected (`issues.md` #1; it matters only for Sweden). Each section changes one choice. The duplicate rule is [`planning/duplicate_rule.md`](../planning/duplicate_rule.md).

For each variant, four measures of the published picture:
- **level:** the |difference| in matched cells;
- **ranking:** the Spearman correlation of countries in the 2022 wave;
- **direction:** the share of countries whose first-to-last change has the same sign;
- **changes:** the correlation of those first-to-last changes.

For thresholds at the accepting end (7–10, exactly 10), the sign is flipped, so 1 means "the same picture".

```python
import sys, subprocess, os
sys.path.insert(0, ".."); os.chdir("..")
import numpy as np, pandas as pd
from pdt import __version__ as pdt_version
from ivs.build import load_ivs, WVS, EVS
from ivs.variants import prepare, cells, picture, first_last_change, THRESHOLDS, FLAGGED
pd.set_option("display.width", 200)
head = lambda r: subprocess.run(["git", "-C", r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
d, _ = load_ivs(wvs_extra=["S020"], evs_extra=["S020"])
d = prepare(d)
print("pdt", pdt_version, "| pdt-wvs", head(WVS), "| pdt-evs", head(EVS), "| rows", len(d))
print("flagged:", FLAGGED)
base = cells(d)
print("baseline cells:", len(base))
```

## DK and no answer dropped, and OWID's other thresholds

```python
rows = {"DK and no answer dropped": picture(base, cells(d, drop_dk=True))}
for name, (lo, hi) in THRESHOLDS.items():
    if not name.startswith("1-4"):
        rows[f"threshold {name}"] = picture(base, cells(d, lo=lo, hi=hi), flip=lo >= 7)
summary = pd.DataFrame(rows).T
summary
```

Where dropping DK moves a cell most: the DK share is large there.

```python
nodk = cells(d, drop_dk=True)
m = base.merge(nodk, on=["year", "S003"], suffixes=("", "_nodk"))
m["diff"] = m.share_nodk - m.share
m.reindex(m["diff"].abs().sort_values(ascending=False).index).head(10)[["year", "S003", "surveys", "N", "share", "share_nodk", "diff", "flag"]].round(1)
```

## Fieldwork year instead of wave year

Each survey moves from its wave's last year to its own fieldwork year (S020). Cells are pooled only where surveys share a country and fieldwork year.

```python
sv = d.groupby(["S001", "S025"]).agg(wave_year=("wave_year", "first"), S020=("S020", "first")).reset_index()
shift = sv.wave_year - sv.S020
print("surveys:", len(sv), "| years moved: median", shift.median(), "| max", shift.max(),
      "| moved 3+ years:", (shift >= 3).sum(), "| distribution:", shift.value_counts().sort_index().to_dict())
fw = cells(d, by=("S020", "S003"))
cb, cf = first_last_change(base), first_last_change(fw)
j = cb.add_suffix("_wave").join(cf.add_suffix("_field"), how="inner")
j["span_wave"] = j.last_wave - j.first_wave; j["span_field"] = j.last_field - j.first_field
j["per_decade_wave"] = 10 * j.change_wave / j.span_wave; j["per_decade_field"] = 10 * j.change_field / j.span_field
print("countries:", len(j), "| same direction:", round((np.sign(j.change_wave) == np.sign(j.change_field)).mean(), 3),
      "| corr of change per decade:", round(j.per_decade_wave.corr(j.per_decade_field), 3),
      "| median |difference| in change per decade: %.2f points" % (j.per_decade_field - j.per_decade_wave).abs().median())
j.assign(d_rate=j.per_decade_field - j.per_decade_wave).reindex((j.per_decade_field - j.per_decade_wave).abs().sort_values(ascending=False).index).head(8).round(1)
```

## The duplicate rule: each survey on its own

Under the recorded rule each survey is its own point, labeled by program, instead of a pooled cell. Here: how far each survey in OWID's 37 pooled cells is from the pooled value.

```python
ps = cells(d, by=("wave_year", "S003", "survey"))
pooled = ps.groupby(["year", "S003"]).filter(lambda g: len(g) > 1).merge(base[["year", "S003", "share"]], on=["year", "S003"], suffixes=("", "_pooled"))
pooled["diff"] = pooled.share - pooled.share_pooled
pooled["program"] = pooled.survey.str[:3]
print("pooled cells:", pooled.groupby(["year", "S003"]).ngroups, "| surveys in them:", len(pooled))
print("|survey - pooled|: median %.1f, max %.1f, over 5 points: %d" % (pooled["diff"].abs().median(), pooled["diff"].abs().max(), (pooled["diff"].abs() > 5).sum()))
pooled.groupby("program")["diff"].describe().round(1)
```

## The summary

```python
table = summary[["median |diff|", "max |diff|", "rank rho 2022", "same direction", "corr of changes"]].copy()
table.loc["fieldwork year"] = [np.nan, np.nan, np.nan, round((np.sign(j.change_wave) == np.sign(j.change_field)).mean(), 3),
                               round(j.per_decade_wave.corr(j.per_decade_field), 3)]
table.loc["each survey on its own (pooled cells)"] = [round(pooled["diff"].abs().median(), 2), round(pooled["diff"].abs().max(), 1),
                                                       np.nan, np.nan, np.nan]
table
```

For fieldwork year, "changes" correlates the change per decade, since the spans differ.
