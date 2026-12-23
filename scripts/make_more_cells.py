"""Survey-level and survey x age-band cells for the 23 countries outside the 55 (Task 19; estimates 0.4.0;
planning/coverage_options.md, "Estimates 0.4.0 (build)").

The 17 with three or more surveys over ten or more years (trend curves) and the 6 with two surveys ten or more
years apart (point-to-point changes). Same rules as scripts/make_time_cells.py and scripts/make_cells.py: valid
answers (F118 1-10), the odd-scale surveys (issue 4) left out, Kish n, the duplicate-case rule of analysis_frame.

Writes data/cells_time_more.parquet and data/cells_binary_more.parquet (gitignored; aggregates). The 55's cell
files are not touched. Prints aggregates only. Local only (needs pdt.load); run under systemd-run MemoryMax=6G.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from ivs.explore import analysis_frame, ODD_SCALE
from ivs.models.cells import build_cells

THE17 = ["Thailand", "Malaysia", "Moldova", "Hong Kong", "Cyprus", "Indonesia", "Jordan", "Kyrgyzstan", "Pakistan",
         "Greece", "Singapore", "Vietnam", "Zimbabwe", "Iran", "Azerbaijan", "Croatia", "Puerto Rico"]
TWO6 = ["Algeria", "Andorra", "Bangladesh", "Ethiopia", "Guatemala", "Morocco"]
MORE = THE17 + TWO6

d = analysis_frame(selected_only=False)
d = d[d.country.isin(MORE)].copy()
assert d.country.nunique() == 23, sorted(set(MORE) - set(d.country))

# survey level, as make_time_cells.py
v = d[d.valid & ~d.survey.isin(ODD_SCALE)].copy()
v["wy"] = v.S017 * v.low
v["w2"] = v.S017 ** 2
v["sa"] = v["mode"].isin([3, 4, 7])
g = v.groupby("survey")
c = pd.DataFrame({"w": g.S017.sum(), "wy": g.wy.sum(), "w2": g.w2.sum(), "raw_n": g.size(),
                  "country": g.country.first(), "program": g.program.first(), "year": g.year.first(),
                  "flag": g.flag.first(), "has_age": g.age.apply(lambda a: a.notna().any()),
                  "selfadm": (g.sa.mean() >= 0.2).astype(float)}).reset_index()
c["n"] = c.w ** 2 / c.w2
c["share"] = c.wy / c.w
c["y"] = c.n * c.share
c["share_published"] = c.share                 # no reversed survey among the 23
c["evs"] = (c.program == "EVS").astype(float)
c["group"] = np.where(c.country.isin(THE17), "trend", "two_survey")
c = c.drop(columns=["w", "wy", "w2"]).sort_values(["country", "year", "program"]).reset_index(drop=True)
k = c.groupby("country").agg(surveys=("survey", "size"), span=("year", lambda y: int(y.max() - y.min())))
assert (k.loc[THE17].surveys >= 3).all() and (k.loc[THE17].span >= 10).all(), k
assert (k.loc[TWO6].surveys == 2).all() and (k.loc[TWO6].span >= 10).all(), k
c.to_parquet(ROOT / "data" / "cells_time_more.parquet")
print(f"{len(c)} surveys, {c.country.nunique()} countries ({(c.group == 'trend').sum()} surveys of the 17, "
      f"{(c.group == 'two_survey').sum()} of the 6), {int(c.raw_n.sum())} answers; {int((~c.has_age).sum())} without ages; "
      f"{int(c.evs.sum())} EVS; {int(c.selfadm.sum())} self-administered")
print("1-4 share range", round(float(c.share.min()), 4), "to", round(float(c.share.max()), 4))

# Pakistan 2001 and any other survey at 0% or 100% accepting: the answer distribution, aggregates only
edge = c[(c.share >= 0.999) | (c.share <= 0.001)].survey
for sv in edge:
    x = v[v.survey == sv]
    dist = (x.groupby("F118").S017.sum() / x.S017.sum()).round(4)
    print(f"{sv}: {len(x)} valid answers; weighted share at each code {dist.to_dict()}")

# survey x age band, as make_cells.py
b, _, _ = build_cells(d)
ycols = [f"y{k}" for k in range(1, 11)]
b = b.drop(columns=ycols)
b.to_parquet(ROOT / "data" / "cells_binary_more.parquet")
print(f"{len(b)} band cells, {b.survey.nunique()} surveys with ages, {b.country.nunique()} countries; "
      f"bands under 30 respondents: {int((b.raw_n < 30).sum())}")
