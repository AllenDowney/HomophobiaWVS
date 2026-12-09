"""Step 4: the analysis frame and weighted shares for the countries the rule selects.

Outcome (planning/outcome_choice.md): `low` = F118 in 1-4 among valid answers (1-10); companions
`top` = F118 == 10, and `dk` = DK or no answer among valid + DK + no answer.
Intervals: the files have no strata or PSU (pdt-wvs, pdt-evs), so a share's standard error uses
the Kish effective sample size of S017 within the group: se = sqrt(p(1-p)/neff). This ignores
clustering, so the intervals are too narrow by the design effect.
"""
import numpy as np
import pandas as pd

from .build import load_ivs
from .variants import prepare, FLAGGED

ODD_SCALE = {"WVS:4101990", "WVS:3562006", "WVS:8622021", "WVS:3562001"}      # issues.md #4
# Kept but flagged: the whole justifiability battery reads less accepting, cause unknown (issues.md #6, pdt-evs 6e57dc1)
SUSPECT = {"EVS:3481999": "Hungary EVS 1999: whole battery reads less accepting, cause unknown (issue 6)"}


def analysis_frame(countries="planning/coverage_countries.csv", selected_only=True):
    extra = ["S020", "X001", "X002", "X003", "mode"]
    d, _ = load_ivs(wvs_extra=extra, evs_extra=extra + ["S036"])
    d = prepare(d)
    d = d[d.S036.ne(1) | d.S036.isna()].copy()                      # duplicate rule
    d["program"] = d.S001.map({1: "EVS", 2: "WVS"})
    c = pd.read_csv(countries, index_col=0)
    if selected_only:
        d = d[d.S003.isin(c[c.passes].index)]
    d["country"] = d.S003.map(c.country)
    d["year"] = d.S020.astype(int)
    d["age"] = d.X003.where(d.X003 >= 15).astype(float)
    born = d.X002.where(d.X002 > 1880).astype(float)
    d["cohort"] = born.fillna(d.year - d.age)                         # year of birth, else year minus age
    d["valid"] = d.F118.between(1, 10).fillna(False)
    d["answered"] = d.valid | d.F118.isin([-1, -2]).fillna(False)
    d["low"] = np.where(d.valid, d.F118.between(1, 4).fillna(False), np.nan)
    d["top"] = np.where(d.valid, (d.F118 == 10).fillna(False), np.nan)
    d["dk"] = np.where(d.answered, d.F118.isin([-1, -2]).fillna(False), np.nan)
    d["owid"] = np.where(d.F118.between(1, 10) | d.F118.isin([-1, -2]), d.F118.between(1, 4).fillna(False), np.nan)
    d["flag"] = d.survey.map(lambda s: FLAGGED.get(s, "odd scale (issue 4)" if s in ODD_SCALE else SUSPECT.get(s, "")))
    return d[d.answered | d.F118.isin([-3, -4, -5])]


def share(g, col="low"):
    """Weighted share (percent) of `col` with a Kish-effective-N standard error."""
    g = g[g[col].notna()]
    w = g.S017
    if w.sum() == 0:
        return pd.Series({"p": np.nan, "se": np.nan, "n": 0})
    p = (w * g[col]).sum() / w.sum()
    neff = w.sum() ** 2 / (w ** 2).sum()
    return pd.Series({"p": 100 * p, "se": 100 * np.sqrt(p * (1 - p) / neff), "n": len(g)})


def by(d, keys, col="low", min_n=1):
    out = d.groupby(keys).apply(lambda g: share(g, col), include_groups=False).reset_index()
    return out[out.n >= min_n]


def trajectories(d):
    """One row per survey: low, top, dk and OWID's share, with program, mode and flags."""
    keys = ["country", "S003", "survey", "program", "year"]
    t = by(d, keys, "low").rename(columns={"p": "low", "se": "low_se", "n": "n"})
    for col in ("top", "dk", "owid"):
        t = t.merge(by(d, keys, col)[keys + ["p"]].rename(columns={"p": col}), on=keys)
    m = d.groupby("survey")["mode"].agg(lambda x: x.where(x > 0).mode().iloc[0] if x.gt(0).any() else np.nan)
    t["mode"] = t.survey.map(m)
    t["flag"] = t.survey.map(d.groupby("survey").flag.first())
    t = t.sort_values(["country", "year"]).reset_index(drop=True)
    t["mode_change"] = t.groupby("country")["mode"].transform(lambda x: x.ne(x.shift()) & x.shift().notna())
    return t
