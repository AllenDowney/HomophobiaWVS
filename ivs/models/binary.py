"""Binary and ordinal models of F118 (planning/model_plan.md, as corrected 2026-12-09).

likelihood="binomial": the 1-4 share (M1, M2, APC). likelihood="ordinal": all ten answers, cumulative
logit with shared cutpoints (M4 = M1's predictor), and country_scale=True gives each country a spread
on the latent scale (M5, first variant). Signs: eta is on the 1-4 side throughout, so in the ordinal
model P(answer <= k) = logistic((c_k + eta) / s_c), and the 1-4 share is logistic((c_4 + eta) / s_c).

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


AGE_GROUP = np.array([0, 0, 1, 1, 2, 2])          # bands -> 18-39, 40-59, 60+
_u, _, _ = np.linalg.svd(np.eye(3) - 1.0 / 3)
AGE_GROUP_BASIS = _u[:, :2]                        # orthonormal sum-to-zero basis, 3 x 2


def _curvature_basis(c):
    """Projection onto age-band functions with no constant and no linear part (band mean ages)."""
    mids = c.groupby("band").age.mean().reindex(range(NBAND)).values
    X = np.column_stack([np.ones(NBAND), (mids - 45) / 10])
    return np.eye(NBAND) - X @ np.linalg.pinv(X)


def build(c, n_countries, n_surveys, variant="M1", long_series=None, house_region=False, mode_code=False,
          d_ident=True, g_centered=True, t_param="eigen", tau_dev_hn=0.25, normal_shocks=False, sigma_T_mean=0.01,
          likelihood="binomial", country_scale=False, dirichlet_conc=1.0, rw2_mult=1.0,
          period_by_age=False, single_country=False):
    """single_country: one country fitted on its own (the per-country check, model_plan.md section 3): the
    period curve is T alone (linear plus RW2, no pooling toward a global trend), and the terms that only
    split a country from the others (D, B_curv, u, the hierarchy on alpha and g) are left out.
    rw2_mult scales the prior scales of every RW2 curve (sigma_T, sigma_dev via mu_dev, sigma_C, sigma_K): sensitivity."""
    n_countries, n_surveys = int(n_countries), int(n_surveys)
    ci, ti, si, band, bi = (c[k].values for k in ("ci", "ti", "si", "band", "bi"))
    zage, evs, sa = c.zage.values, c.evs.values, c.selfadm.values
    zcoh = (c.cohort.values - 1950) / 10
    y, n = c.y.values, c.n.values
    with pm.Model() as m:
        if not single_country:
            s_a = pm.Exponential("sigma_alpha", 1.0)
        if likelihood == "ordinal":
            # no intercept: the cutpoints carry the level, so the country offsets sum to zero (model_plan.md M4)
            alpha = pm.ZeroSumNormal("alpha", sigma=s_a, shape=n_countries)
        elif single_country:
            alpha = pm.Normal("alpha", 0.0, 1.5, shape=1)
        else:
            a0 = pm.Normal("alpha0", 0.0, 1.5)
            # centered: each country's level is well informed by its data (synthetic check: non-centered mixed slowly)
            alpha = pm.Normal("alpha", a0, s_a, shape=n_countries)
        # period: global trend + country deviations (model_plan.md section 3)
        # Prior predictive (model_plan.md step 0, 2026-12-09): with mean 0.05, 90% of prior draws let the global
        # trend depart from a straight line by up to 3.2 logits over 1981-2023; mean 0.01 gives 0.65 (about 15 points).
        s_T = pm.Exponential("sigma_T", 1 / (rw2_mult * sigma_T_mean))   # 0.01 production; 0.05 sensitivity
        if t_param == "centered":
            T = rw2_centered("T", NT, s_T, slope_scale=0.1)
        elif t_param == "nc":
            T = rw2_nc_slope("T", NT, s_T, slope_scale=0.1)
        else:      # CultureWar's eigenbasis: same prior, the linear trend split out (S2: nc diverged, centered mixed slowly)
            T = rw2_eigen_trend("T", NT, s_T, slope_scale=0.1)
        eta = alpha[ci] + T[ti]
        if not single_country:
            mu_dev = pm.Normal("mu_dev", np.log(0.02 * rw2_mult), 0.5)
            # Real fits (2026-12-09): divergent draws sat in the tau_dev tail (median ~1.0 vs ~0.18) under Exponential(mean 0.5).
            # HalfNormal(0.25) is the production prior (Allen, 2026-12-11, model_plan.md 7a); tau_dev_hn=None gives the old one.
            tau_dev = (pm.Exponential("tau_dev", 1 / 0.5) if tau_dev_hn is None else pm.HalfNormal("tau_dev", tau_dev_hn))
            s_dev = pm.Deterministic("sigma_dev", pm.math.exp(mu_dev + tau_dev * pm.Normal("sdev_z", 0, 1, shape=n_countries)))
            sv = c.groupby("ci").year.agg(["min", "max"]).reindex(range(n_countries))   # all cells: dated cells put a survey in more than one year
            Wspan = np.zeros((n_countries, NT))
            for k_, (y0, y1) in sv.iterrows():
                Wspan[k_, int(y0) - YEAR0:int(y1) - YEAR0 + 1] = 1.0
            Wspan /= Wspan.sum(1, keepdims=True)
            if d_ident:
                D = rw2_deviations("D", n_countries, NT, s_dev, Wspan, slope_scale=0.05)
            else:
                D = rw2_nc_slope_many("D", n_countries, NT, s_dev, slope_scale=0.05)
            eta = eta + D[ci, ti]
        if variant in ("M1", "APC"):
            if not single_country:
                g0 = pm.Normal("g0", 0.0, 0.5)
                s_g = pm.Exponential("sigma_g", 1 / 0.2)
            if single_country:
                g = pm.Normal("g", 0.0, 0.5, shape=1)
            elif g_centered:
                g = pm.Normal("g", g0, s_g, shape=n_countries)        # centered: each g_c is well informed
            else:
                g = pm.Deterministic("g", g0 + s_g * pm.Normal("g_z", 0, 1, shape=n_countries))
            P = _curvature_basis(c)
            A_curv = pm.Deterministic("A_curv", pt.dot(P, pm.Normal("A_raw", 0, 0.3, shape=NBAND)))
            eta = eta + g[ci] * zage + A_curv[band]
            if not single_country:
                s_B = pm.Exponential("sigma_B", 1 / 0.1)
                B_curv = pm.Deterministic("B_curv", s_B * pt.dot(pm.Normal("B_raw", 0, 1, shape=(n_countries, NBAND)), P.T))
                eta = eta + B_curv[ci, band]
        if variant == "M2":
            k0 = pm.Normal("k0", 0.0, 0.5)
            s_k = pm.Exponential("sigma_k", 1 / 0.2)
            k = pm.Deterministic("k", k0 + s_k * pm.Normal("k_z", 0, 1, shape=n_countries))
            eta = eta + k[ci] * zcoh
        if variant in ("M2", "APC"):
            s_C = pm.Exponential("sigma_C", 1 / (0.02 * rw2_mult))
            C = rw2_nc_slope("C", NB, s_C, slope_scale=0.05, remove_linear_trend=True)
            eta = eta + C[bi]
            if long_series is not None and len(long_series):
                L = len(long_series)
                s_K = pm.Exponential("sigma_K", 1 / (0.01 * rw2_mult))
                K = rw2_nc_slope_many("K", L, NB, pt.repeat(s_K, L), slope_scale=0.02, remove_linear_trend=True)
                li = np.full(n_countries, -1)
                li[long_series] = np.arange(L)
                lc = li[ci]
                has = (lc >= 0).astype(float)
                eta = eta + has * K[np.maximum(lc, 0), bi]
        if period_by_age:
            # the shared-bends test (model_plan.md section 11): period curvature that differs by age group
            # (18-39, 40-59, 60+), as sum-to-zero deviations from the shared T, linear part and level removed,
            # scale prior as sigma_T. If the bends are shared across cohorts, sigma_AP shrinks to zero.
            s_AP = pm.Exponential("sigma_AP", 1 / (rw2_mult * sigma_T_mean))
            dev = pt.stack([rw2_nc_slope(f"AP{j}", NT, s_AP, slope_scale=1e-3, remove_linear_trend=True) for j in range(2)], axis=0)
            basis = pt.as_tensor_variable(AGE_GROUP_BASIS)
            AP = pm.Deterministic("AP", basis @ dev)
            eta = eta + AP[AGE_GROUP[band], ti]
        # program (house) effect and mode
        h = pm.Normal("h", 0.0, 0.5)
        house = h
        if not single_country:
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
        eps = pm.Deterministic("eps", s_surv * (pm.Normal("eps_z", 0, 1, shape=n_surveys) if normal_shocks else pm.StudentT("eps_z", nu=4, mu=0, sigma=1, shape=n_surveys)))
        eta = eta + eps[si]                       # not stored (memory); rebuilt by eta_from()
        if likelihood == "binomial":
            pm.Potential("lik", pt.sum(y * -pt.softplus(-eta) + (n - y) * -pt.softplus(eta)))
        else:
            Y = c[[f"y{k}" for k in range(1, 11)]].values           # Kish-effective counts (non-integer)
            cut = induced_dirichlet_cutpoints("cutpoints", 9, dirichlet_conc)
            z = cut[None, :] + eta[:, None]
            if country_scale:
                # M5, first variant: a spread per country, log-pooled; location stays in alpha_c
                s_ls = pm.HalfNormal("sigma_scale", 0.25)
                log_s = pm.Deterministic("log_scale", s_ls * pm.ZeroSumNormal("log_scale_z", sigma=1.0, shape=n_countries))
                z = z / pt.exp(log_s)[ci][:, None]
            pm.Potential("lik", pt.sum(Y * ordinal_logp(z)))
    return m


def ordinal_logp(z):
    """log P(answer = k), k = 1..K, from z = cutpoint + eta (cells, K-1): cumulative logit, floored."""
    cdf = pm.math.sigmoid(z)
    ones = pt.ones_like(cdf[:, :1])
    full = pt.concatenate([0 * ones, cdf, ones], axis=1)
    return pt.log(pt.clip(full[:, 1:] - full[:, :-1], 1e-12, 1.0))


def induced_dirichlet_cutpoints(name, n_cut, conc=1.0):
    """Ordered cutpoints with Betancourt's induced-Dirichlet prior, anchored at eta = 0: the category
    probabilities at the anchor are Dirichlet(conc); the Jacobian of cutpoints -> probabilities is
    prod_k s_k (1 - s_k), s_k = logistic(c_k) (bidiagonal map)."""
    cut = pm.Flat(name, shape=n_cut, transform=pm.distributions.transforms.ordered,
                  initval=np.linspace(-2.5, 2.5, n_cut))
    s = pm.math.sigmoid(cut)
    p = pt.concatenate([s[:1], s[1:] - s[:-1], 1 - s[-1:]])
    pm.Potential(f"{name}_prior", pt.sum((conc - 1) * pt.log(pt.clip(p, 1e-12, 1))) + pt.sum(pt.log(s * (1 - s))))
    return cut


STORE = ["alpha", "alpha0", "sigma_alpha", "T", "sigma_T", "D", "sigma_dev", "mu_dev", "tau_dev", "g", "g0", "sigma_g",
         "A_curv", "B_curv", "sigma_B", "k", "k0", "sigma_k", "C", "sigma_C", "K", "sigma_K", "h", "sigma_h", "u",
         "h_post_communist", "m_selfadm", "m_code_change", "eps", "sigma_surv", "cutpoints", "sigma_scale", "log_scale", "AP", "sigma_AP"]


def eta_from(post, c, long_series=None):
    """Rebuild the cell-level linear predictor (draws, cells) from stored draws (dims: draws first)."""
    st = lambda v: post[v].stack(s=("chain", "draw")).transpose("s", ...).values
    ci, ti, si, band, bi = (c[k].values for k in ("ci", "ti", "si", "band", "bi"))
    eta = st("alpha")[:, ci] + st("T")[:, ti]
    if "D" in post:                                  # not in single-country fits
        eta = eta + st("D")[:, ci, ti]
    if "g" in post and "A_curv" in post:
        eta = eta + st("g")[:, ci] * c.zage.values + st("A_curv")[:, band]
        if "B_curv" in post:
            eta = eta + st("B_curv")[:, ci, band]
    if "k" in post:
        eta = eta + st("k")[:, ci] * ((c.cohort.values - 1950) / 10)
    if "C" in post:
        eta = eta + st("C")[:, bi]
    if "K" in post and long_series is not None:
        li = np.full(int(ci.max()) + 1, -1); li[np.asarray(long_series)] = np.arange(len(long_series))
        lc = li[ci]; has = lc >= 0
        eta[:, has] = eta[:, has] + st("K")[:, lc[has], bi[has]]
    if "AP" in post:
        eta = eta + st("AP")[:, AGE_GROUP[band], ti]
    house = st("h")[:, None] + (st("u")[:, ci] if "u" in post else 0.0)
    if "h_post_communist" in post:
        house = house + st("h_post_communist")[:, None] * c.post_communist.values
    eta = eta + house * c.evs.values + st("m_selfadm")[:, None] * c.selfadm.values
    if "m_code_change" in post:
        eta = eta + st("m_code_change")[:, None] * c.mode_change.values
    return eta + st("eps")[:, si]


def cell_loglik(post, c, ordinal, long_series=None):
    """Per-cell log-likelihood kernel (draws, cells) from stored draws: binomial or ordinal."""
    eta = eta_from(post, c, long_series)
    if not ordinal:
        y, n = c.y.values, c.n.values
        return -(y * np.logaddexp(0, -eta) + (n - y) * np.logaddexp(0, eta))
    st = lambda v: post[v].stack(s=("chain", "draw")).transpose("s", ...).values
    z = st("cutpoints")[:, None, :] + eta[:, :, None]
    if "log_scale" in post:
        z = z / np.exp(st("log_scale"))[:, c.ci.values][:, :, None]
    cdf = 1 / (1 + np.exp(-z))
    full = np.concatenate([np.zeros(cdf.shape[:2] + (1,)), cdf, np.ones(cdf.shape[:2] + (1,))], axis=2)
    logp = np.log(np.clip(np.diff(full, axis=2), 1e-12, 1))
    Y = c[[f"y{k}" for k in range(1, 11)]].values
    return (logp * Y[None]).sum(2)
