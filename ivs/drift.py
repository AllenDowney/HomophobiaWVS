"""Who changed, and the replacement-only drift (planning/estimates_v01.md sections 3.4, 3.5 and 9).

The tables for estimates v0.1, built from the production APC fit on interview dates. The interface was
agreed with green (scripts/build_estimates.py, scripts/check_estimates.py), 2026-12-13:

    who_changed() -> DataFrame   one row per scope x f x interval
    drift()       -> DataFrame   one row per scope x variant x f x horizon
    support()     -> dict        which levels the support checks allow (scripts/check_support.py)
    check_drift() -> dict        the corrected check 6.6 (finding 4): {name: {"pass": bool, "detail": ...}}
    FITS                         the files these read, for the provenance hashes

Units. Logit quantities are on the accepting side: the fits' eta is the logit of the 1-4 share, so every
logit rate here is its negative (positive = toward acceptance), per decade. Drift is in points of percent
accepting, positive = more accepting. Intervals are 90% (5th and 95th percentiles of the draws).

The drift, per posterior draw (section 3.5 as section 9 revises it):
- base year t0: the country's last interview year in the fit's cells;
- the age profile at t0, ages 18-89 by single year, at the program-neutral level (h + u_c) * 0.5 (the APC codes
  EVS 1, WVS 0), with no mode term and no survey shock:
      eta(a) = alpha_c + P_c(t0) + g_c z(a) + A_curv(a) + B_curv,c(a) + C(b) + K_c(b),   b = t0 - a - 0.5;
- the age curvatures (A_curv, B_curv), step functions by band in the fit, are interpolated linearly between the
  bands' mean ages, and held at the end bands' values below 23.5 and above 75.5. They count as aging;
- a fraction f of g_c is aging and moves with age; the rest, (1 - f) g_c, moves with the cohort, as do C and K;
- in year t0 + H a person aged a was aged a0 = a - H at t0. Cohorts not yet 18 at t0 (a0 < 18) take the
  cohort terms of the cohort aged 18 at t0: no further generational change. Period is held at P_c(t0);
- the share accepting is the average over ages 18-89 weighted by the WPP 2024 population by single year of age
  in that year (estimates to 2023, the Medium variant after);
- the change D(H) = A(t0 + H) - A(t0). f is common to all countries.
The cohort curvature at birth year b = t0 - a0 - 0.5 is the mean of the grid values at t0 - a0 - 1 and t0 - a0
(the dated cells' convention: half the respondents haven't had their birthday).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .models.cells import YEAR0, COH0, COH1, POST_COMMUNIST
from .models.sweep import split

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "data" / "models"
MAIN = "APC_real_t4000_ss0_dated"         # production (model_plan.md 11.6, 11.8)
DK = "APC_real_t4000_ss0_dk"              # DK counted as 5-10: the DK bound. S020 cells, not dated (stated)
WPP = ROOT / "data" / "wpp_pop_single.csv"
SUPPORT = M / "support_checks.json"       # written by scripts/check_support.py
FITS = [M / f"{n}{s}" for n in (MAIN, DK) for s in (".nc", "_cells.parquet", "_diag.json")] + [WPP]

FS = (0, 0.25, 0.5, 0.75, 1.0)
HORIZONS = (10, 20, 30)
AGES = np.arange(18, 90)
NEW_ADULT_AGE = 18
POOLED_BASE_MIN = 2017                    # finding 6: pooled drift only for base years 2017 and later
FREEZE_COHORT = 1985                      # finding 5: cohort curvature after 1985 frozen at 1985
SHARE_CV_MAX = 0.25                       # finding 8
POOLED_WC = "equal_country_mean_55"
POOLED_DRIFT = "equal_country_mean_base2017on"
REGIONS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas", "Asia and Africa"]
REGION_SCHEME = ("post 1's four groups (scripts/make_post_figures.py, region()): post-communist countries (the "
                 "cells' flag, China excepted) and the Caucasus; Western Europe and Oceania; the Americas; Asia and "
                 "Africa, from the OWID region in planning/coverage_countries.csv")


# ---- keys -------------------------------------------------------------------------------------------

def region4(country, owid_region):
    if country in POST_COMMUNIST and country != "China":
        return REGIONS[1]
    if owid_region in ("Europe", "Oceania"):
        return REGIONS[0]
    if owid_region in ("North America", "South America"):
        return REGIONS[2]
    return REGIONS[3]


def keys():
    """country -> S003, iso3 (WPP), region (four groups)."""
    cc = pd.read_csv(ROOT / "planning" / "coverage_countries.csv")
    cc = cc[cc.passes][["S003", "country", "region"]]
    iso = pd.read_csv(WPP, usecols=["S003", "iso3"]).drop_duplicates()
    k = cc.merge(iso, on="S003", how="left")
    k["region4"] = [region4(c, r) for c, r in zip(k.country, k.region)]
    return k.set_index("country")


def _wpp():
    w = pd.read_csv(WPP)
    w = w[w.age.between(AGES[0], AGES[-1])]
    return {s: g.pivot(index="year", columns="age", values="pop") for s, g in w.groupby("S003")}


# ---- the fit's draws ---------------------------------------------------------------------------------

def load(name):
    import xarray as xr
    post = xr.open_dataset(M / f"{name}.nc", engine="h5netcdf")
    cells = pd.read_parquet(M / f"{name}_cells.parquet")
    diag = json.loads((M / f"{name}_diag.json").read_text())
    return post, cells, diag


def _st(post, v):
    return post[v].stack(s=("chain", "draw")).transpose("s", ...).values.astype("float64")


def arrays(post, cells, diag):
    """The APC fit's draws as numpy arrays (draws first), with what the drift needs from the cells."""
    nC = int(cells.ci.max()) + 1
    a = {"alpha": _st(post, "alpha"), "P": _st(post, "T")[:, None, :] + _st(post, "D"), "g": _st(post, "g"),
         "A": _st(post, "A_curv"), "C": _st(post, "C")}
    S = a["g"].shape[0]
    a["B"] = _st(post, "B_curv") if "B_curv" in post else np.zeros((S, nC, 6))
    u = _st(post, "u") if "u" in post else np.zeros((S, nC))
    a["neutral"] = 0.5 * (_st(post, "h")[:, None] + u)
    ls = diag.get("long_series_idx") or []
    a["long_series"] = list(ls)
    a["K"] = _st(post, "K") if ("K" in post and ls) else None
    a["mids"] = cells.groupby("band").age.mean().reindex(range(6)).values
    a["t1"] = cells.groupby("ci").year.max().astype(int).to_dict()
    a["country"] = cells.drop_duplicates("ci").set_index("ci").country.to_dict()
    a["S"], a["nC"] = S, nC
    return a


def _age_interp(mids, ages):
    """(len(ages), 6): band values -> values at single years of age, linear between band mean ages."""
    return np.column_stack([np.interp(ages, mids, np.eye(6)[j]) for j in range(6)])


def _cohort_curv(a, ci, birth_hi, freeze=False):
    """Cohort curvature C + K_c (draws, len) at the birth-year cell [birth_hi - 1, birth_hi] (mean of the two)."""
    out = 0
    for b in (birth_hi - 1, birth_hi):
        if freeze:
            b = np.minimum(b, FREEZE_COHORT)
        i = np.clip(b, COH0, COH1) - COH0
        v = a["C"][:, i]
        if a["K"] is not None and ci in a["long_series"]:
            v = v + a["K"][:, a["long_series"].index(ci)][:, i]
        out = out + 0.5 * v
    return out


def profile(a, ci, t0, f, H, linear_only=False, freeze=False):
    """eta (draws, AGES) in year t0 + H under the replacement-only counterfactual."""
    z = lambda x: (x - 45) / 10
    a0 = np.maximum(AGES - H, NEW_ADULT_AGE)                     # age at t0 of the cohort aged a at t0 + H
    g = a["g"][:, ci][:, None]
    eta = (a["alpha"][:, ci] + a["P"][:, ci, t0 - YEAR0] + a["neutral"][:, ci])[:, None] \
        + f * g * z(AGES)[None, :] + (1 - f) * g * z(a0)[None, :]
    if not linear_only:
        W = _age_interp(a["mids"], AGES)
        eta = eta + a["A"] @ W.T + a["B"][:, ci, :] @ W.T + _cohort_curv(a, ci, t0 - a0, freeze)
    return eta


def _level(eta, w):
    p = 100 / (1 + np.exp(eta))                                  # percent accepting = 100 * (1 - share 1-4)
    return p @ (w / w.sum())


def country_drift(a, wpp, s003, fs=FS, horizons=HORIZONS, linear_only=False, freeze=False):
    """{(ci, f, H): (base level draws, change draws)} for every country of the fit."""
    out = {}
    for ci in range(a["nC"]):
        t0 = a["t1"][ci]
        pop = wpp[s003[a["country"][ci]]]
        for f in fs:
            base = _level(profile(a, ci, t0, f, 0, linear_only, freeze), pop.loc[t0].values)
            for H in horizons:
                lv = _level(profile(a, ci, t0, f, H, linear_only, freeze), pop.loc[t0 + H].values)
                out[(ci, f, H)] = (base, lv - base)
    return out


def drift_f1_independent(a, wpp, s003, horizons=HORIZONS):
    """Check 6.6's independent computation at f = 1: an age-by-age loop in calendar terms, sharing no code with
    profile(): cohort b = t0 + H - a - 0.5, new adults at the cohort aged 18 at t0, curvatures by np.interp."""
    grid = np.arange(COH0, COH1 + 1)
    out = {}
    for ci in range(a["nC"]):
        t0 = a["t1"][ci]
        pop = wpp[s003[a["country"][ci]]]
        Ck = a["C"].copy()
        if a["K"] is not None and ci in a["long_series"]:
            Ck = Ck + a["K"][:, a["long_series"].index(ci)]
        AB = a["A"] + a["B"][:, ci, :]
        base_eta = a["alpha"][:, ci] + a["P"][:, ci, t0 - YEAR0] + a["neutral"][:, ci]
        lev = {}
        for H in (0,) + tuple(horizons):
            yr = t0 + H
            cols = []
            for age in AGES:
                b = min(yr - age - 0.5, t0 - NEW_ADULT_AGE - 0.5)
                b = float(np.clip(b, COH0, COH1))
                lo = int(np.floor(b)); hi = min(lo + 1, COH1)
                cc = Ck[:, lo - COH0] + (b - lo) * (Ck[:, hi - COH0] - Ck[:, lo - COH0])
                m_ = a["mids"]
                if age <= m_[0]:
                    am = AB[:, 0]
                elif age >= m_[-1]:
                    am = AB[:, -1]
                else:
                    j = int(np.searchsorted(m_, age)) - 1
                    t = (age - m_[j]) / (m_[j + 1] - m_[j])
                    am = (1 - t) * AB[:, j] + t * AB[:, j + 1]
                e = base_eta + a["g"][:, ci] * (age - 45) / 10 + am + cc
                cols.append(100 * (1 - 1 / (1 + np.exp(-e))))
            w = pop.loc[yr].values
            lev[H] = np.column_stack(cols) @ (w / w.sum())
        for H in horizons:
            out[(ci, H)] = lev[H] - lev[0]
    return out


# ---- support ------------------------------------------------------------------------------------------

def support():
    """Which levels the support checks allow (scripts/check_support.py writes data/models/support_checks.json)."""
    s = {"who_changed": {"country": False, "region": False}, "drift": {"country": False, "region": False},
         "region_scheme": REGION_SCHEME}
    if SUPPORT.exists():
        r = json.loads(SUPPORT.read_text())
        for t in ("who_changed", "drift"):
            for lv in ("country", "region"):
                s[t][lv] = bool(r.get("decision", {}).get(t, {}).get(lv, False))
    return s


# ---- tables ---------------------------------------------------------------------------------------------

def _q(x):
    lo, med, hi = np.percentile(x, [5, 50, 95])
    return med, lo, hi


def _share_cols(per, coh):
    tot = per + coh
    tmed, tlo, thi = _q(tot)
    ok = (tlo > 0 or thi < 0) and np.std(tot) / abs(tmed) <= SHARE_CV_MAX
    med, lo, hi = _q(coh / tot) if ok else (np.nan,) * 3
    return {"cohort_share_med": med, "cohort_share_lo90": lo, "cohort_share_hi90": hi, "share_published": bool(ok)}


def _wc_row(scope, level, f, interval, per, coh, n):
    r = {"scope": scope, "level": level, "f": f, "interval": interval, "n_countries": n}
    for name, x in (("period", per), ("cohort", coh), ("total", per + coh)):
        r[f"{name}_per_decade_med"], r[f"{name}_per_decade_lo90"], r[f"{name}_per_decade_hi90"] = _q(x)
    r.update(_share_cols(per, coh))
    return r


def split_draws(post, cells, diag, fs=FS):
    """{f: (period, cohort)}, each (draws, countries), accepting side, logits per decade; and the countries' ci."""
    st = lambda v: _st(post, v)
    P = st("T")[:, None, :] + st("D")
    K = st("K") if "K" in post else None
    out, cis = {}, None
    for f in fs:
        s = split(P, st("g"), st("C"), cells, f, K, diag.get("long_series_idx"))
        per = -s.pivot(index="draw", columns="ci", values="period")
        coh = -s.pivot(index="draw", columns="ci", values="cohort")
        cis = per.columns.values
        out[f] = (per.values, coh.values)
    return out, cis


def who_changed(name=MAIN, levels=None):
    """who_changed.csv: the split of each scope's change into period and cohort parts, by f."""
    levels = levels or support()["who_changed"]
    post, cells, diag = load(name)
    sp, cis = split_draws(post, cells, diag)
    k = keys()
    names = [cells.loc[cells.ci == c, "country"].iloc[0] for c in cis]
    rng = np.random.default_rng(20261211)        # as scripts/sweep_clustered.py: reproduces its interval
    Wd = None
    rows = []
    for f in FS:
        per, coh = sp[f]
        rows.append(_wc_row(POOLED_WC, POOLED_WC, f, "model", per.mean(1), coh.mean(1), per.shape[1]))
        if Wd is None:
            Wd = rng.dirichlet(np.ones(per.shape[1]), size=per.shape[0])
        rows.append(_wc_row(POOLED_WC, POOLED_WC, f, "clustered", (Wd * per).sum(1), (Wd * coh).sum(1), per.shape[1]))
        if levels.get("region"):
            reg = np.array([k.loc[n, "region4"] for n in names])
            for R in REGIONS:
                m = reg == R
                rows.append(_wc_row(R, "region", f, "model", per[:, m].mean(1), coh[:, m].mean(1), int(m.sum())))
        if levels.get("country"):
            for j, n in enumerate(names):
                rows.append(_wc_row(k.loc[n, "iso3"], "country", f, "model", per[:, j], coh[:, j], 1))
    return pd.DataFrame(rows)


def _drift_rows(res, lin, a, k, s003, variant, levels):
    rows = []
    t0 = {ci: a["t1"][ci] for ci in range(a["nC"])}
    names = {ci: a["country"][ci] for ci in range(a["nC"])}
    recent = [ci for ci in range(a["nC"]) if t0[ci] >= POOLED_BASE_MIN]

    def row(scope, level, cis, f, H):
        base = np.mean([res[(ci, f, H)][0] for ci in cis], axis=0)
        ch = np.mean([res[(ci, f, H)][1] for ci in cis], axis=0)
        li = np.mean([lin[(ci, f, H)][1] for ci in cis], axis=0)
        one = len(cis) == 1
        med, lo, hi = _q(ch)
        by = [t0[ci] for ci in cis]
        return {"scope": scope, "level": level, "variant": variant, "f": f, "horizon": H,
                "base_year": by[0] if one else pd.NA, "end_year": by[0] + H if one else pd.NA,
                "base_year_min": min(by), "base_year_max": max(by), "n_countries": len(cis),
                "base_level": float(np.median(base)),
                "replacement_only_change_pts_med": med, "replacement_only_change_pts_lo90": lo,
                "replacement_only_change_pts_hi90": hi, "linear_only_change_pts_med": float(np.median(li))}

    for f in FS:
        for H in HORIZONS:
            rows.append(row(POOLED_DRIFT, "equal_country_mean", recent, f, H))
            if levels.get("region"):
                for R in REGIONS:
                    cis = [ci for ci in recent if k.loc[names[ci], "region4"] == R]
                    if cis:
                        rows.append(row(R, "region", cis, f, H))
            if levels.get("country"):
                for ci in range(a["nC"]):
                    rows.append(row(k.loc[names[ci], "iso3"], "country", [ci], f, H))
    return rows


def drift(levels=None):
    """drift.csv: replacement-only change by scope, variant, f and horizon."""
    levels = levels or support()["drift"]
    k = keys()
    s003 = k.S003.to_dict()
    wpp = _wpp()
    rows = []
    for variant, name, freeze in (("main", MAIN, False), ("cohort_frozen_1985", MAIN, True), ("dk_bound", DK, False)):
        a = arrays(*load(name))
        res = country_drift(a, wpp, s003, freeze=freeze)
        lin = country_drift(a, wpp, s003, linear_only=True)
        rows += _drift_rows(res, lin, a, k, s003, variant, levels)
    df = pd.DataFrame(rows)
    for c in ("base_year", "end_year"):
        df[c] = df[c].astype("Int64")
    return df


# ---- check 6.6, corrected (finding 4) -----------------------------------------------------------------

def check_drift(df=None, tol=1e-6):
    """The corrected drift sanity check. df (drift()'s table) is used for the reported sign of the full drift;
    the rest is recomputed from the production fit at the country level (all 55, published or not)."""
    k = keys()
    s003 = k.S003.to_dict()
    wpp = _wpp()
    a = arrays(*load(MAIN))
    out = {}
    z = country_drift(a, wpp, s003, horizons=(0,))
    mx = max(float(np.abs(v[1]).max()) for v in z.values())
    out["zero_at_H0"] = {"pass": mx <= tol, "detail": f"max |D(0)| over countries, f and draws: {mx:.2e} points"}
    full = country_drift(a, wpp, s003, fs=(1.0,))
    ind = drift_f1_independent(a, wpp, s003)
    dif = max(float(np.abs(full[(ci, 1.0, H)][1] - ind[(ci, H)]).max()) for ci in range(a["nC"]) for H in HORIZONS)
    out["f1_matches_independent"] = {"pass": dif <= 1e-6, "detail": f"max |difference| over countries, horizons and draws: {dif:.2e} points (C, K and the new-adult rule kept)"}
    lin = country_drift(a, wpp, s003, fs=(0,), linear_only=True)
    gmed = np.median(a["g"], axis=0)
    bad = [(a["country"][ci], H, round(float(np.median(lin[(ci, 0, H)][1])), 3))
           for ci in range(a["nC"]) if gmed[ci] > 0 for H in HORIZONS if np.median(lin[(ci, 0, H)][1]) < 0]
    npos = int((gmed > 0).sum())
    out["linear_only_sign_f0"] = {"pass": not bad, "detail": f"{npos} countries with median g_c > 0 (older less accepting); linear-only f = 0 drift (curvatures zeroed) negative in: {bad or 'none'}"}
    if df is not None:
        m = df[(df.variant == "main") & (df.f == 0)]
        neg = m[m.replacement_only_change_pts_med < 0][["scope", "horizon", "replacement_only_change_pts_med"]]
        out["full_sign_f0_reported"] = {"pass": True, "detail": f"not asserted (finding 4). Rows with a negative median at f = 0: {len(neg)} of {len(m)}" + (f": {neg.round(2).values.tolist()}" if len(neg) else "")}
    return out
