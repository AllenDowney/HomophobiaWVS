"""Fit the hierarchical time model (ivs/models/time_hier.py) to the 55 countries' survey cells.

    python scripts/fit_time_hier.py --tune 6000 --draws 6000 --target-accept 0.97     # the stored fit (Unity, 35 min)

At the defaults (4000/2000/0.95) sigma_h missed the bar (R-hat 1.011, bulk ESS 342); the stored fit passes
(R-hat 1.003, bulk ESS 1,129, 1 divergence in 24,000 draws).

Reads data/cells_time.parquet (scripts/make_time_cells.py). Writes data/models/time_hier.nc (thinned to about
1,000 draws), time_hier_diag.json and time_hier_cells.parquet (the cells with their ci, ti and si). On Unity
(slurm/time_hier.sh); the review figures (scripts/make_review_figures.py) read it.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd, arviz as az, nutpie
from ivs.models.time_hier import build_time_hier, prepare, KEY, STORE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--tune", type=int, default=4000)
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--target-accept", type=float, default=0.95)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--name", default="time_hier")
    a, _ = ap.parse_known_args()
    c = prepare(pd.read_parquet("data/cells_time.parquet"))
    m = build_time_hier(c)
    t0 = time.time()
    cm = nutpie.compile_pymc_model(m, backend="numba", var_names=STORE)
    idata = nutpie.sample(cm, draws=a.draws, tune=a.tune, chains=a.chains, seed=a.seed, progress_bar=False,
                          target_accept=a.target_accept, save_warmup=False)
    secs = time.time() - t0
    summ = az.summary(idata, var_names=KEY)
    big = az.summary(idata, var_names=["alpha", "T", "D", "eps"])
    nd = int(idata.sample_stats.diverging.sum())
    diag = {"name": a.name, "surveys": len(c), "countries": int(c.ci.max()) + 1, "draws": a.draws, "tune": a.tune,
            "chains": a.chains, "seconds": round(secs), "divergences": nd, "div_frac": nd / (a.draws * a.chains),
            "target_accept": a.target_accept,
            "max_rhat": float(max(summ.r_hat.max(), big.r_hat.max())),
            "min_ess_bulk": float(min(summ.ess_bulk.min(), big.ess_bulk.min())),
            "key": summ[["mean", "sd", "r_hat", "ess_bulk"]].round(4).to_dict("index")}
    out = Path("data/models"); out.mkdir(parents=True, exist_ok=True)
    (out / f"{a.name}_diag.json").write_text(json.dumps(diag, indent=1))
    pds = idata.posterior.to_dataset() if hasattr(idata.posterior, "to_dataset") else idata.posterior
    thin = max(1, (a.draws * a.chains) // 1000)
    pds[STORE].isel(draw=slice(None, None, thin)).astype("float32").to_netcdf(out / f"{a.name}.nc", engine="h5netcdf")
    c.to_parquet(out / f"{a.name}_cells.parquet")
    print(json.dumps({k: diag[k] for k in ("name", "seconds", "divergences", "max_rhat", "min_ess_bulk")}))


if __name__ == "__main__":
    main()
