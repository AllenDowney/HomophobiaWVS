"""Evidence on the self-administered mode effect (planning/mode_note.md).

    python scripts/mode_evidence.py within     # local: needs pdt.load (systemd-run MemoryMax=6G)
    python scripts/mode_evidence.py placebo    # from the hierarchical time fit (data/models/time_hier.nc)
    python scripts/mode_evidence.py f2f        # needs mode_within.json and time_hier.nc

within: the surveys that mix modes internally (5-95% of valid answers self-administered: mode 3 web, 4 mail,
7 web). For each, the weighted accepting (5-10) share by mode, and the log-odds difference self-administered
minus interviewer for the 1-4 share (negative = self-administered reads more accepting, the sign of the model's
m), raw and adjusted for age band, sex and education (X025, missing as its own level) by a weighted logistic
regression. Standard errors treat S017 as frequency weights rescaled to the Kish effective n of the survey, with
no clustering. Pooled by inverse variance over the six EVS 2017 countries whose self-administered sample was
drawn separately from the face-to-face one (Luijkx et al. 2021, ESR 37(2): Denmark, Finland, Germany, Iceland,
the Netherlands, Switzerland), and separately over the rest: fixed effect, and DerSimonian-Laird random effects
with the predictive SD for a new country. Writes data/models/mode_within.json.

placebo: the hierarchical fit's survey shocks eps (eps > 0 reads less accepting than the curve) for each
country's latest survey, split by whether the latest survey is self-administered, and for the
self-administered surveys that are not a country's latest. If the curve lags late change in general, the
latest interviewer surveys would show negative eps too. A weak check: in countries without a self-administered
survey, only D_c and eps can fit the latest survey, while elsewhere m competes for the same gap. ("Latest" is
the latest year, so Romania, Russia and Ukraine contribute two surveys each.) Writes data/models/mode_placebo.json.

f2f: the decisive check on the hierarchical m. For the mixed surveys, the interviewer respondents alone, and the
whole survey, against the hierarchical curve at the interviewer level (alpha_c + T + D_c + (h + u_c) evs, no m,
no eps), in logits of the 1-4 share (negative = more accepting than the curve). If the interviewer respondents
alone sit as far from the curve as m, the curve lags late change there and m absorbs the lag. Writes
data/models/mode_f2f.json.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd

M = Path("data/models")
PARALLEL = {"Denmark", "Finland", "Germany", "Iceland", "Netherlands", "Switzerland"}


def within():
    import statsmodels.api as sm
    from ivs.explore import analysis_frame, ODD_SCALE
    d = analysis_frame(more=["X025"])
    v = d[d.valid & ~d.survey.isin(ODD_SCALE)].copy()
    v["sa"] = v["mode"].isin([3, 4, 7]).astype(float)
    share = v.groupby("survey").sa.mean()
    mixed = share[(share > 0.05) & (share < 0.95)].index
    rows = []
    for s in mixed:
        g = v[v.survey == s].copy()
        g["band"] = pd.cut(g.age, [0, 30, 40, 50, 60, 70, 200], right=False).astype(str)
        g["sex"] = g.X001.where(g.X001.isin([1, 2])).fillna(0).astype(int).astype(str)
        g["edu"] = g.X025.where(g.X025 > 0).fillna(0).astype(int).astype(str)
        out_edu_missing = round(float((g.edu == "0").mean()), 3)
        w = g.S017.where(g.S017 > 0, np.nan).fillna(g.S017[g.S017 > 0].mean())
        neff = w.sum() ** 2 / (w ** 2).sum()
        fw = w * neff / w.sum()
        y = g.low.astype(float)
        out = {"survey": s, "country": g.country.iloc[0], "program": g.program.iloc[0], "year": int(g.year.iloc[0]),
               "share_selfadm": round(float(share[s]), 3), "n": len(g),
               "n_selfadm": int(g.sa.sum()), "n_interviewer": int((1 - g.sa).sum()),
               "modes": {int(k): int(n) for k, n in g["mode"].value_counts().items()},
               "parallel_samples": g.country.iloc[0] in PARALLEL and g.program.iloc[0] == "EVS",
               "edu_missing": out_edu_missing}
        for lab, sel in (("selfadm", g.sa == 1), ("interviewer", g.sa == 0)):
            out[f"accept_{lab}"] = round(float(100 * (1 - np.average(y[sel], weights=w[sel]))), 1)
        for lab, X in (("raw", g[["sa"]]),
                       ("adjusted", pd.concat([g[["sa"]], pd.get_dummies(g[["band", "sex", "edu"]], drop_first=True)], axis=1))):
            X = sm.add_constant(X.astype(float))
            r = sm.GLM(y, X, family=sm.families.Binomial(), freq_weights=fw).fit()
            out[f"d_{lab}"], out[f"se_{lab}"] = round(float(r.params["sa"]), 3), round(float(r.bse["sa"]), 3)
        rows.append(out)

    def pool(rs, k):
        if not rs:
            return None
        b, se = np.array([r[f"d_{k}"] for r in rs]), np.array([r[f"se_{k}"] for r in rs])
        wt = 1 / se ** 2
        est, sp = float((wt * b).sum() / wt.sum()), float(np.sqrt(1 / wt.sum()))
        q = float((wt * (b - est) ** 2).sum())
        df = len(rs) - 1
        tau2 = max(0.0, (q - df) / (wt.sum() - (wt ** 2).sum() / wt.sum())) if df > 0 else 0.0
        wr = 1 / (se ** 2 + tau2)
        re, sre = float((wr * b).sum() / wr.sum()), float(np.sqrt(1 / wr.sum()))
        return {"estimate": round(est, 3), "se": round(sp, 3), "Q": round(q, 1), "df": df, "tau": round(tau2 ** 0.5, 3),
                "re_estimate": round(re, 3), "re_se": round(sre, 3), "predictive_sd": round((tau2 + sre ** 2) ** 0.5, 3)}
    par = [r for r in rows if r["parallel_samples"]]
    oth = [r for r in rows if not r["parallel_samples"]]
    res = {"surveys": sorted(rows, key=lambda r: r["share_selfadm"]),
           "pooled_parallel": {k: pool(par, k) for k in ("raw", "adjusted")},
           "pooled_other": {k: pool(oth, k) for k in ("raw", "adjusted")}}
    (M / "mode_within.json").write_text(json.dumps(res, indent=1))
    for r in res["surveys"]:
        print(r["survey"], r["country"], r["share_selfadm"], r["accept_interviewer"], r["accept_selfadm"],
              r["d_raw"], r["se_raw"], r["d_adjusted"], r["se_adjusted"], "parallel" if r["parallel_samples"] else "")
    print(json.dumps({k: res[k] for k in ("pooled_parallel", "pooled_other")}))


def placebo():
    import xarray as xr
    c = pd.read_parquet(M / "time_hier_cells.parquet")
    ds = xr.open_dataset(M / "time_hier.nc")
    e = ds.eps.stack(s=("chain", "draw")).transpose("s", ...).values
    c["eps_med"] = np.median(e, axis=0)
    c["latest"] = c.groupby("country").year.transform("max") == c.year
    q = lambda sel: {"surveys": int(sel.sum()), "mean_eps": round(float(e[:, sel.values].mean()), 3),
                     "mean_eps_90": [round(float(x), 3) for x in np.percentile(e[:, sel.values].mean(1), [5, 95])],
                     "share_negative": round(float((c.eps_med[sel] < 0).mean()), 2)}
    res = {"latest_selfadm": q(c.latest & (c.selfadm == 1)),
           "latest_interviewer": q(c.latest & (c.selfadm == 0)),
           "latest_interviewer_since_2015": q(c.latest & (c.selfadm == 0) & (c.year >= 2015)),
           "not_latest_selfadm": q(~c.latest & (c.selfadm == 1)),
           "all_other": q(~c.latest & (c.selfadm == 0)),
           "not_latest_selfadm_surveys": c.loc[~c.latest & (c.selfadm == 1), ["survey", "country", "year", "eps_med"]]
           .round(3).to_dict("records")}
    (M / "mode_placebo.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def f2f():
    import xarray as xr
    from ivs.models.cells import YEAR0
    w = json.load(open(M / "mode_within.json"))["surveys"]
    c = pd.read_parquet(M / "time_hier_cells.parquet")
    s = xr.open_dataset(M / "time_hier.nc").stack(s=("chain", "draw"))
    st = lambda v: s[v].transpose("s", ...).values
    a, T, D, h, u, msa = st("alpha"), st("T"), st("D"), st("h"), st("u"), st("m_selfadm")
    lg = lambda pct: np.log((100 - pct) / pct)            # logit of the 1-4 share from the accepting percent
    rows = []
    for r in w:
        row = c[c.survey == r["survey"]]
        if not len(row):
            continue
        ci, ti, ev = int(row.ci.iloc[0]), int(row.year.iloc[0]) - YEAR0, float(row.evs.iloc[0])
        curve = a[:, ci] + T[:, ti] + D[:, ci, ti] + (h + u[:, ci]) * ev
        whole = float(np.log(row.share.iloc[0] / (1 - row.share.iloc[0])))
        rows.append({"survey": r["survey"], "country": r["country"], "parallel_samples": r["parallel_samples"],
                     "selfadm_flag": int(row.selfadm.iloc[0]),
                     "interviewer_minus_curve": round(float(np.median(lg(r["accept_interviewer"]) - curve)), 2),
                     "whole_minus_curve": round(float(np.median(whole - curve)), 2)})
    par = [r["interviewer_minus_curve"] for r in rows if r["parallel_samples"]]
    res = {"surveys": rows, "m_selfadm_median": round(float(np.median(msa)), 2),
           "parallel_interviewer_mean": round(float(np.mean(par)), 2)}
    (M / "mode_f2f.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"within": within, "placebo": placebo, "f2f": f2f}[sys.argv[1]]()
