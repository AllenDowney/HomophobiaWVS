"""Hierarchical time model: all 55 countries at once, survey level, no age or generation terms (review figures,
review/countries/; written 2026-12-12).

The period and survey parts of the production model (ivs/models/binary.py, model_plan.md section 3) without its
age and cohort parts, on the survey-level cells of the per-country time fits (data/cells_time.parquet). The
log-odds of the 1-4 share at survey s in country c is

    alpha_c + T[year_s] + D_c[year_s] + (h + u_c) * evs_s + m * selfadm_s + eps_s

- alpha_c ~ N(alpha0, sigma_alpha), centered, as in production.
- T: the global RW2 trend in the eigenbasis, sigma_T ~ Exponential(mean 0.01) (production).
- D_c: country deviations (rw2_deviations: mean zero across countries at every year, and zero mean over each
  country's own span), log-pooled scales sigma_dev = exp(mu_dev + tau_dev z_c), tau_dev ~ HalfNormal(0.25).
- h: the EVS - WVS offset, free; u_c: a country's departure from it, only where both programs surveyed it.
- m: the self-administered mode shift.
- eps: Student-t (nu = 4) survey shocks with scale sigma_surv ~ Exponential(mean 0.2).
Unlike the per-country fits (time.py), which put a prior on h from the pooled estimates and have no u_c or m,
the offset here is estimated from all the countries.
"""
import numpy as np
import pymc as pm
import pytensor.tensor as pt
from .rw2 import rw2_deviations, rw2_eigen_trend
from .cells import YEAR0, YEAR1

NT = YEAR1 - YEAR0 + 1


def prepare(c):
    """Index columns for the survey cells: ci (country), ti (year), si (survey)."""
    c = c.sort_values(["country", "year", "program"]).reset_index(drop=True).copy()
    c["ci"] = c.country.astype("category").cat.codes.astype(int)
    c["ti"] = (c.year - YEAR0).astype(int)
    c["si"] = np.arange(len(c))
    return c


def build_time_hier(c):
    nc = int(c.ci.max()) + 1
    ci, ti = c.ci.values, c.ti.values
    y, n, evs, sa = c.y.values, c.n.values, c.evs.values, c.selfadm.values
    with pm.Model() as m:
        a0 = pm.Normal("alpha0", 0.0, 1.5)
        s_a = pm.Exponential("sigma_alpha", 1.0)
        alpha = pm.Normal("alpha", a0, s_a, shape=nc)
        s_T = pm.Exponential("sigma_T", 1 / 0.01)
        T = rw2_eigen_trend("T", NT, s_T, slope_scale=0.1)
        mu_dev = pm.Normal("mu_dev", np.log(0.02), 0.5)
        tau_dev = pm.HalfNormal("tau_dev", 0.25)
        s_dev = pm.Deterministic("sigma_dev", pm.math.exp(mu_dev + tau_dev * pm.Normal("sdev_z", 0, 1, shape=nc)))
        sv = c.groupby("ci").year.agg(["min", "max"])
        W = np.zeros((nc, NT))
        for k, (y0, y1) in sv.iterrows():
            W[k, int(y0) - YEAR0:int(y1) - YEAR0 + 1] = 1.0
        W /= W.sum(1, keepdims=True)
        D = rw2_deviations("D", nc, NT, s_dev, W, slope_scale=0.05)
        h = pm.Normal("h", 0.0, 0.5)
        s_h = pm.Exponential("sigma_h", 1 / 0.5)
        both = (c.groupby("ci").program.nunique().reindex(range(nc)).values > 1).astype(float)
        u = pm.Deterministic("u", s_h * pm.Normal("u_z", 0, 1, shape=nc) * both)
        msa = pm.Normal("m_selfadm", 0.0, 0.5)
        s_surv = pm.Exponential("sigma_surv", 1 / 0.2)
        eps = pm.Deterministic("eps", s_surv * pm.StudentT("eps_z", nu=4, mu=0, sigma=1, shape=len(c)))
        eta = alpha[ci] + T[ti] + D[ci, ti] + (h + u[ci]) * evs + msa * sa + eps
        pm.Potential("lik", pt.sum(y * -pt.softplus(-eta) + (n - y) * -pt.softplus(eta)))
    return m


KEY = ["alpha0", "sigma_alpha", "sigma_T", "mu_dev", "tau_dev", "h", "sigma_h", "m_selfadm", "sigma_surv"]
STORE = KEY + ["alpha", "T", "D", "u", "eps", "sigma_dev"]


def accept_draws(post, ci, evs_level):
    """The accepting (5-10) share in percent, (draws, years 1981-2023), for country index ci at a program level
    (0 WVS, 1 EVS), self-administered off, no survey shock."""
    s = post.stack(s=("chain", "draw"))
    st = lambda v: s[v].transpose("s", ...).values
    eta = st("alpha")[:, ci, None] + st("T") + st("D")[:, ci, :] + (st("h") + st("u")[:, ci])[:, None] * evs_level
    return 100 / (1 + np.exp(eta))
