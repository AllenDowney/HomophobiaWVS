"""Step 5: descriptive accounting of change between consecutive surveys of a country.

For surveys s0 (year t0) and s1 (year t1) of one country and program, restricted to the ages both
cover (ten-year bands with >= 50 valid answers in both; ages lo..hi):
- cohorts in the age range in both years ("stay"): in s0, ages lo..hi-gap; in s1, ages lo+gap..hi;
- cohorts only in s0 ("exit"): ages above hi-gap in s0, older than the range by t1;
- cohorts only in s1 ("entry"): ages below lo+gap in s1, younger than the range in t0.
(gap = t1 - t0. Groups are defined by age, so they partition each survey; cohort = year - age.)

With P0 = w0s*p0s + w0x*p0x and P1 = w1s*p1s + w1e*p1e (w = weighted shares of the window, p =
shares of the outcome), the change splits exactly into
    within = mean(w0s, w1s) * (p1s - p0s)
    entry  = w1e * (p1e - mean(p0s, p1s))
    exit   = -w0x * (p0x - mean(p0s, p1s))
Within-cohort change mixes aging and period; entry and exit mix cohort and age (plan, Step 5).
This is accounting, not mechanism.
"""
import numpy as np
import pandas as pd

BAND_FLOOR = 50


def shared_range(a, b, floor=BAND_FLOOR):
    def bands(g):
        n = g[g.valid & g.age.notna()].assign(band=lambda x: (x.age // 10 * 10).astype(int)).groupby("band").size()
        return set(n[n >= floor].index)
    common = sorted(bands(a) & bands(b))
    if len(common) < 3:
        return None
    # the longest run of consecutive bands
    runs, cur = [], [common[0]]
    for x in common[1:]:
        cur = cur + [x] if x == cur[-1] + 10 else (runs.append(cur) or [x])
    runs.append(cur)
    run = max(runs, key=len)
    if len(run) < 3:
        return None
    # Clamp to the ages actually observed: the youngest band starts at 10 but respondents are 15+
    # (cold review, finding 1). Without this the entering group is empty for short gaps and
    # people who came of age during the gap count as "stay".
    va, vb = a[a.valid & a.age.notna()].age, b[b.valid & b.age.notna()].age
    lo = max(run[0], int(va.min()), int(vb.min()))
    hi = min(run[-1] + 9, int(va.max()), int(vb.max()))
    return (lo, hi)


def _wmean(g, col):
    w = g.S017
    return (w * g[col]).sum() / w.sum() if w.sum() > 0 else np.nan


def decompose(a, b, lo, hi, col="low"):
    t0, t1 = int(a.year.iloc[0]), int(b.year.iloc[0])
    a = a[a.age.between(lo, hi) & a[col].notna()]
    b = b[b.age.between(lo, hi) & b[col].notna()]
    gap = t1 - t0
    if gap > hi - lo:                                   # no cohort is in the range in both years
        return None
    # Groups by age, so they partition each survey: in s0, those still in range gap years later
    # stay and older ones exit; in s1, those already in range gap years earlier stay and younger enter.
    a_s, a_x = a[a.age <= hi - gap], a[a.age > hi - gap]
    b_s, b_e = b[b.age >= lo + gap], b[b.age < lo + gap]
    W0, W1 = a.S017.sum(), b.S017.sum()
    w0s, w0x = a_s.S017.sum() / W0, a_x.S017.sum() / W0
    w1s, w1e = b_s.S017.sum() / W1, b_e.S017.sum() / W1
    p0s, p0x = _wmean(a_s, col), _wmean(a_x, col) if len(a_x) else 0.0
    p1s, p1e = _wmean(b_s, col), _wmean(b_e, col) if len(b_e) else 0.0
    P0, P1 = _wmean(a, col), _wmean(b, col)
    pbar = (p0s + p1s) / 2
    within = (w0s + w1s) / 2 * (p1s - p0s)
    entry = w1e * (p1e - pbar)
    exit_ = -w0x * (p0x - pbar)
    if not np.isfinite([P0, P1, within, entry, exit_]).all():   # an empty group (in a bootstrap draw)
        return None
    assert abs((P1 - P0) - (within + entry + exit_)) < 1e-9
    return {"P0": 100 * P0, "P1": 100 * P1, "change": 100 * (P1 - P0), "within": 100 * within,
            "entry": 100 * entry, "exit": 100 * exit_, "w_entry": w1e, "w_exit": w0x,
            "p_stay0": 100 * p0s, "p_stay1": 100 * p1s, "p_entry": 100 * p1e, "p_exit": 100 * p0x,
            "logit_change": np.log(P1 / (1 - P1)) - np.log(P0 / (1 - P0)) if 0 < P0 < 1 and 0 < P1 < 1 else np.nan,
            "logit_within": np.log(p1s / (1 - p1s)) - np.log(p0s / (1 - p0s)) if 0 < p0s < 1 and 0 < p1s < 1 else np.nan}


def boot(a, b, lo, hi, reps=200, seed=0, col="low"):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(reps):
        ra = a.iloc[rng.integers(0, len(a), len(a))]
        rb = b.iloc[rng.integers(0, len(b), len(b))]
        r = decompose(ra, rb, lo, hi, col)
        if r:
            out.append([r["change"], r["within"], r["entry"] + r["exit"]])
    q = np.percentile(np.array(out), [2.5, 97.5], axis=0)
    return {"change_lo": q[0, 0], "change_hi": q[1, 0], "within_lo": q[0, 1], "within_hi": q[1, 1],
            "replacement_lo": q[0, 2], "replacement_hi": q[1, 2]}


def pairs(d, exclude=(), reps=200):
    """Accounting for every consecutive same-program pair of surveys in each country."""
    rows = []
    for (country, prog), g in d.groupby(["country", "program"]):
        svs = g[g.valid].groupby("survey").year.first().sort_values()      # surveys that asked F118
        svs = svs[~svs.index.isin(exclude)]
        for s0, s1 in zip(svs.index, svs.index[1:]):
            a, b = g[g.survey == s0], g[g.survey == s1]
            rng = shared_range(a, b)
            if rng is None:
                continue
            r = decompose(a, b, *rng)
            if r is None:
                continue
            # DK bounds: DK and no answer counted as 1-4, or as 5-10
            a2, b2 = a[a.answered], b[b.answered]
            hi_ = decompose(a2.assign(x=a2.low.fillna(1.0)), b2.assign(x=b2.low.fillna(1.0)), *rng, col="x")
            lo_ = decompose(a2.assign(x=a2.low.fillna(0.0)), b2.assign(x=b2.low.fillna(0.0)), *rng, col="x")
            modal = lambda x: x["mode"].where(x["mode"] > 0).mode()
            m0, m1 = modal(a), modal(b)
            r.update({"mode0": m0.iloc[0] if len(m0) else np.nan, "mode1": m1.iloc[0] if len(m1) else np.nan})
            r.update({"country": country, "program": prog, "from": s0, "to": s1,
                      "t0": int(a.year.iloc[0]), "t1": int(b.year.iloc[0]), "ages": f"{rng[0]}-{rng[1]}",
                      "within_dk_as_low": hi_["within"] if hi_ else np.nan, "change_dk_as_low": hi_["change"] if hi_ else np.nan,
                      "within_dk_as_high": lo_["within"] if lo_ else np.nan, "change_dk_as_high": lo_["change"] if lo_ else np.nan,
                      "dk0": 100 * (1 - a.valid[a.answered].mean()), "dk1": 100 * (1 - b.valid[b.answered].mean())})
            r.update(boot(a[a.valid], b[b.valid], *rng, reps=reps))
            rows.append(r)
    out = pd.DataFrame(rows)
    out["replacement"] = out.entry + out.exit
    out["mode_change"] = out.mode0.ne(out.mode1) & out.mode0.notna() & out.mode1.notna()
    out["saturated"] = (out[["P0", "P1"]].min(axis=1) < 10) | (out[["P0", "P1"]].max(axis=1) > 90)
    return out
