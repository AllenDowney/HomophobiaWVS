"""Report the real-data fits (model_plan.md section 6, step 2): diagnostics, checks, the sweep, the house effect.

Writes data/models/real_report.json, data/models/real_sweep.csv and figures/model_sweep.png; prints a summary.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, xarray as xr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ivs.models.binary import eta_from
from ivs.models.sweep import split
from ivs.models.cells import YEAR0, COH0, COH1

M = Path("data/models")
FS = np.round(np.arange(0, 1.01, 0.1), 2)


def load(name):
    post = xr.open_dataset(M / f"{name}.nc", engine="h5netcdf")
    cells = pd.read_parquet(M / f"{name}_cells.parquet")
    diag = json.loads((M / f"{name}_diag.json").read_text())
    return post, cells, diag


def st(post, v):
    return post[v].stack(s=("chain", "draw")).transpose("s", ...).values


def ident(post):
    P = st(post, "T")[:, None, :] + st(post, "D")
    if "g" in post:
        g = st(post, "g")
    else:
        k = st(post, "k"); g = -k
        yrs = np.arange(P.shape[2]) + YEAR0
        P = P + k[:, :, None] * (yrs - 1950)[None, None, :] / 10
    return P, g, (st(post, "C") if "C" in post else None)


def ppc(post, cells, diag, rng):
    eta = eta_from(post, cells, diag.get("long_series_idx"))
    p = 1 / (1 + np.exp(-eta))
    nn = np.maximum(np.round(cells.n.values).astype(int), 1)
    sim = rng.binomial(nn[None, :], p) / nn[None, :]
    obs = (cells.y / cells.n).values
    lo, hi = np.percentile(sim, [5, 95], axis=0)
    inside = (obs >= lo) & (obs <= hi)
    # S8-type check: residual (observed minus fitted, logit) on age x time
    lo_ = np.log(np.clip(obs, 1e-3, 1 - 1e-3) / np.clip(1 - obs, 1e-3, 1))
    res = lo_ - eta.mean(0)
    x = (cells.zage * (cells.year - 2000) / 20).values; w = cells.n.values
    X = np.column_stack([np.ones_like(x), x]); W = w[:, None] * X
    beta = np.linalg.solve(X.T @ W, W.T @ res)
    rr = res - X @ beta; s2 = (w * rr ** 2).sum() / (len(x) - 2)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ W)))
    by_band = pd.Series(inside).groupby(cells.band.values).mean().round(3).to_dict()
    return {"ppc_cover90": float(inside.mean()), "ppc_cover90_by_band": by_band,
            "residual_slope_age_x_time": float(beta[1]), "se": float(se[1]), "eta_mean": eta.mean(0)}


def overlap_house(cells_path="data/trajectories.csv"):
    """EVS minus WVS from same-year and one-year-apart surveys of a country, inverse-variance pooled, logits."""
    t = pd.read_csv(cells_path)
    t["lg"] = np.log(t.low / (100 - t.low)); t["se_lg"] = t.low_se / (t.low * (100 - t.low) / 100)
    rows = []
    for c, g in t.groupby("country"):
        e, w = g[g.program == "EVS"], g[g.program == "WVS"]
        for _, a in e.iterrows():
            for _, b in w.iterrows():
                if abs(a.year - b.year) <= 1:
                    rows.append({"country": c, "evs": a.year, "wvs": b.year, "d": a.lg - b.lg, "se": np.hypot(a.se_lg, b.se_lg)})
    r = pd.DataFrame(rows)
    wts = 1 / r.se ** 2
    est = (wts * r.d).sum() / wts.sum()
    # random-effects (DerSimonian-Laird), since the gap varies by country
    q = (wts * (r.d - est) ** 2).sum(); k = len(r)
    tau2 = max(0, (q - (k - 1)) / (wts.sum() - (wts ** 2).sum() / wts.sum()))
    w2 = 1 / (r.se ** 2 + tau2); est2 = (w2 * r.d).sum() / w2.sum(); se2 = np.sqrt(1 / w2.sum())
    return {"pairs": k, "re_estimate": float(est2), "re_lo": float(est2 - 1.645 * se2), "re_hi": float(est2 + 1.645 * se2),
            "tau": float(np.sqrt(tau2)), "pairs_list": r.round(3).to_dict("records")}


def sweep_table(P, g, C, cells, long_series=None, K=None):
    rows = []
    for f in FS:
        s = split(P, g, C, cells, f, K, long_series).groupby("draw")[["period", "cohort"]].mean()
        share = s.cohort / (s.period + s.cohort)
        q = lambda x: np.percentile(x, [5, 50, 95])
        rows.append({"f": f, **dict(zip(("period_lo", "period", "period_hi"), q(s.period))),
                     **dict(zip(("cohort_lo", "cohort", "cohort_hi"), q(s.cohort))),
                     **dict(zip(("cohort_share_lo", "cohort_share", "cohort_share_hi"), q(share)))})
    return pd.DataFrame(rows)


def main():
    rng = np.random.default_rng(0)
    out = {}
    # usage: report_real.py [tag]   e.g. "tdhn25" reads M1_real_t4000_ss0_tdhn25 etc.; no tag reads the first fits
    tag = sys.argv[1] if len(sys.argv) > 1 else ""
    sfx = f"_{tag}" if tag else ""
    names = {"M1": f"M1_real_t4000_ss0{sfx}", "M2": f"M2_real_t4000_ss0{sfx}", "APC": f"APC_real_t4000_ss0{sfx}",
             "APC_noHU99": f"APC_real_t4000_ss0_noHU99{sfx}"}
    etas = {}
    for key, name in names.items():
        if not (M / f"{name}.nc").exists():
            print("missing", name); continue
        post, cells, diag = load(name)
        r = {k: diag[k] for k in ("seconds", "divergences", "max_rhat_key", "min_ess_bulk_key", "max_rhat_eta", "min_ess_bulk_eta")}
        chk = ppc(post, cells, diag, rng); etas[key] = (chk.pop("eta_mean"), cells.survey.values, cells.band.values)
        r.update(chk)
        for v in ("h", "sigma_h", "m_selfadm", "sigma_surv", "sigma_T", "g0", "sigma_g", "k0", "sigma_C"):
            if v in post:
                x = st(post, v); r[v] = [float(np.percentile(x, q)) for q in (5, 50, 95)]
        eps = pd.DataFrame({"survey": sorted(cells.survey.unique())})
        e = st(post, "eps"); eps["eps"] = e.mean(0); eps["eps_lo"] = np.percentile(e, 5, 0); eps["eps_hi"] = np.percentile(e, 95, 0)
        flagged = ["EVS:3481999", "WVS:7521996"]
        r["eps_flagged"] = eps[eps.survey.isin(flagged)].round(3).to_dict("records")
        r["eps_largest"] = eps.reindex(eps.eps.abs().sort_values(ascending=False).index).head(8).round(3).to_dict("records")
        P, g, C = ident(post)
        if key.startswith("APC"):
            ls = diag.get("long_series_idx"); K = st(post, "K") if "K" in post else None
            sw = sweep_table(P, g, C, cells, ls, K); sw.to_csv(M / f"real_sweep_{key}{sfx}.csv", index=False)
            r["sweep"] = sw.round(4).to_dict("records")
            grid = np.arange(COH0, COH1 + 1)
            late, ref = grid >= 1990, (grid >= 1950) & (grid <= 1979)
            con = C[:, late].mean(1) - C[:, ref].mean(1)
            r["cohort_curv_post1990_vs_1950_79"] = [float(np.percentile(con, q)) for q in (5, 50, 95)]
            r["C_curve"] = {int(b): [float(np.percentile(C[:, i], q)) for q in (5, 50, 95)] for i, b in enumerate(grid) if b % 5 == 0}
        out[key] = r
    if "M1" in etas and "M2" in etas:
        out["surface_M1_vs_M2_rmse"] = float(np.sqrt(np.mean((etas["M1"][0] - etas["M2"][0]) ** 2)))
    if "M1" in etas and "APC" in etas:
        out["surface_M1_vs_APC_rmse"] = float(np.sqrt(np.mean((etas["M1"][0] - etas["APC"][0]) ** 2)))
    out["house_overlap_only"] = overlap_house()
    (M / f"real_report{sfx}.json").write_text(json.dumps(out, indent=1, default=float))
    # the headline figure
    if "APC" in out:
        sw = pd.DataFrame(out["APC"]["sweep"])
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        ax.fill_between(sw.f, 100 * sw.cohort_share_lo, 100 * sw.cohort_share_hi, color="#257de0", alpha=0.2, lw=0, label="90% interval")
        ax.plot(sw.f, 100 * sw.cohort_share, color="#257de0", lw=2, marker="o", ms=4, label="generational replacement (cohort) share")
        if "APC_noHU99" in out:
            s2 = pd.DataFrame(out["APC_noHU99"]["sweep"])
            ax.plot(s2.f, 100 * s2.cohort_share, color="#257de0", lw=1, ls="--", label="without Hungary EVS 1999")
        ax.errorbar([0], [41.5], yerr=[[2.5], [2.5]], fmt="s", color="#f47230", ms=6, capsize=4,
                    label="descriptive replacement share, 39-44% (comparable at f = 0 only)")
        ax.set(xlabel="assumed share of the age gap that is aging (f)", ylabel="% of the decline", ylim=(-5, 100),
               title="How much of the decline is generational replacement?")
        ax.legend(frameon=False, fontsize=8, loc="upper right")
        ax.spines[["top", "right"]].set_visible(False); ax.grid(alpha=0.3)
        fig.tight_layout(); fig.savefig(f"figures/model_sweep{sfx}.png", dpi=150)
    for k, v in out.items():
        if isinstance(v, dict) and "divergences" in v:
            print(k, {kk: v[kk] for kk in ("divergences", "max_rhat_key", "min_ess_bulk_key", "max_rhat_eta", "ppc_cover90", "residual_slope_age_x_time", "se")})
            for kk in ("h", "m_selfadm", "sigma_surv", "g0", "k0"):
                if kk in v: print("   ", kk, np.round(v[kk], 3))
            print("    eps flagged", v["eps_flagged"])
            if "sweep" in v:
                print("    sweep (f, cohort share [90%], period, cohort per decade):")
                for s in v["sweep"]:
                    print(f"      f={s['f']:.1f}  {100*s['cohort_share']:5.1f}% [{100*s['cohort_share_lo']:5.1f}, {100*s['cohort_share_hi']:5.1f}]  period {s['period']:.3f}  cohort {s['cohort']:.3f}")
                print("    cohort curvature, post-1990 vs 1950-79:", np.round(v["cohort_curv_post1990_vs_1950_79"], 3))
    for k in ("surface_M1_vs_M2_rmse", "surface_M1_vs_APC_rmse"):
        if k in out: print(k, round(out[k], 4))
    h = out["house_overlap_only"]; print("house, overlap-only:", {k: round(h[k], 3) for k in ("pairs", "re_estimate", "re_lo", "re_hi", "tau")})


if __name__ == "__main__":
    main()
