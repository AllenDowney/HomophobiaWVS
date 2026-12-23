"""The checks before release of the estimates dataset (planning/estimates_v01.md, section 6).

    python scripts/check_estimates.py [--skip-rebuild]

Prints PASS, FAIL, PENDING (a table from ivs/drift.py not there yet) or SANITY (reported, never failing) for
each check, and exits 1 if any check fails. Check 9 rebuilds into a temporary directory and compares.
"""
import argparse, filecmp, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd, yaml

E = ROOT / "estimates"
T = E / "tables"
BAR = {"rhat": 1.01, "ess": 400, "div": 0.005}
KEYCOLS = {"trend": ["iso3", "year"], "countries": ["iso3"], "age_latest": ["iso3", "age_band"],
           "offsets": ["offset", "scope", "method"], "survey_flags": ["survey", "flag_kind", "flag"],
           "owid_years": ["iso3", "year"], "owid_ready": ["entity", "year"], "gai_comparison": ["iso3"],
           "who_changed": ["scope", "fit", "f", "interval"], "surveys": ["survey"], "calibration": ["quantity"], "drift": ["scope", "variant", "f", "horizon"],
           "within_cohort": ["scope"], "cohorts": ["iso3", "birth_decade", "year"], "two_models": ["iso3", "year"],
           "period_turn": ["quantity", "year_start"], "survey_details": ["survey"],
           "countries_more": ["iso3"], "trend_more": ["iso3", "year"], "surveys_more": ["survey"], "age_latest_more": ["iso3", "age_band"]}
results = []


def report(n, name, status, detail=""):
    results.append((n, name, status, detail))
    print(f"[{status}] {n}. {name}" + (f": {detail}" if detail else ""))


def load():
    cb = yaml.safe_load((E / "codebook.yaml").read_text())
    tabs = {}
    for p in sorted(T.glob("*.csv")):
        st = {c: str for c, e in cb.get(p.stem, {}).items() if e["type"] == "string"}
        tabs[p.stem] = pd.read_csv(p, keep_default_na=False, na_values=[""], dtype=st)
    prov = json.loads((E / "provenance.json").read_text())
    return tabs, cb, prov


def drift_module():
    try:
        from ivs import drift
        drift.who_changed, drift.check_drift
        return drift
    except (ImportError, AttributeError):
        return None


def check_fits(prov):
    bad, n = [], 0
    for d in prov["diagnostics"]:
        j = json.loads((ROOT / d).read_text())
        rh = max(v for k, v in j.items() if k.startswith("max_rhat"))
        es = min(v for k, v in j.items() if k.startswith("min_ess_bulk"))
        dv = j["div_frac"]
        n += 1
        if not (round(rh, 3) <= BAR["rhat"] and es >= BAR["ess"] and dv < BAR["div"]):
            bad.append(f"{Path(d).name} (rhat {rh:.3f}, ess {es:.0f}, div {dv:.4f})")
    missing = [f for f in prov["fits"] if f.endswith(".nc") and not any(
        Path(d).name.startswith(Path(f).name.replace("_scalars.nc", "").replace(".nc", "")) for d in prov["diagnostics"])]
    report(1, "fits pass the bar", "FAIL" if bad or missing else "PASS",
           f"{n} diag files; failing {bad}; fits without a diag {missing}" if bad or missing else f"{n} diag files")


def post1_numbers(countries):
    """Post 1's numbers recomputed from post 1's own fits (time_<Country>.nc, never the _wide refits), as
    scripts/time_summary.py does."""
    import xarray as xr
    from ivs.models.time import accept_draws
    M = ROOT / "data" / "models"
    out = {}
    for k in countries:
        n = k.replace(" ", "_")
        c = pd.read_parquet(M / f"time_{n}_cells.parquet")
        A = accept_draws(xr.open_dataset(M / f"time_{n}.nc"), c)
        pdc = 10 * (A[:, -1] - A[:, 0]) / int(c.year.max() - c.year.min())
        out[k] = {"lo": round(float(np.percentile(pdc, 5)), 2), "med": round(float(np.median(pdc)), 2),
                  "first": float(np.median(A[:, 0])), "last": float(np.median(A[:, -1]))}
    return out


def check_published(tabs):
    c, t = tabs["countries"], tabs["trend"]
    p1 = post1_numbers(c.country)
    up = sum(v["lo"] > 0 for v in p1.values())
    med = float(np.median([v["med"] for v in p1.values()]))
    r5 = lambda x: int(np.floor(x + 0.5))
    us = (r5(p1["United States"]["first"]), r5(p1["United States"]["last"]))
    jp = (r5(p1["Japan"]["first"]), r5(p1["Japan"]["last"]))
    ok = up == 46 and round(med, 1) == 10.1 and us == (26, 68) and jp == (20, 79)
    report(2, "post 1's numbers, from post 1's fits", "PASS" if ok else "FAIL",
           f"rising {up} (46), median {med:.2f}/decade (10.1), US {us} (26, 68), Japan {jp} (20, 79)")
    # the published numbers beside them; for trend_fit == time they must equal post 1's
    same = c[c.trend_fit == "time"]
    diff = [k for k in same.country if abs(same.set_index("country").change_per_decade_surveyed_med[k] - p1[k]["med"]) > 0.011]
    sup = int((c.change_per_decade_surveyed_lo90 > 0).sum())
    nup = int((c.change_pts_lo90 > 0).sum())
    wide = "; ".join(f"{r.country} {r.change_per_decade_med:+.1f} [{r.change_per_decade_lo90:+.1f}, {r.change_per_decade_hi90:+.1f}]/decade "
                     f"{r.change_direction} (post 1: {p1[r.country]['med']:+.1f}, lo {p1[r.country]['lo']:+.1f})"
                     for r in c[c.trend_fit == "time_wide"].itertuples())
    report(2, "published numbers beside post 1's (countries on post 1's fits must match)", "FAIL" if diff else "PASS",
           f"mismatches {diff}; at the surveyed level rising {sup}, median {np.median(c.change_per_decade_surveyed_med):.2f}; "
           f"program-neutral rising {nup}, median {np.median(c.change_per_decade_med):.2f}; wide-prior countries: {wide}")
    if "who_changed" not in tabs:
        report(2, "who_changed reproduces 50.8% at f = 0", "PENDING", "who_changed.csv not built (ivs/drift.py)")
        return
    w = tabs["who_changed"]
    p = w[(w.scope == "equal_country_mean_55") & (w.f == 0) & (w.fit == "dated")]
    got = {r.interval: r.cohort_share_med for r in p.itertuples()}
    ok = set(got) == {"model", "clustered"} and all(abs(v - 0.508) <= 0.001 for v in got.values())
    report(2, "who_changed reproduces 50.8% at f = 0", "PASS" if ok else "FAIL", str({k: round(v, 4) for k, v in got.items()}))
    s = w[(w.scope == "equal_country_mean_55") & (w.f == 0) & (w.interval == "model")].set_index("fit").cohort_share_med
    ok = round(s.get("survey_year", 0), 2) == 0.51 and round(s.get("survey_year_dk", 0), 2) == 0.44
    report(2, "who_changed DK sensitivity reproduces 51% to 44% (survey-year fits)", "PASS" if ok else "FAIL", str(s.round(4).to_dict()))
    cal = tabs["calibration"].set_index("quantity").value
    report(2, "calibration: sharp-turn band coverage is post 1's 71%", "PASS" if round(cal["sharp_turn_band_coverage"], 2) == 0.71 else "FAIL",
           f"{cal['sharp_turn_band_coverage']}")


def check_keys(tabs):
    probs = []
    c = tabs["countries"]
    wpp = pd.read_csv(ROOT / "data" / "wpp" / "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz", usecols=["ISO3_code"],
                      low_memory=False).ISO3_code.dropna().unique()
    ents = set(pd.read_csv(ROOT / "planning" / "owid_entities.csv", keep_default_na=False).owid_entity) - {""}
    if len(c) != 55 or c.iso3.nunique() != 55:
        probs.append(f"{len(c)} rows, {c.iso3.nunique()} iso3")
    if not c.iso3.isin(wpp).all():
        probs.append(f"iso3 not in WPP: {list(c.iso3[~c.iso3.isin(wpp)])}")
    iso, iso_more = set(c.iso3), set(tabs["countries_more"].iso3)
    if iso & iso_more:
        probs.append(f"countries_more overlaps countries: {sorted(iso & iso_more)}")
    if not tabs["countries_more"].iso3.isin(wpp).all():
        probs.append("countries_more: iso3 not in WPP")
    for name, df in tabs.items():
        if "iso3" in df and not set(df.iso3).issubset(iso_more if name.endswith("_more") else iso):
            probs.append(f"{name}: unknown iso3")
        for col in ("owid_entity", "entity"):
            if col in df and not set(df[col]).issubset(ents):
                probs.append(f"{name}: {col} not in OWID's list")
        if df.duplicated(KEYCOLS[name]).any():
            probs.append(f"{name}: duplicate keys {KEYCOLS[name]}")
        first = "iso3" if "iso3" in df else KEYCOLS[name][0]
        if list(df.sort_values(first, kind="stable").index) != list(df.index):
            probs.append(f"{name}: not sorted by {first}")
    span = c.set_index("iso3")[["first_year", "last_year"]]
    t = tabs["trend"].join(span, on="iso3")
    if ((t.year < t.first_year) | (t.year > t.last_year)).any():
        probs.append("trend: a year outside its span")
    n = t.groupby("iso3").size()
    if not (n == span.last_year - span.first_year + 1).all():
        probs.append("trend: a span with missing years")
    span = tabs["countries_more"].set_index("iso3")[["first_year", "last_year"]]
    t = tabs["trend_more"].join(span, on="iso3")
    if ((t.year < t.first_year) | (t.year > t.last_year)).any():
        probs.append("trend_more: a year outside its span")
    n = t.groupby("iso3").size()
    if not (n == (span.last_year - span.first_year + 1).reindex(n.index)).all():
        probs.append("trend_more: a span with missing years")
    report(3, "keys", "FAIL" if probs else "PASS", "; ".join(probs))


def check_values(tabs, cb):
    probs = []
    for name, df in tabs.items():
        for col, e in cb[name].items():
            if col not in df:
                continue
            x = df[col]
            if x.isna().any() and not e.get("nullable"):
                probs.append(f"{name}.{col}: {int(x.isna().sum())} missing")
            v = x.dropna()
            if "range" in e and len(v):
                lo, hi = e["range"]
                if (v < lo).any() or (v > hi).any():
                    probs.append(f"{name}.{col}: outside [{lo}, {hi}] ({v.min()}, {v.max()})")
            if "values" in e and not set(v.astype(str) if e["type"] == "boolean" else v).issubset(
                    set(map(str, e["values"])) if e["type"] == "boolean" else set(e["values"])):
                probs.append(f"{name}.{col}: values {sorted(set(v) - set(e['values']))[:5]}")
        for col in df:
            if col.endswith("_med"):
                b = col[:-4]
                if f"{b}_lo90" in df and f"{b}_hi90" in df:
                    m = df[[f"{b}_lo90", col, f"{b}_hi90"]].dropna()
                    if ((m.iloc[:, 0] > m.iloc[:, 1] + 1e-9) | (m.iloc[:, 1] > m.iloc[:, 2] + 1e-9)).any():
                        probs.append(f"{name}.{b}: lo90 <= med <= hi90 fails")
        if {"estimate", "lo90", "hi90"} <= set(df):
            if ((df.lo90 > df.estimate + 1e-9) | (df.estimate > df.hi90 + 1e-9)).any():
                probs.append(f"{name}: lo90 <= estimate <= hi90 fails")
        for lo_, mid, hi_ in (("accept_lo90", "accept_pct", "accept_hi90"),):
            if {lo_, mid, hi_} <= set(df) and ((df[lo_] > df[mid]) | (df[mid] > df[hi_])).any():
                probs.append(f"{name}: {lo_} <= {mid} <= {hi_} fails")
    report(4, "values (ranges, intervals, missing only where documented)", "FAIL" if probs else "PASS", "; ".join(probs))


def check_small(tabs):
    for a, c, s, tag in ((tabs["age_latest"], tabs["countries"], None, ""),
                         (tabs["age_latest_more"], tabs["countries_more"], tabs["surveys_more"], " (the 23, 0.4.0)")):
        small_one(a, c, s, tag)


def small_one(a, c, s, tag):
    probs = []
    if s is not None:
        if (s[s.accept_pct.notna()].respondents < 30).any() or (s[s.dk_pct.notna()].respondents < 30).any():
            probs.append("surveys_more: a share published under 30 respondents")
    if (a.respondents < 30).any():
        probs.append("age_latest has a band under 30")
    have = set(zip(a.survey, a.age_band))
    for r in c.itertuples():
        complete = (r.gap_survey, "18-29") in have and (r.gap_survey, "70+") in have
        if complete == pd.isna(r.gap_young_old_med):
            probs.append(f"{r.iso3}: gap {'NA with both bands published' if complete else 'computed from a suppressed band'}")
        if not (a[(a.iso3 == r.iso3)].survey == r.gap_survey).all():
            probs.append(f"{r.iso3}: age_latest and the gap use different surveys")
    report(5, "small cells" + tag, "FAIL" if probs else "PASS",
           "; ".join(probs) or f"{len(a)} bands published; {int(c.gap_young_old_med.isna().sum())} gaps NA")


def check_new(tabs):
    """Estimates 0.1.1: the surveys table against trend and countries; region against who_changed; programs_overlap."""
    s, t, c, w = tabs["surveys"], tabs["trend"], tabs["countries"], tabs["who_changed"]
    probs = []
    u = s[s.used == 1]
    by_year = u.groupby(["iso3", "year"]).size()
    ty = t.set_index(["iso3", "year"]).surveys_in_year
    if not by_year.reindex(ty.index, fill_value=0).eq(ty).all() or not set(by_year.index) <= set(ty.index):
        probs.append("used surveys by year disagree with trend.surveys_in_year")
    cnt = u.groupby(["iso3", "program"]).size().unstack(fill_value=0).reindex(c.iso3, fill_value=0)
    if not ((cnt.get("WVS", 0).values == c.surveys_wvs.values).all() and (cnt.get("EVS", 0).values == c.surveys_evs.values).all()):
        probs.append("used surveys by program disagree with countries.surveys_wvs/evs")
    if ((s.used == 0) == s.not_used_reason.isna()).any():
        probs.append("not_used_reason missing or set on a used survey")
    if ((s.respondents < 30) | (s.not_used_reason == "odd_scale")).sum() != s.accept_pct.isna().sum() or (s[s.accept_pct.notna()].respondents < 30).any():
        probs.append("a share published under 30 respondents, or withheld above")
    flagged = set(tabs["survey_flags"].survey)
    if not flagged <= set(s.survey):
        probs.append(f"flagged surveys missing from surveys.csv: {sorted(flagged - set(s.survey))}")
    reg = w[w.level == "region"].drop_duplicates("scope").set_index("scope").n_countries
    if not c.region.value_counts().sort_index().equals(reg.sort_index().rename("count")):
        probs.append(f"region counts {c.region.value_counts().to_dict()} disagree with who_changed {reg.to_dict()}")
    for r in c.itertuples():
        cs = u[u.iso3 == r.iso3]
        wy, ey = cs[cs.program == "WVS"].year.values, cs[cs.program == "EVS"].year.values
        exp = "one_program" if not len(wy) or not len(ey) else \
            "close" if (np.abs(wy[:, None] - ey[None, :]) <= 1).any() else \
            "sequential" if wy.max() < ey.min() or ey.max() < wy.min() else "interleaved"
        if exp != r.programs_overlap:
            probs.append(f"{r.iso3}: programs_overlap {r.programs_overlap}, expected {exp}")
    never = sorted(c.country[c.programs_overlap == "sequential"])
    report(10, "surveys table, region and programs_overlap (0.1.1)", "FAIL" if probs else "PASS",
           "; ".join(probs) or f"{len(s)} surveys, {len(u)} used; sequential: {never}; " + str(c.programs_overlap.value_counts().to_dict()))


def check_drift(tabs):
    d = drift_module()
    if d is None or "drift" not in tabs:
        report(6, "drift", "PENDING", "ivs/drift.py or drift.csv not there yet")
        return
    res = d.check_drift(tabs["drift"])
    bad = {k: v for k, v in res.items() if not v["pass"]}
    report(6, "drift (purple's check_drift)", "FAIL" if bad else "PASS",
           "; ".join(f"{k}: {v.get('detail', '')}" for k, v in (bad or res).items()))


def check_flags(tabs):
    f = tabs["survey_flags"]
    probs = []
    doc, mod = f[f.flag_kind == "documented"], f[f.flag_kind == "model"]
    if (doc.source.fillna("").str.strip() == "").any():
        probs.append("a documented flag with no source")
    if (mod.flag != "survey_shock").any() or (doc.flag == "survey_shock").any():
        probs.append("a flag of the wrong kind")
    if (mod.p_exceed < 0.9).any():
        probs.append("a model flag below the rule")
    report(7, "flags", "FAIL" if probs else "PASS", "; ".join(probs) or
           f"{len(doc)} documented, {len(mod)} model ({' '.join(mod.survey)})")
    sw = ((f.survey == "WVS:7521996") & (f.flag_kind == "model")).any()
    hu = ((f.survey == "EVS:3481999") & (f.flag_kind == "model")).any()
    report(7, "sanity: Sweden 1996 (corrected) has no model flag; Hungary 1999 has one", "SANITY",
           f"Sweden 1996 model flag: {'yes' if sw else 'no'}; Hungary 1999 model flag: {'yes' if hu else 'no'}")


def check_codebook(tabs, cb):
    probs = []
    if set(cb) != set(tabs):
        probs.append(f"tables {sorted(set(tabs) ^ set(cb))} in only one of codebook and tables/")
    for name, df in tabs.items():
        cols = set(cb.get(name, {}))
        if cols != set(df.columns):
            probs.append(f"{name}: columns not in codebook {sorted(set(df.columns) - cols)}; entries with no column {sorted(cols - set(df.columns))}")
        for col, e in cb.get(name, {}).items():
            if col not in df:
                continue
            v = df[col].dropna()
            ty = e["type"]
            ok = (ty == "string" and all(isinstance(x, str) for x in v)) or \
                 (ty == "integer" and pd.api.types.is_numeric_dtype(v) and (v == np.round(v)).all()) or \
                 (ty == "number" and pd.api.types.is_numeric_dtype(v)) or \
                 (ty == "boolean" and set(v.astype(str)) <= {"True", "False"})
            if not ok:
                probs.append(f"{name}.{col}: not {ty}")
            if not e.get("definition") or "unit" not in e:
                probs.append(f"{name}.{col}: no definition or unit")
    report(8, "codebook", "FAIL" if probs else "PASS", "; ".join(probs))


def check_rebuild(skip):
    probs = []
    if skip:
        report(9, "rebuild gives identical files", "PENDING", "skipped (--skip-rebuild)")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_estimates.py"), "--out", tmp],
                               cwd=ROOT, capture_output=True, text=True)
            if r.returncode:
                probs.append("the rebuild failed: " + r.stderr[-500:])
            else:
                built = sorted(p.relative_to(tmp) for p in Path(tmp).rglob("*") if p.is_file())
                for p in built:
                    if not (E / p).exists() or not filecmp.cmp(Path(tmp) / p, E / p, shallow=False):
                        probs.append(f"{p} differs")
                mine = {p.relative_to(T) for p in T.glob("*.csv")}
                extra = mine - {p.relative_to("tables") for p in built if p.parts[0] == "tables"}
                if extra:
                    probs.append(f"stale tables not built now: {sorted(map(str, extra))}")
        report(9, "rebuild gives identical files", "FAIL" if probs else "PASS", "; ".join(probs))
    files = [str(p.relative_to(ROOT)) for p in E.rglob("*") if p.is_file()]
    ign = subprocess.run(["git", "check-ignore", *files], cwd=ROOT, capture_output=True, text=True).stdout.split()
    tracked = set(subprocess.run(["git", "ls-files", "estimates"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    untracked = sorted(set(files) - tracked)
    changed = subprocess.run(["git", "status", "--porcelain", "--", "estimates"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    report(9, "every built file is tracked by git, none ignored", "FAIL" if ign or untracked or changed else "PASS",
           f"ignored {ign}; untracked {untracked}; modified since commit: {changed.splitlines()}" if ign or untracked or changed else f"{len(files)} files")


BASE = "e204b39"     # estimates 0.2.2


def check_cohorts(tabs):
    """Estimates 0.3.0 (planning/period_cohort.md section 7.3): within_cohort, cohorts, two_models, the calibration rows,
    period_turn and survey_details, against the fit and the check files."""
    import json as js
    from ivs import cohorts as co, drift as dr
    M = ROOT / "data" / "models"
    wc, ch, tm, c = tabs["within_cohort"], tabs["cohorts"], tabs["two_models"], tabs["countries"]
    probs = []
    k = dr.keys()
    from ivs.explore import analysis_frame
    a, cells, _ = co.load_arrays(co.MAIN)
    fr = analysis_frame(dates=True)
    fr = fr.loc[fr.valid, ["survey", "cohort_dated"]].rename(columns={"cohort_dated": "birth_year"})
    resp = co.birth_counts(fr, co.survey_table(cells))
    del fr
    ld = co.line_draws(a, cells, k.S003.to_dict(), resp)
    iso = {ci: k.loc[a["country"][ci], "iso3"] for ci in range(a["nC"])}
    # markers: the rule of section 2.1, recomputed
    want = {(iso[ci], d): mk for (ci, d), mk in ld["lines"].items()}
    have = {(i, d): sorted(g[g.marker == 1].year) for (i, d), g in ch.groupby(["iso3", "birth_decade"])}
    if want != have:
        probs.append(f"markers differ from the rule at {sorted(set(want) ^ set(have))[:5]} or in their years")
    for (i, d), g in ch.groupby(["iso3", "birth_decade"]):
        mk = want.get((i, d), [])
        if mk and list(g.year) != list(range(mk[0], mk[-1] + 1)):
            probs.append(f"cohorts {i} {d}: years aren't first to last marker")
        if not all(co.qualifies(d, t) for t in g.year):
            probs.append(f"cohorts {i} {d}: a year outside ages 18-85")
        if len(mk) < 2 or mk[-1] - mk[0] < co.MIN_SPAN:
            probs.append(f"cohorts {i} {d}: a line under the span rule")
    if (ch.respondents.notna() != (ch.marker == 1)).any() or (ch.respondents.dropna() < 30).any():
        probs.append("cohorts.respondents: given off a marker, missing at one, or under 30")
    exp_n = {(iso[ci], d, t): resp[(ci, t, d)] for (ci, d), mk in ld["lines"].items() for t in mk}
    got_n = {(r.iso3, r.birth_decade, r.year): int(r.respondents) for r in ch[ch.marker == 1].itertuples()}
    if exp_n != got_n:
        probs.append("cohorts.respondents differ from the single-birth-year counts")
    # changes recomputed from the draws; group means equal the mean of their countries' draws
    st = {}
    for ci in sorted({kk[0] for kk in ld["lines"]}):
        st[ci] = np.mean([ld["rate"][kk] for kk in ld["lines"] if kk[0] == ci], axis=0)
    w = wc.set_index("scope")
    for ci, x in st.items():
        r = w.loc[iso[ci]]
        if abs(np.median(x) - r.change_per_decade_pts_med) > 0.006 or co.direction(x) != r.change_direction:
            probs.append(f"{iso[ci]}: change or direction doesn't match the draws")
    seq = set(c[c.programs_overlap == "sequential"].iso3)
    stated = dict(zip(w.index, w.change_stated))
    if any(stated[i] != int(i not in seq) for i in c.iso3):
        probs.append("change_stated isn't 0 exactly for the sequential countries")
    for g in dr.REGIONS + ["equal_country_mean_55"]:
        cis = [ci for ci in st if g == "equal_country_mean_55" or k.loc[a["country"][ci], "region4"] == g]
        m = np.mean([st[ci] for ci in cis], axis=0)
        if abs(np.median(m) - w.loc[g].change_per_decade_pts_med) > 0.006 or w.loc[g].n_countries != len(cis):
            probs.append(f"{g}: the group mean isn't the mean of its countries' draws")
    if (w[w.level == "country"].n_trajectories.sum() != len(ld["lines"])
            or w.loc["equal_country_mean_55"].n_trajectories != len(ld["lines"])):
        probs.append("n_trajectories doesn't add up to the lines")
    # T6 at every marker
    mx = 0.0
    for (ci, d), mk in ld["lines"].items():
        b = np.arange(d, d + 10)
        for t in mk:
            wt = co.mode_w(ld["mode"], ci, t)
            e0 = co.direct_eta(a, ci, t, b, ld["neutral"], wt)
            for f in (0.0, 1.0):
                mx = max(mx, float(np.abs(co.reallocated_eta(a, ci, t, b, ld["neutral"], wt, f) - e0).max()))
    if mx > 1e-9:
        probs.append(f"T6 fails: {mx:.2g}")
    # two_models against R2 and the late dips; calibration against the check files
    tc = js.loads((M / "trajectory_checks.json").read_text())
    r2 = {(r["country"], r["year"]): r["diff"] for r in tc["R2"]["outside"]}
    out = tm[tm.reason.str.contains("outside")]
    if {(r.country, r.year): r.diff_pts for r in out.itertuples()} != r2:
        probs.append("two_models' outside_trend_band rows differ from R2")
    dips = {d["country"] for d in js.loads((M / "late_dips.json").read_text())["dips"]}
    if set(tm[tm.reason.str.contains("late_dip")].country) != dips:
        probs.append("two_models' late_dip rows aren't the four late-dip countries")
    if (abs(tm.apc_accept_med - tm.trend_accept_med - tm.diff_pts) > 0.051).any():
        probs.append("two_models: diff_pts isn't the difference")
    cal = tabs["calibration"].set_index("quantity").value
    sc = tc["scenarios"]
    exp = {"within_cohort_country_coverage_min": min(v["T2c"]["coverage"] for v in sc.values()),
           "within_cohort_country_false_claim_s2": sc["S2"]["T2c"]["claimed"],
           "within_cohort_line_coverage_min": min(v["T2"]["coverage"] for v in sc.values()),
           "within_cohort_group_coverage": js.loads((M / "group_checks.json").read_text())["GW"]["coverage"]}
    for qn, v in exp.items():
        if abs(cal[qn] - v) > 0.0006:
            probs.append(f"calibration {qn} {cal[qn]} against {v:.4f}")
    if not (c.within_cohort_level == ("country" if tc["decision"]["per_country_published"] else "region")).all():
        probs.append("countries.within_cohort_level doesn't follow the checks")
    # survey_details against surveys.csv
    sd, sv = tabs["survey_details"], tabs["surveys"]
    u = sv[sv.used == 1].set_index("survey").respondents
    if set(sd.survey) != set(u.index) or not (sd.set_index("survey").respondents == u.reindex(sd.survey).values).all():
        probs.append("survey_details: surveys or respondents differ from surveys.csv")
    if (sd[sd.high_pct.notna()].respondents < 30).any() or (sd[sd.age_gradient_pts_per_10y.notna()].age_gradient_respondents < 100).any():
        probs.append("survey_details: a number published under its minimum")
    report(11, "0.3.0 tables: markers, changes from the draws, group means, T6, two_models, calibration, survey_details",
           "FAIL" if probs else "PASS", "; ".join(probs) or
           f"{len(ld['lines'])} lines in {len(st)} countries, {len(ch)} cohort rows, {int(ch.marker.sum())} markers; "
           f"directions {w[w.level == 'country'].change_direction.value_counts().to_dict()}; T6 {mx:.1g}; {len(tm)} two-models rows")
    gr = sd.age_gradient_pts_per_10y.dropna()
    hi = sd.sort_values("year").groupby("country").last()
    named = {n: hi.high_pct.get(n) for n in ("United States", "Japan", "Spain", "Sweden", "Russia", "Nigeria")}
    pt = tabs["period_turn"]
    big = pt[pt.quantity == "largest_bend"].iloc[0]
    report(11, "sanity: post 1's numbers in 0.3.0 (311 of 317, median 4.5; the 7-10 footnote; the 1999 turn)", "SANITY",
           f"older less accepting in {int((gr < 0).sum())} of {len(gr)} surveys, median {-gr.median():.2f} points per 10 years; "
           f"latest 7-10 shares {{{', '.join(f'{n}: {v:.0f}' for n, v in named.items())}}}; "
           f"largest bend at {big.year_start}: {big.per_decade_med:+.2f} [{big.per_decade_lo90:+.2f}, {big.per_decade_hi90:+.2f}]")


def check_unchanged(tabs):
    """Every value of the 0.2.2 tables is unchanged: same rows and columns, except for the columns and rows 0.3.0 adds."""
    import io
    probs, n = [], 0
    names = subprocess.run(["git", "ls-tree", "--name-only", f"{BASE}:estimates/tables"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    for f in names:
        old = pd.read_csv(io.BytesIO(subprocess.run(["git", "show", f"{BASE}:estimates/tables/{f}"], cwd=ROOT, capture_output=True).stdout),
                          dtype=str, keep_default_na=False)
        new = pd.read_csv(T / f, dtype=str, keep_default_na=False)
        miss = set(old.columns) - set(new.columns)
        if miss:
            probs.append(f"{f}: columns dropped {sorted(miss)}")
            continue
        new = new[list(old.columns)]
        if f == "calibration.csv":
            new = new[new.quantity.isin(old.quantity)].reset_index(drop=True)
        if not old.equals(new):
            probs.append(f"{f}: values differ")
        n += 1
    report(12, "0.2.2's tables unchanged in this version (new rows and columns aside)", "FAIL" if probs else "PASS",
           "; ".join(probs) or f"{n} tables")


V030 = "8db61c8"     # estimates 0.3.0
MORE17 = 17
MORE6 = 6


def check_same_55(tabs):
    """0.4.0, check 13: every 0.3.0 table file is byte-identical, except calibration.csv, where every 0.3.0 line is
    unchanged and the added lines are the short_series_* rows."""
    probs, n = [], 0
    names = subprocess.run(["git", "ls-tree", "--name-only", f"{V030}:estimates/tables"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    for f in names:
        old = subprocess.run(["git", "show", f"{V030}:estimates/tables/{f}"], cwd=ROOT, capture_output=True).stdout
        new = (T / f).read_bytes()
        n += 1
        if f == "calibration.csv":
            ol, nl = old.decode().splitlines(), new.decode().splitlines()
            added = [l for l in nl if l not in ol]
            if [l for l in nl if l in ol] != ol or not all(l.startswith("short_series_") for l in added):
                probs.append("calibration.csv: a 0.3.0 line changed or an added line isn't short_series_*")
        elif old != new:
            probs.append(f"{f} differs")
    report(13, "the 55: every 0.3.0 table byte-identical (calibration: 0.3.0 lines unchanged, short_series_* rows added)",
           "FAIL" if probs else "PASS", "; ".join(probs) or f"{n} tables from {V030}")


def check_no_23_pooled(tabs):
    """0.4.0, check 14: no country of the 23 in any table of the 55, the pooled and group tables included."""
    cm = tabs["countries_more"]
    iso, names, ents = set(cm.iso3), set(cm.country), set(cm.owid_entity)
    s003 = {sv.split(":")[1][:-4] for sv in tabs["surveys_more"].survey}
    probs = []
    for name, df in tabs.items():
        if name.endswith("_more"):
            continue
        for col in ("iso3", "scope", "country", "owid_entity", "entity", "gai_country"):
            if col in df and set(df[col].dropna().astype(str)) & (iso | names | ents):
                probs.append(f"{name}.{col}")
        for col in ("survey", "gap_survey", "surveys"):
            if col in df:
                ids = {x.split(":")[1][:-4] for v in df[col].dropna().astype(str) for x in v.split() if ":" in x}
                if ids & s003:
                    probs.append(f"{name}.{col}")
    report(14, "the 23 in no table of the 55 (who_changed, within_cohort, drift, offsets, period_turn, calibration, cohorts, ...)",
           "FAIL" if probs else "PASS", "; ".join(probs) or f"{sum(not k.endswith('_more') for k in tabs)} tables")


def check_more(tabs):
    """0.4.0, check 15: the new rows."""
    import xarray as xr
    cm, tm, sm, al = tabs["countries_more"], tabs["trend_more"], tabs["surveys_more"], tabs["age_latest_more"]
    probs = []
    cov = cm.coverage.value_counts().to_dict()
    if cov != {"trend": MORE17, "two_survey": MORE6}:
        probs.append(f"coverage {cov}")
    tr, two = cm[cm.coverage == "trend"], cm[cm.coverage == "two_survey"]
    if set(tm.iso3) != set(tr.iso3):
        probs.append("trend_more's countries are not the trend countries")
    if (tr.last_year - tr.first_year < 10).any() or (tr.surveys < 3).any() or (two.surveys != 2).any() or (two.last_year - two.first_year < 10).any():
        probs.append("a country outside its coverage rule")
    last = tm.sort_values("year").groupby("iso3").last()
    for r in tr.itertuples():
        if (last.accept_med[r.iso3], last.accept_lo90[r.iso3], last.accept_hi90[r.iso3]) != (r.latest_accept_med, r.latest_accept_lo90, r.latest_accept_hi90):
            probs.append(f"{r.iso3}: latest_accept isn't the curve's last year")
    if (tr.latest_basis != "curve").any() or (two.latest_basis != "survey").any() or two.sharp_turn.notna().any() or two.trend_fit.notna().any():
        probs.append("latest_basis, sharp_turn or trend_fit wrong for a coverage")
    u = sm[sm.used == 1]
    sv = u.set_index("survey")
    for r in two.itertuples():
        s = u[u.iso3 == r.iso3].sort_values("year")
        if len(s) != 2:
            probs.append(f"{r.iso3}: {len(s)} used surveys")
            continue
        l = s.iloc[-1]
        if (l.accept_pct, l.accept_lo90, l.accept_hi90) != (r.latest_accept_med, r.latest_accept_lo90, r.latest_accept_hi90) and \
                (round(l.accept_pct, 1), round(l.accept_lo90, 1), round(l.accept_hi90, 1)) != (r.latest_accept_med, r.latest_accept_lo90, r.latest_accept_hi90):
            probs.append(f"{r.iso3}: latest_accept isn't the latest survey's share")
    cnt = u.groupby(["iso3", "program"]).size().unstack(fill_value=0).reindex(cm.iso3, fill_value=0)
    if not ((cnt.get("WVS", 0).values == cm.surveys_wvs.values).all() and (cnt.get("EVS", 0).values == cm.surveys_evs.values).all()):
        probs.append("used surveys by program disagree with countries_more.surveys_wvs/evs")
    if (u.groupby("iso3").year.min().reindex(cm.iso3).values != cm.first_year.values).any() or \
            (u.groupby("iso3").year.max().reindex(cm.iso3).values != cm.last_year.values).any():
        probs.append("first or last year disagrees with surveys_more")
    if u.accept_pct.isna().any():
        probs.append("a used survey of the 23 has no point")
    by_year = u[u.iso3.isin(tr.iso3)].groupby(["iso3", "year"]).size()
    ty = tm.set_index(["iso3", "year"]).surveys_in_year
    if not by_year.reindex(ty.index, fill_value=0).eq(ty).all():
        probs.append("surveys_more by year disagree with trend_more.surveys_in_year")
    for r in cm.itertuples():
        cs = u[u.iso3 == r.iso3]
        wy, ey = cs[cs.program == "WVS"].year.values, cs[cs.program == "EVS"].year.values
        exp = "one_program" if not len(wy) or not len(ey) else \
            "close" if (np.abs(wy[:, None] - ey[None, :]) <= 1).any() else \
            "sequential" if wy.max() < ey.min() or ey.max() < wy.min() else "interleaved"
        if exp != r.programs_overlap:
            probs.append(f"{r.iso3}: programs_overlap {r.programs_overlap}, expected {exp}")
        if r.coverage == "trend" and (r.trend_fit == "time_wide") != (exp == "sequential"):
            probs.append(f"{r.iso3}: trend_fit {r.trend_fit} with programs_overlap {exp}")
    # the two-survey changes' direction agrees with their interval
    d = np.where(cm.change_pts_lo90 > 0, "rise", np.where(cm.change_pts_hi90 < 0, "fall", "unclear"))
    if (d != cm.change_direction.values).any():
        probs.append("change_direction disagrees with change_pts's interval")
    if not set(al.survey) <= set(cm.gap_survey):
        probs.append("age_latest_more from a survey other than gap_survey")
    dirs = {k: g.change_direction.value_counts().to_dict() for k, g in cm.groupby("coverage")}
    report(15, "the 23 (0.4.0): coverage, curves, points, latest levels, programs_overlap", "FAIL" if probs else "PASS",
           "; ".join(probs) or f"{len(tr)} trend, {len(two)} two-survey; {len(u)} used surveys of {len(sm)}; directions {dirs}; "
           f"wide prior: {sorted(tr.country[tr.trend_fit == 'time_wide'])}")


def check_version(prov):
    """Every hand-written file that names the version names the one in VERSION (NOTICE said 0.1 until 0.2.2)."""
    v = (E / "VERSION").read_text().strip()
    probs = []
    if not (E / "NOTICE").read_text().splitlines()[0].endswith(f"version {v}"):
        probs.append("NOTICE's first line")
    readme = (E / "README.md").read_text()
    if f"estimates v{v}," not in readme or f"Version {v}." not in readme:
        probs.append("README's credit line or citation")
    ds = yaml.safe_load((E / "dataset.yaml").read_text())
    if f"Version {v}." not in " ".join(ds["citation"].split()):
        probs.append("dataset.yaml citation")
    cur = [r["id"] for r in ds["releases"] if r.get("status") == "current"]
    if cur != [v]:
        probs.append(f"dataset.yaml current release {cur}")
    if not (E / "CHANGELOG.md").read_text().split("\n## ", 1)[1].startswith(f"{v} "):
        probs.append("CHANGELOG's first entry")
    if prov.get("version") != v:
        probs.append(f"provenance.json version {prov.get('version')}")
    report(10, f"every file names version {v}", "FAIL" if probs else "PASS", "; ".join(probs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-rebuild", action="store_true")
    a = ap.parse_args()
    tabs, cb, prov = load()
    check_fits(prov)
    check_published(tabs)
    check_keys(tabs)
    check_values(tabs, cb)
    check_small(tabs)
    check_drift(tabs)
    check_flags(tabs)
    check_new(tabs)
    check_codebook(tabs, cb)
    check_cohorts(tabs)
    check_unchanged(tabs)
    check_same_55(tabs)
    check_no_23_pooled(tabs)
    check_more(tabs)
    check_rebuild(a.skip_rebuild)
    check_version(prov)
    st = [r[2] for r in results]
    print(f"\n{st.count('PASS')} pass, {st.count('FAIL')} fail, {st.count('PENDING')} pending, {st.count('SANITY')} sanity")
    sys.exit(1 if "FAIL" in st else 0)


if __name__ == "__main__":
    main()
