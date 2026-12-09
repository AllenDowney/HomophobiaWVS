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

# Reproducing Our World in Data's indicator

Task 2. OWID's `never_just_agg_homosexuality` (the share saying homosexuality is never or rarely justified, F118 in 1–4), computed as owid/etl 59cc3b8 computes it, from the IVS built here from pdt-wvs and pdt-evs. The procedure, the stopping rule and the review are in [`planning/owid_reproduction.md`](../planning/owid_reproduction.md).

```python
import sys, subprocess
sys.path.insert(0, "..")
import os
os.chdir("..")
import pandas as pd
from pdt import load, __version__ as pdt_version
from ivs.build import load_ivs, MISSING, WVS, EVS
from ivs.owid import owid_share, finish, compare, kept

def head(repo):
    return subprocess.run(["git", "-C", repo, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

d, reports = load_ivs(evs_extra=["S036"], corrected=False)    # the published values, as OWID read them
print("pdt", pdt_version, "| pdt-wvs", head(WVS), "| pdt-evs", head(EVS))
print("IVS rows:", len(d), "| EVS:", (d.S001 == 1).sum(), "| WVS:", (d.S001 == 2).sum())
print("F118 blanks (Stata's .):", d.F118.isna().sum())
print("F118 codes:", d.F118.value_counts().sort_index().to_dict())
```

## The comparison

```python
owid = pd.read_csv("data/owid_never_just_agg_homosexuality.csv")
cells = finish(owid_share(d))
m = compare(cells, owid)
m.to_csv("data/owid_comparison.csv", index=False)
b = m[m.side == "both"]
print("cells:", m.side.value_counts().to_dict())
print("equal to 0.001 points:", b.equal.sum(), "of", len(b))
print("within 1 point:", (b["diff"].abs() <= 1).sum(), "| cells with N > 500:", (b.N > 500).sum())
print("fail the stopping rule:", (~b.passes).sum())
print("pooled cells (more than one survey):", (b.surveys > 1).sum(), "| of them WVS+EVS:", (b.sources == "EVS+WVS").sum())
b[~b.equal][["entity", "year", "N", "surveys", "sources", "share", "owid", "diff"]]
```

## With Sweden 1996 corrected

pdt-wvs found the whole justifiability battery of WVS Sweden 1996 reverse-coded in the 2026 re-issue (pdt-wvs 9b1d150; issues.md #1). With F118 reversed for that survey, the reproduction matches every cell.

```python
dc, _ = load_ivs(corrected=True)
mc = compare(finish(owid_share(dc)), owid)
bc = mc[mc.side == "both"]
print("corrected: equal to 0.001 points:", bc.equal.sum(), "of", len(bc), "| fail:", (~bc.passes).sum())
```

## The one discrepancy: Sweden 1998 (WVS 1996)

OWID's value is what this survey gives with the 1–10 scale reversed. In every other Swedish survey, WVS and EVS, F118 falls with age; in this one it rises.

```python
w = load(WVS, ["S003", "S025", "S017", "F118"], missing=MISSING).data
g = w[(w.S025 == 7521996) & kept(w.F118)]
rev = g.F118.where(g.F118 < 1, 11 - g.F118)
print("as in the file: %.5f" % (100 * (g.S017 * g.F118.between(1, 4)).sum() / g.S017.sum()))
print("reversed:       %.5f" % (100 * (g.S017 * rev.between(1, 4)).sum() / g.S017.sum()))
print("OWID:           %.5f" % owid.query("entity == 'Sweden' and year == 1998").never_just_agg_homosexuality.iloc[0])
```

```python
rows = []
for repo in (WVS, EVS):
    x = load(repo, ["S003", "S020", "S025", "F118", "X003"], missing=MISSING).data
    x = x[x.F118.between(1, 10) & (x.X003 > 0)]
    for s, gg in x.groupby("S025"):
        if len(gg) > 100:
            rows.append({"repo": repo.split("/")[-1], "S025": s, "S003": gg.S003.iloc[0], "S020": gg.S020.iloc[0], "n": len(gg),
                         "corr_age_F118": round(gg.X003.astype(float).corr(gg.F118.astype(float)), 2)})
ages = pd.DataFrame(rows)
print(len(ages), "surveys with over 100 answers; the corr of age and F118 is positive in", (ages.corr_age_F118 > 0).sum())
print(ages[ages.S003 == 752].to_string(index=False))
ages.sort_values("corr_age_F118", ascending=False).head(5)
```
