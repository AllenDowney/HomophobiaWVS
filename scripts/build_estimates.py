"""Build the estimates dataset (planning/estimates_v01.md; from 0.3.0 also planning/period_cohort.md section 7.3).

    python scripts/build_estimates.py [--out estimates] [--no-owid]

Reads the existing fits in data/models, the cells in data/, the OWID and WPP files in data/, and, for surveys.csv,
owid_years.csv, owid_ready.csv, survey_details.csv and the respondent counts of cohorts.csv, the respondent data
through ivs/build.py (pdt.load on ~/pdt-wvs and ~/pdt-evs). It prints aggregates only. Writes aggregates only:
  <out>/tables/*.csv       the tables (section 3 of the plan)
  <out>/codebook.yaml      every column of every table
  <out>/provenance.json    the inputs and fits used, with SHA-256, the pdt commits and the git commit
who_changed.csv and drift.csv come from ivs/drift.py (purple); until that module exists they are skipped.
README, LICENSE, NOTICE, VERSION, CHANGELOG, dataset.yaml and sources.yaml are written by hand.
Deterministic: running it twice gives identical files (check 9).
New in 0.3.0: within_cohort.csv, cohorts.csv and two_models.csv from ivs/cohorts.py (the production APC fit), with
the checks of planning/period_cohort.md section 10 (data/models/trajectory_checks.json, group_checks.json);
period_turn.csv from the fit's turning points (scripts/turning_points.py); survey_details.csv (the 7-10 share and
the age gradient per survey); countries.within_cohort_level; and the calibration rows for the trajectory checks.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, xarray as xr, yaml

from ivs.models.time import program_level
from ivs.build import WVS as WVS_REPO, EVS as EVS_REPO
from ivs.drift import region4

M = ROOT / "data" / "models"
D = ROOT / "data"
APC = "APC_real_t4000_ss0_dated"
H_MU, H_SD_FIT, SIGMA_H = 0.35, 0.15, 0.30        # the time fits' prior on h; the hierarchical fit's sigma_h
H_SD_NEUTRAL = float(np.hypot(H_SD_FIT, SIGMA_H))  # finding 9: the spread used for single-program countries
TURN_FACTOR, TURN_W, TURN_MIN_SPAN = 0.5, 8, 6     # section 3.9
SMALL = 30                                         # minimum respondents in a published cell
BANDS = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
GAI_PERIOD = (2017, 2020)
DIPS_NOTE = "the curve's end rests on a single survey that dips (post 1, 'The latest surveys')"
NOTES = {
    "Albania": "Its WVS surveys (1998, 2002) and EVS surveys (2008, 2018) never overlap, so the change across the "
               "switch of program can't be separated from the program offset; with the wider offset prior (trend_fit "
               "time_wide) its direction is unclear.",
    "India": "The 2001 and 2006 surveys asked the item differently, on fewer points, and are excluded (issue 4).",
    "South Korea": "The 1990 survey used only some of the ten codes and is excluded (issue 4).",
}


def q(x, axis=0):
    lo, med, hi = np.percentile(x, [5, 50, 95], axis=axis)
    return med, lo, hi


def put(row, name, x, nd=2):
    med, lo, hi = q(x)
    row[f"{name}_med"], row[f"{name}_lo90"], row[f"{name}_hi90"] = round(float(med), nd), round(float(lo), nd), round(float(hi), nd)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def accept(eta):
    """Percent accepting (5-10) from the log-odds of the 1-4 share."""
    return 100 / (1 + np.exp(eta))


# ---------------------------------------------------------------- keys
def countries():
    cc = pd.read_csv(ROOT / "planning" / "coverage_countries.csv")
    cc = cc[cc.passes][["S003", "country"]]
    ent = pd.read_csv(ROOT / "planning" / "owid_entities.csv", keep_default_na=False)[["S003", "owid_entity"]]
    wpp = pd.read_csv(D / "wpp" / "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz", usecols=["LocID", "ISO3_code"],
                      low_memory=False).dropna().drop_duplicates()
    k = cc.merge(ent, on="S003", how="left").merge(wpp, left_on="S003", right_on="LocID", how="left")
    assert len(k) == 55 and k.ISO3_code.notna().all() and k.owid_entity.ne("").all(), k
    k = k.rename(columns={"ISO3_code": "iso3"})[["S003", "iso3", "owid_entity", "country"]]
    return k.sort_values("iso3").reset_index(drop=True)


KEYS = ["iso3", "owid_entity", "country"]


# ---------------------------------------------------------------- per-country time fits
H_SD_WIDE = 0.34    # the refits of the sequential-program countries (time_<Country>_wide.nc; estimates_v01.md section 11)


def time_fit(country, wide=False):
    """Post 1's per-country fit, or for the sequential-program countries the refit with h ~ N(0.35, 0.34)."""
    k = country.replace(" ", "_") + ("_wide" if wide else "")
    c = pd.read_parquet(M / f"time_{k}_cells.parquet")
    s = xr.open_dataset(M / f"time_{k}.nc").stack(s=("chain", "draw"))
    return c, s, M / f"time_{k}.nc"


def neutral_eta(c, s, seed):
    """(eta at the program-neutral level, eta at the country's program level, h used for the shift), draws x years."""
    a, h = s.alpha.values, s.h.values
    T = s["T"].transpose("s", ...).values
    pl = program_level(c)
    surveyed = a[:, None] + T + h[:, None] * (pl - 0.5)
    if pl == 0.5:
        return a[:, None] + T, surveyed, h
    h_new = np.random.default_rng(seed).normal(H_MU, H_SD_NEUTRAL, len(a))
    return surveyed - h_new[:, None] * (pl - 0.5), surveyed, h_new


def turn_stat(T, years):
    """Section 3.9: |median over draws of (slope over the next w years - slope over the previous w)| at each year,
    in logits per year, with the pivot held at the nearest year that has w years on each side."""
    span = int(years[-1] - years[0])
    if span < TURN_MIN_SPAN:
        return np.full(len(years), np.nan)
    w = min(TURN_W, span // 2)
    out = []
    for i in range(len(years)):
        p = min(max(i, w), len(years) - 1 - w)
        d = (T[:, p + w] - T[:, p]) / w - (T[:, p] - T[:, p - w]) / w
        out.append(abs(float(np.median(d))))
    return np.array(out)


def turn_threshold():
    c = pd.read_parquet(M / "time_Synthetic10_cells.parquet")
    s = xr.open_dataset(M / "time_Synthetic10.nc").stack(s=("chain", "draw"))
    yrs = np.arange(int(c.year.min()), int(c.year.max()) + 1)
    st = turn_stat(s["T"].transpose("s", ...).values, yrs)
    thr = TURN_FACTOR * np.nanmax(st)
    flagged = yrs[st >= thr]
    # where the synthetic fit's 90% band misses the truth (fit_time.synthetic regenerates it from its seed)
    from fit_time import synthetic
    truth = 100 * np.array(synthetic(10)[1]["accept"])
    A = 100 * s.accept.transpose("s", ...).values
    lo, hi = np.percentile(A, [5, 95], axis=0)
    missed = yrs[(truth < lo) | (truth > hi)]
    assert len(flagged) and np.isin(missed, flagged).any(), f"the sharp-turn rule doesn't flag the synthetic series: {flagged}"
    return thr, float(np.nanmax(st)), {"flagged": [int(v) for v in flagged], "band_misses_truth": [int(v) for v in missed]}


def trend_tables(keys, cells_time, report):
    thr, smax, syn_flagged = turn_threshold()
    report["sharp_turn"] = {"synthetic_max_logit_per_year": round(smax, 5), "factor": TURN_FACTOR,
                            "threshold_logit_per_year": round(thr, 5), "synthetic_years": syn_flagged}
    trend, ctry, draws, fits, counts = [], [], {}, [], {0.25: 0, 0.5: 0, 0.75: 0}
    for _, kr in keys.iterrows():
        wide = overlap(cells_time[cells_time.country == kr.country]) == "sequential"
        c, s, path = time_fit(kr.country, wide)
        fits.append(path)
        yrs = np.arange(int(c.year.min()), int(c.year.max()) + 1)
        eta_n, eta_s, h_used = neutral_eta(c, s, int(kr.S003))
        An, As = accept(eta_n), accept(eta_s)
        draws[kr.country] = {"years": yrs, "neutral": An, "c": c, "s": s}
        slope = 10 * np.gradient(An, axis=1)                    # central differences, one-sided at the ends
        st = turn_stat(s["T"].transpose("s", ...).values, yrs)
        for f in counts:
            counts[f] += int(np.nansum(st >= f / TURN_FACTOR * thr) > 0)
        sy = c.year.values
        pl = program_level(c)
        plab = {0.0: "WVS", 1.0: "EVS", 0.5: "both"}[pl]
        for j, y in enumerate(yrs):
            r = {**kr[KEYS].to_dict(), "year": int(y)}
            put(r, "accept", An[:, j], 1)
            put(r, "accept_surveyed", As[:, j], 1)
            r["program_level"] = plab
            put(r, "slope", slope[:, j], 1)
            r["nearest_survey_years"] = int(np.abs(sy - y).min())
            r["surveys_in_year"] = int((sy == y).sum())
            r["near_turn"] = pd.NA if np.isnan(st[j]) else int(st[j] >= thr)
            trend.append(r)
        span = int(yrs[-1] - yrs[0])
        latest = c[c.year == c.year.max()].sort_values("n").iloc[-1]
        r = {**kr[KEYS].to_dict(), "first_year": int(yrs[0]), "last_year": int(yrs[-1]), "surveys": len(c),
             "surveys_wvs": int((c.program == "WVS").sum()), "surveys_evs": int((c.program == "EVS").sum()),
             "program_level": plab}
        ch, chs = An[:, -1] - An[:, 0], As[:, -1] - As[:, 0]
        put(r, "change_pts", ch, 1)
        put(r, "change_per_decade", 10 * ch / span, 2)
        put(r, "change_per_decade_surveyed", 10 * chs / span, 2)
        lo, hi = np.percentile(ch, [5, 95])
        r["change_direction"] = "rise" if lo > 0 else "fall" if hi < 0 else "unclear"
        r["latest_selfadm"] = int(cells_time.set_index("survey").selfadm[latest.survey])
        r["sharp_turn"] = pd.NA if np.isnan(st).all() else int(np.nanmax(st) >= thr)
        r["_h_used"] = h_used
        r["trend_fit"] = "time_wide" if wide else "time"
        ctry.append(r)
    report["sharp_turn"]["countries_flagged_at_factor"] = {str(k): v for k, v in counts.items()}
    return pd.DataFrame(trend), ctry, draws, fits


CLOSE_YEARS = 1     # a WVS and an EVS survey of a country are close in time if their S020 years differ by at most this
REGION_OWID = pd.read_csv(ROOT / "planning" / "coverage_countries.csv").set_index("country").region.to_dict()


def overlap(c):
    """one_program; close (some WVS and EVS survey within CLOSE_YEARS); otherwise interleaved (the programs alternate
    in time) or sequential (every survey of one program precedes every survey of the other)."""
    w, e = c[c.program == "WVS"].year.values, c[c.program == "EVS"].year.values
    if not len(w) or not len(e):
        return "one_program"
    if (np.abs(w[:, None] - e[None, :]) <= CLOSE_YEARS).any():
        return "close"
    return "sequential" if w.max() < e.min() or e.max() < w.min() else "interleaved"


# ---------------------------------------------------------------- generation gap and age bands
def wilson(p, n, z=1.645):
    den = 1 + z ** 2 / n
    mid = (p + z ** 2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return mid - half, mid + half


def latest_bands(keys, path=D / "cells_binary.parquet"):
    cb = pd.read_parquet(path)
    out = []
    for _, kr in keys.iterrows():
        s = cb[cb.country == kr.country]
        last = s[s.year == s.year.max()]
        sv = last.groupby("survey").n.sum().idxmax()          # the larger if two programs share the latest year
        d = last[last.survey == sv].sort_values("band").copy()
        d["p"] = 1 - d.y / d.n
        for k in KEYS:
            d[k] = kr[k]
        out.append(d)
    return pd.concat(out, ignore_index=True)


def age_latest(bands):
    b = bands[bands.raw_n >= SMALL].copy()
    lo, hi = wilson(b.p.values, b.n.values)
    t = pd.DataFrame({**{k: b[k].values for k in KEYS}, "survey": b.survey.values, "program": b.program.values,
                      "year": b.year.astype(int).values, "age_band": [BANDS[i] for i in b.band],
                      "accept_pct": (100 * b.p).round(1).values, "accept_lo90": (100 * lo).round(1),
                      "accept_hi90": (100 * hi).round(1), "respondents": b.raw_n.astype(int).values,
                      "n_eff": b.n.round(1).values})
    return t.sort_values(["iso3", "age_band"]).reset_index(drop=True)


def gap(bands, report):
    rows, suppressed = {}, int((bands.raw_n < SMALL).sum())
    report["small_cells"] = {"latest_survey_cells": len(bands), "under_30": suppressed,
                             "which": bands[bands.raw_n < SMALL].apply(lambda r: f"{r.survey} {BANDS[r.band]} ({r.raw_n})", axis=1).tolist()}
    for k, d in bands.groupby("country"):
        if not ((d.band == 0).any() and (d.band == 5).any()):          # a band with no respondents at all (0.4.0)
            rows[k] = {"gap_survey": d.survey.iloc[0], "gap_young_old_med": np.nan, "gap_young_old_lo90": np.nan,
                       "gap_young_old_hi90": np.nan, "gap_note": f"a band has fewer than {SMALL} respondents"}
            continue
        y, o = d[d.band == 0].iloc[0], d[d.band == 5].iloc[0]
        r = {"gap_survey": y.survey}
        if y.raw_n < SMALL or o.raw_n < SMALL:
            r.update(gap_young_old_med=np.nan, gap_young_old_lo90=np.nan, gap_young_old_hi90=np.nan,
                     gap_note=f"a band has fewer than {SMALL} respondents")
        else:                                                # Newcombe's hybrid score interval, Wilson 90% on Kish n
            l1, u1 = wilson(y.p, y.n)
            l2, u2 = wilson(o.p, o.n)
            dd = y.p - o.p
            r.update(gap_young_old_med=round(100 * dd, 1),
                     gap_young_old_lo90=round(100 * (dd - np.sqrt((y.p - l1) ** 2 + (u2 - o.p) ** 2)), 1),
                     gap_young_old_hi90=round(100 * (dd + np.sqrt((u1 - y.p) ** 2 + (o.p - l2) ** 2)), 1), gap_note="")
        rows[k] = r
    return rows


# ---------------------------------------------------------------- APC fit: age gradient and offsets
def apc_gradient():
    s = xr.open_dataset(M / f"{APC}.nc").stack(s=("chain", "draw"))
    cc = pd.read_parquet(M / f"{APC}_cells.parquet", columns=["country", "ci"]).drop_duplicates()
    g = s.g.transpose("s", ...).values
    return {r.country: -g[:, int(r.ci)] for r in cc.itertuples()}


def offsets(keys, ctry_h, report):
    rows = []
    def add(offset, scope, method, x=None, est=None, lo=None, hi=None, se=None, note=""):
        if x is not None:
            est, lo, hi = q(x)
        rows.append({"offset": offset, "scope": scope, "method": method, "estimate": round(float(est), 3),
                     "lo90": round(float(lo), 3), "hi90": round(float(hi), 3),
                     "se": np.nan if se is None else round(float(se), 3), "unit": "logit_accepting", "note": note})
    P = "program_evs_minus_wvs"
    sc = xr.open_dataset(M / f"{APC}_scalars.nc").stack(s=("chain", "draw"))
    add(P, "all_55", "production APC fit on interview dates", -sc.h.values,
        note="EVS surveys read less accepting than WVS ones of the same country and year. The smooth country trends take up part of what the close overlaps attribute to program")
    ov = json.load(open(M / "real_report.json"))["house_overlap_only"]
    add(P, "all_55", "close overlaps, random effects", est=-ov["re_estimate"], lo=-ov["re_hi"], hi=-ov["re_lo"],
        note=f"{ov['pairs']} same-year or one-year-apart pairs; between-country spread tau {ov['tau']:.2f}; the less model-dependent estimate")
    hs = xr.open_dataset(M / "time_hier.nc").stack(s=("chain", "draw"))
    add(P, "all_55", "hierarchical time fit", -hs.h.values, note="the offset common to all countries")
    add("program_sigma_h", "all_55", "hierarchical time fit", hs.sigma_h.values,
        note="the between-country spread of the program offset (a standard deviation, unsigned)")
    hc = pd.read_parquet(M / "time_hier_cells.parquet")
    hci = dict(zip(hc.country, hc.ci))
    both = hc.groupby("country").program.nunique() > 1
    u = hs.u.transpose("s", ...).values
    for _, kr in keys.iterrows():
        k = kr.country
        if both[k]:
            seq = overlap(hc[hc.country == k]) == "sequential"
            add(P, kr.iso3, "per-country time fit" + (", wide prior" if seq else ""), -ctry_h[k],
                note=f"posterior; prior N(0.35, {H_SD_WIDE if seq else H_SD_FIT}) on the 1-4 side"
                     + ("; the programs are sequential, so it is close to its prior" if seq else ""))
            add(P, kr.iso3, "hierarchical time fit, h + u_c", -(hs.h.values + u[:, hci[k]]))
        else:
            add(P, kr.iso3, "prior, not estimated", x=-ctry_h[k],
                note=f"one program surveyed this country, so the offset can't be estimated from its data; the program-neutral level uses N(0.35, {H_SD_NEUTRAL:.2f}) on the 1-4 side")
    mw = json.load(open(M / "mode_within.json"))["pooled_parallel"]
    z = 1.645
    for kind, key_e, key_s, label in (("adjusted", "estimate", "se", "EVS 2017 parallel samples, fixed effect, adjusted"),
                                      ("adjusted", "re_estimate", "re_se", "EVS 2017 parallel samples, random effects, adjusted"),
                                      ("raw", "estimate", "se", "EVS 2017 parallel samples, fixed effect, raw")):
        e, se_ = -mw[kind][key_e], mw[kind][key_s]
        add("mode_selfadm", "all_55", label, est=e, lo=e - z * se_, hi=e + z * se_, se=se_,
            note="self-administered minus interviewer, within the same surveys (planning/mode_note.md)")
    cav = "mostly reflects the curve lagging recent change in the countries that went self-administered, not a mode effect (planning/mode_note.md)"
    add("mode_selfadm", "all_55", "hierarchical time fit", -hs.m_selfadm.values, note=cav)
    add("mode_selfadm", "all_55", "production APC fit on interview dates", -sc.m_selfadm.values, note=cav)
    o = pd.DataFrame(rows)
    o["_k"] = o.scope.ne("all_55")
    return o.sort_values(["offset", "_k", "scope", "method"]).drop(columns="_k").reset_index(drop=True)


# ---------------------------------------------------------------- survey flags
DATES = {  # survey: (source, description)
    "WVS:1522012": ("planning/issues.md #7; pdt-wvs c3a13c6", "interview dates (Dec 2011) and fieldwork months (Dec 2012) disagree by a year; placed at the fieldwork months"),
    "WVS:2031991": ("planning/issues.md #7", "fieldwork months (S022 = S023 = 199009) are in 1990, not S020's 1991"),
    "WVS:762014": ("planning/issues.md #7; pdt-wvs 66b0bdd", "a few interview dates (20111231) fall outside the fieldwork months (201405)"),
    "EVS:2501990": ("planning/issues.md #8; pdt-evs 0a1cc7f", "S022 reads 199906, after S023; the Method Overview gives June 1990"),
    "EVS:8261990": ("planning/issues.md #8; pdt-evs 0a1cc7f", "S022 reads 199906, after S023; the Method Overview gives June 1990"),
    "EVS:6882018": ("planning/issues.md #8; pdt-evs 0a1cc7f", "interview dates fall outside S022-S023; the dates agree with the Method Overview"),
    "EVS:3482008": ("planning/issues.md #8; pdt-evs 0a1cc7f", "interview dates spread over all of 2008, possibly with days and months swapped"),
    "EVS:2462009": ("planning/issues.md #8; pdt-evs 0a1cc7f", "some interview dates fall outside S022-S023"),
    "EVS:7922009": ("planning/issues.md #8; pdt-evs 0a1cc7f", "some interview dates fall outside S022-S023"),
    "EVS:8262009": ("planning/issues.md #8; pdt-evs 0a1cc7f", "some interview dates fall outside S022-S023"),
    "EVS:2762008": ("planning/issues.md #8; pdt-evs 0a1cc7f", "some interview dates fall outside S022-S023"),
}


def survey_flags(keys, cells_time, draws, report):
    from ivs.explore import ODD_SCALE
    by_s003 = keys.set_index("S003")
    info = cells_time.set_index("survey")
    hc = pd.read_parquet(M / "time_hier_cells.parquet")
    hs = xr.open_dataset(M / "time_hier.nc").stack(s=("chain", "draw"))
    eps = -hs.eps.transpose("s", ...).values                     # accepting side
    sig = hs.sigma_surv.values
    p_ex = (np.abs(eps) > 2 * sig[:, None]).mean(0)
    hier = {sv: (eps[:, i], p_ex[i]) for i, sv in enumerate(hc.survey)}
    ctry_eps = {}
    for k, d in draws.items():
        e = -d["s"].eps.transpose("s", ...).values
        for i, sv in enumerate(d["c"].survey):
            ctry_eps[sv] = e[:, i]

    def row(sv, kind, flag, desc, source):
        prog, s025 = sv.split(":")
        s003, yr = int(s025) // 10000, int(s025) % 10000
        if s003 not in by_s003.index:
            return None
        kr = by_s003.loc[s003]
        r = {"iso3": kr.iso3, "owid_entity": kr.owid_entity, "country": kr.country, "survey": sv, "program": prog,
             "year": int(info.loc[sv, "year"]) if sv in info.index else yr, "flag_kind": kind, "flag": flag,
             "description": desc, "source": source, "used": int(sv in info.index)}
        if sv in hier:
            put(r, "eps_hier", hier[sv][0], 3)
            r["p_exceed"] = round(float(hier[sv][1]), 3)
        else:
            r.update(eps_hier_med=np.nan, eps_hier_lo90=np.nan, eps_hier_hi90=np.nan, p_exceed=np.nan)
        if sv in ctry_eps:
            put(r, "eps_country", ctry_eps[sv], 3)
        else:
            r.update(eps_country_med=np.nan, eps_country_lo90=np.nan, eps_country_hi90=np.nan)
        return r

    rows = [row("WVS:7521996", "documented", "reversed_coding",
                "the justifiability battery is reverse-coded in the 2026-02-14 re-issue; corrected here (11 - x)",
                "planning/issues.md #1; pdt-wvs 9b1d150 (F118 repo_note); reported to the WVS 2026-12-09"),
            row("EVS:3481999", "documented", "battery_reads_low",
                "the whole justifiability battery reads far less accepting than WVS Hungary 1998, cause unknown; kept",
                "planning/issues.md #6; pdt-evs 6e57dc1 (F118 repo_note)")]
    rows.append(row("EVS:3481991", "documented", "distribution_unusual",
                    "answers bunched at 1 (73%) and 10 (13%), with almost no age gradient; kept",
                    "planning/issues.md #6"))
    rows += [row(sv, "documented", "date_conflict", desc, src) for sv, (src, desc) in DATES.items()]
    rows += [row(sv, "documented", "odd_scale", "the item was asked or coded on fewer than ten points; excluded",
                 "planning/issues.md #4; pdt-wvs ca40234 (F118 note)") for sv in sorted(ODD_SCALE)]
    for sv in cells_time[cells_time.selfadm == 1].survey:
        rows.append(row(sv, "documented", "self_administered",
                        "20% or more of respondents answered by web or mail; no mode adjustment (planning/mode_note.md)",
                        "the survey's mode variable; planning/mode_note.md"))
    thr = float(np.median(2 * sig))
    for i, sv in enumerate(hc.survey):
        if p_ex[i] >= 0.9:
            rows.append(row(sv, "model", "survey_shock",
                            f"reads off its country's curve: P(|eps| > 2 sigma_surv) = {p_ex[i]:.2f} in the hierarchical time fit (2 sigma_surv ~ {thr:.2f} logits)",
                            "time_hier.nc"))
    f = pd.DataFrame([r for r in rows if r is not None])
    report["survey_flags"] = f.groupby(["flag_kind", "flag"]).size().to_dict()
    report["survey_flags"] = {f"{a}/{b}": int(v) for (a, b), v in report["survey_flags"].items()}
    return f.sort_values(["iso3", "year", "survey", "flag_kind", "flag"]).reset_index(drop=True)


# ---------------------------------------------------------------- surveys
def surveys(keys, cells_time, report, more=None):
    """One row per survey of the 55 countries in the IVS (corrected coding), used or not. more = (keys, cells, report
    key) adds the same table for the 23 countries outside the 55 (0.4.0), from the same load."""
    from ivs.build import load_ivs
    from ivs.variants import prepare
    d, _ = load_ivs(wvs_extra=["S020", "mode"], evs_extra=["S020", "mode", "S036"], corrected=True)
    d = prepare(d)
    d = d[d.S036.ne(1) | d.S036.isna()]                                  # the duplicate-case rule, as analysis_frame
    t = survey_rows(d[d.S003.isin(keys.S003)].copy(), keys, cells_time, report, "surveys")
    if more is None:
        return t
    mk, mc, name = more
    return t, survey_rows(d[d.S003.isin(mk.S003)].copy(), mk, mc, report, name)


def survey_rows(d, keys, cells_time, report, name):
    from ivs.explore import ODD_SCALE
    d["valid"] = d.F118.between(1, 10).fillna(False)
    d["answered"] = d.valid | d.F118.isin([-1, -2]).fillna(False)
    d["acc"] = d.F118.between(5, 10).fillna(False).astype(float)
    used = cells_time.set_index("survey")
    kk = keys.set_index("S003")
    rows = []
    for sv, g in d.groupby("survey"):
        kr = kk.loc[int(g.S003.iloc[0])]
        v = g[g.valid]
        n = len(v)
        r = {"iso3": kr.iso3, "owid_entity": kr.owid_entity, "country": kr.country, "survey": sv,
             "program": sv.split(":")[0], "year": int(g.S020.iloc[0]), "used": int(sv in used.index)}
        r["not_used_reason"] = "" if r["used"] else ("odd_scale" if sv in ODD_SCALE else "not_asked" if n == 0 else "other")
        m = g["mode"].where(g["mode"] > 0)
        r["mode_code"] = int(m.mode().iloc[0]) if m.notna().any() else pd.NA
        r["selfadm"] = int(used.selfadm[sv]) if r["used"] else int(g["mode"].isin([3, 4, 7]).mean() >= 0.2)
        r["respondents"] = n
        if n >= SMALL and sv not in ODD_SCALE:          # an odd-scale survey's 5-10 share isn't comparable
            w = v.S017
            p = float((w * v.acc).sum() / w.sum())
            neff = float(w.sum() ** 2 / (w ** 2).sum())
            lo, hi = wilson(p, neff)
            r.update(accept_pct=round(100 * p, 2), accept_lo90=round(100 * lo, 2), accept_hi90=round(100 * hi, 2),
                     n_eff=round(neff, 1))
        else:
            r.update(accept_pct=np.nan, accept_lo90=np.nan, accept_hi90=np.nan, n_eff=np.nan)
        a = g[g.answered]
        r["dk_pct"] = round(100 * float((a.S017 * ~a.valid).sum() / a.S017.sum()), 2) if len(a) >= SMALL else np.nan
        rows.append(r)
    t = pd.DataFrame(rows)
    assert (t.not_used_reason != "other").all(), t[t.not_used_reason == "other"]
    assert set(t.survey[t.used == 1]) == set(cells_time.survey), "surveys.csv and the time cells disagree"
    report[name] = {"rows": len(t), "used": int(t.used.sum()),
                         "not_used": t[t.used == 0].groupby("not_used_reason").size().to_dict()}
    return t.sort_values(["iso3", "year", "survey"]).reset_index(drop=True)


# ---------------------------------------------------------------- OWID
def owid_years(keys, draws, report):
    from ivs.build import load_ivs
    from ivs.owid import kept
    from ivs.variants import prepare, cells
    ow = pd.read_csv(D / "owid_never_just_agg_homosexuality.csv")
    ow = ow[ow.entity.isin(keys.owid_entity)]
    pub, _ = load_ivs(wvs_extra=["S020"], evs_extra=["S020"], corrected=False)
    cor, _ = load_ivs(wvs_extra=["S020"], evs_extra=["S020"], corrected=True)
    pub, cor = prepare(pub), prepare(cor)
    pub, cor = pub[pub.S003.isin(keys.S003)], cor[cor.S003.isin(keys.S003)]
    by = ("wave_year", "S003")
    rp = cells(pub, by, lo=5, hi=10, drop_dk=True).rename(columns={"share": "raw_published_pct"})
    rc = cells(cor, by, lo=5, hi=10, drop_dk=True).rename(columns={"share": "raw_corrected_pct"})
    # the surveys OWID pools in each cell, with their weight in OWID's denominator and their fieldwork year
    k = pub[kept(pub.F118)]
    sw = k.groupby(["wave_year", "S003", "survey"]).agg(w=("S017", "sum"), S020=("S020", "first")).reset_index()
    out = []
    kk = keys.set_index("owid_entity")
    for r in ow.sort_values(["entity", "year"]).itertuples():
        kr = kk.loc[r.entity]
        s = sw[(sw.wave_year == r.year) & (sw.S003 == kr.S003)]
        o = {**{"iso3": kr.iso3, "owid_entity": r.entity, "country": kr.country}, "year": int(r.year),
             "surveys": " ".join(s.survey), "fieldwork_years": " ".join(str(int(v)) for v in s.S020),
             "owid_reject_pct": round(float(r.never_just_agg_homosexuality), 2),
             "owid_complement_pct": round(100 - float(r.never_just_agg_homosexuality), 2)}
        m = lambda t, col: t[(t.year == r.year) & (t.S003 == kr.S003)][col]
        o["raw_published_pct"] = round(float(m(rp, "raw_published_pct").iloc[0]), 2)
        o["raw_corrected_pct"] = round(float(m(rc, "raw_corrected_pct").iloc[0]), 2)
        d = draws[kr.country]
        yrs, A = d["years"], d["neutral"]
        sx = d["s"]
        a, h, T = sx.alpha.values, sx.h.values, sx["T"].transpose("s", ...).values
        if ((s.S020 < yrs[0]) | (s.S020 > yrs[-1])).any() or not len(s):
            o.update(trend_surveyed_pct=np.nan, trend_pct_med=np.nan, trend_pct_lo90=np.nan, trend_pct_hi90=np.nan)
        else:
            w = (s.w / s.w.sum()).values
            j = (s.S020.values - yrs[0]).astype(int)
            ev = s.survey.str.startswith("EVS").astype(float).values
            surv = sum(wi * accept(a + T[:, ji] + h * (e - 0.5)) for wi, ji, e in zip(w, j, ev))
            neu = sum(wi * A[:, ji] for wi, ji in zip(w, j))
            o["trend_surveyed_pct"] = round(float(np.median(surv)), 2)
            put(o, "trend_pct", neu, 2)
        out.append(o)
    t = pd.DataFrame(out).sort_values(["iso3", "year"]).reset_index(drop=True)
    dk = (t.raw_published_pct - t.owid_complement_pct)
    report["owid"] = {"cells": len(t), "dk_convention_median_pts": round(float(dk.median()), 2),
                      "dk_convention_max_abs_pts": round(float(dk.abs().max()), 2),
                      "smoothing_median_abs_pts": round(float((t.trend_surveyed_pct - t.raw_corrected_pct).abs().median()), 2),
                      "offset_median_abs_pts": round(float((t.trend_pct_med - t.trend_surveyed_pct).abs().median()), 2)}
    ready = t[t.trend_pct_med.notna()][["owid_entity", "year", "trend_pct_med"]].rename(
        columns={"owid_entity": "entity", "trend_pct_med": "accept_pct_trend"})
    return t, ready.sort_values(["entity", "year"]).reset_index(drop=True)


GAI_NAMES = {"Czechia": "Czech Republic", "United Kingdom": "Great Britain"}   # Table A.2's names, where they differ


TRAJ_SRC = "data/models/trajectory_checks.json (scripts/check_trajectories.py); planning/period_cohort.md section 10"
GROUP_SRC = "data/models/group_checks.json (scripts/check_support.py --groups); planning/period_cohort.md section 10"


def trajectory_calibration():
    """Estimates 0.3.0: the synthetic checks of within-cohort change (T2 per line, T2c per country, GW per group),
    as the range over the five scenarios (one seed each), so the methods page can quote them."""
    tc = json.load(open(M / "trajectory_checks.json"))
    gc = json.load(open(M / "group_checks.json"))
    sc = tc["scenarios"]
    rows = []
    def add(qty, val, unit, note, src=TRAJ_SRC):
        rows.append({"quantity": qty, "value": round(float(val), 3), "unit": unit, "source": src, "note": note})
    t2 = [v["T2"] for v in sc.values()]
    t2c = [v["T2c"] for v in sc.values()]
    var = [v["T2c"] for k, v in sc.items() if k != "S2"]
    five = "over the five synthetic scenarios S1, S2, S3, S7 and S9n, one seed each"
    four = "over S1, S3, S7 and S9n, where the true change varies between countries"
    add("within_cohort_line_coverage_min", min(r["coverage"] for r in t2), "fraction of lines", f"T2: lowest share of lines whose 90% interval covered the true change per decade, {five}")
    add("within_cohort_line_coverage_max", max(r["coverage"] for r in t2), "fraction of lines", f"T2: the same, highest")
    add("within_cohort_line_rmse_min", min(r["rmse_pts_per_decade"] for r in t2), "points per decade", f"T2: lowest root-mean-square error of a line's change, {five}")
    add("within_cohort_line_rmse_max", max(r["rmse_pts_per_decade"] for r in t2), "points per decade", "T2: the same, highest")
    add("within_cohort_country_coverage_min", min(r["coverage"] for r in t2c), "fraction of countries", f"T2c: lowest share of countries whose statement's 90% interval covered the truth, {five}")
    add("within_cohort_country_coverage_max", max(r["coverage"] for r in t2c), "fraction of countries", "T2c: the same, highest")
    add("within_cohort_country_rmse_min", min(r["rmse_pts_per_decade"] for r in t2c), "points per decade", f"T2c: lowest root-mean-square error of the country statement, {five}")
    add("within_cohort_country_rmse_max", max(r["rmse_pts_per_decade"] for r in t2c), "points per decade", "T2c: the same, highest")
    add("within_cohort_country_slope_min", min(r["slope"] for r in var), "ratio", f"T2c: lowest calibration slope (true on estimated), {four}; below 1 means differences between countries are overstated")
    add("within_cohort_country_slope_max", max(r["slope"] for r in var), "ratio", "T2c: the same, highest")
    add("within_cohort_country_wrong_sign_max", max(r["wrong_sign"] for r in var), "fraction of countries", f"T2c: highest share of countries stated to rise or fall where the truth went the other way, {four}")
    add("within_cohort_country_false_claim_s2", sc["S2"]["T2c"]["claimed"], "fraction of countries", "T2c: share of countries stated to rise or fall in S2, where no country changed within cohorts")
    gw = gc["GW"]
    add("within_cohort_group_coverage", gw["coverage"], "fraction of rows", "GW: share of group means (4 groups x 5 scenarios) whose 90% interval covered the truth", GROUP_SRC)
    add("within_cohort_group_rmse", gw["rmse"], "points per decade", "GW: root-mean-square error of the group means", GROUP_SRC)
    return rows


def calibration(report):
    """The method's constants that the README quotes, one row each (estimates 0.1.1; the trajectory rows 0.3.0)."""
    syn = json.load(open(M / "time_Synthetic10_diag.json"))
    st = report["sharp_turn"]
    return pd.DataFrame(trajectory_calibration() + short_series_calibration() + [
        {"quantity": "sharp_turn_band_coverage", "value": round(float(syn["truth_coverage_90"]), 3), "unit": "fraction of years",
         "source": "data/models/time_Synthetic10_diag.json (scripts/fit_time.py --synthetic 10)",
         "note": "share of years in which the 90% band of a per-country time fit covered the true curve, for a synthetic country with a sharp turn and 10 surveys"},
        {"quantity": "sharp_turn_factor", "value": TURN_FACTOR, "unit": "fraction",
         "source": "planning/estimates_v01.md section 3.9", "note": "near_turn's threshold as a fraction of the synthetic curve's largest change of slope"},
        {"quantity": "sharp_turn_threshold", "value": st["threshold_logit_per_year"], "unit": "logit per year per year",
         "source": "data/models/time_Synthetic10.nc", "note": "the change of slope over w-year windows above which near_turn is 1"},
    ]).sort_values("quantity").reset_index(drop=True)


def gai(keys, draws, report):
    rows = []
    for _, kr in keys.iterrows():
        d = draws[kr.country]
        yrs = d["years"]
        sel = (yrs >= GAI_PERIOD[0]) & (yrs <= GAI_PERIOD[1])
        r = {**kr[KEYS].to_dict(), "gai_country": GAI_NAMES.get(kr.country, kr.country), "gai_edition": "2021",
             "gai_table": "A.2", "gai_period": f"{GAI_PERIOD[0]}-{GAI_PERIOD[1]}", "years_in_period": int(sel.sum())}
        if sel.any():
            put(r, "accept_period_mean", d["neutral"][:, sel].mean(1), 1)
        else:
            r.update(accept_period_mean_med=np.nan, accept_period_mean_lo90=np.nan, accept_period_mean_hi90=np.nan)
        rows.append(r)
    t = pd.DataFrame(rows)
    # the rank correlation with Table A.2, computed locally from data/gai/ (scripts/gai_table_a2.py); no GAI value is written
    a2 = D / "gai" / "gai2021_tableA2.csv"
    if a2.exists():
        from scipy.stats import spearmanr
        m = t.merge(pd.read_csv(a2), on="gai_country", how="left")
        assert m.gai_2017_2020.notna().all(), f"no Table A.2 row for {list(m.country[m.gai_2017_2020.isna()])}"
        m = m[m.accept_period_mean_med.notna()]
        rho = spearmanr(m.accept_period_mean_med, m.gai_2017_2020).statistic
        report["gai"] = {"spearman_rho": round(float(rho), 3), "countries": len(m), "table_a2_sha256": sha(a2)}
    else:
        report["gai"] = "rank correlation not computed: data/gai/gai2021_tableA2.csv absent (scripts/gai_table_a2.py)"
    return t


# ---------------------------------------------------------------- purple's tables
def drift_tables(report):
    try:
        from ivs import drift
        fns = (drift.who_changed, drift.drift, drift.support)
    except (ImportError, AttributeError) as e:
        report["drift"] = f"pending: ivs/drift.py not available ({type(e).__name__})"
        return None
    wc, dr, sup = drift.who_changed(), drift.drift(), drift.support()
    # the DK sensitivity (README; estimates 0.1.1): the survey-year fit and its DK-as-accepting twin, pooled rows only
    wc["fit"] = "dated"
    sens = []
    for fit, name in (("survey_year", "APC_real_t4000_ss0"), ("survey_year_dk", "APC_real_t4000_ss0_dk")):
        w = drift.who_changed(name, levels={})
        w["fit"] = fit
        sens.append(w)
        report.setdefault("who_changed_fits", []).append(f"data/models/{name}.nc")
    wc = pd.concat([wc, *sens], ignore_index=True)
    rel = lambda f: str(Path(f).resolve().relative_to(ROOT)) if Path(f).is_absolute() else str(f)
    report["drift"] = {"support": sup, "fits": [rel(f) for f in getattr(drift, "FITS", [])]}
    return {"who_changed": wc.sort_values(["scope", "fit", "f", "interval"]).reset_index(drop=True),
            "drift": dr.sort_values(["scope", "variant", "f", "horizon"]).reset_index(drop=True), "support": sup,
            "fits": list(getattr(drift, "FITS", [])) + [ROOT / f for f in report["who_changed_fits"]]}


# ---------------------------------------------------------------- 0.3.0: cohorts and the period turn
TURNS = M / f"turning_points_{APC}.json"


def trajectory_support():
    """within_cohort_level, from the checks of planning/period_cohort.md section 10."""
    tc = json.load(open(M / "trajectory_checks.json"))["decision"]
    gw = json.load(open(M / "group_checks.json"))["GW"]["pass"]
    lev = "country" if tc["per_country_published"] else "region" if gw else "equal_country_mean"
    return tc, lev


def respondent_frame():
    """The analysis frame on interview dates, valid answers only, with the columns the 0.3.0 tables need."""
    from ivs.explore import analysis_frame
    d = analysis_frame(dates=True)
    return d.loc[d.valid, ["survey", "S017", "F118", "age", "low", "cohort_dated"]].rename(columns={"cohort_dated": "birth_year"})


def cohort_tables(keys, countries_t, trend, frame, report):
    from ivs import cohorts, drift
    k = drift.keys()
    k["owid_entity"] = keys.set_index("country").owid_entity
    dec, _ = trajectory_support()
    dips = {d["country"].replace("_", " ") for d in json.load(open(M / "late_dips.json"))["dips"]}
    a_cells = pd.read_parquet(M / f"{APC}_cells.parquet")
    resp = cohorts.birth_counts(frame, cohorts.survey_table(a_cells))
    t, rep = cohorts.tables(k, countries_t.set_index("iso3"), trend, dec, dips, resp, name=APC)
    report["within_cohort"] = rep
    return t


def period_turn(report):
    """The 1999 turn (planning/model_plan.md section 11.3), from the production fit: the global period curve's slopes
    over 1990-98, 1998-2007 and 2007-18, the changes of slope at 1998 and 2007, and the largest change of slope on the
    knot grid. On the accepting side: the fit's curve is on the 1-4 side, so signs are flipped and lo/hi swapped."""
    j = json.load(open(TURNS))
    pg = j["period_global"]
    rows = []
    def add(qty, y0, y1, lmh, note):
        lo, med, hi = (-v for v in lmh)
        rows.append({"quantity": qty, "year_start": y0, "year_end": y1, "per_decade_med": round(med, 3),
                     "per_decade_lo90": round(hi, 3), "per_decade_hi90": round(lo, 3), "fit": j["fit"], "note": note})
    for seg, lmh in zip(pg["segments"], pg["slopes_per_decade"]):
        y0, y1 = (int(v) for v in seg.split("-"))
        add("slope", y0, y1, lmh, "the common period curve's average slope over the segment; positive: acceptance rising")
    for b in pg["bends"]:
        add("bend", int(b["at"]), int(b["at"]), b["slope_change"], "slope of the next segment minus the previous one; negative: change slowed")
    grid = j["period_knot_grid"]
    big = max(grid, key=lambda g: g["bend"][1])
    add("largest_bend", int(big["year"]), int(big["year"]), big["bend"],
        "the knot grid's largest change of slope anywhere: slope over the next 8 years minus slope over the previous 8")
    report["period_turn"] = {"largest_bend_year": int(big["year"])}
    return pd.DataFrame(rows).sort_values(["quantity", "year_start"]).reset_index(drop=True)


AGE_GRAD_MIN = 100      # post 1: respondents aged 18-79 with a valid answer needed for a survey's age gradient


def survey_details(keys, cells_time, frame, report):
    """Estimates 0.3.0: the per-survey numbers of post 1 that 0.2.2 lacked, for the used surveys: the share answering
    7-10 and the age gradient (scripts/age_gradient_count.py; exploratory_findings.md section 3). Reads the respondent
    data; writes survey aggregates only."""
    from ivs.explore import ODD_SCALE
    d = frame[frame.survey.isin(cells_time.survey) & ~frame.survey.isin(ODD_SCALE)]
    kk = keys.set_index("country")
    ct = cells_time.set_index("survey")
    rows = []
    for sv, g in d.groupby("survey"):
        kr = kk.loc[ct.country[sv]]
        r = {"iso3": kr.iso3, "owid_entity": kr.owid_entity, "country": ct.country[sv], "survey": sv,
             "program": ct.program[sv], "year": int(ct.year[sv]), "respondents": len(g)}
        w = g.S017
        r["high_pct"] = round(100 * float((w * g.F118.between(7, 10)).sum() / w.sum()), 2) if len(g) >= SMALL else np.nan
        a = g[g.age.between(18, 79)]
        r["age_gradient_respondents"] = len(a)
        if len(a) >= AGE_GRAD_MIN:
            w, x, y = a.S017, a.age / 10, 1.0 - a.low
            xm, ym = (w * x).sum() / w.sum(), (w * y).sum() / w.sum()
            r["age_gradient_pts_per_10y"] = round(100 * float((w * (x - xm) * (y - ym)).sum() / (w * (x - xm) ** 2).sum()), 2)
        else:
            r["age_gradient_pts_per_10y"] = np.nan
        rows.append(r)
    t = pd.DataFrame(rows)
    assert set(t.survey) == set(cells_time.survey), "survey_details and the time cells disagree"
    gr = t.age_gradient_pts_per_10y.dropna()
    report["survey_details"] = {"surveys": len(t), "with_age_gradient": int(len(gr)), "older_less_accepting": int((gr < 0).sum()),
                                "median_gradient_pts_per_10y": round(float(gr.median()), 2)}
    return t.sort_values(["iso3", "year", "survey"]).reset_index(drop=True)


# ---------------------------------------------------------------- 0.4.0: the 23 countries outside the 55
# planning/coverage_options.md, "Decision after the check" and "Estimates 0.4.0 (build)". Separate tables; the 23 are
# in no group or pooled statistic, and nothing above reads them.
CELLS_MORE = D / "cells_time_more.parquet"
BANDS_MORE = D / "cells_binary_more.parquet"
SHORT = M / "short_series_checks.json"
OPTB_DRAWS = 4000


def more_keys():
    cc = pd.read_csv(ROOT / "planning" / "coverage_countries.csv")
    cm = pd.read_parquet(CELLS_MORE)
    grp = cm.groupby("country").group.first()
    cc = cc[cc.country.isin(grp.index)][["S003", "country"]]
    ent = pd.read_csv(ROOT / "planning" / "owid_entities.csv", keep_default_na=False)[["S003", "owid_entity"]]
    wpp = pd.read_csv(D / "wpp" / "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz", usecols=["LocID", "ISO3_code"],
                      low_memory=False).dropna().drop_duplicates()
    k = cc.merge(ent, on="S003", how="left").merge(wpp, left_on="S003", right_on="LocID", how="left")
    assert len(k) == 23 and k.ISO3_code.notna().all() and k.owid_entity.ne("").all(), k
    assert not set(k.S003) & set(countries().S003), "a country of the 23 is among the 55"
    k = k.rename(columns={"ISO3_code": "iso3"})[["S003", "iso3", "owid_entity", "country"]]
    k["coverage"] = k.country.map(grp)
    return k.sort_values("iso3").reset_index(drop=True), cm


def option_b(c, seed):
    """Program-neutral and as-surveyed accepting draws at each of the country's surveys (draws x surveys), as checked
    in the short-series check (scripts/check_short_series.py option_b)."""
    rng = np.random.default_rng(seed)
    sig = xr.open_dataset(M / "time_hier.nc").sigma_surv.values.ravel()
    n = c.n.values
    p = np.clip(c.share.values, 0.5 / n, 1 - 0.5 / n)       # the 1-4 share; the clip binds only at 0 or 100%
    se = np.sqrt(1 / (n * p * (1 - p)))
    k = len(c)
    surveyed = np.log(p / (1 - p))[None, :] - rng.normal(0, 1, (OPTB_DRAWS, k)) * se[None, :] \
        - rng.choice(sig, (OPTB_DRAWS, 1)) * rng.standard_t(4, (OPTB_DRAWS, k))
    h = rng.normal(H_MU, H_SD_WIDE, (OPTB_DRAWS, 1))
    return accept(surveyed - h * (c.evs.values - 0.5)[None, :]), accept(surveyed)


def more_tables(report):
    mk, cm = more_keys()
    rep = report.setdefault("more", {})
    t17 = mk[mk.coverage == "trend"].reset_index(drop=True)
    sub = {}
    trend, ctry, draws, fits = trend_tables(t17, cm, sub)
    rep["sharp_turn_countries_flagged_at_factor"] = sub["sharp_turn"]["countries_flagged_at_factor"]
    rows = {r["country"]: r for r in ctry}
    tr = trend.set_index(["country", "year"])
    for k, r in rows.items():
        r.pop("_h_used")
        put(r, "latest_accept", draws[k]["neutral"][:, -1], 1)
        r["latest_basis"] = "curve"
        assert r["latest_accept_med"] == tr.loc[(k, r["last_year"]), "accept_med"]
    for kr in mk[mk.coverage == "two_survey"].itertuples():
        c = cm[cm.country == kr.country].sort_values("year").reset_index(drop=True)
        An, As = option_b(c, int(kr.S003))
        span = int(c.year.iloc[-1] - c.year.iloc[0])
        r = {"iso3": kr.iso3, "owid_entity": kr.owid_entity, "country": kr.country, "first_year": int(c.year.iloc[0]),
             "last_year": int(c.year.iloc[-1]), "surveys": len(c), "surveys_wvs": int((c.program == "WVS").sum()),
             "surveys_evs": int((c.program == "EVS").sum()),
             "program_level": {0.0: "WVS", 1.0: "EVS", 0.5: "both"}[program_level(c)], "trend_fit": ""}
        ch, chs = An[:, -1] - An[:, 0], As[:, -1] - As[:, 0]
        put(r, "change_pts", ch, 1)
        put(r, "change_per_decade", 10 * ch / span, 2)
        put(r, "change_per_decade_surveyed", 10 * chs / span, 2)
        lo, hi = np.percentile(ch, [5, 95])
        r["change_direction"] = "rise" if lo > 0 else "fall" if hi < 0 else "unclear"
        last = c.iloc[-1]
        r["latest_selfadm"] = int(last.selfadm)
        r["sharp_turn"] = pd.NA
        r["latest_basis"] = "survey"
        r["_latest_survey"] = last.survey
        rows[kr.country] = r
    bands = latest_bands(mk, BANDS_MORE)
    last_sv = cm.sort_values(["year", "n"]).groupby("country").survey.last()
    b1 = bands.groupby("country").survey.first()
    assert len(b1) == 23 and (b1 == last_sv.reindex(b1.index)).all(), "age bands not from the latest survey"
    sm = {}
    gaps = gap(bands, sm)
    rep["small_cells"] = sm["small_cells"]
    for k, r in rows.items():
        r.update(gaps[k])
        r["coverage"] = mk.set_index("country").coverage[k]
        r["latest_year"] = r["last_year"]
        r["programs_overlap"] = overlap(cm[cm.country == k])
        r["notes"] = ""
    rep["fits"] = [str(f.relative_to(ROOT)) for f in fits]
    rep["latest_survey_two"] = {k: r["_latest_survey"] for k, r in rows.items() if "_latest_survey" in r}
    return mk, cm, rows, trend.sort_values(["iso3", "year"]).reset_index(drop=True), bands, fits


def finish_more(rows, surveys_more):
    """latest_accept of the two-survey countries: the latest survey's share and Wilson interval, as surveys_more.csv."""
    from codebook import COUNTRIES_MORE_ORDER
    sv = surveys_more.set_index("survey")
    for r in rows.values():
        s = r.pop("_latest_survey", None)
        if s is not None:
            r["latest_accept_med"], r["latest_accept_lo90"], r["latest_accept_hi90"] = (
                round(float(sv.accept_pct[s]), 1), round(float(sv.accept_lo90[s]), 1), round(float(sv.accept_hi90[s]), 1))
    t = pd.DataFrame(list(rows.values()))
    return t[COUNTRIES_MORE_ORDER].sort_values("iso3").reset_index(drop=True)


SHORT_SRC = "data/models/short_series_checks.json (scripts/check_short_series.py); planning/coverage_options.md, 'Short-series check (results)'"


def short_series_calibration():
    """Estimates 0.4.0: the short-series check of the time model (S1-S5) and of the two-survey change (option b), as the
    lowest and highest value over the four span cells (10, 15, 20 and 25 years)."""
    j = json.load(open(SHORT))
    cells = j["cells"]
    spans = "over the four span cells of 10, 15, 20 and 25 years"
    rows = []
    def add(qty, vals, unit, note):
        for m, f in (("min", min), ("max", max)):
            rows.append({"quantity": f"short_series_{qty}_{m}", "value": round(float(f(vals)), 3), "unit": unit,
                         "source": SHORT_SRC, "note": f"{note}: {'lowest' if m == 'min' else 'highest'} {spans}"})
    v = lambda k: [cells[s][k]["value"] for s in cells]
    add("change_coverage", v("S1"), "fraction of series", "S1: share of synthetic series whose 90% interval of change_pts covered the true change (bar 0.80)")
    add("slope", v("S2"), "ratio", "S2: calibration slope, true change on estimated (bar 0.75 to 1.2; below 0.75 at 10, 15 and 20 years, meaning differences in change between countries are overstated)")
    add("false_claims", v("S3"), "fraction of series", "S3: share of flat synthetic series stated to rise or fall (bar 0.20)")
    add("wrong_sign", v("S4"), "fraction of series", "S4: share of changing synthetic series stated to move the wrong way (bar 0.05)")
    add("curve_coverage", v("S5"), "fraction of years", "S5: share of years whose 90% band covered the true curve (bar 0.80)")
    add("two_survey_coverage", [j["option_b"][s]["all"]["S1"] for s in j["option_b"]], "fraction of pairs",
        "the two-survey change (option b): share of synthetic pairs whose 90% interval covered the true change (bar 0.80)")
    return rows


# ---------------------------------------------------------------- write
def write(df, path):
    df.to_csv(path, index=False, float_format="%.6g", lineterminator="\n")


def git_state():
    """The last commit that changed the code the build runs (not HEAD, so committing the outputs doesn't change them)."""
    code = ["ivs", "scripts/build_estimates.py", "scripts/codebook.py", "scripts/fit_time.py"]
    head = subprocess.run(["git", "log", "-1", "--format=%H", "--", *code], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *code], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return head, bool(dirty)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "estimates"))
    ap.add_argument("--no-owid", action="store_true", help="skip surveys, owid_years and owid_ready (a partial build, "
                    "for testing; not a release)")
    a = ap.parse_args()
    out = Path(a.out)
    (out / "tables").mkdir(parents=True, exist_ok=True)
    report = {}
    keys = countries()
    cells_time = pd.read_parquet(D / "cells_time.parquet")
    trend, ctry, draws, fits = trend_tables(keys, cells_time, report)
    bands = latest_bands(keys)
    gaps = gap(bands, report)
    grad = apc_gradient()
    ctry_h = {r["country"]: r.pop("_h_used") for r in ctry}
    flags = survey_flags(keys, cells_time, draws, report)
    dips = {d["country"].replace("_", " ") for d in json.load(open(M / "late_dips.json"))["dips"]}
    dt = drift_tables(report)
    sup = dt["support"] if dt else None
    _, wc_level = trajectory_support()
    lev = lambda table: "pending" if sup is None else ("country" if sup[table].get("country") else
                                                        "region" if sup[table].get("region") else "equal_country_mean")
    cols = []
    for r in ctry:
        k = r["country"]
        r.update(gaps[k])
        put(r, "age_gradient", grad[k], 3)
        r["who_changed_level"], r["drift_level"] = lev("who_changed"), lev("drift")
        r["within_cohort_level"] = wc_level
        r["late_dip"] = int(k in dips)
        fk = flags[flags.country == k]
        r["documented_flags"] = int((fk.flag_kind == "documented").sum())
        r["model_flags"] = int((fk.flag_kind == "model").sum())
        r["notes"] = NOTES.get(k, "")
        r["region"] = region4(k, REGION_OWID[k])
        r["programs_overlap"] = overlap(cells_time[cells_time.country == k])
    countries_t = pd.DataFrame(ctry)
    order = KEYS + ["region", "first_year", "last_year", "surveys", "surveys_wvs", "surveys_evs", "program_level", "programs_overlap", "trend_fit",
                    *[f"{n}_{s}" for n in ("change_pts", "change_per_decade", "change_per_decade_surveyed") for s in ("med", "lo90", "hi90")],
                    "change_direction", "gap_young_old_med", "gap_young_old_lo90", "gap_young_old_hi90", "gap_survey", "gap_note",
                    "age_gradient_med", "age_gradient_lo90", "age_gradient_hi90", "who_changed_level", "drift_level",
                    "within_cohort_level", "latest_selfadm", "sharp_turn", "late_dip", "documented_flags", "model_flags", "notes"]
    countries_t = countries_t[order].sort_values("iso3").reset_index(drop=True)
    tables = {"trend": trend.sort_values(["iso3", "year"]).reset_index(drop=True), "countries": countries_t,
              "age_latest": age_latest(bands), "offsets": offsets(keys, ctry_h, report), "survey_flags": flags,
              "gai_comparison": gai(keys, draws, report), "calibration": calibration(report)}
    mk, cm, more_rows, trend_more, bands_more, fits_more = more_tables(report)
    tables["trend_more"] = trend_more
    tables["age_latest_more"] = age_latest(bands_more)
    if not a.no_owid:
        tables["surveys"], tables["surveys_more"] = surveys(keys, cells_time, report, more=(mk, cm, "surveys_more"))
        tables["countries_more"] = finish_more(more_rows, tables["surveys_more"])
    if not a.no_owid:
        tables["owid_years"], tables["owid_ready"] = owid_years(keys, draws, report)
    if dt:
        tables["who_changed"], tables["drift"] = dt["who_changed"], dt["drift"]
    frame = respondent_frame()
    tables.update(cohort_tables(keys, countries_t, tables["trend"], frame, report))
    tables["period_turn"] = period_turn(report)
    tables["survey_details"] = survey_details(keys, cells_time, frame, report)
    del frame
    for name, df in tables.items():
        write(df, out / "tables" / f"{name}.csv")
    for name in ("who_changed", "drift"):            # no stale copy while purple's module is pending
        if not dt and (out / "tables" / f"{name}.csv").exists():
            (out / "tables" / f"{name}.csv").unlink()
    from codebook import CODEBOOK
    cb = {t: CODEBOOK[t] for t in CODEBOOK if t in tables}
    (out / "codebook.yaml").write_text("# Every column of every table in tables/ (generated by scripts/build_estimates.py).\n"
                                      + yaml.safe_dump(cb, sort_keys=False, allow_unicode=True, width=110))
    # provenance
    inputs = sorted((D / "wpp").glob("*.gz")) + [D / "cells_time.parquet", D / "cells_binary.parquet", D / "owid_never_just_agg_homosexuality.csv",
              ROOT / "planning" / "coverage_countries.csv",
              ROOT / "planning" / "owid_entities.csv", M / "late_dips.json", M / "real_report.json", M / "mode_within.json",
              M / "trajectory_checks.json", M / "group_checks.json", TURNS, CELLS_MORE, BANDS_MORE, SHORT]
    inputs += [p for p in (M / "support_checks.json",) if p.exists()]     # purple's section 5 results, read by support()
    fitfiles = sorted(set(fits) | set(fits_more) | {M / f"{APC}.nc", M / f"{APC}_scalars.nc", M / "time_hier.nc", M / "time_Synthetic10.nc"}
                      | ({Path(f) if Path(f).is_absolute() else ROOT / f for f in dt["fits"]} if dt else set()))
    diags = []
    for f in fitfiles:
        if f.suffix != ".nc":
            continue
        dj = f.with_name(f.name.replace("_scalars.nc", ".nc").replace(".nc", "_diag.json"))
        if dj.exists() and dj not in diags:
            diags.append(dj)
    head, dirty = git_state()
    import pdt
    prov = {"dataset": "ivs-acceptance-estimates", "version": (ROOT / "estimates" / "VERSION").read_text().strip()
            if (ROOT / "estimates" / "VERSION").exists() else "0.1.0",
            "code_commit": head, "code_modified_since_commit": dirty,
            "toolkit": {"publicdatatoolkit": pdt.__version__,
                        "pdt-wvs": subprocess.run(["git", "-C", WVS_REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
                        "pdt-evs": subprocess.run(["git", "-C", EVS_REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()},
            "survey_files": {"wvs": {"file": "Trends_VS_1981_2022_stata_v4_1", "doi": "10.14281/18241.27"},
                             "evs": {"file": "ZA7503 v3.0.0", "doi": "10.4232/1.14021"}},
            "inputs": {str(p.relative_to(ROOT)): sha(p) for p in inputs},
            "fits": {str(p.relative_to(ROOT)): sha(p) for p in fitfiles},
            "diagnostics": [str(p.relative_to(ROOT)) for p in diags],
            "build_report": report}
    (out / "provenance.json").write_text(json.dumps(prov, indent=1, sort_keys=False, default=str) + "\n")
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
