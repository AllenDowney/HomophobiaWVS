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


def analysis_frame(countries="planning/coverage_countries.csv", selected_only=True, dates=False, more=()):
    """dates=True adds `iyear`, each respondent's interview year, and `cohort_dated` (model_plan.md section 11.6).
    `more`: further variables to load from both programs (as pdt.load names them)."""
    extra = ["S020", "X001", "X002", "X003", "mode"] + list(more)
    wx, ex = extra, extra + ["S036"]
    if dates:
        wx, ex = wx + ["S012", "S022", "S023"], ex + ["S022", "S023"]
        d, _ = load_ivs(wvs_extra=wx, evs_extra=ex + ["S012"])     # S012 in pdt-evs from 0a1cc7f
    else:
        d, _ = load_ivs(wvs_extra=wx, evs_extra=ex)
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
    if dates:
        d["iyear"], d["s012_valid"], d["s012_used"] = interview_year(d, return_used=True)
        # X002 only where it is recorded, not derived: a recorded birth year splits iyear - age - X002 between 0
        # and 1 by birthday; a single offset for everyone (0, or 1 as in Chile 2012 and ten others) is derived or shifted
        off = (d.iyear - d.age - born).where(born.notna() & d.age.notna())
        at0 = (off == 0).groupby(d.survey).transform("mean")
        in01 = off.isin([0, 1]).groupby(d.survey).transform("mean")
        d["x002_recorded"] = (at0 > 0.05) & (at0 < 0.95) & (in01 > 0.9)
        # a birth year X002 averages iyear - age - 0.5 (half the respondents haven't had their birthday), so the
        # fallback uses the same convention
        d["cohort_dated"] = born.where(d.x002_recorded).fillna(d.iyear - d.age - 0.5)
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


# pdt-evs 0a1cc7f repo_notes: France and Great Britain 1990's S022 reads 199906, after S023; the Method Overview
# gives June 1990. Serbia 2018's S012 agrees with the Method Overview and its S022/S023 look wrong.
S022_FIX = {"EVS:2501990": 199006, "EVS:8261990": 199006}
TRUST_S012 = {"EVS:6882018"}


def interview_year(d, return_used=False):
    """Each respondent's interview year (model_plan.md section 11.6): S012 where valid; in a dated survey,
    the survey's median date for the rest and for dates outside the survey's fieldwork window (S022 to S023,
    padded by three months; with no consistent window, over a year from the median); in an undated survey, the midpoint of its fieldwork months
    (S022, S023) when they are consistent (start <= end, start in or after 1980); else S020."""
    s = pd.to_numeric(d.S012, errors="coerce") if "S012" in d else pd.Series(np.nan, index=d.index)
    ok = s.between(19800101, 20301231) & ((s // 100) % 100).between(1, 12)
    frac = lambda v: v // 10000 + (((v // 100) % 100) - 0.5) / 12          # YYYYMMDD -> fractional year
    yr = frac(s.where(ok))
    a = pd.to_numeric(d.S022, errors="coerce"); b = pd.to_numeric(d.S023, errors="coerce")
    for sv, v in S022_FIX.items():
        a = a.mask(d.survey == sv, v)
    fm = lambda v: v // 100 + ((v % 100) - 0.5) / 12                      # YYYYMM -> fractional year (mid-month)
    fw_ok = a.notna() & b.notna() & (a >= 198001) & (a <= b) & (a % 100).between(1, 12) & (b % 100).between(1, 12)
    # a date outside the survey's own fieldwork window, padded by three months, is missing (Brazil 2014: a few
    # at 20111231 against fieldwork 201405; Guatemala 2020 runs a little past S023; Chile 2012: all of S012
    # is December 2011 against fieldwork December 2012, so the file can't say which, and the window rule takes S022/S023)
    lo, hi = fm(a) - 0.5 / 12 - 0.25, fm(b) + 0.5 / 12 + 0.25
    yr = yr.where(~fw_ok | ((yr >= lo) & (yr <= hi)) | d.survey.isin(TRUST_S012))
    med = yr.groupby(d.survey).transform("median")
    yr = yr.where(fw_ok | ((yr - med).abs() <= 1.0))  # no consistent window: a date over a year from the median is an error
    med = yr.groupby(d.survey).transform("median")
    mid = ((fm(a) + fm(b)) / 2).where(fw_ok).groupby(d.survey).transform("median")
    out = np.floor(yr.fillna(med).fillna(mid)).fillna(d.S020.astype(float)).astype(int)
    if return_used:                              # which valid S012 dates were kept (for the report in make_cells)
        return out, ok, yr.notna()
    return out
