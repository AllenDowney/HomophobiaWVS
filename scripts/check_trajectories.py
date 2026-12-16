"""The trajectory checks of planning/period_cohort.md, section 4.1: T1, T2, T2c, T4, T5, T6, R1, R2, R3 and R4.

Reads (no microdata, no new fit):
- the synthetic APC fits S1 and S3 (old settings, S020 cells), S2, S7 and S9n (production settings, dated cells) and
  S10 (reported only): data/models/<fit>.nc, _cells.parquet, _diag.json. The truths are rebuilt from each fit's
  seed and diag (check_support.truth_full), which reads only those cell files;
- the production fit APC_real_t4000_ss0_dated and its cells (T6, R2, R3);
- estimates/tables/trend.csv and countries.csv (R2, R3, T5's subgroups); planning/coverage_countries.csv and
  data/wpp_pop_single.csv through ivs.drift.keys() (country -> ISO numeric code, ISO3, group).

Bars, fixed before the run (section 4): T1, T2, T4, T5 the standing ones (coverage >= 0.85, slope in [0.8, 1.2]);
T2c Allen's relaxed bars of 2026-12-15 (coverage >= 0.80, slope in [0.75, 1.2], S2 claims <= 20%, wrong sign
<= 5%). Every stored draw is used: the .nc files keep 1,000 per fit (4 chains x 250). Writes data/models/trajectory_checks.json and prints a summary.

    python scripts/check_trajectories.py
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from ivs import cohorts as co
from ivs import drift as dr
from check_support import truth_full, cohort_extra, metrics

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "data" / "models"
SCEN = [("S1", "APC_S1_s0_t4000_ss0"), ("S2", "APC_S2_s0_t4000_ss0_dated"), ("S3", "APC_S3_s0_t4000_ss0"),
        ("S7", "APC_S7_s0_t4000_ss0_dated"), ("S9n", "APC_S9n_s0_t4000_ss0_dated")]
R1_FIT = ("S10", "APC_S10_s0_t4000_ss0_base")
REAL = "APC_real_t4000_ss0_dated"
TARGET_DRAWS = 8000
BARS = {"standing": {"coverage": 0.85, "slope": (0.8, 1.2)},
        "T2c": {"coverage": 0.80, "slope": (0.75, 1.2), "s2_claims_max": 0.20, "wrong_sign_max": 0.05}}


# ---- truths -------------------------------------------------------------------------------------------------

def true_eta(truth, name, ci, t, b, dated):
    """The scenario's surface on the 1-4 side at year t, birth years b (no survey shock, no program effect)."""
    b = np.asarray(b, dtype=float)
    age = t - b - (0.5 if dated else 0.0)
    u = t - 2000
    fa = truth["aging_frac"] or 0.0
    g = np.asarray(truth.get("g", np.zeros(len(truth["alpha"]))))
    k = np.asarray(truth.get("cohort_slope", np.zeros(len(g))))
    eta = truth["alpha"][ci] + truth["period_slope"][ci] * u + truth["period_curv"][ci] * u ** 2 \
        + fa * g[ci] * (age - 45) / 10 + k[ci] * (b - 1950) / 10 + cohort_extra(truth, name, ci, b)
    if name == "S10":                       # from 1998 on, people under 40 decline an extra 0.5 logits per decade
        eta = eta - (age < 40) * 0.5 * max((t - 1998) / 10, 0.0)
    return eta


def true_level(truth, name, ci, t, b, dated):
    return float((100.0 / (1.0 + np.exp(true_eta(truth, name, ci, t, b, dated)))).mean())


# ---- metrics ------------------------------------------------------------------------------------------------

def covered(draws, truth):
    lo, hi = np.percentile(draws, [5, 95], axis=0)
    return (truth >= lo) & (truth <= hi)


def clustered_se(x, clusters):
    """SE of the mean of x (0/1) with clusters: sqrt(sum_c (sum_i (x_ci - p))^2) / N."""
    x = np.asarray(x, dtype=float)
    p = x.mean()
    s = pd.Series(x - p).groupby(np.asarray(clusters)).sum()
    return float(np.sqrt((s ** 2).sum()) / len(x))


def slope_ok(slope, rng):
    return slope is None or rng[0] <= slope <= rng[1]


def thin_for(name):
    """Every stored draw: the .nc files keep 1,000 (4 chains x 250, thinned when saved), under TARGET_DRAWS."""
    import xarray as xr
    with xr.open_dataset(M / f"{name}.nc", engine="h5netcdf") as p:
        n = p.sizes["chain"] * p.sizes["draw"]
    return max(1, n // TARGET_DRAWS)


def r4_null(D, cis, reps=200, seed=1):
    """The count of countries with level coverage below 0.85 when a posterior draw stands in for the truth."""
    rng = np.random.default_rng(seed)
    lo, hi = np.percentile(D, [5, 95], axis=0)
    out = []
    for _ in range(reps):
        tr = D[rng.integers(D.shape[0])]
        pc = pd.Series((tr >= lo) & (tr <= hi)).groupby(cis).mean()
        out.append(int((pc < 0.85).sum()))
    return out


# ---- one synthetic fit ------------------------------------------------------------------------------------------

def run_fit(scen, name, k, s003, ctab):
    a, cells, diag = co.load_arrays(name, thin=thin_for(name))
    truth = truth_full(cells, diag)
    L, levels, rates = co.trajectories(a, cells, s003)
    dated = a["dated"]
    iso = {ci: k.loc[a["country"][ci], "iso3"] for ci in range(a["nC"])}
    # T1: levels at markers
    pts, D, T = [], [], []
    for (ci, d), lv in levels.items():
        for t, dr_ in lv.items():
            pts.append((ci, d, t)); D.append(dr_); T.append(true_level(truth, scen, ci, t, np.arange(d, d + 10), dated))
    D, T = np.column_stack(D), np.array(T)
    cis = np.array([p[0] for p in pts])
    cov = covered(D, T)
    m1 = metrics(D, T)
    t1 = {"points": len(T), "coverage": float(cov.mean()), "se_clustered": clustered_se(cov, cis),
          "rmse_pts": m1["rmse"], "slope_reported": m1["slope"]}
    t1["pass"] = t1["coverage"] >= BARS["standing"]["coverage"]
    pc = pd.Series(cov).groupby(cis).mean()
    null = r4_null(D, cis)
    r4 = {"below_085": int((pc < 0.85).sum()), "countries": int(len(pc)), "null_median": float(np.median(null)),
          "null_5_95": [float(np.percentile(null, 5)), float(np.percentile(null, 95))],
          "low_countries": sorted(a["country"][c] for c in pc[pc < 0.85].index)}
    # T2: per-line rates
    keys = list(rates)
    R = np.column_stack([rates[kk] for kk in keys])
    TR = np.array([10 * (true_level(truth, scen, ci, L[(ci, d)][-1], np.arange(d, d + 10), dated)
                         - true_level(truth, scen, ci, L[(ci, d)][0], np.arange(d, d + 10), dated))
                   / (L[(ci, d)][-1] - L[(ci, d)][0]) for ci, d in keys])
    cov2 = covered(R, TR)
    m2 = metrics(R, TR)
    varies = np.std(TR) > 1e-6
    t2 = {"lines": len(keys), "coverage": float(cov2.mean()), "se_clustered": clustered_se(cov2, [c for c, _ in keys]),
          "rmse_pts_per_decade": m2["rmse"], "slope": m2["slope"] if varies else None, "truth_sd": float(np.std(TR))}
    t2["pass"] = t2["coverage"] >= BARS["standing"]["coverage"] and slope_ok(t2["slope"], BARS["standing"]["slope"])
    # T2c: the country statement
    st = co.statements(L, rates)
    cs = sorted(st)
    SD = np.column_stack([st[c] for c in cs])
    ST = np.array([TR[[i for i, kk in enumerate(keys) if kk[0] == c]].mean() for c in cs])
    lo, hi = np.percentile(SD, [5, 95], axis=0)
    cov3 = (ST >= lo) & (ST <= hi)
    m3 = metrics(SD, ST)
    claim = (lo > 0) | (hi < 0)
    wrong = ((lo > 0) & (ST < 0)) | ((hi < 0) & (ST > 0))
    v3 = np.std(ST) > 1e-6
    b3 = BARS["T2c"]
    t2c = {"countries": len(cs), "coverage": float(cov3.mean()), "coverage_se": float(np.sqrt(cov3.mean() * (1 - cov3.mean()) / len(cs))),
           "slope": m3["slope"] if v3 else None, "rmse_pts_per_decade": m3["rmse"], "claimed": float(claim.mean()),
           "wrong_sign": float(wrong.mean()), "truth_positive": float((ST > 0).mean())}
    ok = t2c["coverage"] >= b3["coverage"] and slope_ok(t2c["slope"], b3["slope"])
    ok = ok and (t2c["claimed"] <= b3["s2_claims_max"] if scen == "S2" else t2c["wrong_sign"] <= b3["wrong_sign_max"])
    t2c["pass"] = bool(ok)
    # records for T4, T5, GW
    recs = [{"scen": scen, "ci": ci, "iso3": iso[ci], "dec": d, "covered": bool(c)} for (ci, d), c in zip(keys, cov2)]
    step = set(truth.get("step_countries") or [])
    for r in recs:
        r["step"] = r["ci"] in step
        r["long_series"] = r["ci"] in set(a["long_series"])
    grp = {c: k.loc[a["country"][c], "region4"] for c in cs}
    gw = [{"scen": scen, "group": g_, "draws": SD[:, [i for i, c in enumerate(cs) if grp[c] == g_]].mean(1),
           "truth": float(ST[[i for i, c in enumerate(cs) if grp[c] == g_]].mean())} for g_ in dr.REGIONS]
    dec_counts = pd.Series([d for _, d in keys]).value_counts().sort_index().to_dict()
    return {"fit": name, "thin": thin_for(name), "draws": int(a["S"]), "lines_by_decade": {str(kk): int(v) for kk, v in dec_counts.items()},
            "T1": t1, "T2": t2, "T2c": t2c, "R4": r4}, recs, gw


def r1(k, s003):
    scen, name = R1_FIT
    a, cells, diag = co.load_arrays(name, thin=thin_for(name))
    truth = truth_full(cells, diag)
    L, levels, rates = co.trajectories(a, cells, s003)
    out = {"fit": name, "by_decade": {}}
    rows = []
    for (ci, d), mk in L.items():
        b = np.arange(d, d + 10)
        tr = 10 * (true_level(truth, scen, ci, mk[-1], b, a["dated"]) - true_level(truth, scen, ci, mk[0], b, a["dated"])) / (mk[-1] - mk[0])
        lo, med, hi = np.percentile(rates[(ci, d)], [5, 50, 95])
        rows.append({"dec": d, "cov": lo <= tr <= hi, "err": med - tr})
    df = pd.DataFrame(rows)
    for d, g in df.groupby("dec"):
        out["by_decade"][str(d)] = {"lines": len(g), "coverage": float(g["cov"].mean()), "mean_error": float(g.err.mean()),
                                    "rmse": float(np.sqrt((g.err ** 2).mean()))}
    out["all"] = {"lines": len(df), "coverage": float(df["cov"].mean()), "mean_error": float(df.err.mean()),
                  "rmse": float(np.sqrt((df.err ** 2).mean()))}
    return out


# ---- the production fit: T6, R2, R3 ------------------------------------------------------------------------------

def real_checks(k, s003, trend):
    a, cells, diag = co.load_arrays(REAL, thin=thin_for(REAL))
    sv = co.survey_table(cells)
    L, levels, rates = co.trajectories(a, cells, s003)
    neut, one = co.neutral(a, cells, s003)
    mw = co.mode_weights(sv)
    # T6: the code check on f-invariance, at every marker of every line
    mx = 0.0
    for (ci, d), mk in L.items():
        b = np.arange(d, d + 10)
        for t in mk:
            w = co.mode_w(mw, ci, t)
            e0 = co.direct_eta(a, ci, t, b, neut, w)
            for f in (0.0, 0.5, 1.0):
                mx = max(mx, float(np.abs(co.reallocated_eta(a, ci, t, b, neut, w, f) - e0).max()))
    t6 = {"max_abs_diff": mx, "pass": mx <= 1e-9}
    # R2: the APC level at each survey's own age mix, against trend.csv (program-neutral)
    rows = []
    for _, s in sv.iterrows():
        c = cells[cells.survey == s.survey]
        ci = int(s.ci)
        lv = 0.0
        for _, r in c.iterrows():
            t = int(round(r.year))
            eta = a["alpha"][:, ci] + a["P"][:, ci, t - 1981] + neut[:, ci] + a["g"][:, ci] * r.zage \
                + a["A"][:, int(r.band)] + a["B"][:, ci, int(r.band)] + co._ccurv(a, ci, [int(r.bi) + 1900])[:, 0] \
                + a["m"] * co.mode_w(mw, ci, t)
            lv = lv + r.n * 100.0 / (1.0 + np.exp(eta))
        lv = float(np.median(lv / c.n.sum()))
        iso3 = k.loc[s.country, "iso3"]
        tr = trend[(trend.iso3 == iso3) & (trend.year == s.year)]
        if not len(tr):
            continue
        tr = tr.iloc[0]
        rows.append({"country": s.country, "survey": s.survey, "year": int(s.year), "apc": lv, "trend": tr.accept_med,
                     "lo": tr.accept_lo90, "hi": tr.accept_hi90, "surveyed": tr.accept_surveyed_med, "one_program": bool(one[ci])})
    r2 = pd.DataFrame(rows)
    r2["diff"] = r2.apc - r2.trend
    r2["outside"] = (r2.apc < r2.lo) | (r2.apc > r2.hi)
    op = r2[r2.one_program]
    R2 = {"surveys": len(r2), "median_abs_diff": float(r2["diff"].abs().median()), "p90_abs_diff": float(r2["diff"].abs().quantile(0.9)),
          "max_abs_diff": float(r2["diff"].abs().max()), "share_outside": float(r2.outside.mean()),
          "one_program_median_abs_diff_vs_surveyed": float((op.apc - op.surveyed).abs().median()) if len(op) else None,
          "outside": r2[r2.outside].sort_values("diff", key=abs, ascending=False)[["country", "year", "apc", "trend", "lo", "hi", "diff"]].round(1).to_dict("records")}
    # R3: the statement's direction against the trend's change over the same years
    st = co.statements(L, rates)
    rows = []
    for ci, draws in st.items():
        mk = [L[kk] for kk in L if kk[0] == ci]
        t0, t1 = min(m[0] for m in mk), max(m[-1] for m in mk)
        iso3 = k.loc[a["country"][ci], "iso3"]
        tt = trend[trend.iso3 == iso3].set_index("year").accept_med
        ch = float(tt.get(t1, np.nan) - tt.get(t0, np.nan))
        lo, med, hi = np.percentile(draws, [5, 50, 95])
        rows.append({"country": a["country"][ci], "direction": co.direction(draws), "med": med, "lo": lo, "hi": hi,
                     "t0": t0, "t1": t1, "trend_change": ch})
    r3 = pd.DataFrame(rows)
    dis = r3[((r3.direction == "rise") & (r3.trend_change < 0)) | ((r3.direction == "fall") & (r3.trend_change > 0))]
    R3 = {"countries": len(r3), "directions": r3.direction.value_counts().to_dict(),
          "disagree": dis.round(2).to_dict("records"),
          "unclear": sorted(r3[r3.direction == "unclear"].country.tolist()),
          "lines": len(L), "lines_by_decade": pd.Series([d for _, d in L]).value_counts().sort_index().astype(int).to_dict(),
          "mode_switch_countries": sorted(a["country"][c] for c in mw)}
    R3["lines_by_decade"] = {str(kk): int(v) for kk, v in R3["lines_by_decade"].items()}
    return t6, R2, R3


# ---- pooled over scenarios: T4, T5 ------------------------------------------------------------------------------

def pooled_rule(df, label):
    p = float(df.covered.mean())
    return {"group": label, "lines": len(df), "coverage": p, "se_clustered": clustered_se(df.covered, df.scen + ":" + df.iso3),
            "pass": p >= BARS["standing"]["coverage"]}


def main():
    k = dr.keys()
    s003 = k.S003.to_dict()
    trend = pd.read_csv(ROOT / "estimates" / "tables" / "trend.csv")
    ctab = pd.read_csv(ROOT / "estimates" / "tables" / "countries.csv").set_index("iso3")
    out = {"bars": BARS, "scenarios": {}}
    recs, gw = [], []
    for scen, name in SCEN:
        r, rc, g = run_fit(scen, name, k, s003, ctab)
        out["scenarios"][scen] = r
        recs += rc; gw += g
        print(scen, json.dumps({kk: r[kk] for kk in ("T1", "T2", "T2c")}, default=float), flush=True)
    df = pd.DataFrame(recs)
    out["T4"] = [pooled_rule(g, str(d)) for d, g in df.groupby("dec")]
    four = set(ctab[ctab.surveys == 4].index); onep = set(ctab[ctab.programs_overlap == "one_program"].index)
    seq = set(ctab[ctab.programs_overlap == "sequential"].index)
    out["T5"] = [pooled_rule(df[df.iso3.isin(four)], "4 surveys"), pooled_rule(df[df.iso3.isin(onep)], "one program"),
                 pooled_rule(df[df.long_series], "long series"), pooled_rule(df[(df.scen == "S9n") & df.step], "S9n step countries")]
    sq = pooled_rule(df[df.iso3.isin(seq)], "sequential (reported only)")
    sq.pop("pass")
    out["T5_reported"] = sq
    # GW is judged in check_support.py --groups; the rows are saved here for it
    np.savez_compressed(M / "trajectory_group_rows.npz", scen=np.array([g["scen"] for g in gw]), group=np.array([g["group"] for g in gw]),
                        draws=np.column_stack([g["draws"] for g in gw]), truth=np.array([g["truth"] for g in gw]))
    out["R1"] = r1(k, s003)
    out["T6"], out["R2"], out["R3"] = real_checks(k, s003, trend)
    t1 = all(v["T1"]["pass"] for v in out["scenarios"].values())
    t2 = all(v["T2"]["pass"] for v in out["scenarios"].values())
    t2c = all(v["T2c"]["pass"] for v in out["scenarios"].values())
    out["decision"] = {"T1": t1, "T2": t2, "T2c": t2c, "T6": out["T6"]["pass"],
                       "decades_dropped": [r["group"] for r in out["T4"] if not r["pass"]],
                       "subgroups_off": [r["group"] for r in out["T5"] if not r["pass"]],
                       "per_country_published": bool(t1 and t2 and t2c and out["T6"]["pass"])}
    (M / "trajectory_checks.json").write_text(json.dumps(out, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else (float(o) if isinstance(o, (np.floating,)) else str(o))))
    print("T4", json.dumps(out["T4"])); print("T5", json.dumps(out["T5"])); print("T5 reported", json.dumps(sq))
    print("R1", json.dumps(out["R1"]["all"])); print("T6", out["T6"])
    print("R2", json.dumps({kk: v for kk, v in out["R2"].items() if kk != "outside"}), "outside:", len(out["R2"]["outside"]))
    print("R3", json.dumps({kk: v for kk, v in out["R3"].items() if kk not in ("disagree",)}), "disagree:", out["R3"]["disagree"])
    for s, r in out["scenarios"].items():
        print(s, "R4", r["R4"])
    print("decision", out["decision"])


if __name__ == "__main__":
    main()
