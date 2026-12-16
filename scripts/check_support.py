"""The support checks for per-country and regional who-changed and drift (planning/estimates_v01.md section 5, as
section 9 revises it: findings 5, 7 and 8).

On synthetic fits whose truths are regenerated from their seeds (ivs/models/synthetic.py is deterministic):
1. per-country split recovery: S1, S2, S7 at all five f; criteria: coverage of the 90% intervals >= 85% (the
   binomial SE reported), calibration slope (truth on posterior median, across countries) in [0.8, 1.2], RMSE
   < 0.1 logits per decade; shares where the publication rule shows them, coverage >= 85%;
   S9 (step in 5 countries): the step countries' MAE <= the other countries' 90th percentile of absolute error,
   for both parts at every f, with the truth computed including the step, in its identified form (the step's
   within-country linear part joins the gradient; cohort_bend.md, review finding 1), the raw form reported;
2. per-country age gradient g_c: S1, S2, S7: coverage >= 85%, slope in [0.8, 1.2], RMSE < 0.05;
3. drift recovery: S2, S3, S7, against the identified truth, at every f (finding 8: all five f; section 5's
   body says f = 0, and section 9 wins): coverage >= 85%, slope in [0.8, 1.2], RMSE < 1 point, at H = 20;
4. regional averages (finding 7) of the split (S1, S2, S7) and the drift (S2, S3, S7): the same criteria,
   over all region x f x part rows of the scenarios together (split), and region x scenario x f rows at
   H = 20 (drift; regions average the countries with base years 2017 and later, as the published rows do).
A calibration slope is NA only where the truth is constant across units (S2's period part at f = 0, for
instance); elsewhere it is held to the bar, with the truth's SD reported beside it.
S3's drift truth is the identified one (truth_drift, identified=True); the raw truth is reported beside it.

Writes data/models/support_checks.json (read by ivs.drift.support()) and prints a summary.
    python scripts/check_support.py
With --groups: only G1-G3 and GW of planning/period_cohort.md sections 4.2-4.3 (group components on S1, S2, S3, S7
and S9n at f = 0, 0.5 and 1; group within-cohort change from the rows scripts/check_trajectories.py saves), written
to data/models/group_checks.json.
    python scripts/check_support.py --groups
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from ivs import drift as dr
from ivs.models.synthetic import _base
from ivs.models.sweep import AGES as SWEEP_AGES, country_spans

M = Path("data/models")
# production settings (tau_dev ~ HalfNormal(0.25), dated cells), run 2026-12-13 for these checks
NEW = {"S2": "APC_S2_s0_t4000_ss0_dated", "S7": "APC_S7_s0_t4000_ss0_dated", "S9n": "APC_S9n_s0_t4000_ss0_dated"}
# the 2026-12-09 fits: tau_dev ~ Exponential(mean 0.5), S020 cells, 4,000 draws
OLD = {"S1": "APC_S1_s0_t4000_ss0", "S3": "APC_S3_s0_t4000_ss0", "S9": "APC_S9_s0_t4000_ss0",
       "S2": "APC_S2_s0_t4000_ss0", "S7": "APC_S7_s0_t4000_ss0"}
SPLIT = [("S1", OLD["S1"]), ("S2", NEW["S2"]), ("S7", NEW["S7"])]
STEP = [("S9n", NEW["S9n"]), ("S9", OLD["S9"])]           # S9n decides; S9 (old, step mostly in long series) reported
DRIFT = [("S2", NEW["S2"]), ("S3", OLD["S3"]), ("S7", NEW["S7"])]
COMPARE = [("S2", OLD["S2"]), ("S7", OLD["S7"])]          # the old-settings fits, for the settings comparison only
COVER, SLOPE, RMSE_SPLIT, RMSE_G, RMSE_DRIFT = 0.85, (0.8, 1.2), 0.1, 0.05, 1.0


# ---- truths -------------------------------------------------------------------------------------------

def truth_full(cells, diag):
    """The truth dict with alpha regenerated from the seed (scenario() doesn't store it)."""
    t = dict(diag["truth"])
    rng = np.random.default_rng(diag["seed"])
    alpha, _, _, _, _ = _base(cells, rng)
    g = rng.normal(0.25, 0.08, len(alpha))                  # the next draw in scenario()
    assert np.allclose(g, t["g"]), "the seed does not reproduce the truth"
    t["alpha"] = alpha
    return t


def cohort_extra(truth, name, ci, b):
    """The truth's cohort curvature at birth years b (array): S3's departure, S9's step."""
    b = np.asarray(b, dtype=float)
    out = np.zeros_like(b)
    if name == "S3":
        out = out + np.where(b > 1985, -0.4 * np.clip((b - 1985) / 10, 0, 1), 0.0)
    if name in ("S9", "S9n") and ci in truth["step_countries"]:
        out = out + np.where((b >= 1960) & (b < 1970), 0.5, 0.0)
    return out


def step_slope(cells, truth, name, ci):
    """The within-country linear part of S9's step: its n-weighted regression on the cells' cohort, per decade of
    birth. In a country without K_c it can't be told from g_c and the period (cohort_bend.md, review finding 1).
    S3's post-1985 departure is treated the same way (period_cohort.md section 4.2, G1), in every country."""
    if name == "S3":
        pass
    elif name not in ("S9", "S9n") or ci not in truth["step_countries"]:
        return 0.0
    c = cells[cells.ci == ci]
    x, w = c.cohort.values / 10, c.n.values
    y = cohort_extra(truth, name, ci, c.cohort.values)
    xm, ym = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.sum(w * (x - xm) * (y - ym)) / np.sum(w * (x - xm) ** 2))


def truth_split(cells, truth, name, f, identified=False):
    """Per country: (period, cohort) per decade, accepting side, at aging fraction f, in the fit's identification
    (cohort has no linear part), with the truth's cohort curvature (S3, S9) in the cohort part (finding 8).
    identified=True (S9): the step's within-country linear part s joins the gradient, as truth_drift does for S3,
    so f splits it: period gains f s per decade and cohort loses it (on the 1-4 side); the total is unchanged."""
    C = int(cells.ci.max()) + 1
    g = np.asarray(truth.get("g", np.zeros(C))); ps = np.asarray(truth["period_slope"]); pc = np.asarray(truth["period_curv"])
    k = np.asarray(truth.get("cohort_slope", np.zeros(C)))
    rows = {}
    for ci, (t0, t1) in country_spans(cells).iterrows():
        dt = t1 - t0
        if dt < 5:
            continue
        u0, u1 = t0 - 2000, t1 - 2000
        dP = ps[ci] * (u1 - u0) + pc[ci] * (u1 ** 2 - u0 ** 2) + k[ci] * dt / 10
        gi = (truth["aging_frac"] or 0) * g[ci] - k[ci]
        cb = cohort_extra(truth, name, ci, t1 - SWEEP_AGES).mean() - cohort_extra(truth, name, ci, t0 - SWEEP_AGES).mean()
        per = 10 * (dP + (1 - f) * gi * dt / 10) / dt
        coh = 10 * (-(1 - f) * gi * dt / 10 + cb) / dt
        if identified:
            sl = step_slope(cells, truth, name, ci)
            per, coh = per + f * sl, coh - f * sl
        rows[ci] = (-per, -coh)
    return rows


def s3_linear(truth):
    """S3's departure split as the fit identifies it: a linear part L(b) = m + s (b - mean grid), unweighted over
    the cohort grid 1900-2005 (as C's linear trend is removed, rw2._center), and the linear-free rest."""
    grid = np.arange(dr.COH0, dr.COH1 + 1, dtype=float)
    dep = cohort_extra(truth, "S3", 0, grid)
    kk = grid - grid.mean()
    sl = float((dep - dep.mean()) @ kk / (kk @ kk))
    return lambda b: dep.mean() + sl * (np.asarray(b, dtype=float) - grid.mean())


def truth_drift(a, truth, name, wpp, s003, f, horizons=dr.HORIZONS, identified=True):
    """{(ci, H): change in points} from the truth, by the same counterfactual as ivs.drift (period held at t0, new
    adults at the cohort aged 18 at t0, WPP weights), at aging fraction f.

    identified=True: the truth in the fit's identification, so that it is defined at every f. The truth's linear
    cohort terms (k (b - 1950)/10, and the linear part L of S3's departure, which the fit can't tell from a
    gradient; model_plan.md section 10, S3: "what a linear-free curve can show") join the identified gradient
    g_i = f_true g - k - 10 s, which f then splits between aging and cohort like the fit's g_c; only S3's
    linear-free rest stays a cohort curvature. At H = 0 this equals the truth exactly.
    identified=False: the raw truth at the truth's own f (every cohort term moves with the cohort)."""
    C = len(truth["alpha"])
    g = np.asarray(truth.get("g", np.zeros(C))); k = np.asarray(truth.get("cohort_slope", np.zeros(C)))
    ps = np.asarray(truth["period_slope"]); pc = np.asarray(truth["period_curv"])
    fa = truth["aging_frac"] or 0
    if name == "S3":
        L = s3_linear(truth)
        gm = float(np.arange(dr.COH0, dr.COH1 + 1).mean())
        m_, s_ = float(L(gm)), float(L(1.0) - L(0.0))          # L(b) = m + s (b - gm)
    else:
        L, m_, s_, gm = (lambda b: 0.0 * np.asarray(b, dtype=float)), 0.0, 0.0, 0.0
    z = lambda x: (x - 45) / 10
    out = {}
    for ci in range(a["nC"]):
        t0 = a["t1"][ci]
        pop = wpp[s003[a["country"][ci]]]
        u = t0 - 2000
        lev = {}
        for H in (0,) + tuple(horizons):
            a0 = np.maximum(dr.AGES - H, dr.NEW_ADULT_AGE)
            b = t0 - a0 - 0.5
            base = truth["alpha"][ci] + ps[ci] * u + pc[ci] * u ** 2
            extra = cohort_extra(truth, name, ci, b)
            if identified:
                gi = fa * g[ci] - k[ci] - 10 * s_
                const = base + k[ci] * (t0 - 1995.5) / 10 + m_ + s_ * (t0 - 0.5 - gm - 45)
                eta = const + f * gi * z(dr.AGES) + (1 - f) * gi * z(a0) + (extra - L(b))
            else:
                eta = base + fa * g[ci] * z(dr.AGES) + k[ci] * (b - 1950) / 10 + extra
            lev[H] = dr._level(eta[None, :], pop.loc[t0 + H].values)[0]
        for H in horizons:
            out[(ci, H)] = lev[H] - lev[0]
    return out


# ---- metrics ------------------------------------------------------------------------------------------

def metrics(draws, truth):
    """draws (S, n), truth (n): coverage, its binomial SE, RMSE and MAE of the median, calibration slope."""
    draws, truth = np.asarray(draws), np.asarray(truth)
    lo, med, hi = np.percentile(draws, [5, 50, 95], axis=0)
    cov = float(np.mean((truth >= lo) & (truth <= hi)))
    n = len(truth)
    slope = float(np.polyfit(med, truth, 1)[0]) if np.std(truth) > 1e-9 and np.std(med) > 0 else None
    return {"n": n, "coverage": cov, "coverage_se": float(np.sqrt(cov * (1 - cov) / n)) if n else None,
            "rmse": float(np.sqrt(np.mean((med - truth) ** 2))), "mae": float(np.mean(np.abs(med - truth))),
            "slope": slope, "truth_sd": float(np.std(truth)), "abs_err": np.abs(med - truth)}


def verdict(m, rmse_max):
    ok = m["coverage"] >= COVER and m["rmse"] < rmse_max
    if m["slope"] is not None:
        ok = ok and SLOPE[0] <= m["slope"] <= SLOPE[1]
    return bool(ok)


def clean(m):
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if k != "abs_err"}


def diag_summary(name):
    d = json.loads((M / f"{name}_diag.json").read_text())
    ok = d["max_rhat_key"] <= 1.01 and d["max_rhat_eta"] <= 1.01 and min(d["min_ess_bulk_key"], d["min_ess_bulk_eta"]) >= 400 and d["div_frac"] < 0.005
    return {"name": name, "tau_dev_hn": d.get("tau_dev_hn"), "cells": d.get("cells") or "S020", "draws": d["draws"],
            "max_rhat": round(max(d["max_rhat_key"], d["max_rhat_eta"]), 4),
            "min_ess_bulk": round(min(d["min_ess_bulk_key"], d["min_ess_bulk_eta"])), "divergences": d["divergences"],
            "div_frac": round(d["div_frac"], 5), "passes_bar": bool(ok)}


# ---- the checks ------------------------------------------------------------------------------------------

def split_check(scen, name, regions_acc):
    post, cells, diag = dr.load(name)
    truth = truth_full(cells, diag)
    sp, cis = dr.split_draws(post, cells, diag)
    k = dr.keys()
    reg = np.array([k.loc[cells.loc[cells.ci == c, "country"].iloc[0], "region4"] for c in cis])
    res = {"fit": diag_summary(name), "by_f": {}}
    for f in dr.FS:
        ts = truth_split(cells, truth, scen, f)
        tp = np.array([ts[c][0] for c in cis]); tc = np.array([ts[c][1] for c in cis])
        per, coh = sp[f]
        r = {}
        for part, d_, t_ in (("period", per, tp), ("cohort", coh, tc)):
            m = metrics(d_, t_)
            r[part] = clean(m) | {"pass": verdict(m, RMSE_SPLIT)}
            for R in dr.REGIONS:
                msk = reg == R
                regions_acc.append({"scen": scen, "f": f, "part": part, "region": R,
                                    "draws": d_[:, msk].mean(1), "truth": t_[msk].mean()})
        # shares, where the publication rule shows them
        pub, sd, st_ = [], [], []
        for j in range(len(cis)):
            if dr._share_cols(per[:, j], coh[:, j])["share_published"]:
                pub.append(j); sd.append(coh[:, j] / (per[:, j] + coh[:, j])); st_.append(tc[j] / (tp[j] + tc[j]))
        if pub:
            m = metrics(np.column_stack(sd), np.array(st_))
            r["share"] = clean(m) | {"published": len(pub), "pass": bool(m["coverage"] >= COVER)}
        else:
            r["share"] = {"published": 0, "pass": True}
        r["pass"] = r["period"]["pass"] and r["cohort"]["pass"] and r["share"]["pass"]
        res["by_f"][str(f)] = r
    # the age gradient (check 2), fit's g on the 1-4 side against the identified truth
    g = dr._st(post, "g")
    C = g.shape[1]
    gt = (truth["aging_frac"] or 0) * np.asarray(truth["g"]) - np.asarray(truth.get("cohort_slope", np.zeros(C)))
    m = metrics(g, gt)
    res["g"] = clean(m) | {"pass": verdict(m, RMSE_G)}
    res["pass_split"] = all(v["pass"] for v in res["by_f"].values())
    return res


def step_check(scen, name):
    post, cells, diag = dr.load(name)
    truth = truth_full(cells, diag)
    sp, cis = dr.split_draws(post, cells, diag)
    step = np.isin(cis, truth["step_countries"])
    ls = set(diag.get("long_series_idx") or [])
    res = {"fit": diag_summary(name), "step_countries": [cells.loc[cells.ci == c, "country"].iloc[0] for c in truth["step_countries"]],
           "step_countries_long_series": int(sum(c in ls for c in truth["step_countries"])), "by_f": {}}
    ok = True
    for f in dr.FS:
        r = {}
        for kind, ident in (("identified", True), ("raw", False)):
            ts = truth_split(cells, truth, scen, f, identified=ident)
            for i, part in enumerate(("period", "cohort")):
                t_ = np.array([ts[c][i] for c in cis])
                m = metrics(sp[f][i], t_)
                e = m["abs_err"]
                mae_step, p90 = float(e[step].mean()), float(np.percentile(e[~step], 90))
                key = part if ident else f"{part}_raw"
                r[key] = {"step_mae": round(mae_step, 4), "others_p90": round(p90, 4), "others_mae": round(float(e[~step].mean()), 4),
                          "step_coverage": round(float(metrics(sp[f][i][:, step], t_[step])["coverage"]), 3),
                          "pass": mae_step <= p90}
                if ident:
                    ok = ok and r[key]["pass"]
        res["by_f"][str(f)] = r
    res["step_slopes_per_decade"] = [round(step_slope(cells, truth, scen, c), 4) for c in truth["step_countries"]]
    res["pass"] = bool(ok)
    return res


def drift_check(scen, name, wpp, s003, regions_acc):
    """Drift recovery at every f, the bar held at each (section 9, finding 8: all five f)."""
    post, cells, diag = dr.load(name)
    truth = truth_full(cells, diag)
    ftrue = truth["aging_frac"] or 0.0
    a = dr.arrays(post, cells, diag)
    fit = dr.country_drift(a, wpp, s003)
    k = dr.keys()
    reg = np.array([k.loc[a["country"][ci], "region4"] for ci in range(a["nC"])])
    recent = np.array([a["t1"][ci] >= dr.POOLED_BASE_MIN for ci in range(a["nC"])])
    res = {"fit": diag_summary(name), "f_true": ftrue, "by_f": {}}
    for f in dr.FS:
        tru = truth_drift(a, truth, scen, wpp, s003, f)
        rf = {}
        for H in dr.HORIZONS:
            D = np.column_stack([fit[(ci, f, H)][1] for ci in range(a["nC"])])
            T = np.array([tru[(ci, H)] for ci in range(a["nC"])])
            m = metrics(D, T)
            rf[str(H)] = clean(m) | {"truth_mean": round(float(T.mean()), 3)}
            if H == 20:
                rf["pass_H20"] = verdict(m, RMSE_DRIFT)
            for R in dr.REGIONS:
                msk = (reg == R) & recent
                regions_acc.append({"scen": scen, "f": f, "H": H, "region": R, "draws": D[:, msk].mean(1), "truth": T[msk].mean()})
            pm_ = D[:, recent].mean(1)
            rf[str(H)]["equal_country_mean_base2017on"] = {
                "est": round(float(np.median(pm_)), 3), "truth": round(float(T[recent].mean()), 3),
                "covered": bool(np.percentile(pm_, 5) <= T[recent].mean() <= np.percentile(pm_, 95))}
        res["by_f"][str(f)] = rf
    if scen == "S3":
        raw = truth_drift(a, truth, scen, wpp, s003, ftrue, identified=False)
        D = np.column_stack([fit[(ci, ftrue, 20)][1] for ci in range(a["nC"])])
        res["raw_truth_f_true_H20"] = clean(metrics(D, np.array([raw[(ci, 20)] for ci in range(a["nC"])])))
    res["pass"] = all(bool(v["pass_H20"]) for v in res["by_f"].values())
    res["pass_f0"] = bool(res["by_f"]["0"]["pass_H20"])
    return res


def region_summary(acc, rmse_max, filt=lambda r: True):
    rows = [r for r in acc if filt(r)]
    m = metrics(np.column_stack([r["draws"] for r in rows]), np.array([r["truth"] for r in rows]))
    miss = [{k: (v if not isinstance(v, float) else round(v, 3)) for k, v in r.items() if k not in ("draws",)}
            | {"est": round(float(np.median(r["draws"])), 3)}
            for r, e in zip(rows, m["abs_err"]) if not (np.percentile(r["draws"], 5) <= r["truth"] <= np.percentile(r["draws"], 95))]
    return clean(m) | {"pass": verdict(m, rmse_max), "missed": miss}


def main():
    k = dr.keys()
    s003 = k.S003.to_dict()
    wpp = dr._wpp()
    out = {"settings": {"new": NEW, "old": OLD}, "criteria": {"coverage": COVER, "slope": SLOPE, "rmse_split": RMSE_SPLIT,
                                                              "rmse_g": RMSE_G, "rmse_drift_H20": RMSE_DRIFT}}
    reg_split, reg_drift = [], []
    out["split"] = {s: split_check(s, n, reg_split) for s, n in SPLIT}
    out["split_old_settings"] = {s: split_check(s, n, []) for s, n in COMPARE}
    out["step"] = {s: step_check(s, n) for s, n in STEP}
    out["drift"] = {s: drift_check(s, n, wpp, s003, reg_drift) for s, n in DRIFT}
    out["drift_old_settings"] = {s: drift_check(s, n, wpp, s003, []) for s, n in COMPARE}
    out["region_split"] = region_summary(reg_split, RMSE_SPLIT)
    out["region_drift"] = region_summary(reg_drift, RMSE_DRIFT, lambda r: r["H"] == 20)
    out["region_drift_all_H"] = region_summary(reg_drift, RMSE_DRIFT)
    c1 = all(v["pass_split"] for v in out["split"].values())
    c1_step = out["step"]["S9n"]["pass"]
    c2 = all(v["g"]["pass"] for v in out["split"].values())
    c3 = all(v["pass"] for v in out["drift"].values())
    fits_ok = all(v["fit"]["passes_bar"] for grp in ("split", "drift") for v in out[grp].values()) and out["step"]["S9n"]["fit"]["passes_bar"]
    out["decision"] = {
        "who_changed": {"country": bool(c1 and c1_step and fits_ok), "region": bool(out["region_split"]["pass"] and fits_ok)},
        "drift": {"country": bool(c2 and c3 and fits_ok), "region": bool(out["region_drift"]["pass"] and fits_ok)},
        "checks": {"1_split": c1, "1_step_S9n": c1_step, "2_g": c2, "3_drift": c3, "fits_pass_bar": fits_ok,
                   "4_region_split": out["region_split"]["pass"], "4_region_drift": out["region_drift"]["pass"]}}
    (M / "support_checks.json").write_text(json.dumps(out, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    # summary
    for s, v in list(out["split"].items()) + [(s + " (old settings)", v) for s, v in out["split_old_settings"].items()]:
        print(f"\n{s}: fit {v['fit']}")
        for f, r in v["by_f"].items():
            print(f"  f={f}: " + "; ".join(f"{p} cov {r[p]['coverage']:.3f}±{r[p]['coverage_se']:.3f} rmse {r[p]['rmse']:.3f} slope {r[p]['slope']}" for p in ("period", "cohort"))
                  + f"; share n={r['share']['published']} cov {r['share'].get('coverage')} -> {r['pass']}")
        g = v["g"]; print(f"  g: cov {g['coverage']:.3f}±{g['coverage_se']:.3f} rmse {g['rmse']:.3f} slope {g['slope']} -> {g['pass']}")
    for s, v in out["step"].items():
        print(f"\n{s} step {v['step_countries']} (long series {v['step_countries_long_series']}): fit {v['fit']}")
        for f, r in v["by_f"].items():
            print(f"  f={f}: " + "; ".join(f"{p} step MAE {r[p]['step_mae']} vs others p90 {r[p]['others_p90']} (mae {r[p]['others_mae']}) {r[p]['pass']}" for p in ("period", "cohort", "period_raw", "cohort_raw")))
    for s, v in list(out["drift"].items()) + [(s + " (old settings)", v) for s, v in out["drift_old_settings"].items()]:
        print(f"\ndrift {s} (true f={v['f_true']}): fit {v['fit']['name']} -> {v['pass']} (f = 0 only: {v['pass_f0']})")
        for f, rf in v["by_f"].items():
            print(f"  f={f}: " + "; ".join(f"H={H} cov {rf[H]['coverage']:.3f}±{rf[H]['coverage_se']:.3f} rmse {rf[H]['rmse']:.3f} slope {None if rf[H]['slope'] is None else round(rf[H]['slope'], 3)}" for H in ("10", "20", "30"))
                  + f"; pooled H20 {rf['20']['equal_country_mean_base2017on']} pass_H20 {rf['pass_H20']}")
        if "raw_truth_f_true_H20" in v:
            r = v["raw_truth_f_true_H20"]; print(f"  raw truth, true f, H=20: cov {r['coverage']:.3f} rmse {r['rmse']:.3f} slope {r['slope']}")
    for key in ("region_split", "region_drift", "region_drift_all_H"):
        r = out[key]; print(f"\n{key}: n {r['n']} cov {r['coverage']:.3f}±{r['coverage_se']:.3f} rmse {r['rmse']:.3f} slope {r['slope']} -> {r['pass']}; missed {len(r['missed'])}")
    print("\ndecision", json.dumps(out["decision"], indent=1))


# ---- group components and group within-cohort change (period_cohort.md sections 4.2 and 4.3) -------------------

GROUP_SCEN = [("S1", OLD["S1"]), ("S2", NEW["S2"]), ("S3", OLD["S3"]), ("S7", NEW["S7"]), ("S9n", NEW["S9n"])]
GROUP_FS = (0.0, 0.5, 1.0)


def group_checks():
    """G1-G3 and GW. Writes data/models/group_checks.json. GW reads the rows check_trajectories.py saved."""
    k = dr.keys()
    rows, shares = [], []
    for scen, name in GROUP_SCEN:
        post, cells, diag = dr.load(name)
        truth = truth_full(cells, diag)
        sp, cis = dr.split_draws(post, cells, diag, fs=GROUP_FS)
        reg = np.array([k.loc[cells.loc[cells.ci == c, "country"].iloc[0], "region4"] for c in cis])
        ident = scen in ("S3", "S9n")
        for f in GROUP_FS:
            ts = truth_split(cells, truth, scen, f, identified=ident)
            tr = truth_split(cells, truth, scen, f, identified=False)
            per, coh = sp[f]
            tp = np.array([ts[c][0] for c in cis]); tc = np.array([ts[c][1] for c in cis])
            rp = np.array([tr[c][0] for c in cis]); rc = np.array([tr[c][1] for c in cis])
            for R in dr.REGIONS:
                m = reg == R
                pd_, cd_ = per[:, m].mean(1), coh[:, m].mean(1)
                for part, d_, t_, r_ in (("period", pd_, tp[m].mean(), rp[m].mean()), ("cohort", cd_, tc[m].mean(), rc[m].mean())):
                    rows.append({"scen": scen, "f": f, "group": R, "part": part, "draws": d_, "truth": t_, "truth_raw": r_})
                if f in (0.0, 0.5) and dr._share_cols(pd_, cd_)["share_published"]:
                    T_ = tc[m].mean() / (tp[m].mean() + tc[m].mean())
                    shares.append({"scen": scen, "f": f, "group": R, "draws": cd_ / (pd_ + cd_), "truth": T_})
        post.close()
    out = {"G1": {}, "G3": {}}
    for R in dr.REGIONS:
        rr = [r for r in rows if r["group"] == R]
        m = metrics(np.column_stack([r["draws"] for r in rr]), np.array([r["truth"] for r in rr]))
        mr = metrics(np.column_stack([r["draws"] for r in rr]), np.array([r["truth_raw"] for r in rr]))
        out["G1"][R] = clean(m) | {"pass": verdict(m, RMSE_SPLIT), "rows": len(rr), "effective_rows_about": 10,
                                   "raw_truth": {"coverage": mr["coverage"], "rmse": mr["rmse"], "slope": mr["slope"]}}
        lo, hi = np.percentile(np.column_stack([r["draws"] for r in rr]), [5, 95], axis=0)
        out["G3"][R] = {"median_width_90": float(np.median(hi - lo)), "rmse": m["rmse"]}
    m = metrics(np.column_stack([r["draws"] for r in shares]), np.array([r["truth"] for r in shares]))
    out["G2"] = clean(m) | {"rows": len(shares), "pass": bool(m["coverage"] >= COVER)}
    z = np.load(M / "trajectory_group_rows.npz")
    m = metrics(z["draws"], z["truth"])
    out["GW"] = clean(m) | {"rows": int(len(z["truth"])), "pass": verdict(m, np.inf), "unit": "points per decade"}
    (M / "group_checks.json").write_text(json.dumps(out, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    for R in dr.REGIONS:
        g = out["G1"][R]
        print(f"G1 {R}: cov {g['coverage']:.3f}±{g['coverage_se']:.3f} rmse {g['rmse']:.4f} slope {g['slope']} -> {g['pass']}; raw truth {g['raw_truth']}; G3 {out['G3'][R]}")
    print("G2", {kk: out["G2"][kk] for kk in ("rows", "coverage", "rmse", "slope", "pass")})
    print("GW", {kk: out["GW"][kk] for kk in ("rows", "coverage", "rmse", "slope", "pass")})
    return out


if __name__ == "__main__":
    if "--groups" in sys.argv:
        group_checks()
    else:
        main()
