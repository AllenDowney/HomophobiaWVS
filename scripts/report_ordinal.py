"""M4 / M5 and S6: synthetic recovery, grouped CV by survey, and the real-data posterior predictive checks
(model_plan.md M4, M5, S6). Writes data/models/ordinal_report.json and prints a summary.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from report_real import load, st, M
from ivs.models.binary import eta_from
from ivs.models.cells import YEAR0

YC = [f"y{k}" for k in range(1, 11)]
FIT = {(v, d): f"{v}_{d}" + ("_s0" if d != "real" else "") + "_t4000_ss0" for v in ("M4", "M5") for d in ("O1", "S6", "real")}


def diag_row(d):
    n = d["draws"] * d["chains"]
    r = {"divergences": d["divergences"], "div_frac": d["divergences"] / n,
         "max_rhat": max(d["max_rhat_key"], d["max_rhat_eta"]), "min_ess": min(d["min_ess_bulk_key"], d["min_ess_bulk_eta"])}
    r["passes"] = round(r["max_rhat"], 3) <= 1.01 and r["min_ess"] >= 400 and r["div_frac"] < 0.005
    return r


def probs(post, cells, long_series, thin=5):
    """Category probabilities (draws, cells, 10) and the 1-4 logit (draws, cells)."""
    eta = eta_from(post, cells, long_series)[::thin]
    cut = st(post, "cutpoints")[::thin]
    z = cut[:, None, :] + eta[:, :, None]
    if "log_scale" in post:
        z = z / np.exp(st(post, "log_scale")[::thin])[:, cells.ci.values][:, :, None]
    cdf = 1 / (1 + np.exp(-z))
    full = np.concatenate([np.zeros(cdf.shape[:2] + (1,)), cdf, np.ones(cdf.shape[:2] + (1,))], axis=2)
    return np.clip(np.diff(full, axis=2), 1e-12, 1), z[:, :, 3]


def share_change(post, cells, truth=None):
    """Per country, the change in the 1-4 logit over its span from the period curve alone (age held fixed):
    M4: dP; M5: dP / s_c. With a truth: the true change, (true period change) / s_c."""
    P = st(post, "T")[:, None, :] + st(post, "D")
    s = np.exp(st(post, "log_scale")) if "log_scale" in post else np.ones((P.shape[0], P.shape[1]))
    rows = []
    for ci, g in cells.drop_duplicates("survey").groupby("ci"):
        t0, t1 = g.year.min(), g.year.max()
        est = (P[:, ci, t1 - YEAR0] - P[:, ci, t0 - YEAR0]) / s[:, ci] * 10 / (t1 - t0)
        row = {"ci": ci, "est": float(est.mean())}
        if truth is not None:
            ps, pc = np.asarray(truth["period_slope"]), np.asarray(truth["period_curv"])
            per = lambda t: ps[ci] * (t - 2000) + pc[ci] * (t - 2000) ** 2
            row["true"] = float((per(t1) - per(t0)) / np.exp(truth["log_scale"][ci]) * 10 / (t1 - t0))
        rows.append(row)
    return pd.DataFrame(rows)


def synthetic(res):
    for (v, d), name in FIT.items():
        if d == "real" or not (M / f"{name}.nc").exists():
            continue
        post, cells, diag = load(name)
        truth = diag["truth"]
        r = diag_row(diag)
        cut = st(post, "cutpoints").mean(0); tc = np.array(truth["cutpoints"])
        r["cut_spacing_err_max"] = float(np.max(np.abs((cut - cut[3]) - (tc - tc[3]))))
        if "log_scale" in post:
            ls = st(post, "log_scale"); tl = np.array(truth["log_scale"])
            lo, hi = np.percentile(ls, [5, 95], axis=0)
            r["log_scale_corr"] = float(np.corrcoef(ls.mean(0), tl)[0, 1]) if tl.std() > 0 else None
            r["log_scale_cover90"] = float(np.mean((tl >= lo) & (tl <= hi)))
            r["sigma_scale"] = [float(np.percentile(st(post, "sigma_scale"), q)) for q in (5, 50, 95)]
            r["true_log_scale_sd"] = float(tl.std())
        sc = share_change(post, cells, truth)
        r["share_change_rmse"] = float(np.sqrt(np.mean((sc.est - sc.true) ** 2)))
        r["share_change_mean_est"] = float(sc.est.mean()); r["share_change_mean_true"] = float(sc.true.mean())
        res[f"{v}_{d}"] = r


def cv(res):
    out = {}
    for d in ("O1", "S6", "real"):
        per = {}
        for v in ("M4", "M5"):
            rows = []
            for k in range(10):
                f = M / f"{FIT[(v, d)]}_cv{k}of10_diag.json"
                if not f.exists():
                    break
                c = json.loads(f.read_text())["cv"]
                rows += list(zip(c["held_surveys"], c["per_survey"]))
            if len(rows) == 0:
                continue
            per[v] = pd.Series(dict(rows))
        if len(per) == 2 and len(per["M4"]) == len(per["M5"]):
            diff = (per["M5"] - per["M4"]).dropna()
            out[d] = {"surveys": int(len(diff)), "M4": float(per["M4"].sum()), "M5": float(per["M5"].sum()),
                      "M5_minus_M4": float(diff.sum()), "se": float(diff.std() * np.sqrt(len(diff))),
                      "surveys_favoring_M5": float((diff > 0).mean())}
        elif per:
            out[d] = {v: f"{len(s)} surveys scored" for v, s in per.items()}
    res["cv"] = out


def real_ppc(res, rng):
    for v in ("M4", "M5"):
        name = FIT[(v, "real")]
        if not (M / f"{name}.nc").exists():
            continue
        post, cells, diag = load(name)
        r = diag_row(diag)
        p, z4 = probs(post, cells, diag.get("long_series_idx"))
        # survey-level shares: observed vs replicated (multinomial on the rounded Kish n of each cell)
        nn = np.maximum(np.round(cells.n.values).astype(int), 1)
        rep = np.stack([np.array([rng.multinomial(m, q / q.sum()) for m, q in zip(nn, p[i])]) for i in range(0, p.shape[0], 4)])
        sv = cells.si.values
        obs = pd.DataFrame(cells[YC].values).groupby(sv).sum(); obs = obs.div(obs.sum(axis=1), axis=0).values
        reps = np.stack([pd.DataFrame(x).groupby(sv).sum().pipe(lambda t: t.div(t.sum(axis=1), axis=0)).values for x in rep])
        lo, hi = np.percentile(reps, [5, 95], axis=0)
        cover = (obs >= lo) & (obs <= hi)
        r["cover90_by_category"] = {str(k + 1): float(cover[:, k].mean()) for k in range(10)}
        r["cover90_all"] = float(cover.mean())
        # heaping at 6: surveys with more at 6 than at 5
        r["heap6_observed"] = int((obs[:, 5] > obs[:, 4]).sum())
        r["heap6_replicated_median"] = float(np.median((reps[:, :, 5] > reps[:, :, 4]).sum(1)))
        # do the thresholds move together? ratio of the change at k = 1 to the change at k = 9, consecutive pairs
        svy = cells.drop_duplicates("survey").set_index("si")[["country", "program", "year"]].sort_values("year")
        def ratio(sh):
            cum = np.clip(np.cumsum(sh, axis=1)[:, :9], 1e-4, 1 - 1e-4); lg = np.log(cum / (1 - cum))
            rs = []
            for _, g in svy.groupby(["country", "program"]):
                ii = g.index.values
                for a, b in zip(ii[:-1], ii[1:]):
                    d = lg[b] - lg[a]
                    if abs(d.mean()) > 0.25 and abs(d[8]) > 1e-6:
                        rs.append(d[0] / d[8])
            return float(np.median(rs)), len(rs)
        r["shift_ratio_k1_k9_observed"], r["pairs"] = ratio(obs)
        rr = [ratio(x)[0] for x in reps[:50]]
        r["shift_ratio_k1_k9_replicated"] = [float(np.percentile(rr, q)) for q in (5, 50, 95)]
        r["cutpoints"] = [float(x) for x in st(post, "cutpoints").mean(0)]
        if "log_scale" in post:
            ls = st(post, "log_scale")
            r["sigma_scale"] = [float(np.percentile(st(post, "sigma_scale"), q)) for q in (5, 50, 95)]
            names = cells.drop_duplicates("ci").set_index("ci").country.sort_index()
            m_ = pd.Series(ls.mean(0), index=names.values).sort_values()
            r["log_scale_extremes"] = {**m_.head(4).round(2).to_dict(), **m_.tail(4).round(2).to_dict()}
        # the section 5 quantities on the 1-4 scale, from the ordinal fit: the equal-country change per decade
        sc = share_change(post, cells)
        r["share_1to4_logit_change_per_decade"] = float(sc.est.mean())
        for x in ("h", "g0", "m_selfadm", "sigma_surv"):
            if x in post:
                r[x] = [float(np.percentile(st(post, x), q)) for q in (5, 50, 95)]
        res[f"{v}_real"] = r
    b = "M1_real_t4000_ss0_tdhn25"        # the binary M1 (same predictor), for comparison
    if (M / f"{b}.nc").exists():
        post, cells, diag = load(b)
        res["M1_binary_real"] = {"share_1to4_logit_change_per_decade": float(share_change(post, cells).est.mean()),
                                 **{x: [float(np.percentile(st(post, x), q)) for q in (5, 50, 95)] for x in ("h", "g0", "m_selfadm")}}


def main():
    res = {}
    synthetic(res); cv(res); real_ppc(res, np.random.default_rng(0))
    (M / "ordinal_report.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
