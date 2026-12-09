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


def rw2_deviations(name, groups, n, sigma, span_weights, *, slope_scale=0.05, dims=None):
    """Country deviations from a shared trend, identified (written here, 2026-12-09).

    Raw curves are the RW2 prior of rw2_nc_slope_many. Two constraints remove directions the data
    can't see, without changing the family of fitted surfaces:
    - the mean across groups is subtracted at every t, so the shared trend T carries the common
      curve (synthetic check S2: divergences sat where T's scale was large, the T-vs-mean-of-D ridge);
    - each group's mean over its own observed span (span_weights, rows summing to 1) is subtracted,
      so the group's level is in alpha_c, not in unobserved years.
    """
    z = pm.Normal(f"{name}_z_delta", 0.0, 1.0, shape=(groups, n - 2))
    slope = slope_scale * pm.Normal(f"{name}_slope_z", 0.0, 1.0, shape=(groups, 1))
    rw1 = slope + pt.concatenate([pt.zeros((groups, 1)), pt.cumsum(sigma[:, None] * z, axis=1)], axis=1)
    f = pt.concatenate([pt.zeros((groups, 1)), pt.cumsum(rw1, axis=1)], axis=1)
    f = f - pt.mean(f, axis=0, keepdims=True)
    W = pt.as_tensor(np.asarray(span_weights, dtype="float64"))
    f = f - pt.sum(W * f, axis=1, keepdims=True)
    return pm.Deterministic(name, f, dims=dims)


def rw2_centered(name, n, sigma, *, slope_scale=0.2, remove_linear_trend=False, dims=None):
    """Centered RW2 with a free initial slope: CultureWar rw2_double_cumsum(use_init_priors=True,
    non_centered=False). For a curve the likelihood informs strongly (the global trend T: synthetic
    check S2's remaining divergences sat at large sigma_T, the non-centered funnel's other side)."""
    delta = pm.Normal(f"{name}_delta2", mu=0.0, sigma=sigma, shape=n - 2)
    v0 = pm.Normal(f"{name}_slope_init", mu=0.0, sigma=slope_scale)
    rw1 = v0 + pt.concatenate([pt.zeros(1), pt.cumsum(delta)])
    f = pt.concatenate([pt.zeros(1), pt.cumsum(rw1)])
    return pm.Deterministic(name, _center(f, n, remove_linear_trend), dims=dims)


def rw2_trend_basis(n):
    """Eigenbasis of the mean-centered RW2 prior with the linear ramp split out.
    Copied unchanged from CultureWar 408bb44 notebooks/model_blocks/rw2.py (Task 178)."""
    L = np.zeros((n, n - 2))
    for k in range(2, n):
        L[k, : k - 1] = np.arange(k - 1, 0, -1)
    P = np.eye(n) - 1 / n
    lam, U = np.linalg.eigh(P @ L @ L.T @ P)
    keep = lam > 1e-9 * lam.max()
    M = U[:, keep] * np.sqrt(lam[keep])
    r = P @ np.arange(n, dtype=float)
    a = M.T @ r / (r @ r)
    M_perp = M - np.outer(r, a)
    return M_perp, r, a


def rw2_eigen_trend(name, n, sigma, *, slope_scale=0.2, dims=None):
    """Same prior as rw2_double_cumsum(use_init_priors=True, non_centered=True), other coordinates.
    Copied unchanged from CultureWar 408bb44 (rw2_eigen_trend)."""
    M_perp, r, a = rw2_trend_basis(n)
    w = pm.Normal(f"{name}_w", 0.0, 1.0, shape=n - 2)
    beta = pm.Flat(f"{name}_trend")
    v0 = pm.Deterministic(f"{name}_slope_init", beta - sigma * pt.dot(a, w))
    pm.Potential(f"{name}_slope_init_prior", pm.logp(pm.Normal.dist(0.0, slope_scale), v0))
    return pm.Deterministic(name, sigma * pt.dot(M_perp, w) + beta * r, dims=dims)
