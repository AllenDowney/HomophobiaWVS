"""Post 1's age-gradient count on the current survey set (odd-scale surveys excluded).

The gradient is exploratory.md's: the change in the 1-4 share per 10 years of age,
from a weighted linear fit within each survey, ages 18-79, surveys with 100+ such
respondents. Prints the count of surveys where older respondents are less accepting.
Recounted 2026-12-13: 311 of 317, median 4.5 points per 10 years.
"""
import numpy as np
from ivs.explore import analysis_frame, ODD_SCALE


def gradient(g):
    g = g[g.valid & g.age.between(18, 79)]
    if len(g) < 100:                                   # surveys with no ages (issue 5)
        return np.nan
    w, x, y = g.S017, g.age / 10, g.low
    xm, ym = (w * x).sum() / w.sum(), (w * y).sum() / w.sum()
    return 100 * (w * (x - xm) * (y - ym)).sum() / (w * (x - xm) ** 2).sum()


d = analysis_frame()
d = d[~d.survey.isin(ODD_SCALE)]
grad = (d.groupby(["country", "survey", "program", "year"])
        .apply(gradient, include_groups=False).rename("per_10y").reset_index().dropna())
print(f"older less accepting in {(grad.per_10y > 0).sum()} of {len(grad)} surveys with ages; "
      f"median {grad.per_10y.median():.1f} points per 10 years of age")
print(grad[grad.per_10y <= 0][["country", "year", "program", "per_10y"]].round(2).to_string(index=False))
