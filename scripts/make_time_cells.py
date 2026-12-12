"""Survey-level cells for the per-country time fits (post 1; planning/post1_brief.md, "Per-country trends").

One row per survey of the 55 countries: the Kish effective n of the valid answers (F118 1-10) and the
Kish-effective count answering 1-4 (y), at the survey's fieldwork year (S020). Unlike the model cells, surveys
with no ages recorded are kept (no age terms here). The odd-scale surveys (issue 4) are left out.
Also: `selfadm`, the self-administered flag by the model cells' rule (ivs/models/cells.py: 20% or more of the
respondents have mode 3, 4 or 7), for the hierarchical time fit; and `share_published`, the 1-4 share as the file
publishes it, which differs from `share` only for Sweden 1996 (issue 1; reversed, its 1-4 share as published is
the corrected 7-10 share), for the review figures.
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
v["sa"] = v["mode"].isin([3, 4, 7])
REVERSED = "WVS:7521996"                       # issue 1: corrected here; as published, 1-4 is the corrected 7-10
v["wy_pub"] = v.S017 * v.low.where(v.survey != REVERSED, v.F118.ge(7))
g = v.groupby("survey")
c = pd.DataFrame({"w": g.S017.sum(), "wy": g.wy.sum(), "w2": g.w2.sum(), "raw_n": g.size(),
                  "country": g.country.first(), "program": g.program.first(), "year": g.year.first(),
                  "flag": g.flag.first(), "has_age": g.age.apply(lambda a: a.notna().any()),
                  "wy_pub": g.wy_pub.sum(),
                  "selfadm": (g.sa.mean() >= 0.2).astype(float)}).reset_index()
c["n"] = c.w ** 2 / c.w2
c["share"] = c.wy / c.w                       # weighted share answering 1-4
c["y"] = c.n * c.share
c["share_published"] = c.wy_pub / c.w
c["evs"] = (c.program == "EVS").astype(float)
c = c.drop(columns=["w", "wy", "w2", "wy_pub"]).sort_values(["country", "year", "program"]).reset_index(drop=True)
c.to_parquet("data/cells_time.parquet")
print(f"{len(c)} surveys, {c.country.nunique()} countries, {int(c.raw_n.sum())} answers; "
      f"{int((~c.has_age).sum())} without ages; {int(c.evs.sum())} EVS")
