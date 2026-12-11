"""Build the model cells from pdt.load (local only; Unity gets the parquet files, never the surveys).

  data/cells_binary.parquet    survey x age band: n (Kish), y (1-4 count), covariates
  data/cells_ordinal.parquet   the same rows plus y1..y10, the Kish-effective count of each answer
  data/cells_binary_dk.parquet   sensitivity: DK and no answer counted as 5-10
  data/cells_binary_odd.parquet  sensitivity: the odd-scale surveys (issue 4) included
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from ivs.models.cells import build_cells

c, countries, surveys = build_cells()
ycols = [f"y{k}" for k in range(1, 11)]
old = Path("data/cells_binary.parquet")
if old.exists():
    o = pd.read_parquet(old)
    same = o.drop(columns=[x for x in o.columns if x in ycols]).reset_index(drop=True)
    new = c.drop(columns=ycols)[same.columns]
    pd.testing.assert_frame_equal(same, new, check_exact=False, rtol=1e-9)
    print("binary cells unchanged")
c.drop(columns=ycols).to_parquet("data/cells_binary.parquet")
c.to_parquet("data/cells_ordinal.parquet")
gap = np.abs(c[ycols].sum(axis=1) - c.n).max()
low = np.abs(c[ycols[:4]].sum(axis=1) - c.y).max()
print(f"{len(c)} cells, {c.country.nunique()} countries, {c.survey.nunique()} surveys; max |sum y_k - n| {gap:.2e}, max |y1..4 - y| {low:.2e}")

from ivs.explore import analysis_frame
d = analysis_frame()
for tag, kw in (("dk", {"dk_high": True}), ("odd", {"exclude": set()})):
    v, _, _ = build_cells(d, **kw)
    v.drop(columns=ycols).to_parquet(f"data/cells_binary_{tag}.parquet")
    print(tag, len(v), "cells,", v.survey.nunique(), "surveys; pooled 1-4 share", round(v.y.sum() / v.n.sum(), 4))
print("base pooled 1-4 share", round(c.y.sum() / c.n.sum(), 4))

# interview dates and birth years (model_plan.md section 11.6)
dd = analysis_frame(dates=True)
v, _, _ = build_cells(dd, dated=True)
v.drop(columns=ycols).to_parquet("data/cells_binary_dated.parquet")
split = v.groupby("survey").year.nunique()
print("dated:", len(v), "cells,", v.survey.nunique(), "surveys;", int((split > 1).sum()), "surveys span two or more interview years;",
      "evs S012:", "S012" in dd and dd[dd.program == "EVS"].S012.notna().any())
base = c.groupby("survey").year.first()
main = v.groupby(["survey", "year"]).n.sum().reset_index().sort_values("n").drop_duplicates("survey", keep="last").set_index("survey").year
moved = main - base.reindex(main.index)          # each survey's main interview year (most respondents) minus S020
print("surveys whose main interview year differs from S020:", int((moved != 0).sum()), moved[moved != 0].to_dict())
dd_ = dd[dd.answered]
dr = dd_.groupby("survey").agg(valid=("s012_valid", "sum"), used=("s012_used", "sum"), n=("survey", "size"), S020=("year", "first"))
dr["dropped"] = dr.valid - dr.used
print("S012 valid in", int((dr.valid > 0).sum()), "surveys; dates dropped by the fieldwork-window rule:")
print(dr[dr.dropped > 0].assign(share=lambda t: (t.dropped / t.valid).round(3)).sort_values("share", ascending=False).to_string())
print("X002 recorded in", int(dd_.groupby("survey").x002_recorded.first().sum()), "of", dd_.survey.nunique(), "surveys")
print("cohort shift (dated - year-age), weighted mean by cell:", round(float(np.average(v.cohort - (v.year - v.age), weights=v.n)), 3))
