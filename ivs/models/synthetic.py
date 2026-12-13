"""Synthetic data on the real grid (model_plan.md section 6, step 1).

The cells (countries, surveys, ages, cohorts, Kish n, programs, gaps) are the real ones; the
outcome is drawn from a known truth. Each scenario returns (cells with y replaced, truth dict).
Logit-scale truths; 1-4 share = logistic(eta). Survey shocks sd 0.15 in every scenario.
"""
import numpy as np
import pandas as pd

from .cells import YEAR0


def _base(c, rng):
    C = int(c.ci.max()) + 1
    alpha = rng.normal(0.6, 1.0, C)
    slope = rng.normal(-0.05, 0.02, C)                      # logits per year: about -0.5 per decade
    curv = rng.normal(0, 0.0008, C)                         # mild bend
    t = c.year.values - 2000
    period = slope[c.ci] * t + curv[c.ci] * t ** 2
    eps = rng.normal(0, 0.15, int(c.si.max()) + 1)
    return alpha, period, eps, slope, curv


def scenario(c, name, seed=0):
    rng = np.random.default_rng(seed)
    c = c.copy()
    C = int(c.ci.max()) + 1
    alpha, period, eps, slope, curv = _base(c, rng)
    zage = c.zage.values
    zcoh = (c.cohort.values - 1950) / 10
    g = rng.normal(0.25, 0.08, C)                           # life-course slope per decade of age
    eta = alpha[c.ci] + eps[c.si]
    truth = {"name": name, "aging_frac": None, "period_slope": slope, "period_curv": curv}
    if name in ("S1", "S3", "S4", "S5", "S8", "S9", "S9n", "O1", "S6", "S10"):
        eta = eta + period + g[c.ci] * zage
        truth.update(aging_frac=1.0, g=g)
    if name == "S2":
        k = -g                                              # later cohorts more accepting, no period, no age
        eta = eta + k[c.ci] * zcoh
        truth.update(aging_frac=0.0, g=g, cohort_slope=k, period_slope=np.zeros(C), period_curv=np.zeros(C))
    if name == "S3":
        dep = np.where(c.cohort.values > 1985, -0.4 * np.clip((c.cohort.values - 1985) / 10, 0, 1), 0.0)
        eta = eta + dep
        truth["cohort_departure"] = -0.4
    if name == "S4":
        h = 0.3 + 0.3 * c.post_communist.values
        eta = eta + h * c.evs.values - 0.2 * c.selfadm.values
        truth.update(h=0.3, h_post_communist=0.3, m_selfadm=-0.2)
    if name == "S5":
        target = "EVS:3481999"
        bump = np.where(c.survey.values == target, 1.0, 0.0)
        eta = eta + bump
        truth["shifted_survey"] = target
    if name == "S7":
        # the unidentified direction: half the gradient is aging, half cohort, with the period slope adjusted
        f = 0.5
        a = f * g
        kc = -(1 - f) * g                                   # cohort slope per decade of birth
        # a*zage + kc*zcoh has the same surface as g*zage plus a period slope of kc/10 per year
        eta = eta + period + a[c.ci] * zage + kc[c.ci] * zcoh
        truth.update(aging_frac=f, g=g, cohort_slope=kc)
    if name == "S8":
        drift = 0.15 * (c.year.values - 2000) / 20         # the age slope weakens over time
        eta = eta - drift * zage
        truth["age_period_drift"] = 0.15
    if name == "S9":
        few = rng.choice(C, 5, replace=False)
        step = np.where(np.isin(c.ci.values, few) & (c.cohort.values >= 1960) & (c.cohort.values < 1970), 0.5, 0.0)
        eta = eta + step
        truth.update(step_countries=few.tolist(), step=0.5)
    if name == "S9n":
        # S9 with its step in countries that aren't long series (estimates_v01.md section 9, finding 8): long
        # series (span >= 25 years, >= 6 surveys, as fit_binary.py) get their own cohort curve K_c, which
        # could absorb a step; the others have none, so this asks whether the per-country split sees it there
        span = c.groupby("ci").year.agg(lambda y: y.max() - y.min())
        cnt = c.drop_duplicates("survey").groupby("ci").size()
        long_ = set(span[(span >= 25) & (cnt >= 6)].index)
        pool = np.array([k for k in range(C) if k not in long_])
        few = rng.choice(pool, 5, replace=False)
        step = np.where(np.isin(c.ci.values, few) & (c.cohort.values >= 1960) & (c.cohort.values < 1970), 0.5, 0.0)
        eta = eta + step
        truth.update(step_countries=few.tolist(), step=0.5, step_cohorts=[1960, 1970])
    if name == "S10":
        # power check for the shared-bends test (model_plan.md 11.3): from 1998 on, people under 40 decline an
        # extra 0.5 logits per decade, older people don't: a bend at 1998 for the young only
        young = (c.age.values < 40).astype(float)
        eta = eta - young * 0.5 * np.clip((c.year.values - 1998) / 10, 0, None)
        truth["young_bend_1998"] = -0.5
    if name in ("O1", "S6"):
        return _ordinal(c, eta, eps, truth, rng, country_scales=(name == "S6"))
    p = 1 / (1 + np.exp(-eta))
    nn = np.maximum(np.round(c.n.values).astype(int), 1)
    yy = rng.binomial(nn, p)
    c["y"] = yy / nn * c.n.values
    c["eta_true"] = eta
    c["eps_true"] = eps[c.si]
    return c, truth


# Ordinal truths (model_plan.md M4/M5, S6). Cutpoints: the pooled real cumulative logits, shifted so that
# c_4 = 0, which makes eta the logit of the 1-4 share as in the binary scenarios.

def true_cutpoints(c):
    q = c[[f"y{k}" for k in range(1, 11)]].sum().values
    cum = np.cumsum(q / q.sum())[:-1]
    cut = np.log(cum / (1 - cum))
    return cut - cut[3]


def _ordinal(c, eta, eps, truth, rng, country_scales):
    """O1: M1's truth (period + aging) on a shared response scale; S6: the same with a spread per country,
    log sd 0.3 (P(answer <= k) = logistic((c_k + eta) / s_c)), so the 1-4 share moves too."""
    C = int(c.ci.max()) + 1
    cut = true_cutpoints(c)
    log_s = rng.normal(0, 0.3, C); log_s -= log_s.mean()
    s = np.exp(log_s) if country_scales else np.ones(C)
    z = (cut[None, :] + eta[:, None]) / s[c.ci.values][:, None]
    cdf = 1 / (1 + np.exp(-z))
    p = np.diff(np.column_stack([np.zeros(len(c)), cdf, np.ones(len(c))]), axis=1)
    nn = np.maximum(np.round(c.n.values).astype(int), 1)
    Y = np.array([rng.multinomial(m, pk / pk.sum()) for m, pk in zip(nn, p)])
    for k in range(10):
        c[f"y{k + 1}"] = Y[:, k] / nn * c.n.values
    c["y"] = c[["y1", "y2", "y3", "y4"]].sum(axis=1)
    c["eta_true"] = eta
    c["eps_true"] = eps[c.si]
    truth.update(cutpoints=cut.tolist(), log_scale=(log_s if country_scales else np.zeros(C)).tolist())
    return c, truth
