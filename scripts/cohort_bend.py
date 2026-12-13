"""Diagnosis of the young-cohort bend in the S2 fit on dated cells (planning/cohort_bend.md).

Prints, for the production-setting synthetic fits and their S020 counterparts:
1. how the dated cells place cohorts: recorded cohort minus (year - age), by birth period;
2. the simulated data's own departure from the truth at young cohorts: binomial noise (eta_true includes the
   survey shocks) and, separately, the shocks' weighted mean by cohort;
3. the same departure over 300 regenerated seeds (no fits), dated and S020 cells: is seed 0 unusual?
4. the RW2 scale of C and K, and K's young-cohort contrast;
5. the support checks at all five f, recomputed with the fit's C replaced by the truth (zero), and by the fit's
   C debiased (its draws minus their posterior mean, which keeps C's spread): how much of each failure the bend
   explains (review finding 2).
    python scripts/cohort_bend.py
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import check_support as cs
import ivs.drift as dr
from ivs.models.sweep import split
from ivs.models.synthetic import scenario

GRID = np.arange(1900, 2006)
YOUNG, MID = GRID >= 1995, (GRID >= 1975) & (GRID < 1985)
FITS = ["APC_S2_s0_t4000_ss0_dated", "APC_S2_s0_t4000_ss0", "APC_S7_s0_t4000_ss0_dated", "APC_S7_s0_t4000_ss0"]


def placement(c):
    c = c.assign(d=c.cohort - (c.year - c.age), bd=(np.clip(c.cohort, 1900, 2004) // 5 * 5).astype(int))
    return c[c.bd >= 1960].groupby("bd").apply(lambda g: pd.Series({"cells": len(g), "n": g.n.sum(), "d": np.average(g.d, weights=g.n)}))


def data_departure(c):
    p = np.clip(c.y / c.n, 1e-3, 1 - 1e-3)
    c = c.assign(noise=np.log(p / (1 - p)) - c.eta_true, bd=(np.clip(c.cohort, 1900, 2004) // 5 * 5).astype(int))
    return c[c.bd >= 1960].groupby("bd").apply(lambda g: pd.Series({"noise": np.average(g.noise, weights=g.n), "eps": np.average(g.eps_true, weights=g.n)}))


def young_shift(c, young_from=1990):
    """One-step logit shift of the simulated data from the truth, cohorts young_from+ minus 1975-84 (score / information)."""
    p = 1 / (1 + np.exp(-c.eta_true.values)); y, n, b = c.y.values, c.n.values, c.cohort.values
    sh = lambda m: (y[m] - n[m] * p[m]).sum() / (n[m] * p[m] * (1 - p[m])).sum()
    return sh(b >= young_from) - sh((b >= 1975) & (b < 1985))


def with_c(post, cells, diag, Cuse, wpp, s003):
    truth = cs.truth_full(cells, diag); sc = diag["data"]
    st = lambda v: dr._st(post, v)
    P, g, K, ls = st("T")[:, None, :] + st("D"), st("g"), st("K"), diag["long_series_idx"]
    out = {}
    for f in dr.FS:
        s = split(P, g, Cuse, cells, f, K, ls)
        per = -s.pivot(index="draw", columns="ci", values="period"); coh = -s.pivot(index="draw", columns="ci", values="cohort")
        cis = per.columns.values
        ts = cs.truth_split(cells, truth, sc, f)
        tp = np.array([ts[c][0] for c in cis]); tc = np.array([ts[c][1] for c in cis])
        sd, st_ = [], []
        for j in range(len(cis)):
            if dr._share_cols(per.values[:, j], coh.values[:, j])["share_published"]:
                sd.append(coh.values[:, j] / (per.values[:, j] + coh.values[:, j])); st_.append(tc[j] / (tp[j] + tc[j]))
        mp, mc, ms = cs.metrics(per.values, tp), cs.metrics(coh.values, tc), cs.metrics(np.column_stack(sd), np.array(st_))
        out[f"split f={f}"] = f"period cov {mp['coverage']:.3f} slope {None if mp['slope'] is None else round(mp['slope'], 3)}; cohort cov {mc['coverage']:.3f}; shares n={len(sd)} cov {ms['coverage']:.3f}"
    a = dr.arrays(post, cells, diag); a["C"] = Cuse
    fit = dr.country_drift(a, wpp, s003, horizons=(20,))
    for f in dr.FS:
        tru = cs.truth_drift(a, truth, sc, wpp, s003, f, horizons=(20,))
        D = np.column_stack([fit[(c, f, 20)][1] for c in range(a["nC"])]); T = np.array([tru[(c, 20)] for c in range(a["nC"])])
        m = cs.metrics(D, T)
        out[f"drift f={f}"] = f"H=20 cov {m['coverage']:.3f} rmse {m['rmse']:.3f} mean error {float(np.median(D, 0).mean() - T.mean()):+.3f}"
    return out


def main():
    pd.set_option("display.width", 200)
    k = dr.keys(); s003 = k.S003.to_dict(); wpp = dr._wpp()
    for nm in FITS:
        post, cells, diag = dr.load(nm)
        st = lambda v: dr._st(post, v)
        C = st("C"); con = C[:, YOUNG].mean(1) - C[:, MID].mean(1)
        K = st("K"); kc = (K[:, :, YOUNG].mean(2) - K[:, :, MID].mean(2)).mean(1)
        print(f"\n=== {nm}")
        print("1. placement (recorded cohort minus year - age):"); print(placement(cells).round(3).T.to_string())
        print("2. simulated data minus truth, logit:"); print(data_departure(cells).round(3).T.to_string())
        print(f"4. C contrast (1995-2005 minus 1975-84): {np.median(con):.3f} [{np.percentile(con, 5):.3f}, {np.percentile(con, 95):.3f}]; "
              f"sigma_C {np.median(st('sigma_C')):.4f}; sigma_K {np.median(st('sigma_K')):.4f}; K contrast (mean over long series) {np.median(kc):.3f}")
        if "S2" in nm or "dated" in nm:
            for label, Cuse in (("fit's C", C), ("C = truth (0)", np.zeros_like(C)), ("C debiased", C - C.mean(0))):
                print(f"5. {label}:")
                for k_, v in with_c(post, cells, diag, Cuse, wpp, s003).items():
                    print(f"     {k_}: {v}")
    print("\n3. young-cohort data shift over 300 seeds (S2; no fits):")
    for label, f in (("dated", "data/cells_binary_dated.parquet"), ("S020", "data/cells_binary.parquet")):
        base = pd.read_parquet(f)
        sims = [scenario(base, "S2", s)[0] for s in range(300)]
        for yf in (1990, 1995):
            v = np.array([young_shift(c, yf) for c in sims])
            print(f"   {label}, cohorts {yf}+: seed 0 {v[0]:+.3f}; mean {v.mean():+.3f}, SD {v.std():.3f}; seeds with |shift| >= seed 0's: {np.mean(np.abs(v) >= abs(v[0])):.3f}")


if __name__ == "__main__":
    main()
