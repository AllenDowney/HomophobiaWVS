"""Sensitivities of the APC sweep (model_plan.md section 6, step 5; section 7a) and the population-weighted sweep.

Reads the production APC fit and each sensitivity fit from data/models; writes
data/models/sensitivity_report.json and prints a table. Population weights: data/wpp_pop15.csv
(scripts/fetch_wpp.py; planning/population_weights.md).
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from report_real import load, st, ident, M
from ivs.models.sweep import split
from ivs.models.cells import COH0, COH1

BASE = "APC_real_t4000_ss0_tdhn25"
FITS = {   # label: (file name, what changed)
    "production": (BASE, "tau_dev HalfNormal(0.25), Student-t shocks, sigma_T mean 0.01"),
    "tau_dev Exponential(0.5)": ("APC_real_t4000_ss0", "the first prior on tau_dev"),
    "sigma_T mean 0.05": ("APC_real_t4000_ss0_sT05", "prior predictive allowed 3.2-logit departures"),
    "normal shocks": ("APC_real_t4000_ss0_normal", "in place of Student-t(4)"),
    "RW2 scales x0.5": ("APC_real_t4000_ss0_rw2x05", "sigma_T, sigma_dev (mu_dev), sigma_C, sigma_K"),
    "RW2 scales x2": ("APC_real_t4000_ss0_rw2x2", "the same, doubled"),
    "DK counted as 5-10": ("APC_real_t4000_ss0_dk", "DK and no answer in the denominator"),
    "odd-scale surveys included": ("APC_real_t4000_ss0_odd", "issue 4"),
    "Hungary EVS 1999 dropped": ("APC_real_t4000_ss0_noHU99_tdhn25", ""),
    "India dropped": ("APC_real_t4000_ss0_noIndia", ""),
    "n_eff / 2": ("APC_real_t4000_ss0_neff2", "design effect doubled"),
    "n_eff / 3": ("APC_real_t4000_ss0_neff3", "design effect tripled"),
    "mode-code covariate": ("APC_real_t4000_ss0_modecode", "a step where the recorded mode changes"),
}
FSW = (0.0, 0.5, 1.0)


def per_country(post, cells, diag, f):
    P, g, C = ident(post)
    ls = diag.get("long_series_idx"); K = st(post, "K") if "K" in post else None
    return split(P, g, C, cells, f, K, ls)


def summarize(s, weights=None):
    """Per-draw pooled period and cohort rates and the cohort share; weights by ci (None: equal)."""
    if weights is None:
        m = s.groupby("draw")[["period", "cohort"]].mean()
    else:
        s = s.assign(w=s.ci.map(weights))
        m = s.groupby("draw").apply(lambda d: pd.Series({"period": np.average(d.period, weights=d.w),
                                                         "cohort": np.average(d.cohort, weights=d.w)}), include_groups=False)
    share = m.cohort / (m.period + m.cohort)
    q = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]
    return {"cohort_share": q(share), "period": q(m.period), "cohort": q(m.cohort), "total": q(m.period + m.cohort)}


def pop_weights(cells):
    """Mean adult population (15+) over each country's survey span."""
    w = pd.read_csv("data/wpp_pop15.csv")
    sp = cells.drop_duplicates("survey").groupby(["ci", "country"]).year.agg(["min", "max"]).reset_index()
    out = {}
    for _, r in sp.iterrows():
        x = w[(w.country == r.country) & w.year.between(r["min"], r["max"])].pop15
        out[int(r.ci)] = float(x.mean())
    return out


def main():
    res = {}
    for label, (name, note) in FITS.items():
        if not (M / f"{name}.nc").exists():
            print("missing", label, name); continue
        post, cells, diag = load(name)
        r = {"name": name, "note": note, "divergences": diag["divergences"], "div_frac": diag["divergences"] / (diag["draws"] * diag["chains"]),
             "max_rhat": max(diag["max_rhat_key"], diag["max_rhat_eta"]), "min_ess": min(diag["min_ess_bulk_key"], diag["min_ess_bulk_eta"])}
        r["passes"] = round(r["max_rhat"], 3) <= 1.01 and r["min_ess"] >= 400 and r["div_frac"] < 0.005
        splits = {f: per_country(post, cells, diag, f) for f in FSW}
        r["equal"] = {str(f): summarize(s) for f, s in splits.items()}
        if label in ("production", "India dropped"):
            wts = pop_weights(cells)
            r["population"] = {str(f): summarize(s, wts) for f, s in splits.items()}
            tot = sum(wts.values())
            r["largest_weights"] = {cells[cells.ci == k].country.iloc[0]: round(v / tot, 3)
                                    for k, v in sorted(wts.items(), key=lambda kv: -kv[1])[:5]}
        for v in ("h", "g0", "m_selfadm", "sigma_surv"):
            if v in post:
                r[v] = [float(np.percentile(st(post, v), q)) for q in (5, 50, 95)]
        if "C" in post:
            grid = np.arange(COH0, COH1 + 1); C = st(post, "C")
            con = C[:, grid >= 1990].mean(1) - C[:, (grid >= 1950) & (grid <= 1979)].mean(1)
            r["cohort_curv_post1990"] = [float(np.percentile(con, q)) for q in (5, 50, 95)]
        res[label] = r
    (M / "sensitivity_report.json").write_text(json.dumps(res, indent=1))
    pct = lambda x: f"{100 * x[1]:5.1f} [{100 * x[0]:5.1f}, {100 * x[2]:5.1f}]"
    print(f"{'fit':30s} {'pass':5s} {'div%':>6s} {'rhat':>6s} {'ess':>5s}   share f=0            f=0.5                f=1                  total/dec  h      curv1990")
    for label, r in res.items():
        e = r["equal"]
        print(f"{label:30s} {str(r['passes']):5s} {100 * r['div_frac']:6.2f} {r['max_rhat']:6.3f} {r['min_ess']:5.0f}   "
              f"{pct(e['0.0']['cohort_share'])}  {pct(e['0.5']['cohort_share'])}  {pct(e['1.0']['cohort_share'])}  "
              f"{e['0.0']['total'][1]:+.3f}    {r.get('h', [0, np.nan])[1]:.2f}  {r.get('cohort_curv_post1990', [0, np.nan])[1]:+.2f}")
        if "population" in r:
            p = r["population"]
            print(f"{'  population-weighted':30s} {'':5s} {'':6s} {'':6s} {'':5s}   {pct(p['0.0']['cohort_share'])}  {pct(p['0.5']['cohort_share'])}  "
                  f"{pct(p['1.0']['cohort_share'])}  {p['0.0']['total'][1]:+.3f}   largest weights {r['largest_weights']}")


if __name__ == "__main__":
    main()
