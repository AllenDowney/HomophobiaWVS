"""The sweep over the aging fraction f (model_plan.md, MA, as revised 2026-12-09).

From one APC fit (cohort term without a linear part), for each country over its own span
[first, last survey year], the change in the age-standardized level (ages 20-75, equal weights)
on the logit scale splits exactly into
    period part  = [P(t1) - P(t0)] + (1 - f) g_c (t1 - t0) / 10
    cohort part  = -(1 - f) g_c (t1 - t0) / 10 + [Cbar(t1) - Cbar(t0)]
where P = T + D_c and Cbar(t) = mean over ages of the cohort curvature at birth year t - age.
Aging adds nothing at a fixed age mix. Rates are per decade; shares are cohort / (period + cohort).
"""
import numpy as np
import pandas as pd

from .cells import YEAR0, COH0, COH1

AGES = np.arange(20, 76)


def components(post, cells, thin=1):
    """Posterior arrays (draws first): P = T + D (draws, C, NT), g (draws, C), Ccurv (draws, NB) or None."""
    st = lambda v: post[v].stack(s=("chain", "draw")).transpose("s", ...).values[::thin]
    T, D = st("T"), st("D")
    P = T[:, None, :] + D
    g = st("g") if "g" in post else None
    C = st("C") if "C" in post else None
    K = st("K") if "K" in post else None
    return P, g, C, K


def country_spans(cells):
    sv = cells.groupby("ci").year.agg(["min", "max"])     # all cells (dated cells span years)
    return sv


def split(P, g, Ccurv, cells, f, K=None, long_series=None):
    """Per country and draw: (period part, cohort part, total) over the country's span, logits per decade."""
    spans = country_spans(cells)
    out = []
    for ci, (t0, t1) in spans.iterrows():
        dt = t1 - t0
        if dt < 5:
            continue
        i0, i1 = t0 - YEAR0, t1 - YEAR0
        dP = P[:, ci, i1] - P[:, ci, i0]
        cb = np.zeros(P.shape[0])
        if Ccurv is not None:
            b0 = np.clip(t0 - AGES, COH0, COH1) - COH0
            b1 = np.clip(t1 - AGES, COH0, COH1) - COH0
            cb = Ccurv[:, b1].mean(1) - Ccurv[:, b0].mean(1)
            if K is not None and long_series is not None and ci in long_series:
                li = list(long_series).index(ci)
                cb = cb + K[:, li, b1].mean(1) - K[:, li, b0].mean(1)
        gl = g[:, ci] if g is not None else 0.0
        period = dP + (1 - f) * gl * dt / 10
        cohort = -(1 - f) * gl * dt / 10 + cb
        out.append(pd.DataFrame({"ci": ci, "draw": np.arange(P.shape[0]), "period": 10 * period / dt,
                                 "cohort": 10 * cohort / dt, "years": dt}))
    return pd.concat(out)


def sweep(P, g, Ccurv, cells, fs=(0, 0.25, 0.5, 0.75, 1.0), K=None, long_series=None):
    """Equal-country average per-decade period and cohort parts, and the cohort share, for each f."""
    rows = []
    for f in fs:
        s = split(P, g, Ccurv, cells, f, K, long_series)
        m = s.groupby("draw")[["period", "cohort"]].mean()
        share = m.cohort / (m.period + m.cohort)
        q = lambda x: np.percentile(x, [5, 50, 95])
        rows.append({"f": f, **{f"period_{k}": v for k, v in zip(("lo", "med", "hi"), q(m.period))},
                     **{f"cohort_{k}": v for k, v in zip(("lo", "med", "hi"), q(m.cohort))},
                     **{f"cohort_share_{k}": v for k, v in zip(("lo", "med", "hi"), q(share))}})
    return pd.DataFrame(rows)


def truth_sweep(cells, truth, fs=(0, 0.25, 0.5, 0.75, 1.0)):
    """The same quantities from a synthetic truth (linear components only; no cohort curvature in S1, S2, S7)."""
    spans = country_spans(cells)
    g = np.asarray(truth.get("g", np.zeros(len(spans))))
    ps = np.asarray(truth["period_slope"]); pc = np.asarray(truth["period_curv"])
    k = np.asarray(truth.get("cohort_slope", np.zeros(len(spans))))
    rows = []
    for f in fs:
        per, coh = [], []
        for ci, (t0, t1) in spans.iterrows():
            dt = t1 - t0
            if dt < 5:
                continue
            u0, u1 = t0 - 2000, t1 - 2000
            dP = ps[ci] * (u1 - u0) + pc[ci] * (u1 ** 2 - u0 ** 2)
            # the identified period path is the true period plus the cohort's linear part (k per decade of birth)
            dP_ident = dP + k[ci] * dt / 10
            # identified cross-sectional gradient: aging slope minus cohort slope
            a_true = (truth["aging_frac"] or 0) * g[ci]
            g_ident = a_true - k[ci]
            per.append(10 * (dP_ident + (1 - f) * g_ident * dt / 10) / dt)
            coh.append(10 * (-(1 - f) * g_ident * dt / 10) / dt)
        per, coh = np.mean(per), np.mean(coh)
        rows.append({"f": f, "period": per, "cohort": coh, "cohort_share": coh / (per + coh)})
    return pd.DataFrame(rows)
