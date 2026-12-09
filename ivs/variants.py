"""One choice varied at a time from OWID's indicator (plan, Step 3).

Every function returns cells: one row per (year, S003) or per survey, with share (percent), N,
the surveys in it, and `flag` naming any survey with an open data issue.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .owid import kept

# Surveys with an open data issue, flagged in every output until it's settled.
FLAGGED = {"WVS:7521996": "Sweden 1996: F118 reverse-coded in the 2026 re-issue; reversed here unless corrected=False (issue 1)"}

THRESHOLDS = {"1-4 (OWID)": (1, 4), "7-10": (7, 10), "exactly 1": (1, 1), "exactly 10": (10, 10), "5-6": (5, 6)}


def prepare(d):
    d = d.copy()
    d["survey"] = d.S001.map({1: "EVS", 2: "WVS"}) + ":" + d.S025.astype(str)
    return d


def cells(d, by=("wave_year", "S003"), lo=1, hi=4, drop_dk=False):
    """Weighted share of F118 in lo..hi by `by`, with OWID's denominator unless drop_dk."""
    k = d[d.F118.between(1, 10)] if drop_dk else d[kept(d.F118)]
    k = k.assign(wy=k.S017 * k.F118.between(lo, hi).fillna(False))
    g = k.groupby(list(by))
    out = pd.DataFrame({"share": 100 * g.wy.sum() / g.S017.sum(), "N": g.size(),
                        "surveys": g.survey.agg(lambda s: " ".join(sorted(set(s))))}).reset_index()
    out["flag"] = out.surveys.map(lambda s: "; ".join(v for k_, v in FLAGGED.items() if k_ in s.split()))
    return out.rename(columns={by[0]: "year"}) if by[0] != "year" else out


def first_last_change(c):
    """Per country: last minus first share over its cells in time order (countries with 2+ cells)."""
    c = c.sort_values("year")
    g = c.groupby("S003")
    out = pd.DataFrame({"first": g.year.first(), "last": g.year.last(), "change": g.share.last() - g.share.first(), "n": g.size()})
    return out[out.n >= 2]


def picture(base, var, cross_year=2022, flip=False):
    """How much `var` changes the published picture relative to `base` (both from cells()).

    level: |difference| in matched cells; rank: Spearman of countries in cross_year;
    direction: share of countries whose first-to-last change has the same sign; changes: correlation of
    those changes. flip=True compares a threshold that measures the opposite end (7-10, exactly 10).
    """
    s = -1 if flip else 1
    m = base.merge(var, on=["year", "S003"], suffixes=("_b", "_v"))
    diff = (m.share_v - m.share_b).abs()
    cy = m[m.year == cross_year]
    rho = spearmanr(cy.share_b, s * cy.share_v).statistic if len(cy) > 2 else np.nan
    cb, cv = first_last_change(base), first_last_change(var)
    j = cb.join(cv, lsuffix="_b", rsuffix="_v", how="inner")
    same = (np.sign(j.change_b) == np.sign(s * j.change_v)).mean()
    r = np.corrcoef(j.change_b, s * j.change_v)[0, 1]
    return {"matched cells": len(m), "median |diff|": round(diff.median(), 2), "max |diff|": round(diff.max(), 1),
            "cells |diff| > 1": int((diff > 1).sum()), f"rank rho {cross_year}": round(rho, 3),
            "countries": len(j), "same direction": round(same, 3), "corr of changes": round(r, 3)}
