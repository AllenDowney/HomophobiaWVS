"""RW2 priors, copied from CultureWar (read only) at commit 408bb44, notebooks/model_blocks/rw2.py.

`rw2_nc_slope` is CultureWar's function unchanged except for `remove_linear_trend`, taken from its
`_center`. `rw2_nc_slope_many` is the same prior vectorized over groups (country deviations),
written here.
"""
import numpy as np
import pymc as pm
import pytensor.tensor as pt


def _center(f, n, remove_linear_trend, axis=-1):
    f0 = f - pt.mean(f, axis=axis, keepdims=True)
    if not remove_linear_trend:
        return f0
    k = np.arange(n, dtype="float64") - (n - 1) / 2.0
    k = pt.as_tensor(k / np.sqrt((k ** 2).sum()))
    proj = pt.sum(f0 * k, axis=axis, keepdims=True)
    return f0 - proj * k


def rw2_nc_slope(name, n, sigma, *, slope_scale=0.2, remove_linear_trend=False, dims=None):
    """Mean-zero RW2 with a free initial slope, non-centered (CultureWar rw2_nc_slope)."""
    z = pm.Normal(f"{name}_z_delta", 0.0, 1.0, shape=n - 2)
    slope = slope_scale * pm.Normal(f"{name}_slope_z", 0.0, 1.0)
    rw1 = slope + pt.concatenate([pt.zeros(1), pt.cumsum(sigma * z)])
    f = pt.concatenate([pt.zeros(1), pt.cumsum(rw1)])
    return pm.Deterministic(name, _center(f, n, remove_linear_trend), dims=dims)


def rw2_nc_slope_many(name, groups, n, sigma, *, slope_scale=0.2, remove_linear_trend=False, dims=None):
    """The same prior for `groups` independent curves; sigma has shape (groups,)."""
    z = pm.Normal(f"{name}_z_delta", 0.0, 1.0, shape=(groups, n - 2))
    slope = slope_scale * pm.Normal(f"{name}_slope_z", 0.0, 1.0, shape=(groups, 1))
    rw1 = slope + pt.concatenate([pt.zeros((groups, 1)), pt.cumsum(sigma[:, None] * z, axis=1)], axis=1)
    f = pt.concatenate([pt.zeros((groups, 1)), pt.cumsum(rw1, axis=1)], axis=1)
    return pm.Deterministic(name, _center(f, n, remove_linear_trend, axis=1), dims=dims)
