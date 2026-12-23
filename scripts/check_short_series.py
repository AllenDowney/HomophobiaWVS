"""Task 19: the time model on short series (planning/coverage_options.md, "Short-series check (plan)", frozen at f801338).

    python scripts/check_short_series.py run --shard K --shards N   # fit shard K of the job list (resumable)
    python scripts/check_short_series.py summary                    # bars, option b, priors, real cut-down, the 17

The job list is the same in every process (fixed seed), so shards can run in parallel. Each fit is the per-country
time model (ivs/models/time.py) at the 55's settings, scored as scripts/build_estimates.py publishes the 55: the
program-neutral curve An (neutral_eta) and change_pts with its 90% interval and direction.

Reads: estimates/tables/trend.csv and countries.csv (the 55's program-neutral curves and spans), data/coverage_surveys.csv
(the 17's survey years and Kish n, survey-level aggregates), data/models/time_<Country>.nc (sigma_surv spread; the
real cut-down's full fits), data/cells_time.parquet (survey-level aggregates, the real cut-down), data/models/time_hier.nc
(option b's sigma_surv). summary also reads the 17's survey shares through pdt.load (ivs/explore.py), aggregates only.
Writes data/models/short_series/shard_<K>.jsonl, data/models/short_series_checks.json and
planning/short_series_results.csv (bars per cell; no survey records). Prints aggregates only.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd

M = ROOT / "data" / "models"
OUT = M / "short_series"
SEED = 20261223
SPANS = (10, 15, 20, 25)
CELL = {10: (10, 12), 15: (13, 17), 20: (18, 22), 25: (23, 25)}
H_TRUE = (0.20, 0.30)              # model_results.md, "Hierarchical time fit": h and sigma_h
H_FIXED = (-0.25, 0.85)
H_SD_WIDE = 0.34
ORDERS = ("EWW", "EEW", "WWE", "WEE")
FLATS = (3, 10, 40, 75)
TURN_AT = (0.2, 0.5, 0.8)
KEY = ["alpha", "sigma_T", "h", "sigma_surv"]
PRIOR_SD = {"sigma_T": 0.02, "sigma_surv": 0.2}   # Exponential(mean m) has SD m
LADDER = ((2000, 0.95), (4000, 0.99), (8000, 0.99))
TUNE = 2000
BAR = {"S1": 0.80, "S2": (0.75, 1.2), "S3": 0.20, "S4": 0.05, "S5": 0.80, "S6": 0.70}
SAMPLING = {"rhat": 1.01, "ess": 400, "div": 0.005}
THE17 = ["Thailand", "Malaysia", "Moldova", "Hong Kong", "Cyprus", "Indonesia", "Jordan", "Kyrgyzstan", "Pakistan",
         "Greece", "Singapore", "Vietnam", "Zimbabwe", "Iran", "Azerbaijan", "Croatia", "Puerto Rico"]
TWO6 = ["Algeria", "Andorra", "Bangladesh", "Ethiopia", "Guatemala", "Morocco"]
FOUR = {"Croatia": "WEEE", "Cyprus": "WEWW", "Jordan": "WWWW", "Moldova": "WWWE"}


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1 / (1 + np.exp(-x))


def acc(eta):
    """Percent accepting from the log-odds of the 1-4 share."""
    return 100 * (1 - expit(eta))


def sharp(t):
    """fit_time.synthetic's truth: the 1-4 log-odds, accepting 15% to 70%, steepest in 1998."""
    t = np.asarray(t, dtype=float)
    return np.log(0.85 / 0.15) - (np.log(0.85 / 0.15) - np.log(0.30 / 0.70)) / (1 + np.exp(-(t - 1998) / 5))


# ---- inputs (aggregates) ---------------------------------------------------------------------------------------

def inputs():
    trend = pd.read_csv(ROOT / "estimates" / "tables" / "trend.csv")
    ctry = pd.read_csv(ROOT / "estimates" / "tables" / "countries.csv")
    curves = {k: g.set_index("year").accept_med for k, g in trend.groupby("country")}
    cs = pd.read_csv(ROOT / "data" / "coverage_surveys.csv")
    cs = cs[cs.asked & (cs.valid > 0) & cs.country.isin(THE17)]
    assert cs.country.nunique() == 17 and len(cs) == 55, (cs.country.nunique(), len(cs))
    timings = []
    for k in sorted(THE17):
        y = np.sort(cs[cs.country == k].year.values)
        if len(y) == 3:
            timings.append((k, (y[1] - y[0]) / (y[-1] - y[0])))
    assert len(timings) == 13
    import xarray as xr
    sig = []
    for k in sorted(ctry.country):
        s = xr.open_dataset(M / f"time_{k.replace(' ', '_')}.nc")
        sig.append(float(s.sigma_surv.median()))
        s.close()
    four = {}
    for k, order in FOUR.items():
        y = np.sort(cs[cs.country == k].year.values)
        four[k] = (int(y[-1] - y[0]), [(v - y[0]) / (y[-1] - y[0]) for v in y], order)
    return {"curves": curves, "span": ctry.set_index("country")[["first_year", "last_year"]], "neff": cs.neff.values,
            "timings": timings, "sigma_pool": np.array(sig), "four": four, "S003": None}


# ---- the job list ----------------------------------------------------------------------------------------------

def jobs(inp):
    rng = np.random.default_rng(SEED)
    J, rot = [], [0]
    span = inp["span"]
    def fr3():
        k, f = inp["timings"][rot[0] % 13]
        rot[0] += 1
        return [0.0, f, 1.0], k
    def window(country, S):
        a, b = int(span.loc[country, "first_year"]), int(span.loc[country, "last_year"])
        return int(rng.integers(a, b - S + 1))
    def add(**kw):
        kw["id"] = len(J)
        kw["seed"] = int(rng.integers(0, 2**31 - 1))
        kw["n"] = [float(v) for v in rng.choice(inp["neff"], size=len(kw["fracs"]))]
        kw["sigma"] = float(rng.choice(inp["sigma_pool"]))
        kw.setdefault("h", float(rng.normal(*H_TRUE)))
        J.append(kw)
    countries = sorted(inp["curves"])
    for S in SPANS:
        elig = [k for k in countries if span.loc[k, "last_year"] - span.loc[k, "first_year"] >= S]
        for k in elig:                                                       # set A
            f, tk = fr3()
            add(set="A", S=S, truth="curve", country=k, start=window(k, S), shift=0.0, fracs=f, timing=tk, order="WWW", h_sd=0.15)
        for k in rng.choice(elig, 20, replace=False):                        # set A-low
            f, tk = fr3()
            add(set="A-low", S=S, truth="curve", country=str(k), start=window(str(k), S), target=float(rng.uniform(2, 10)),
                fracs=f, timing=tk, order="WWW", h_sd=0.15)
        for at in TURN_AT:                                                   # set B
            for _ in range(10):
                f, tk = fr3()
                add(set="B", S=S, truth="sharp", start=int(round(1998 - at * S)), turn_at=at, fracs=f, timing=tk, order="WWW", h_sd=0.15)
        for lev in FLATS:                                                    # set C
            for _ in range(10):
                f, tk = fr3()
                add(set="C", S=S, truth="flat", level=lev, start=int(rng.integers(1995, 2022 - S + 1)), fracs=f, timing=tk,
                    order="WWW", h_sd=0.15)
        for order in ORDERS:                                                 # set D
            for _ in range(4):
                k = str(rng.choice(elig)); f, tk = fr3()
                add(set="D", S=S, truth="curve", country=k, start=window(k, S), shift=0.0, fracs=f, timing=tk, order=order, h_sd=H_SD_WIDE)
            for lev in (10, 40):
                f, tk = fr3()
                add(set="D", S=S, truth="flat", level=lev, start=int(rng.integers(1995, 2022 - S + 1)), fracs=f, timing=tk,
                    order=order, h_sd=H_SD_WIDE)
            for hf in H_FIXED:
                k = str(rng.choice(elig)); f, tk = fr3()
                add(set="D", S=S, truth="curve", country=k, start=window(k, S), shift=0.0, fracs=f, timing=tk, order=order,
                    h_sd=H_SD_WIDE, h=hf, h_fixed=True)
    for k4, (S4, fr, order) in inp["four"].items():                         # 4-survey series, reported
        elig = [k for k in countries if span.loc[k, "last_year"] - span.loc[k, "first_year"] >= S4]
        for _ in range(10):
            k = str(rng.choice(elig))
            add(set="4-survey", S=S4, truth="curve", country=k, start=window(k, S4), shift=0.0, fracs=fr, timing=k4, order=order,
                h_sd=H_SD_WIDE if order in ("WEEE", "WWWE") else 0.15)
    for k in countries:                                                      # the real cut-down
        for S in SPANS:
            J.append({"id": len(J), "set": "real", "S": S, "country": k, "seed": int(rng.integers(0, 2**31 - 1))})
    return J


def truth_eta(job, inp, years):
    years = np.asarray(years)
    if job["truth"] == "sharp":
        return sharp(years)
    if job["truth"] == "flat":
        return np.full(len(years), logit(1 - job["level"] / 100))
    cur = inp["curves"][job["country"]]
    e = logit(np.clip(1 - cur.reindex(years).values / 100, 1e-4, 1 - 1e-4))
    if "target" in job:                                   # A-low: shift so the window's mean accepting is the target
        from scipy.optimize import brentq
        w = np.arange(job["start"], job["start"] + job["S"] + 1)
        ew = logit(np.clip(1 - cur.reindex(w).values / 100, 1e-4, 1 - 1e-4))
        d = brentq(lambda d: acc(ew + d).mean() - job["target"], -15, 15)
        return e + d
    return e


def series(job, inp):
    rng = np.random.default_rng(job["seed"])
    S = job["S"]
    years = np.array([job["start"] + int(round(f * S)) for f in job["fracs"]])
    evs = np.array([1.0 if p == "E" else 0.0 for p in job["order"]])
    eta = truth_eta(job, inp, years) + job["h"] * (evs - 0.5) + job["sigma"] * rng.standard_t(4, len(years))
    n = np.round(job["n"])
    y = rng.binomial(n.astype(int), expit(eta)).astype(float)
    return pd.DataFrame({"year": years, "evs": evs, "n": n, "y": y, "program": np.where(evs == 1, "EVS", "WVS"),
                         "survey": [f"s{i}" for i in range(len(years))]})


# ---- fitting and scoring -----------------------------------------------------------------------------------------

def fit(c, h_sd, seed):
    import nutpie, arviz as az
    from ivs.models.time import build_time
    for k, (draws, ta) in enumerate(LADDER):
        m = build_time(c, h_sd=h_sd)
        cm = nutpie.compile_pymc_model(m, backend="numba", var_names=KEY + ["T", "accept"])
        idata = nutpie.sample(cm, draws=draws, tune=TUNE, chains=4, seed=seed, progress_bar=False, target_accept=ta, save_warmup=False)
        s1 = az.summary(idata, var_names=KEY)
        s2 = az.summary(idata, var_names=["T", "accept"])
        rh = float(max(s1.r_hat.max(), s2.r_hat.max()))
        es = float(min(s1.ess_bulk.min(), s2.ess_bulk.min()))
        dv = int(idata.sample_stats.diverging.sum()) / (draws * 4)
        ok = round(rh, 3) <= SAMPLING["rhat"] and es >= SAMPLING["ess"] and dv < SAMPLING["div"]
        if ok:
            break
    pds = idata.posterior.to_dataset() if hasattr(idata.posterior, "to_dataset") else idata.posterior
    st = pds.stack(s=("chain", "draw"))
    return st, {"attempts": k + 1, "rhat": rh, "ess": es, "div_frac": dv, "sampling_ok": bool(ok)}


def score(c, st, seed, truth_acc=None, years_eval=None):
    """As build_estimates.trend_tables: An from neutral_eta; change_pts from the grid's first to last year."""
    from build_estimates import neutral_eta, accept
    eta_n, _, _ = neutral_eta(c, st, seed)
    An = accept(eta_n)
    yrs = np.arange(int(c.year.min()), int(c.year.max()) + 1)
    out = {"An": An, "years": yrs}
    ch = An[:, -1] - An[:, 0]
    lo, med, hi = np.percentile(ch, [5, 50, 95])
    out.update(change_med=float(med), change_lo=float(lo), change_hi=float(hi),
               direction="rise" if lo > 0 else "fall" if hi < 0 else "unclear")
    for v in ("sigma_T", "sigma_surv"):
        x = st[v].values
        out[f"{v}_med"] = float(np.median(x))
        out[f"{v}_sd_ratio"] = float(np.std(x) / PRIOR_SD[v])
    return out


def run_job(job, inp):
    t0 = time.time()
    if job["set"] == "real":
        return run_real(job)
    c = series(job, inp)
    st, sd = fit(c, job["h_sd"], job["seed"] % 100000)
    sc = score(c, st, job["seed"])
    yrs = sc["years"]
    te = truth_eta(job, inp, yrs)
    ta = acc(te)
    tch = float(ta[-1] - ta[0])
    lo, hi = np.percentile(sc["An"], [5, 95], axis=0)
    r = {k: v for k, v in job.items() if k not in ("n",)}
    r.update({k: v for k, v in sc.items() if k not in ("An", "years")}, **sd)
    r.update(true_change=tch, covered=bool(sc["change_lo"] <= tch <= sc["change_hi"]),
             curve_cov=float(((ta >= lo) & (ta <= hi)).mean()), true_mean=float(ta.mean()),
             flat=job["truth"] == "flat",
             wrong=bool((sc["direction"] == "rise" and tch < 0) or (sc["direction"] == "fall" and tch > 0)),
             claim=sc["direction"] != "unclear", seconds=round(time.time() - t0, 1))
    return r


def cut(c, S):
    """3 real surveys: first and last whose years differ by the span closest to S (within 2), latest such pair; the
    middle the survey nearest the midpoint strictly between them."""
    c = c.sort_values(["year", "survey"]).reset_index(drop=True)
    best = None
    for i in range(len(c)):
        for j in range(len(c)):
            d = c.year[j] - c.year[i]
            if d <= 0 or abs(d - S) > 2:
                continue
            mid = c[(c.year > c.year[i]) & (c.year < c.year[j])]
            if not len(mid):
                continue
            key = (abs(d - S), -c.year[j], -c.year[i])
            if best is None or key < best[0]:
                m = (mid.year - (c.year[i] + c.year[j]) / 2).abs().sort_values(kind="stable").index[0]
                best = (key, [i, m, j])
    return None if best is None else c.loc[best[1]].reset_index(drop=True)


def run_real(job):
    import xarray as xr
    from build_estimates import overlap, time_fit, neutral_eta, accept, countries as keys
    k = job["country"]
    allc = pd.read_parquet(ROOT / "data" / "cells_time.parquet")
    full = allc[allc.country == k].reset_index(drop=True)
    cc = cut(full, job["S"])
    r = {"id": job["id"], "set": "real", "S": job["S"], "country": k}
    if cc is None:
        r["skipped"] = "no pair of surveys within 2 years of the span with one between"
        return r
    s003 = int(keys().set_index("country").S003[k])
    seq_full = overlap(full) == "sequential"
    fc, fs, _ = time_fit(k, seq_full)
    en, _, _ = neutral_eta(fc, fs, s003)
    A = accept(en)
    y0 = int(fc.year.min())
    t0, t1 = int(cc.year.iloc[0]), int(cc.year.iloc[-1])
    ref = A[:, t1 - y0] - A[:, t0 - y0]
    rlo, rmed, rhi = np.percentile(ref, [5, 50, 95])
    rdir = "rise" if rlo > 0 else "fall" if rhi < 0 else "unclear"
    h_sd = H_SD_WIDE if overlap(cc) == "sequential" else 0.15
    st, sd = fit(cc[["year", "evs", "n", "y", "program", "survey"]], h_sd, job["seed"] % 100000)
    sc = score(cc, st, s003)
    r.update({kk: v for kk, v in sc.items() if kk not in ("An", "years")}, **sd)
    r.update(years=[int(v) for v in cc.year], span=t1 - t0, programs="".join(p[0] for p in cc.program), h_sd=h_sd,
             ref_med=float(rmed), ref_lo=float(rlo), ref_hi=float(rhi), ref_direction=rdir,
             covers_ref=bool(sc["change_lo"] <= rmed <= sc["change_hi"]), agree=sc["direction"] == rdir,
             sign_disagree=bool({sc["direction"], rdir} == {"rise", "fall"}),
             width_ratio=float((sc["change_hi"] - sc["change_lo"]) / (rhi - rlo)))
    return r


def run(shard, shards):
    inp = inputs()
    J = jobs(inp)
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"shard_{shard}.jsonl"
    done = set()
    if f.exists():
        done = {json.loads(l)["id"] for l in f.read_text().splitlines() if l.strip()}
    mine = [j for j in J if j["id"] % shards == shard and j["id"] not in done]
    print(f"shard {shard}: {len(mine)} of {len(J)} jobs to do", flush=True)
    for j in mine:
        r = run_job(j, inp)
        with open(f, "a") as fh:
            fh.write(json.dumps(r, default=float) + "\n")
    print(f"shard {shard} done", flush=True)


# ---- summary -------------------------------------------------------------------------------------------------------

def se_bar(p, n):
    return float(np.sqrt(p * (1 - p) / n)) if n else None


def slope(x, y):
    x, y = np.asarray(x), np.asarray(y)
    b = np.polyfit(x, y, 1)[0]
    res = y - np.polyval(np.polyfit(x, y, 1), x)
    se = np.sqrt(res.var(ddof=2) / ((x - x.mean()) ** 2).sum())
    return float(b), float(se)


def clustered(v):
    v = np.asarray(v)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


def bars(df):
    """S1-S7 for one span cell of the synthetic sets."""
    out = {}
    a = df[df.set.isin(["A", "A-low", "B", "C"])]
    out["S1"] = {"n": len(a), "value": float(a.covered.mean()), "se": se_bar(BAR["S1"], len(a)), "bar": f">= {BAR['S1']}",
                 "pass": bool(a.covered.mean() >= BAR["S1"])}
    al = df[df.set.isin(["A", "A-low"])]
    b, se = slope(al.change_med, al.true_change)
    out["S2"] = {"n": len(al), "value": b, "se": se, "bar": f"in {list(BAR['S2'])}", "pass": bool(BAR["S2"][0] <= b <= BAR["S2"][1])}
    c = df[df.set == "C"]
    out["S3"] = {"n": len(c), "value": float(c.claim.mean()), "se": se_bar(BAR["S3"], len(c)), "bar": f"<= {BAR['S3']}",
                 "pass": bool(c.claim.mean() <= BAR["S3"])}
    w = df[df.set.isin(["A", "A-low", "B"])]
    out["S4"] = {"n": len(w), "value": float(w.wrong.mean()), "se": se_bar(BAR["S4"], len(w)), "bar": f"<= {BAR['S4']}",
                 "pass": bool(w.wrong.mean() <= BAR["S4"])}
    m, s = clustered(al.curve_cov)
    out["S5"] = {"n": len(al), "value": m, "se": s, "bar": f">= {BAR['S5']}", "pass": bool(m >= BAR["S5"])}
    bb = df[df.set == "B"]
    m, s = clustered(bb.curve_cov)
    out["S6"] = {"n": len(bb), "value": m, "se": s, "bar": f">= {BAR['S6']}", "pass": bool(m >= BAR["S6"])}
    allf = df[df.set.isin(["A", "A-low", "B", "C"])]
    out["S7"] = {"n": len(allf), "value": float(allf.sampling_ok.mean()), "se": None, "bar": "every fit passes",
                 "pass": bool(allf.sampling_ok.all()), "escalated": int((allf.attempts > 1).sum())}
    return out


def set_d(d):
    out = {"S1": {"n": len(d), "value": float(d.covered.mean()), "se": se_bar(BAR["S1"], len(d)), "pass": bool(d.covered.mean() >= BAR["S1"])}}
    fl = d[d.flat]
    out["S3"] = {"n": len(fl), "value": float(fl.claim.mean()), "se": se_bar(BAR["S3"], len(fl)), "pass": bool(fl.claim.mean() <= BAR["S3"])}
    nf = d[~d.flat]
    out["S4"] = {"n": len(nf), "value": float(nf.wrong.mean()), "se": se_bar(BAR["S4"], len(nf)), "pass": bool(nf.wrong.mean() <= BAR["S4"])}
    out["S7"] = {"n": len(d), "value": float(d.sampling_ok.mean()), "pass": bool(d.sampling_ok.all())}
    out["pass"] = all(v["pass"] for v in out.values() if isinstance(v, dict))
    by = {}
    for o, g in d.groupby("order"):
        by[o] = {"n": len(g), "coverage": float(g.covered.mean()), "false_claims": float(g[g.flat].claim.mean()),
                 "wrong_sign": float(g[~g.flat].wrong.mean()), "fixed_h_coverage": float(g[g.get("h_fixed", False) == True].covered.mean())
                 if "h_fixed" in g and (g.h_fixed == True).any() else None}
    out["by_order"] = by
    fx = d[d.get("h_fixed", pd.Series(False, index=d.index)) == True]
    out["fixed_h"] = {str(h): {"n": len(g), "coverage": float(g.covered.mean()), "wrong_sign": float(g.wrong.mean())} for h, g in fx.groupby("h")}
    return out


def option_b(inp, S, rng, pairs=10000, M=2000):
    """The two-survey interval (plan, option b), checked by Monte Carlo at span S."""
    import xarray as xr
    hs = xr.open_dataset(M_HIER).sigma_surv.values.ravel()
    span = inp["span"]
    countries = [k for k in sorted(inp["curves"]) if span.loc[k, "last_year"] - span.loc[k, "first_year"] >= S]
    wA, wL, wC = len(countries), 20, 40
    rows = []
    for i in range(pairs):
        u = rng.uniform() * (wA + wL + wC)
        if u < wA + wL:
            k = str(rng.choice(countries))
            st = int(rng.integers(span.loc[k, "first_year"], span.loc[k, "last_year"] - S + 1))
            job = {"truth": "curve", "country": k, "start": st, "S": S}
            if u >= wA:
                job["target"] = float(rng.uniform(2, 10))
            kind = "A" if u < wA else "A-low"
        else:
            job = {"truth": "flat", "level": float(rng.choice(FLATS)), "start": 2000, "S": S}
            kind = "C"
        yrs = np.array([job["start"], job["start"] + S])
        te = truth_eta(job, inp, yrs)
        diff = rng.uniform() < 0.5
        if diff:
            evs = np.array([1.0, 0.0]) if rng.uniform() < 0.5 else np.array([0.0, 1.0])
            v = rng.uniform()
            h = H_FIXED[0] if v < 0.125 else H_FIXED[1] if v < 0.25 else float(rng.normal(*H_TRUE))
        else:
            evs, h = np.zeros(2), float(rng.normal(*H_TRUE))
        sig = float(rng.choice(inp["sigma_pool"]))
        n = np.round(rng.choice(inp["neff"], 2))
        eta = te + h * (evs - 0.5) + sig * rng.standard_t(4, 2)
        y = rng.binomial(n.astype(int), expit(eta))
        p = np.clip(y / n, 0.5 / n, 1 - 0.5 / n)
        se = np.sqrt(1 / (n * p * (1 - p)))
        sm = rng.choice(hs, (M, 1))
        lev = logit(p)[None, :] - rng.normal(0, 1, (M, 2)) * se[None, :] - sm * rng.standard_t(4, (M, 2)) \
            - rng.normal(0.35, H_SD_WIDE, (M, 1)) * (evs - 0.5)[None, :]
        ch = acc(lev[:, 1]) - acc(lev[:, 0])
        lo, hi = np.percentile(ch, [5, 95])
        tch = float(acc(te[1]) - acc(te[0]))
        dirn = "rise" if lo > 0 else "fall" if hi < 0 else "unclear"
        rows.append({"kind": kind, "diff_programs": diff, "flat": kind == "C", "covered": lo <= tch <= hi,
                     "claim": dirn != "unclear", "wrong": (dirn == "rise" and tch < 0) or (dirn == "fall" and tch > 0),
                     "big_shock": sig > 0.3})
    d = pd.DataFrame(rows)
    def b(g):
        fl, nf = g[g.flat], g[~g.flat]
        return {"n": len(g), "S1": float(g.covered.mean()), "S3": float(fl.claim.mean()), "S4": float(nf.wrong.mean()),
                "pass": bool(g.covered.mean() >= BAR["S1"] and fl.claim.mean() <= BAR["S3"] and nf.wrong.mean() <= BAR["S4"])}
    return {"all": b(d), "same_program": b(d[~d.diff_programs]), "different_programs": b(d[d.diff_programs]),
            "shock_scale_over_0.3": {"n": int(d.big_shock.sum()), "coverage": float(d[d.big_shock].covered.mean())}}


M_HIER = M / "time_hier.nc"


def levels17():
    """The 17's survey shares (weighted percent accepting, 5-10 among valid), aggregates only."""
    from ivs.explore import analysis_frame, ODD_SCALE
    d = analysis_frame(selected_only=False)
    d = d[d.valid & d.country.isin(THE17 + TWO6) & ~d.survey.isin(ODD_SCALE)]
    d["acc"] = d.F118.between(5, 10).astype(float)
    g = d.groupby(["country", "survey", "program", "year"]).apply(
        lambda x: pd.Series({"respondents": len(x), "accept_pct": 100 * (x.S017 * x.acc).sum() / x.S017.sum()}), include_groups=False)
    return g.reset_index()


def summary():
    inp = inputs()
    recs = []
    for f in sorted(OUT.glob("shard_*.jsonl")):
        recs += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    df = pd.DataFrame(recs)
    nj = len(jobs(inp))
    assert len(df) == nj and df.id.nunique() == nj, f"{len(df)} records of {nj} jobs"
    syn = df[df.set != "real"].copy()
    for col in ("flat", "covered", "claim", "wrong", "sampling_ok"):
        syn[col] = syn[col].astype(bool)
    syn["h_fixed"] = syn.get("h_fixed", False)
    syn["h_fixed"] = syn.h_fixed.fillna(False).astype(bool)
    res = {"frozen_at": "f801338", "jobs": nj, "cells": {}}
    table = []
    for S in SPANS:
        b = bars(syn[syn.S == S])
        res["cells"][str(S)] = b
        for k, v in b.items():
            table.append({"span_cell": S, "check": k, "replicates": v["n"], "value": round(v["value"], 4),
                          "mc_se": None if v["se"] is None else round(v["se"], 4), "bar": v["bar"], "result": "PASS" if v["pass"] else "FAIL"})
    d = syn[syn.set == "D"]
    res["SD"] = set_d(d)
    for k in ("S1", "S3", "S4", "S7"):
        v = res["SD"][k]
        table.append({"span_cell": "D pooled", "check": f"SD:{k}", "replicates": v["n"], "value": round(v["value"], 4),
                      "mc_se": None if v.get("se") is None else round(v["se"], 4), "bar": {"S1": ">= 0.8", "S3": "<= 0.2", "S4": "<= 0.05", "S7": "every fit passes"}[k],
                      "result": "PASS" if v["pass"] else "FAIL"})
    res["SD_by_span"] = {str(S): {"n": len(g), "coverage": float(g.covered.mean()), "false_claims": float(g[g.flat].claim.mean()),
                                  "wrong_sign": float(g[~g.flat].wrong.mean())} for S, g in d.groupby("S")}
    f4 = syn[syn.set == "4-survey"]
    res["four_survey"] = {k: {"n": len(g), "span": int(g.S.iloc[0]), "coverage": float(g.covered.mean()),
                              "curve_coverage": float(g.curve_cov.mean()), "wrong_sign": float(g.wrong.mean()),
                              "sampling_ok": float(g.sampling_ok.mean())} for k, g in f4.groupby("timing")}
    # priors against posteriors
    pp = {}
    for (S, st), g in syn.groupby(["S", "set"]):
        pp[f"{st} {S}"] = {v: {"posterior_median": float(g[f"{v}_med"].median()), "sd_over_prior_sd": float(g[f"{v}_sd_ratio"].median())}
                           for v in ("sigma_T", "sigma_surv")}
    res["priors"] = pp
    res["priors_pooled"] = {v: {"posterior_median": float(syn[f"{v}_med"].median()), "sd_over_prior_sd_median": float(syn[f"{v}_sd_ratio"].median()),
                                "prior_mean": PRIOR_SD[v]} for v in ("sigma_T", "sigma_surv")}
    res["truth_sigma_vs_posterior"] = {"corr": float(np.corrcoef(syn.sigma, syn.sigma_surv_med)[0, 1]),
                                       "coverage_big_shock": float(syn[(syn.sigma > 0.3) & syn.set.isin(["A", "A-low", "B", "C"])].covered.mean()),
                                       "n_big_shock": int(((syn.sigma > 0.3) & syn.set.isin(["A", "A-low", "B", "C"])).sum())}
    # real cut-down
    real = df[df.set == "real"]
    rr = (real[real.get("skipped").isna()] if "skipped" in real else real).copy()
    for col in ("covers_ref", "agree", "sign_disagree", "sampling_ok"):
        rr[col] = rr[col].astype(bool)
    res["real"] = {"fits": len(rr), "skipped": int(real.get("skipped").notna().sum()) if "skipped" in real else 0, "by_span": {}}
    for S, g in rr.groupby("S"):
        res["real"]["by_span"][str(S)] = {"n": len(g), "covers_full_median": float(g.covers_ref.mean()), "direction_agrees": float(g.agree.mean()),
                                         "sign_disagree": float(g.sign_disagree.mean()), "width_ratio_median": float(g.width_ratio.median()),
                                         "sampling_ok": float(g.sampling_ok.mean()), "cut_stated": float((g.direction != "unclear").mean()),
                                         "full_stated": float((g.ref_direction != "unclear").mean())}
    res["real"]["pooled"] = {"covers_full_median": float(rr.covers_ref.mean()), "sign_disagree": float(rr.sign_disagree.mean()),
                             "direction_agrees": float(rr.agree.mean()), "width_ratio_median": float(rr.width_ratio.median())}
    res["real"]["flag_to_allen"] = bool(rr.sign_disagree.mean() > 0.05)
    # option b
    rng = np.random.default_rng(SEED + 1)
    res["option_b"] = {str(S): option_b(inp, S, rng) for S in SPANS}
    for S in SPANS:
        v = res["option_b"][str(S)]["all"]
        table.append({"span_cell": S, "check": "option b", "replicates": v["n"], "value": round(v["S1"], 4), "mc_se": round(se_bar(0.8, v["n"]), 4),
                      "bar": f"S1 >= 0.8 ({v['S1']:.3f}); S3 <= 0.2 ({v['S3']:.3f}); S4 <= 0.05 ({v['S4']:.3f})", "result": "PASS" if v["pass"] else "FAIL"})
    # the 17's levels and spans, and the decision rules
    lv = levels17()
    res["levels"] = {k: {"surveys": [f"{r.program} {int(r.year)}: {r.accept_pct:.1f}" for r in g.sort_values("year").itertuples()]}
                     for k, g in lv.groupby("country")}
    from build_estimates import overlap
    dec = {}
    cs = pd.read_csv(ROOT / "data" / "coverage_surveys.csv")
    cs = cs[cs.asked & (cs.valid > 0)]
    for k in THE17:
        s = cs[cs.country == k]
        sp = int(s.year.max() - s.year.min())
        cell = next(S for S, (a, b) in CELL.items() if a <= sp <= b)
        ov = overlap(s.assign(program=s.program))
        cell_ok = all(v["pass"] for v in res["cells"][str(cell)].values())
        seq_ok = res["SD"]["pass"] if ov == "sequential" else True
        curve = cell_ok and seq_ok
        ob = res["option_b"][str(cell)]["all"]["pass"]
        dec[k] = {"span": sp, "cell": cell, "programs_overlap": ov, "cell_pass": cell_ok, "sequential_pass": seq_ok,
                  "result": "curve" if curve else ("point-to-point change" if ob else "neither passes: for Allen")}
    for k in TWO6:
        s = cs[cs.country == k]
        sp = int(s.year.max() - s.year.min())
        cell = next(S for S, (a, b) in CELL.items() if a <= sp <= b)
        ob = res["option_b"][str(cell)]["all"]["pass"]
        dec[k] = {"span": sp, "cell": cell, "result": "point-to-point change" if ob else "option b fails: for Allen"}
    res["decision"] = dec
    (M / "short_series_checks.json").write_text(json.dumps(res, indent=1, default=float))
    pd.DataFrame(table).to_csv(ROOT / "planning" / "short_series_results.csv", index=False)
    print(pd.DataFrame(table).to_string(index=False))
    print(json.dumps({k: res[k] for k in ("SD", "four_survey", "priors_pooled", "truth_sigma_vs_posterior", "real")}, indent=1, default=float))
    print(json.dumps(res["option_b"], indent=1))
    print(json.dumps(res["decision"], indent=1))
    print(json.dumps(res["levels"], indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "summary", "count"])
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.shard, a.shards)
    elif a.cmd == "count":
        J = jobs(inputs())
        print(pd.Series([j["set"] + " " + str(j["S"]) for j in J]).value_counts().sort_index().to_string(), "\ntotal", len(J))
    else:
        summary()


if __name__ == "__main__":
    main()
