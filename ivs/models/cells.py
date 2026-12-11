"""Cells for the binary and ordinal models: survey x ten-year age band, with Kish-effective counts.

Bands: 18-29 (ages 15-17 join it), 30-39, ..., 60-69, 70+. Respondents without an age are left
out (the three WVS surveys of 1981-82 with no ages, issues.md #5). The odd-scale surveys (issue 4)
are excluded. y and n are weighted: n = Kish n_eff of the cell, y = n * weighted share of 1-4.
"""
import numpy as np
import pandas as pd


YEAR0, YEAR1 = 1981, 2023          # period grid
COH0, COH1 = 1900, 2005            # cohort grid
BANDS = [15, 30, 40, 50, 60, 70]   # lower edges; last band is 70+
POST_COMMUNIST = {"Albania", "Armenia", "Belarus", "Bosnia and Herzegovina", "Bulgaria", "Czechia", "Estonia",
                  "Georgia", "Hungary", "Latvia", "Lithuania", "North Macedonia", "Poland", "Romania", "Russia",
                  "Serbia", "Slovakia", "Slovenia", "Ukraine", "China"}


def build_cells(d=None, exclude=None, dk_high=False, dated=False):
    """dk_high: the DK sensitivity (model_plan.md section 6, step 5): DK and no answer count as 5-10.
    dated: cells are survey x interview year x band, with year = interview year and the cell's cohort the
    weighted mean of X002 (else interview year - age) (section 11.6); d needs analysis_frame(dates=True)."""
    # imported here: the toolkit (pdt) is needed to build cells, not to fit (Unity has only the cells)
    from ..explore import analysis_frame, ODD_SCALE
    if exclude is None:
        exclude = ODD_SCALE
    if d is None:
        d = analysis_frame()
    keep = (d.answered if dk_high else d.valid) & d.age.notna() & ~d.survey.isin(exclude)
    v = d[keep].copy()
    if dk_high:
        v["low"] = v.low.fillna(0.0)
    v["band"] = np.digitize(v.age, BANDS) - 1
    v["wy"] = v.S017 * v.low
    v["w2"] = v.S017 ** 2
    v["wage"] = v.S017 * v.age
    keys = ["survey", "band"]
    if dated:
        v["wcoh"] = v.S017 * v.cohort_dated
        keys = ["survey", "iyear", "band"]
    g = v.groupby(keys)
    for k in range(1, 11):                     # the ten answers, for the ordinal models
        v[f"wq{k}"] = v.S017 * (v.F118 == k)
    c = pd.DataFrame({"w": g.S017.sum(), "wy": g.wy.sum(), "w2": g.w2.sum(), "wage": g.wage.sum(), "raw_n": g.size(),
                      **{f"wq{k}": g[f"wq{k}"].sum() for k in range(1, 11)},
                      **({"wcoh": g.wcoh.sum()} if dated else {})}).reset_index()
    c = c[c.w > 0]
    c["n"] = c.w ** 2 / c.w2
    c["share"] = c.wy / c.w
    c["y"] = c.n * c.share
    for k in range(1, 11):                     # Kish-effective count of answer k: n * weighted share of k
        c[f"y{k}"] = (c.n * c[f"wq{k}"] / c.w).astype("float64")   # plain floats: pytensor rejects pandas Float64
    c = c.drop(columns=[f"wq{k}" for k in range(1, 11)])
    c["age"] = c.wage / c.w
    s = d.groupby("survey").agg(country=("country", "first"), year=("year", "first"), program=("program", "first"),
                                mode=("mode", lambda m: m.where(m > 0).mode().iloc[0] if m.gt(0).any() else np.nan),
                                selfadm=("mode", lambda m: m.isin([3, 4, 7]).mean() >= 0.2))
    c = c.merge(s, left_on="survey", right_index=True)
    if dated:
        c["year"] = c.iyear
        c["cohort"] = c.wcoh / c.w
        c = c.drop(columns=["iyear", "wcoh"])
    else:
        c["cohort"] = c.year - c.age
    countries = sorted(c.country.unique())
    surveys = sorted(c.survey.unique())
    c["ci"] = c.country.map({k: i for i, k in enumerate(countries)})
    c["si"] = c.survey.map({k: i for i, k in enumerate(surveys)})
    c["ti"] = (c.year - YEAR0).astype(int)
    c["bi"] = np.clip(np.round(c.cohort).astype(int), COH0, COH1) - COH0
    c["evs"] = (c.program == "EVS").astype(float)
    c["selfadm"] = c.selfadm.astype(float)
    c["post_communist"] = c.country.isin(POST_COMMUNIST).astype(float)
    c["zage"] = (c.age - 45) / 10                  # per decade of age, centered at 45
    # mode-code change: the survey's recorded mode differs from the country's previous survey in that program
    sv = c.drop_duplicates("survey").sort_values("year")
    sv["mode_change"] = sv.groupby(["country", "program"])["mode"].transform(lambda x: x.ne(x.shift()) & x.shift().notna())
    c["mode_change"] = c.survey.map(sv.set_index("survey").mode_change).astype(float)
    return c.reset_index(drop=True), countries, surveys
