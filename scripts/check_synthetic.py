"""Evaluate the synthetic fits against their truths and the plan's pass criteria (model_plan.md section 6, step 1).

Reads data/models/<name>.nc, <name>_cells.parquet and <name>_diag.json; writes
data/models/synthetic_checks.json and prints a table.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, arviz as az
from ivs.models.cells import YEAR0, COH0, COH1
from ivs.models.sweep import split, truth_sweep

M = Path("data/models")


def load(name):
    import xarray as xr
    post = xr.open_dataset(M / f"{name}.nc", engine="h5netcdf")
    cells = pd.read_parquet(M / f"{name}_cells.parquet")
    diag = json.loads((M / f"{name}_diag.json").read_text())
    return post, cells, diag


def draws(post, v, thin=1):
    return post[v].stack(s=("chain", "draw")).transpose("s", ...).values[::thin]


def ident(post, cells):
    """P (draws, C, NT) and g (draws, C) in the convention 'cohort has no linear part', for any variant."""
    P = draws(post, "T")[:, None, :] + draws(post, "D")
    if "g" in post:
        g = draws(post, "g")
    else:                                            # M2: cohort slope k per decade of birth -> gradient -k
        k = draws(post, "k")
        g = -k
        yrs = np.arange(P.shape[2]) + YEAR0
        P = P + k[:, :, None] * (yrs - 1950)[None, None, :] / 10
    C = draws(post, "C") if "C" in post else None
    return P, g, C


def true_period(cells, truth, years):
    ps, pc = np.asarray(truth["period_slope"]), np.asarray(truth["period_curv"])
    k = np.asarray(truth.get("cohort_slope", np.zeros(len(ps))))
    u = years - 2000
    return ps[:, None] * u[None, :] + pc[:, None] * u[None, :] ** 2 + k[:, None] * (years[None, :] - 1950) / 10


def cell_check(post, cells, long_series=None):
    from ivs.models.binary import eta_from
    eta = eta_from(post, cells, long_series)
    lo, hi = np.percentile(eta, [5, 95], axis=0)
    return {"eta_rmse": float(np.sqrt(np.mean((eta.mean(0) - cells.eta_true.values) ** 2))),
            "eta_cover90": float(np.mean((cells.eta_true.values >= lo) & (cells.eta_true.values <= hi)))}


def trend_check(P, cells, truth):
    yrs = np.arange(P.shape[2]) + YEAR0
    tp = true_period(cells, truth, yrs)
    errs, cov, errs_m, cov_m = [], [], [], []
    for ci, g in cells.drop_duplicates("survey").groupby("ci"):
        ys = np.sort(g.year.unique()); i = ys - YEAR0
        fit = P[:, ci, i] - P[:, ci, i[:1]]
        tru = tp[ci, i] - tp[ci, i[0]]
        lo, hi = np.percentile(fit, [5, 95], axis=0)
        errs += list(fit.mean(0)[1:] - tru[1:]); cov += list(((tru >= lo) & (tru <= hi))[1:])
        # anchored on the country's mean over its survey years, so one survey doesn't set the reference
        fm = P[:, ci, i] - P[:, ci, i].mean(1, keepdims=True); tm = tp[ci, i] - tp[ci, i].mean()
        lo2, hi2 = np.percentile(fm, [5, 95], axis=0)
        errs2 = list(fm.mean(0) - tm); cov2 = list((tm >= lo2) & (tm <= hi2))
        errs_m.extend(errs2); cov_m.extend(cov2)
    return {"trend_rmse": float(np.sqrt(np.mean(np.square(errs)))), "trend_cover90": float(np.mean(cov)),
            "trend_rmse_meananchor": float(np.sqrt(np.mean(np.square(errs_m)))), "trend_cover90_meananchor": float(np.mean(cov_m))}


def sweep_check(P, g, C, cells, truth, f):
    s = split(P, g, C, cells, f).groupby("draw")[["period", "cohort"]].mean()
    share = s.cohort / (s.period + s.cohort)
    t = truth_sweep(cells, truth, fs=(f,)).iloc[0]
    lo, hi = np.percentile(share, [5, 95])
    return {"f": f, "cohort_share_est": float(share.median()), "cohort_share_lo": float(lo), "cohort_share_hi": float(hi),
            "cohort_share_true": float(t.cohort_share), "abs_error_points": float(100 * abs(share.median() - t.cohort_share))}


def main():
    res = {}
    names = sorted(p.stem for p in M.glob(sys.argv[1] if len(sys.argv) > 1 else "*_S*_s0_*.nc") if not p.stem.endswith("_scalars"))
    for name in names:
        post, cells, diag = load(name)
        truth = diag["truth"]
        r = {"diag": {k: diag[k] for k in ("seconds", "divergences", "max_rhat_key", "min_ess_bulk_key", "max_rhat_eta", "min_ess_bulk_eta")}}
        r.update(cell_check(post, cells, diag.get("long_series_idx")))
        P, g, C = ident(post, cells)
        r.update(trend_check(P, cells, truth))
        if truth.get("aging_frac") is not None and diag["data"] in ("S1", "S2", "S7"):
            r["sweep_true_f"] = sweep_check(P, g, C, cells, truth, truth["aging_frac"])
            r["sweep_all"] = [sweep_check(P, g, C, cells, truth, f) for f in (0, 0.5, 1)]
        if diag["data"] == "S3" and C is not None:
            grid = np.arange(COH0, COH1 + 1)
            dep = -0.4 * np.clip((grid - 1985) / 10, 0, 1)
            k = grid - grid.mean(); k = k / np.sqrt((k ** 2).sum())
            dep0 = dep - dep.mean(); dep_c = dep0 - (dep0 @ k) * k     # what a linear-free curve can show
            late, ref = (grid >= 1990), (grid >= 1950) & (grid <= 1979)
            est = C[:, late].mean(1) - C[:, ref].mean(1)
            tru = dep_c[late].mean() - dep_c[ref].mean()
            lo, hi = np.percentile(C, [5, 95], axis=0)
            post85 = grid > 1985
            r["S3"] = {"contrast_est": float(np.median(est)), "contrast_lo": float(np.percentile(est, 5)), "contrast_hi": float(np.percentile(est, 95)),
                       "contrast_true": float(tru), "recovered_frac": float(np.median(est) / tru),
                       "cover_post1985": float(np.mean((dep_c[post85] >= lo[post85]) & (dep_c[post85] <= hi[post85])))}
        if diag["data"] == "S4":
            r["S4"] = {v: {"est": float(draws(post, v).mean()), "lo": float(np.percentile(draws(post, v), 5)), "hi": float(np.percentile(draws(post, v), 95))}
                       for v in ("h", "h_post_communist", "m_selfadm") if v in post}
            r["S4"]["truth"] = {"h": 0.3, "h_post_communist": 0.3, "m_selfadm": -0.2}
        if diag["data"] == "S5":
            si = int(cells[cells.survey == truth["shifted_survey"]].si.iloc[0])
            e = draws(post, "eps")[:, si]
            r["S5"] = {"eps_est": float(e.mean()), "eps_lo": float(np.percentile(e, 5)), "eps_hi": float(np.percentile(e, 95)),
                       "eps_true": float(1.0 + cells[cells.si == si].eps_true.iloc[0])}
            ci = int(cells[cells.si == si].ci.iloc[0]); yr = int(cells[cells.si == si].year.iloc[0])
            ys = np.sort(cells[cells.ci == ci].year.unique()); nb = [y for y in ys if y != yr]
            yrs = np.arange(P.shape[2]) + YEAR0; tp = true_period(cells, truth, yrs)
            fit = P[:, ci, :].mean(0); i = np.array(nb) - YEAR0
            r["S5"]["neighbour_trend_err"] = float(np.max(np.abs((fit[i] - fit[i[0]]) - (tp[ci, i] - tp[ci, i[0]]))))
        if diag["data"] == "S8":
            from ivs.models.binary import eta_from
            eta = eta_from(post, cells, diag.get("long_series_idx")).mean(0)
            obs = np.log(np.clip(cells.y / cells.n, 1e-3, 1 - 1e-3) / np.clip(1 - cells.y / cells.n, 1e-3, 1))
            x = (cells.zage * (cells.year - 2000) / 20).values; w = cells.n.values
            res_ = obs - eta
            X = np.column_stack([np.ones_like(x), x]); W = np.diag(w)
            beta = np.linalg.solve(X.T @ W @ X, X.T @ W @ res_)
            rr = res_ - X @ beta; s2 = (w * rr ** 2).sum() / (len(x) - 2)
            se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ W @ X)))
            r["S8"] = {"residual_slope_on_age_x_time": float(beta[1]), "se": float(se[1]), "truth": -0.15}
        if diag["data"] == "S9" and C is not None:
            grid = np.arange(COH0, COH1 + 1)
            step = (grid >= 1960) & (grid < 1970); nbh = ((grid >= 1945) & (grid < 1960)) | ((grid >= 1970) & (grid < 1985))
            est = C[:, step].mean(1) - C[:, nbh].mean(1)
            r["S9"] = {"global_C_step_contrast": float(np.median(est)), "lo": float(np.percentile(est, 5)), "hi": float(np.percentile(est, 95)),
                       "truth": "0.5 in 5 countries only (about 0.045 if spread over 55)", "countries": truth["step_countries"]}
        res[name] = r
    (M / "synthetic_checks.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(k, json.dumps({kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != "sweep_all"}))


if __name__ == "__main__":
    main()
