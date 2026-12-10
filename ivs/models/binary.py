"""Binary models of the 1-4 share (planning/model_plan.md, as corrected 2026-12-09).

One builder, three variants:
- "M1"  age x period: per-country linear age slope g_c + age curvature; no cohort term.
- "M2"  cohort x period: per-country linear cohort slope + cohort curvature; no age term.
- "APC" per-country linear age slope g_c + age curvature + cohort curvature (linear removed).
        The convention "cohort has no linear part" fixes the unidentified direction; the sweep
        reallocates g_c between aging and cohort afterwards (sweep.py).

Every variant: country level alpha_c, global period RW2 T + country deviation RW2 D_c (log-pooled
scales), program (house) h + u_c, self-administered m, survey shock eps_s. Likelihood: the binomial
kernel on Kish-effective counts (y and n need not be integers).
"""
import numpy as np
import pymc as pm
import pytensor.tensor as pt

from .rw2 import rw2_nc_slope, rw2_nc_slope_many, rw2_deviations, rw2_centered, rw2_eigen_trend
from .cells import YEAR0, YEAR1, COH0, COH1

NT = YEAR1 - YEAR0 + 1
NB = COH1 - COH0 + 1
NBAND = 6


def _curvature_basis(c):
    """Projection onto age-band functions with no constant and no linear part (band mean ages)."""
    mids = c.groupby("band").age.mean().reindex(range(NBAND)).values
    X = np.column_stack([np.ones(NBAND), (mids - 45) / 10])
    return np.eye(NBAND) - X @ np.linalg.pinv(X)


def build(c, n_countries, n_surveys, variant="M1", long_series=None, house_region=False, mode_code=False,
          d_ident=True, g_centered=True, t_param="eigen", tau_dev_hn=None):
    n_countries, n_surveys = int(n_countries), int(n_surveys)
    ci, ti, si, band, bi = (c[k].values for k in ("ci", "ti", "si", "band", "bi"))
    zage, evs, sa = c.zage.values, c.evs.values, c.selfadm.values
    zcoh = (c.cohort.values - 1950) / 10
    y, n = c.y.values, c.n.values
    with pm.Model() as m:
        a0 = pm.Normal("alpha0", 0.0, 1.5)
        s_a = pm.Exponential("sigma_alpha", 1.0)
        # centered: each country's level is well informed by its data (synthetic check: non-centered mixed slowly)
        alpha = pm.Normal("alpha", a0, s_a, shape=n_countries)
        # period: global trend + country deviations (model_plan.md section 3)
        # Prior predictive (model_plan.md step 0, 2026-12-09): with mean 0.05, 90% of prior draws let the global
        # trend depart from a straight line by up to 3.2 logits over 1981-2023; mean 0.01 gives 0.65 (about 15 points).
        s_T = pm.Exponential("sigma_T", 1 / 0.01)
        if t_param == "centered":
            T = rw2_centered("T", NT, s_T, slope_scale=0.1)
        elif t_param == "nc":
            T = rw2_nc_slope("T", NT, s_T, slope_scale=0.1)
        else:      # CultureWar's eigenbasis: same prior, the linear trend split out (S2: nc diverged, centered mixed slowly)
            T = rw2_eigen_trend("T", NT, s_T, slope_scale=0.1)
        mu_dev = pm.Normal("mu_dev", np.log(0.02), 0.5)
        # Real fits (2026-12-09): divergent draws sit in the tau_dev tail (median ~1.0 vs ~0.18); tau_dev_hn tests a
        # HalfNormal prior that trims that tail (a prior change, so a model change: planning/model_results.md).
        tau_dev = (pm.Exponential("tau_dev", 1 / 0.5) if tau_dev_hn is None else pm.HalfNormal("tau_dev", tau_dev_hn))
        s_dev = pm.Deterministic("sigma_dev", pm.math.exp(mu_dev + tau_dev * pm.Normal("sdev_z", 0, 1, shape=n_countries)))
        sv = c.drop_duplicates("survey").groupby("ci").year.agg(["min", "max"]).reindex(range(n_countries))
        Wspan = np.zeros((n_countries, NT))
        for k_, (y0, y1) in sv.iterrows():
            Wspan[k_, int(y0) - YEAR0:int(y1) - YEAR0 + 1] = 1.0
        Wspan /= Wspan.sum(1, keepdims=True)
        if d_ident:
            D = rw2_deviations("D", n_countries, NT, s_dev, Wspan, slope_scale=0.05)
        else:
            D = rw2_nc_slope_many("D", n_countries, NT, s_dev, slope_scale=0.05)
        eta = alpha[ci] + T[ti] + D[ci, ti]
        if variant in ("M1", "APC"):
            g0 = pm.Normal("g0", 0.0, 0.5)
            s_g = pm.Exponential("sigma_g", 1 / 0.2)
            if g_centered:
                g = pm.Normal("g", g0, s_g, shape=n_countries)        # centered: each g_c is well informed
            else:
                g = pm.Deterministic("g", g0 + s_g * pm.Normal("g_z", 0, 1, shape=n_countries))
            P = _curvature_basis(c)
            A_curv = pm.Deterministic("A_curv", pt.dot(P, pm.Normal("A_raw", 0, 0.3, shape=NBAND)))
            s_B = pm.Exponential("sigma_B", 1 / 0.1)
            B_curv = pm.Deterministic("B_curv", s_B * pt.dot(pm.Normal("B_raw", 0, 1, shape=(n_countries, NBAND)), P.T))
            eta = eta + g[ci] * zage + A_curv[band] + B_curv[ci, band]
        if variant == "M2":
            k0 = pm.Normal("k0", 0.0, 0.5)
            s_k = pm.Exponential("sigma_k", 1 / 0.2)
            k = pm.Deterministic("k", k0 + s_k * pm.Normal("k_z", 0, 1, shape=n_countries))
            eta = eta + k[ci] * zcoh
        if variant in ("M2", "APC"):
            s_C = pm.Exponential("sigma_C", 1 / 0.02)
            C = rw2_nc_slope("C", NB, s_C, slope_scale=0.05, remove_linear_trend=True)
            eta = eta + C[bi]
            if long_series is not None and len(long_series):
                L = len(long_series)
                s_K = pm.Exponential("sigma_K", 1 / 0.01)
                K = rw2_nc_slope_many("K", L, NB, pt.repeat(s_K, L), slope_scale=0.02, remove_linear_trend=True)
                li = np.full(n_countries, -1)
                li[long_series] = np.arange(L)
                lc = li[ci]
                has = (lc >= 0).astype(float)
                eta = eta + has * K[np.maximum(lc, 0), bi]
        # program (house) effect and mode
        h = pm.Normal("h", 0.0, 0.5)
        s_h = pm.Exponential("sigma_h", 1 / 0.5)
        # u_c only where both programs surveyed the country; elsewhere it can't be told from alpha_c
        both = c.groupby("ci").program.nunique().reindex(range(n_countries)).fillna(1).values > 1
        u = pm.Deterministic("u", s_h * pm.Normal("u_z", 0, 1, shape=n_countries) * both.astype(float))
        house = h + u[ci]
        if house_region:
            house = house + pm.Normal("h_post_communist", 0.0, 0.5) * c.post_communist.values
        eta = eta + house * evs + pm.Normal("m_selfadm", 0.0, 0.5) * sa
        if mode_code:
            eta = eta + pm.Normal("m_code_change", 0.0, 0.5) * c.mode_change.values
        # Student-t (nu = 4) survey shocks: a survey that reads off as a whole (Hungary EVS 1999) goes here,
        # not into the country trend (synthetic check S5 failed with normal shocks)
        s_surv = pm.Exponential("sigma_surv", 1 / 0.2)
        eps = pm.Deterministic("eps", s_surv * pm.StudentT("eps_z", nu=4, mu=0, sigma=1, shape=n_surveys))
        eta = eta + eps[si]                       # not stored (memory); rebuilt by eta_from()
        pm.Potential("lik", pt.sum(y * -pt.softplus(-eta) + (n - y) * -pt.softplus(eta)))
    return m


STORE = ["alpha", "alpha0", "sigma_alpha", "T", "sigma_T", "D", "sigma_dev", "mu_dev", "tau_dev", "g", "g0", "sigma_g",
         "A_curv", "B_curv", "sigma_B", "k", "k0", "sigma_k", "C", "sigma_C", "K", "sigma_K", "h", "sigma_h", "u",
         "h_post_communist", "m_selfadm", "m_code_change", "eps", "sigma_surv"]


def eta_from(post, c, long_series=None):
    """Rebuild the cell-level linear predictor (draws, cells) from stored draws (dims: draws first)."""
    st = lambda v: post[v].stack(s=("chain", "draw")).transpose("s", ...).values
    ci, ti, si, band, bi = (c[k].values for k in ("ci", "ti", "si", "band", "bi"))
    eta = st("alpha")[:, ci] + st("T")[:, ti] + st("D")[:, ci, ti]
    if "g" in post and "A_curv" in post:
        eta = eta + st("g")[:, ci] * c.zage.values + st("A_curv")[:, band] + st("B_curv")[:, ci, band]
    if "k" in post:
        eta = eta + st("k")[:, ci] * ((c.cohort.values - 1950) / 10)
    if "C" in post:
        eta = eta + st("C")[:, bi]
    if "K" in post and long_series is not None:
        li = np.full(int(ci.max()) + 1, -1); li[np.asarray(long_series)] = np.arange(len(long_series))
        lc = li[ci]; has = lc >= 0
        eta[:, has] = eta[:, has] + st("K")[:, lc[has], bi[has]]
    house = st("h")[:, None] + st("u")[:, ci]
    if "h_post_communist" in post:
        house = house + st("h_post_communist")[:, None] * c.post_communist.values
    eta = eta + house * c.evs.values + st("m_selfadm")[:, None] * c.selfadm.values
    if "m_code_change" in post:
        eta = eta + st("m_code_change")[:, None] * c.mode_change.values
    return eta + st("eps")[:, si]
