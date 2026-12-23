"""Fit the per-country time model (ivs/models/time.py) to one country, or to a synthetic country.

    python scripts/fit_time.py --country "United States"
    python scripts/fit_time.py --synthetic 4      # a known curve, observed in 4 surveys (or 10)
    python scripts/fit_time.py --country Slovakia --last drop     # without the latest survey (name suffix _droplast)
    python scripts/fit_time.py --country Slovakia --last repeat   # with a made-up second survey a year after the
                                                                  # latest, same program, n and result (_repeatlast)
    python scripts/fit_time.py --country Albania --h-sd 0.34       # wider prior on the program offset (_wide)
    python scripts/fit_time.py --country Japan --mode-prior=-0.10,0.07 --mode-tag exp   # with a mode term
                                                                  # (name suffix _modeexp; planning/mode_note.md)
The --last fits measure how much the curve's end follows one survey (post 1, "The latest surveys").

Writes data/models/time_<Country>.nc (posterior of accept, T, alpha, h, sigma_T, sigma_surv; thinned) and
data/models/time_<Country>_diag.json. Reads data/cells_time.parquet (scripts/make_time_cells.py), or with --cells
the 23 more countries' cells (scripts/make_more_cells.py).
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, arviz as az, nutpie
from ivs.models.time import build_time, grid

KEY = ["alpha", "sigma_T", "h", "sigma_surv"]


def synthetic(k, seed=0):
    """A country with a known curve: the accepting share rises from 15% in 1981 to 70% in 2022, fastest in the
    1990s (log-odds 1-4 share: a logistic step), observed in k surveys of n_eff 1,000, alternating programs,
    with survey shocks of sd 0.1 and the program offset 0.35."""
    rng = np.random.default_rng(seed)
    years = np.linspace(1981, 2022, k).round().astype(int)
    truth = lambda t: np.log(0.85 / 0.15) - (np.log(0.85 / 0.15) - np.log(0.30 / 0.70)) / (1 + np.exp(-(t - 1998) / 5))
    evs = (np.arange(k) % 2).astype(float)
    eta = truth(years) + 0.35 * (evs - 0.5) + rng.normal(0, 0.1, k)
    n = np.full(k, 1000.0)
    y = rng.binomial(1000, 1 / (1 + np.exp(-eta))).astype(float)
    c = pd.DataFrame({"country": f"Synthetic{k}", "year": years, "evs": evs, "n": n, "y": y,
                      "program": np.where(evs == 1, "EVS", "WVS"), "survey": [f"S{i}" for i in range(k)]})
    yrs = np.arange(years.min(), years.max() + 1)
    return c, {"accept": (1 - 1 / (1 + np.exp(-truth(yrs)))).tolist()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", default="")
    ap.add_argument("--synthetic", type=int, default=0)
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--tune", type=int, default=2000)
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--target-accept", type=float, default=0.95)
    ap.add_argument("--sigma-T-mean", type=float, default=0.02)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--last", choices=["drop", "repeat"], default=None)
    ap.add_argument("--mode-prior", default=None, help="MU,SD of the self-administered term m")
    ap.add_argument("--mode-tag", default="")
    ap.add_argument("--h-sd", type=float, default=None, help="SD of the prior on h (default 0.15); name suffix _wide")
    ap.add_argument("--cells", default="data/cells_time.parquet", help="the survey cells; data/cells_time_more.parquet "
                    "for the 23 countries outside the 55 (estimates 0.4.0, scripts/make_more_cells.py)")
    a, _ = ap.parse_known_args()       # the array script passes --tune/--draws/--sampler-seed too
    truth = None
    if a.synthetic:
        c, truth = synthetic(a.synthetic)
        name = f"time_Synthetic{a.synthetic}"
    else:
        allc = pd.read_parquet(a.cells)
        c = allc[allc.country == a.country.replace("_", " ")].reset_index(drop=True)
        assert len(c), f"no surveys for {a.country}"
        name = f"time_{a.country.replace(' ', '_')}"
        if a.last:
            i = c.year.idxmax()
            if a.last == "drop":
                c = c.drop(index=i).reset_index(drop=True)
            else:
                extra = c.loc[[i]].assign(year=c.year[i] + 1, survey=c.survey[i] + "+1")
                c = pd.concat([c, extra], ignore_index=True)
            name += f"_{a.last}last"
    if a.sigma_T_mean != 0.02:                    # sensitivity runs keep their own files
        name += f"_sT{a.sigma_T_mean:g}"
    mp = tuple(float(x) for x in a.mode_prior.split(",")) if a.mode_prior else None
    if mp:
        name += f"_mode{a.mode_tag}"
        KEY.append("m_selfadm")
    if a.h_sd is not None:                         # the estimates' wide-offset refits (estimates_v01.md section 11)
        name += "_wide"
    m = build_time(c, sigma_T_mean=a.sigma_T_mean, m_prior=mp, **({"h_sd": a.h_sd} if a.h_sd is not None else {}))
    t0 = time.time()
    cm = nutpie.compile_pymc_model(m, backend="numba", var_names=KEY + ["T", "accept", "eps"])
    idata = nutpie.sample(cm, draws=a.draws, tune=a.tune, chains=a.chains, seed=a.seed, progress_bar=False,
                          target_accept=a.target_accept, save_warmup=False)
    secs = time.time() - t0
    out = Path("data/models"); out.mkdir(parents=True, exist_ok=True)
    summ = az.summary(idata, var_names=KEY)
    big = az.summary(idata, var_names=["T", "accept"])
    nd = int(idata.sample_stats.diverging.sum())
    diag = {"name": name, "country": a.country or name, "surveys": len(c), "years": [int(c.year.min()), int(c.year.max())],
            "draws": a.draws, "tune": a.tune, "chains": a.chains, "seconds": round(secs), "divergences": nd,
            "div_frac": nd / (a.draws * a.chains), "target_accept": a.target_accept, "sigma_T_mean": a.sigma_T_mean, "h_sd": a.h_sd if a.h_sd is not None else 0.15, "seed": a.seed,
            "max_rhat": float(max(summ.r_hat.max(), big.r_hat.max())), "min_ess_bulk": float(min(summ.ess_bulk.min(), big.ess_bulk.min())),
            "key": summ[["mean", "sd", "r_hat", "ess_bulk"]].round(4).to_dict("index")}
    if truth:
        acc = idata.posterior["accept"].stack(s=("chain", "draw")).values
        lo, hi = np.percentile(acc, [5, 95], axis=1)
        tr = np.array(truth["accept"])
        diag["truth_coverage_90"] = float(((tr >= lo) & (tr <= hi)).mean())
        diag["max_abs_err_points"] = float(100 * np.abs(np.median(acc, axis=1) - tr).max())
    (out / f"{name}_diag.json").write_text(json.dumps(diag, indent=1))
    pds = idata.posterior.to_dataset() if hasattr(idata.posterior, "to_dataset") else idata.posterior
    thin = max(1, (a.draws * a.chains) // 1000)
    post = pds[KEY + ["T", "accept", "eps"]].isel(draw=slice(None, None, thin)).astype("float32")
    post = post.assign_coords(year=("accept_dim_0", grid(c))) if "accept_dim_0" in post.dims else post
    post.to_netcdf(out / f"{name}.nc", engine="h5netcdf")
    c.to_parquet(out / f"{name}_cells.parquet")
    print(json.dumps({k: diag[k] for k in ("name", "seconds", "divergences", "max_rhat", "min_ess_bulk") + (("truth_coverage_90", "max_abs_err_points") if truth else ())}))


if __name__ == "__main__":
    main()
