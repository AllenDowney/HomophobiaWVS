"""Per-country time model for post 1 (planning/post1_brief.md, "Per-country trends").

One country, fitted alone, in the style of CultureWar's time model (CultureWar time_model_plan.md, read only):
the log-odds of the 1-4 share at survey s is

    alpha + T[year_s] + h * (evs_s - 1/2) + eps_s

- T: a smooth curve on the country's yearly grid, first to last survey: CultureWar's RW2 in its eigenbasis
  (linear trend split out), with sigma_T ~ Exponential(mean sigma_T_mean) per year^2, as in the single-country
  check fits (model_plan.md section 11.3) at their main scale.
- h: the EVS - WVS program offset. Within one country, program and year are partly confounded, so h gets a
  prior from the pooled estimates, not a free value: the model's 0.21 and the close overlaps' 0.50 logits
  (model_results.md), N(0.35, 0.15). The curve is drawn at the country's own program's level where one program
  surveyed it, and midway where both did (`program_level`), so it goes through the country's own surveys.
- eps: a survey shock, Student-t (nu = 4) with scale sigma_surv ~ Exponential(mean 0.2), as in production:
  the variation between surveys beyond sampling, so one survey that reads off doesn't bend the curve.
No age or generation terms: this is the trend of the adult population as surveyed.

h_sd widens the prior on h: the estimates (0.2) refit the countries whose programs are sequential, one program's
surveys all before the other's, with SD 0.34 = sqrt(0.15^2 + 0.30^2) (planning/estimates_v01.md, section 11).

Optional mode term (planning/mode_note.md; not in post 1's fits): with m_prior=(mu, sd), m ~ N(mu, sd) is added
for self-administered surveys (`selfadm`), and the curve (`accept`) is at the interviewer level.
"""
import numpy as np
import pymc as pm
import pytensor.tensor as pt
from .rw2 import rw2_eigen_trend

H_MU, H_SD = 0.35, 0.15


def grid(c):
    y0, y1 = int(c.year.min()), int(c.year.max())
    return np.arange(y0, y1 + 1)


def build_time(c, sigma_T_mean=0.02, m_prior=None, h_sd=H_SD):
    yrs = grid(c)
    ti = (c.year.values - yrs[0]).astype(int)
    ns = len(c)
    y, n, evs = c.y.values, c.n.values, c.evs.values
    with pm.Model() as m:
        alpha = pm.Normal("alpha", 0.0, 1.5)
        s_T = pm.Exponential("sigma_T", 1 / sigma_T_mean)
        T = rw2_eigen_trend("T", len(yrs), s_T, slope_scale=0.1)
        h = pm.Normal("h", H_MU, h_sd)
        s_surv = pm.Exponential("sigma_surv", 1 / 0.2)
        eps = pm.Deterministic("eps", s_surv * pm.StudentT("eps_z", nu=4, mu=0, sigma=1, shape=ns))
        eta = alpha + T[ti] + h * (evs - 0.5) + eps
        if m_prior is not None:
            eta = eta + pm.Normal("m_selfadm", m_prior[0], m_prior[1]) * c.selfadm.values
        pm.Potential("lik", pt.sum(y * -pt.softplus(-eta) + (n - y) * -pt.softplus(eta)))
        # the curve the post plots: the 5-10 (accepting) share at the country's program level, no survey shock
        pm.Deterministic("accept", 1 - pm.math.sigmoid(alpha + T + h * (program_level(c) - 0.5)))
    return m


def program_level(c):
    """1 if only the EVS surveyed the country, 0 if only the WVS, 0.5 if both."""
    progs = set(c.program)
    return 0.5 if len(progs) > 1 else float(progs == {"EVS"})


def accept_draws(ds, c):
    """The plotted curve, in percent, (draws, years), from a fit's stored alpha, T and h (data/models/time_*.nc)."""
    s = ds.stack(s=("chain", "draw"))
    a, h = s["alpha"].values, s["h"].values
    T = s["T"].transpose("s", ...).values
    eta = a[:, None] + T + h[:, None] * (program_level(c) - 0.5)
    return 100 * (1 - 1 / (1 + np.exp(-eta)))
