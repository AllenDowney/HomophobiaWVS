"""Cohort trajectories and within-cohort change (planning/period_cohort.md, sections 2.1 and 2.2).

A trajectory is the share accepting among people born in one decade in one country, read off the APC fit's surface
and followed across the years the country was surveyed. It doesn't depend on the aging fraction f, because the sweep
only relabels g_c after the fit (section 1); `reallocated_eta` and `direct_eta` check that in code (T6).

Definitions (section 2.1), per country c, birth decade d (1920s-1980s) and year t:
- the surface, per birth year b = d .. d + 9, on the 1-4 side:
      eta = alpha_c + P_c(t) + neutral_c + g_c z(age) + A_curv(age) + B_curv,c(age) + C(b) + K_c(b) + m w_c(t),
  age = t - b - 0.5 on the dated cells (completed years; half the year's births haven't had their birthday) and
  t - b on S020 cells; z(age) = (age - 45) / 10; A_curv and B_curv interpolated between the bands' mean ages
  (ivs.drift._age_interp); C and K at grid index b; no survey shock;
- the level: the mean over the ten birth years of 100 (1 - logistic(eta)), percent accepting;
- program-neutral: neutral_c = (h + u_c) / 2. In one-program countries the fit fixes u_c = 0, so each draw takes
  u* ~ N(0, sigma_h) with that draw's sigma_h, seeded by the country's ISO numeric code (S003);
- mode as surveyed (w_c): in countries whose surveys from the first self-administered one on are all
  self-administered, w ramps linearly from 0 at the previous survey's year to 1 at that first survey, and stays 1;
  elsewhere w = 0;
- a year qualifies for decade d if all ten birth years are aged 18 to 85: t - (d + 9) - 0.5 >= 18 and
  t - d - 0.5 <= 85 (so t >= d + 28 and t <= d + 85);
- markers: survey years that qualify and have at least 30 respondents born in the decade. Respondents per decade
  come from the band cells (raw_n of the cells whose mean birth year falls in the decade), an approximation: the
  cells are by survey, interview year and age band, not birth year;
- a line is shown if it has at least two markers, the first and last at least 8 years apart;
- its change: 10 (level(t1) - level(t0)) / (t1 - t0), points per decade, from the draws of the difference;
- the country statement: the mean of its lines' changes, equal weight, per draw; direction rise or fall where the
  90% interval excludes 0, else unclear.
"""
import numpy as np
import pandas as pd

from .models.cells import YEAR0, COH0, COH1
from . import drift as dr

DECADES = tuple(range(1920, 1990, 10))
AGE_MIN, AGE_MAX = 18, 85
MIN_RESP, MIN_SPAN = 30, 8


# ---- the fit ----------------------------------------------------------------------------------------------

def load_arrays(name, thin=1):
    """The fit's draws as numpy arrays (draws first), thinned before stacking to keep memory small."""
    post, cells, diag = dr.load(name)
    post = post.isel(draw=slice(None, None, thin))
    st = lambda v: dr._st(post, v)
    nC = int(cells.ci.max()) + 1
    a = {"alpha": st("alpha"), "P": st("T")[:, None, :] + st("D"), "g": st("g"), "A": st("A_curv"), "C": st("C"),
         "h": st("h"), "sigma_h": st("sigma_h"), "m": st("m_selfadm")}
    S = a["g"].shape[0]
    a["B"] = st("B_curv") if "B_curv" in post else np.zeros((S, nC, 6))
    a["u"] = st("u") if "u" in post else np.zeros((S, nC))
    ls = list(diag.get("long_series_idx") or [])
    a["long_series"] = ls
    a["K"] = st("K") if ("K" in post and ls) else None
    a["mids"] = cells.groupby("band").age.mean().reindex(range(6)).values
    a["S"], a["nC"] = S, nC
    a["dated"] = diag.get("cells") == "dated"
    a["country"] = cells.drop_duplicates("ci").set_index("ci").country.to_dict()
    post.close()
    return a, cells, diag


def survey_table(cells):
    """One row per survey: ci, country, year (the interview year with the most respondents), program, selfadm."""
    by = cells.groupby(["survey", "year"]).raw_n.sum().reset_index()
    yr = by.sort_values(["survey", "raw_n", "year"], ascending=[True, False, True]).drop_duplicates("survey")
    s = cells.drop_duplicates("survey").set_index("survey")[["ci", "country", "program", "selfadm"]]
    s["year"] = yr.set_index("survey").year.round().astype(int)
    return s.reset_index().sort_values(["ci", "year", "survey"]).reset_index(drop=True)


def decade_respondents(cells, surveys):
    """{(ci, year, decade): respondents}: raw_n of the cells whose mean birth year is in the decade, by survey
    year (surveys fielded in the same year are summed)."""
    c = cells.merge(surveys[["survey", "year"]].rename(columns={"year": "syear"}), on="survey")
    c["dec"] = (np.floor(c.cohort / 10) * 10).astype(int)
    return c.groupby(["ci", "syear", "dec"]).raw_n.sum().to_dict()


def qualifies(d, t, offset=0.5):
    return (t - (d + 9) - offset >= AGE_MIN) and (t - d - offset <= AGE_MAX)


def lines(cells, surveys, offset=0.5):
    """{(ci, d): sorted marker years} for every line shown (section 2.1)."""
    resp = decade_respondents(cells, surveys)
    out = {}
    for ci, s in surveys.groupby("ci"):
        years = sorted(set(s.year))
        for d in DECADES:
            mk = [t for t in years if qualifies(d, t, offset) and resp.get((ci, t, d), 0) >= MIN_RESP]
            if len(mk) >= 2 and mk[-1] - mk[0] >= MIN_SPAN:
                out[(ci, d)] = mk
    return out


def mode_weights(surveys):
    """{ci: function t -> w}: the mode term's weight, as surveyed (section 2.1)."""
    out = {}
    for ci, s in surveys.groupby("ci"):
        s = s.sort_values("year")
        sa = s.selfadm.values.astype(bool)
        if not sa.any():
            continue
        k = int(np.argmax(sa))
        if not sa[k:].all():
            continue                                  # Germany, Sweden: an interviewed survey after a self-administered one
        tk = int(s.year.values[k])
        tp = int(s.year.values[k - 1]) if k > 0 else None
        out[ci] = (tp, tk)
    return out


def mode_w(mw, ci, t):
    if ci not in mw:
        return 0.0
    tp, tk = mw[ci]
    if t >= tk:
        return 1.0
    if tp is None or t <= tp:
        return 0.0
    return (t - tp) / (tk - tp)


def neutral(a, cells, s003):
    """(draws, C): the program-neutral term, with u* drawn for one-program countries."""
    one = cells.groupby("ci").program.nunique().reindex(range(a["nC"])).fillna(1).values == 1
    u = a["u"].copy()
    for ci in np.where(one)[0]:
        rng = np.random.default_rng(int(s003[a["country"][ci]]))
        u[:, ci] = rng.normal(0.0, 1.0, a["S"]) * a["sigma_h"]
    return 0.5 * (a["h"][:, None] + u), one


def _ccurv(a, ci, b):
    i = np.clip(np.asarray(b, dtype=int), COH0, COH1) - COH0
    v = a["C"][:, i]
    if a["K"] is not None and ci in a["long_series"]:
        v = v + a["K"][:, a["long_series"].index(ci)][:, i]
    return v


def direct_eta(a, ci, t, b, neut, w):
    """(draws, len(b)) on the 1-4 side at year t for birth years b."""
    off = 0.5 if a["dated"] else 0.0
    age = t - np.asarray(b, dtype=float) - off
    W = dr._age_interp(a["mids"], age)
    eta = (a["alpha"][:, ci] + a["P"][:, ci, t - YEAR0] + neut[:, ci] + a["m"] * w)[:, None] \
        + a["g"][:, ci][:, None] * ((age - 45) / 10)[None, :]
    return eta + a["A"] @ W.T + a["B"][:, ci, :] @ W.T + _ccurv(a, ci, b)


def reallocated_eta(a, ci, t, b, neut, w, f, tbar=2000.0):
    """The same surface built from the sweep's reallocation at aging fraction f (sweep.py): period path
    P_f(t) = P(t) + (1 - f) g (t - tbar)/10, aging f g z(age), cohort slope -(1 - f) g (b + off + 45 - tbar)/10.
    Must equal direct_eta at every f (T6, a code check)."""
    off = 0.5 if a["dated"] else 0.0
    b = np.asarray(b, dtype=float)
    age = t - b - off
    g = a["g"][:, ci][:, None]
    W = dr._age_interp(a["mids"], age)
    Pf = (a["P"][:, ci, t - YEAR0])[:, None] + (1 - f) * g * (t - tbar) / 10
    aging = f * g * ((age - 45) / 10)[None, :]
    cohort = -(1 - f) * g * ((b + off + 45 - tbar) / 10)[None, :]
    rest = (a["alpha"][:, ci] + neut[:, ci] + a["m"] * w)[:, None] + a["A"] @ W.T + a["B"][:, ci, :] @ W.T + _ccurv(a, ci, b)
    return Pf + aging + cohort + rest


def level(eta):
    """Percent accepting averaged over the columns (birth years)."""
    return (100.0 / (1.0 + np.exp(eta))).mean(1)


def trajectories(a, cells, s003):
    """For every line: marker years, level draws at each marker, and the change per decade.
    Returns (lines dict, {(ci, d): {t: draws}}, {(ci, d): rate draws})."""
    sv = survey_table(cells)
    off = 0.5 if a["dated"] else 0.0
    L = lines(cells, sv, off)
    mw = mode_weights(sv)
    neut, _ = neutral(a, cells, s003)
    levels, rates = {}, {}
    for (ci, d), mk in L.items():
        b = np.arange(d, d + 10)
        levels[(ci, d)] = {t: level(direct_eta(a, ci, t, b, neut, mode_w(mw, ci, t))) for t in mk}
        t0, t1 = mk[0], mk[-1]
        rates[(ci, d)] = 10 * (levels[(ci, d)][t1] - levels[(ci, d)][t0]) / (t1 - t0)
    return L, levels, rates


def statements(L, rates):
    """{ci: draws of the mean change per decade over the country's lines}."""
    out = {}
    for ci in sorted({k[0] for k in L}):
        out[ci] = np.mean([rates[k] for k in L if k[0] == ci], axis=0)
    return out


def direction(draws):
    lo, hi = np.percentile(draws, [5, 95])
    return "rise" if lo > 0 else ("fall" if hi < 0 else "unclear")
