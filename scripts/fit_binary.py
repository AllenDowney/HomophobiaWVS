"""Fit a binary model to the real cells or a synthetic scenario; save idata and diagnostics.

    python scripts/fit_binary.py --variant M1 --data real
    python scripts/fit_binary.py --variant APC --data S3 --seed 1

idata -> data/models/<name>.nc; diagnostics -> data/models/<name>_diag.json (both gitignored).
Run under systemd-run MemoryMax=6G (CLAUDE.md, model_plan.md section 7).
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")       # no Python headers here; nutpie compiles with numba
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, arviz as az, nutpie
from ivs.models.binary import build
from ivs.models.synthetic import scenario

KEY = ["alpha0", "sigma_alpha", "sigma_T", "mu_dev", "tau_dev", "h", "sigma_h", "m_selfadm", "sigma_surv",
       "g0", "sigma_g", "sigma_B", "k0", "sigma_k", "sigma_C", "sigma_K", "h_post_communist", "m_code_change", "sigma_scale", "sigma_AP"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="M1", choices=["M1", "M2", "APC", "M4", "M5"],
                    help="M4: ordinal, M1 predictor, shared cutpoints; M5: M4 plus a spread per country")
    ap.add_argument("--data", default="real")
    ap.add_argument("--seed", type=int, default=0, help="synthetic-data seed")
    ap.add_argument("--sampler-seed", type=int, default=None, help="sampler seed (default seed + 7)")
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--tune", type=int, default=1500)
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--house-region", action="store_true")
    ap.add_argument("--mode-code", action="store_true")
    ap.add_argument("--neff-div", type=float, default=1.0)
    ap.add_argument("--drop", default="", help="comma-separated surveys or countries to drop")
    ap.add_argument("--tag", default="")
    ap.add_argument("--old-d", action="store_true", help="D centered over the whole grid (before the 2026-12-09 fix)")
    ap.add_argument("--noncentered-g", action="store_true", help="g_c non-centered (before the 2026-12-09 fix)")
    ap.add_argument("--t-param", default="eigen", choices=["eigen", "nc", "centered"], help="coordinates for the global trend T")
    ap.add_argument("--tau-dev-hn", type=float, default=0.25, help="HalfNormal scale for tau_dev (production 0.25)")
    ap.add_argument("--tau-dev-exp", action="store_true", help="sensitivity: tau_dev ~ Exponential(mean 0.5), the first prior")
    ap.add_argument("--normal-shocks", action="store_true", help="sensitivity: normal survey shocks in place of Student-t(4)")
    ap.add_argument("--sigma-T-mean", type=float, default=0.01, help="prior mean of sigma_T (production 0.01)")
    ap.add_argument("--rw2-mult", type=float, default=1.0, help="sensitivity: multiply every RW2 prior scale")
    ap.add_argument("--cells", default="", help="cells variant: data/cells_binary_<this>.parquet (dk, odd)")
    ap.add_argument("--period-by-age", action="store_true", help="test: period curvature by age group (18-39, 40-59, 60+)")
    ap.add_argument("--only-program", default="", choices=["", "WVS", "EVS"], help="robustness: one program's surveys only")
    ap.add_argument("--target-accept", type=float, default=0.95, help="NUTS target acceptance (0.99 for the single-country fits)")
    ap.add_argument("--only-country", default="", help="per-country check: fit this country alone (no pooling)")
    ap.add_argument("--folds", type=int, default=0, help="grouped K-fold CV by survey: number of folds")
    ap.add_argument("--fold", type=int, default=0, help="which fold to hold out (with --folds)")
    a = ap.parse_args()
    ordinal = a.variant in ("M4", "M5")
    base = "M1" if ordinal else a.variant
    c = pd.read_parquet("data/cells_ordinal.parquet" if ordinal else f"data/cells_binary{'_' + a.cells if a.cells else ''}.parquet")
    if a.drop or a.only_program or a.only_country:
        drop = a.drop.split(",") if a.drop else []
        c = c[~c.survey.isin(drop) & ~c.country.isin(drop)].copy()
        if a.only_program:
            c = c[c.program == a.only_program].copy()
        if a.only_country:
            c = c[c.country == a.only_country.replace("_", " ")].copy()     # underscores for spaces (slurm lists split on spaces)
        for col, key in (("ci", "country"), ("si", "survey")):
            c[col] = c[key].map({k: i for i, k in enumerate(sorted(c[key].unique()))})
    truth = None
    if a.data != "real":
        c, truth = scenario(c, a.data, seed=a.seed)
    if a.neff_div != 1:
        for col in ["y", "n"] + [f"y{k}" for k in range(1, 11) if f"y{k}" in c]:
            c[col] /= a.neff_div
    c_full = c.copy()
    held = np.array([], dtype=int)
    if a.folds:
        # folds of surveys, fixed by a seed independent of the data seed; held-out cells keep their predictors
        # (so their survey shocks come from the prior) and lose their counts
        folds = np.random.default_rng(20261211).permutation(int(c.si.max()) + 1) % a.folds
        held = np.flatnonzero(folds == a.fold)
        ho = c.si.isin(held)
        for col in ["y", "n"] + [f"y{k}" for k in range(1, 11) if f"y{k}" in c]:
            c.loc[ho, col] = 0.0
    nC, nS = int(c.ci.max()) + 1, int(c.si.max()) + 1
    sv = c.drop_duplicates("survey")
    span = c.groupby("ci").year.agg(lambda y: y.max() - y.min())      # all cells (dated cells span years)
    cnt = sv.groupby("ci").size()
    long_series = np.array(sorted(span[(span >= 25) & (cnt >= 6)].index)) if base != "M1" and not a.only_country else None
    m = build(c, nC, nS, base, likelihood="ordinal" if ordinal else "binomial", country_scale=(a.variant == "M5"), long_series=long_series, house_region=a.house_region, mode_code=a.mode_code,
              d_ident=not a.old_d, g_centered=not a.noncentered_g, t_param=a.t_param, tau_dev_hn=None if a.tau_dev_exp else a.tau_dev_hn,
              normal_shocks=a.normal_shocks, sigma_T_mean=a.sigma_T_mean, rw2_mult=a.rw2_mult, period_by_age=a.period_by_age, single_country=bool(a.only_country))
    name = (f"{a.variant}_{a.data}" + (f"_s{a.seed}" if a.data != "real" else "") + f"_t{a.tune}"
            + (f"_ss{a.sampler_seed}" if a.sampler_seed is not None else "") + (f"_{a.tag}" if a.tag else "")
            + (f"_cv{a.fold}of{a.folds}" if a.folds else ""))
    t0 = time.time()
    from ivs.models.binary import STORE
    store = [v for v in STORE if v in m.named_vars]
    cm = nutpie.compile_pymc_model(m, backend="numba", var_names=store)   # store only these (memory)
    idata = nutpie.sample(cm, draws=a.draws, tune=a.tune, chains=a.chains, seed=(a.seed + 7 if a.sampler_seed is None else a.sampler_seed), progress_bar=False,
                          target_accept=a.target_accept, save_warmup=False)   # warmup draws kept in memory OOM-killed tune 16000 under 6G
    secs = time.time() - t0
    out = Path("data/models"); out.mkdir(parents=True, exist_ok=True)
    c_full.to_parquet(out / f"{name}_cells.parquet")      # with the held-out counts, for scoring
    names = [k for k in KEY if k in idata.posterior]
    summ = az.summary(idata, var_names=names)
    big = az.summary(idata, var_names=[v for v in ("T", "D", "g", "k", "C") if v in store])
    diag = {"name": name, "variant": a.variant, "data": a.data, "seed": a.seed, "draws": a.draws, "tune": a.tune,
            "chains": a.chains, "seconds": round(secs), "divergences": int(idata.sample_stats.diverging.sum()),
            "max_rhat_key": float(summ.r_hat.max()), "min_ess_bulk_key": float(summ.ess_bulk.min()),
            "max_rhat_eta": float(big.r_hat.max()), "min_ess_bulk_eta": float(big.ess_bulk.min()),   # over T, D, g, k, C
            "long_series_idx": None if long_series is None else [int(x) for x in long_series],
            "long_series": None if long_series is None else len(long_series), "d_ident": not a.old_d, "g_centered": not a.noncentered_g, "t_param": a.t_param, "tau_dev_hn": None if a.tau_dev_exp else a.tau_dev_hn, "normal_shocks": a.normal_shocks, "sigma_T_mean": a.sigma_T_mean, "rw2_mult": a.rw2_mult, "only_program": a.only_program, "only_country": a.only_country, "target_accept": a.target_accept, "period_by_age": a.period_by_age, "cells": a.cells,
            "div_frac": int(idata.sample_stats.diverging.sum()) / (a.draws * a.chains),
            "key": summ[["mean", "sd", "r_hat", "ess_bulk"]].round(4).to_dict("index"), "truth": {k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in (truth or {}).items()}}
    (out / f"{name}_diag.json").write_text(json.dumps(diag, indent=1))
    # Storage: only what the checks and reports need, thinned to about 1,000 draws, float32 (about 50 MB)
    pds = idata.posterior.to_dataset() if hasattr(idata.posterior, "to_dataset") else idata.posterior
    keep = [v for v in pds.data_vars if not v.endswith(("_z", "_z_delta", "_slope_z", "_raw"))]
    thin = max(1, (a.draws * a.chains) // 1000)
    post = pds[keep].isel(draw=slice(None, None, thin)).astype("float32")
    post.to_netcdf(out / f"{name}.nc", engine="h5netcdf")
    # Diagnosis file: every scalar parameter, unthinned, with the divergence flag per draw (a few hundred KB)
    sc = pds[[v for v in pds.data_vars if set(pds[v].dims) == {"chain", "draw"}]].astype("float32")
    ssd = idata.sample_stats.to_dataset() if hasattr(idata.sample_stats, "to_dataset") else idata.sample_stats
    sc["diverging"] = ssd["diverging"]
    sc.to_netcdf(out / f"{name}_scalars.nc", engine="h5netcdf")
    if a.folds:
        # held-out log score per survey: log of the posterior mean of the survey's likelihood (kernel on
        # Kish-effective counts, the same for every model compared)
        from ivs.models.binary import cell_loglik
        ll = cell_loglik(post, c_full, ordinal, long_series)           # (draws, cells)
        ho = c_full.si.isin(held).values
        per = pd.DataFrame(ll[:, ho].T).groupby(c_full.si.values[ho]).sum().values   # (surveys, draws)
        mx = per.max(1, keepdims=True)
        score = (mx[:, 0] + np.log(np.exp(per - mx).mean(1)))
        diag["cv"] = {"fold": a.fold, "folds": a.folds, "held_surveys": [int(x) for x in held],
                      "logscore": float(score.sum()), "per_survey": [float(x) for x in score]}
        (out / f"{name}_diag.json").write_text(json.dumps(diag, indent=1))
    print(json.dumps({k: diag[k] for k in ("name", "seconds", "divergences", "max_rhat_key", "min_ess_bulk_key", "max_rhat_eta", "min_ess_bulk_eta")}))


if __name__ == "__main__":
    main()
