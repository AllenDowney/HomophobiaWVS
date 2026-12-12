"""Survey-level cells for the per-country time fits (post 1; planning/post1_brief.md, "Per-country trends").

One row per survey of the 55 countries: the Kish effective n of the valid answers (F118 1-10) and the
Kish-effective count answering 1-4 (y), at the survey's fieldwork year (S020). Unlike the model cells, surveys
with no ages recorded are kept (no age terms here). The odd-scale surveys (issue 4) are left out.
Writes data/cells_time.parquet (gitignored; derived from WVS/EVS, so only the aggregate goes to Unity).
Local only (needs pdt.load). Run under systemd-run MemoryMax=6G.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from ivs.explore import analysis_frame, ODD_SCALE

d = analysis_frame()
v = d[d.valid & ~d.survey.isin(ODD_SCALE)].copy()
v["wy"] = v.S017 * v.low
v["w2"] = v.S017 ** 2
g = v.groupby("survey")
c = pd.DataFrame({"w": g.S017.sum(), "wy": g.wy.sum(), "w2": g.w2.sum(), "raw_n": g.size(),
                  "country": g.country.first(), "program": g.program.first(), "year": g.year.first(),
                  "flag": g.flag.first(), "has_age": g.age.apply(lambda a: a.notna().any())}).reset_index()
c["n"] = c.w ** 2 / c.w2
c["share"] = c.wy / c.w                       # weighted share answering 1-4
c["y"] = c.n * c.share
c["evs"] = (c.program == "EVS").astype(float)
c = c.drop(columns=["w", "wy", "w2"]).sort_values(["country", "year", "program"]).reset_index(drop=True)
c.to_parquet("data/cells_time.parquet")
print(f"{len(c)} surveys, {c.country.nunique()} countries, {int(c.raw_n.sum())} answers; "
      f"{int((~c.has_age).sum())} without ages; {int(c.evs.sum())} EVS")
