"""Interview dates (S012) and birth years (X002) by survey, for the analysis surveys (model_plan.md section 11).

Writes data/survey_dates.csv (gitignored; per-survey summaries only, no microdata) and prints a summary:
  s012_valid   share of respondents with a valid interview date (YYYYMMDD)
  y_min, y_max, y_med   interview years (valid dates only); off_share: share not in S020's year
  s020_in_range   whether S020 lies within [y_min, y_max]
  x002_valid   share with a recorded birth year; x002_derived: share equal to S020 - age or S020 - age - 1
               (a file whose X002 equals S020 - age for every respondent was derived from age)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from ivs import explore
from ivs.build import load_ivs

_orig = load_ivs
def _with_s012(*a, **k):
    k["wvs_extra"] = list(k.get("wvs_extra", ())) + ["S012", "S022", "S023"]
    k["evs_extra"] = list(k.get("evs_extra", ())) + ["S022", "S023"]     # pdt-evs has no S012 yet
    return _orig(*a, **k)
explore.load_ivs = _with_s012
d = explore.analysis_frame()
d = d[d.answered]
s = pd.to_numeric(d.S012, errors="coerce") if "S012" in d else pd.Series(np.nan, index=d.index)
ok = s.between(19000101, 20301231)
iy = (s // 10000).where(ok)
im = ((s // 100) % 100).where(ok)
ok = ok & im.between(1, 12)
d["iyear"] = iy.where(ok)
d["x2"] = d.X002.where(d.X002 > 1880).astype(float)
# a recorded birth year puts year - age - X002 at 0 or 1 depending on the birthday (about half each, with
# interview year = S020); one derived from age puts it at a single value for everyone
d["x2_off0"] = d.x2.notna() & d.age.notna() & (d.x2 == d.year - d.age)
rows = []
for sv, g in d.groupby("survey"):
    v = g.iyear.dropna()
    r = {"survey": sv, "country": g.country.iloc[0], "program": g.program.iloc[0], "S020": int(g.year.iloc[0]),
         "n": len(g), "s012_valid": ok[g.index].mean()}
    if len(v):
        r.update(y_min=int(v.min()), y_max=int(v.max()), y_med=float(v.median()), off_share=float((v != r["S020"]).mean()),
                 s020_in_range=bool(v.min() <= r["S020"] <= v.max()), years=",".join(f"{int(y)}:{int((v == y).sum())}" for y in sorted(v.unique())))
    for k_ in ("S022", "S023"):
        x = pd.to_numeric(g[k_], errors="coerce")
        x = x[x > 190000]
        r[k_] = int(x.mode().iloc[0]) if len(x) else np.nan
    r["x002_valid"] = g.x2.notna().mean()
    r["x002_off0"] = g.x2_off0[g.x2.notna() & g.age.notna()].mean() if g.x2.notna().any() else np.nan
    r["x002_recorded"] = bool(r["x002_valid"] > 0.5 and 0.05 < r["x002_off0"] < 0.95)
    rows.append(r)
t = pd.DataFrame(rows)
t.to_csv("data/survey_dates.csv", index=False)
dated = t[t.s012_valid > 0.5]
print(len(t), "surveys;", len(dated), "with S012 valid for over half;", (t.s012_valid > 0).sum(), "with any")
print("by program, dated surveys:", dated.groupby("program").size().to_dict(), "first dated year", dated.S020.min())
print("two calendar years:", (dated.y_min != dated.y_max).sum(), "; over 25% off S020's year:", (dated.off_share > 0.25).sum())
print("S020 outside its own S012 range:"); print(t[t.s020_in_range == False][["survey", "country", "S020", "y_min", "y_max", "years", "s012_valid"]].to_string(index=False))
print("partial S012 (0 < valid < 0.9):"); print(t[(t.s012_valid > 0) & (t.s012_valid < 0.9)][["survey", "S020", "s012_valid"]].to_string(index=False))
fw = t.dropna(subset=["S022", "S023"])
print("S022/S023 (fieldwork start/end YYYYMM) present:", len(fw), "surveys;", fw.groupby("program").size().to_dict())
print("fieldwork spans two calendar years:", ((fw.S022 // 100) != (fw.S023 // 100)).sum(), "; S020 outside [start, end] year:",
      ((t.S020 < t.S022 // 100) | (t.S020 > t.S023 // 100)).sum())
print(t[(t.S020 < t.S022 // 100) | (t.S020 > t.S023 // 100)][["survey", "country", "S020", "S022", "S023", "y_min", "y_max"]].to_string(index=False))
print("X002: surveys with a birth year for over half:", (t.x002_valid > 0.5).sum(), "of", len(t),
      "; recorded (offset split between 0 and 1):", t.x002_recorded.sum())
print("share at offset 0, deciles:", t.x002_off0.quantile([0, .1, .25, .5, .75, .9, 1]).round(3).to_dict())
print("recorded by program:", t[t.x002_recorded].groupby("program").size().to_dict(),
      "; not recorded by program:", t[~t.x002_recorded].groupby("program").size().to_dict())
print(t[t.survey.str.startswith("WVS:152")][["survey", "S020", "S022", "S023", "y_min", "y_max", "years"]].to_string(index=False))
