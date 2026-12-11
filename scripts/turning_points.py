"""Turning points: the identified bends of the age, period and cohort curves in the APC fit (model_plan.md section 11).

The linear parts of age, period and cohort can't be separated (cohort = year - age), but a change of
slope can: adding any linear reallocation to the three curves leaves every slope difference unchanged.
So the evidence for "change at the same time" (period) versus "change at the same age" (aging) versus
"change between generations" (cohort) is in the bends. For each curve this reports slopes per decade over
consecutive segments, the bends (slope differences) with 90% intervals, and the RMS departure from a
straight line over the observed range. Writes data/models/turning_points_<name>.json.

Period: the global trend T, and P = T + D_c averaged over countries whose span covers the segment.
Cohort: the shared cohort curvature C. Age: the shared age curvature A_curv at the bands' mean ages.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from report_real import load, st, M
from ivs.models.cells import YEAR0, COH0

NAME = sys.argv[1] if len(sys.argv) > 1 else "APC_real_t4000_ss0_tdhn25"
P_SEG = [1990, 1998, 2007, 2018]           # chosen after seeing the evidence figure (post hoc): see the knot grid below
C_SEG = [1930, 1950, 1970, 1990]
q = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]


def slopes(curve, knots, x0):
    """curve (draws, n) on an integer grid starting at x0; slope per decade between consecutive knots."""
    i = np.array(knots) - x0
    return np.stack([10 * (curve[:, b] - curve[:, a]) / (kb - ka) for a, b, ka, kb in zip(i[:-1], i[1:], knots[:-1], knots[1:])], axis=1)


def rms_departure(curve, x):
    X = np.column_stack([np.ones_like(x, dtype=float), x])
    H = X @ np.linalg.pinv(X)
    r = curve - curve @ H.T
    return np.sqrt((r ** 2).mean(1))


def summarize(sl, knots, unit):
    out = {"segments": [f"{a}-{b}" for a, b in zip(knots[:-1], knots[1:])], "slopes_per_decade": [q(sl[:, j]) for j in range(sl.shape[1])]}
    bends = np.diff(sl, axis=1)
    out["bends"] = [{"at": knots[j + 1], "slope_change": q(bends[:, j]), "p_positive": float((bends[:, j] > 0).mean())} for j in range(bends.shape[1])]
    out["unit"] = unit
    return out


def main():
    post, cells, diag = load(NAME)
    T, D, C, A = st(post, "T"), st(post, "D"), st(post, "C"), st(post, "A_curv")
    res = {"fit": NAME}
    # period, global
    res["period_global"] = summarize(slopes(T, P_SEG, YEAR0), P_SEG, "logits per decade")
    yrs = np.arange(1990, 2019)
    res["period_global"]["rms_departure_1990_2018"] = q(rms_departure(T[:, yrs - YEAR0], yrs))
    # period, equal-country, over countries whose span covers each segment
    sp = cells.groupby("ci").year.agg(["min", "max"])
    P = T[:, None, :] + D
    seg_sl = []
    for a, b in zip(P_SEG[:-1], P_SEG[1:]):
        cs = sp[(sp["min"] <= a) & (sp["max"] >= b)].index.values
        seg_sl.append((cs, 10 * (P[:, cs, b - YEAR0] - P[:, cs, a - YEAR0]) / (b - a)))
    both = sorted(set(seg_sl[0][0]) & set(seg_sl[1][0]) & set(seg_sl[2][0]))
    sl = np.stack([10 * (P[:, both, b - YEAR0] - P[:, both, a - YEAR0]).mean(1) / (b - a) for a, b in zip(P_SEG[:-1], P_SEG[1:])], axis=1)
    res["period_countries"] = summarize(sl, P_SEG, "logits per decade, equal-country")
    res["period_countries"]["countries"] = len(both)
    # per country: share of countries whose own bends have the same sign as the global ones
    cb = np.diff(np.stack([10 * (P[:, both, b - YEAR0] - P[:, both, a - YEAR0]) / (b - a) for a, b in zip(P_SEG[:-1], P_SEG[1:])], axis=2), axis=2).mean(0)
    gsign = np.sign(np.median(np.diff(slopes(T, P_SEG, YEAR0), axis=1), axis=0))
    res["period_countries"]["share_same_sign_as_global"] = [float((np.sign(cb[:, j]) == gsign[j]).mean()) for j in range(2)]
    # per country: how many have their own 1998 bend clearly positive (90% interval above 0); D_c is pooled
    # toward 0, so countries inherit T's bend unless their data say otherwise
    b98 = (10 * (P[:, both, 2007 - YEAR0] - P[:, both, 1998 - YEAR0]) / 9) - (10 * (P[:, both, 1998 - YEAR0] - P[:, both, 1990 - YEAR0]) / 8)
    lo98 = np.percentile(b98, 5, axis=0); hi98 = np.percentile(b98, 95, axis=0)
    res["period_countries"]["bend_1998_interval_above_0"] = int((lo98 > 0).sum())
    res["period_countries"]["bend_1998_interval_below_0"] = int((hi98 < 0).sum())
    # knot grid (not chosen after looking): the local bend at every year, slope over the next 8 years minus
    # slope over the previous 8, for the global trend; and for the cohort curve, 10 years either side
    W = 8
    grid = []
    for k in range(YEAR0 + W + 1, 2023 - W + 1):
        i = k - YEAR0
        b = 10 * ((T[:, i + W] - T[:, i]) - (T[:, i] - T[:, i - W])) / W
        grid.append({"year": k, "bend": q(b)})
    res["period_knot_grid"] = grid
    cg = []
    for k in range(1920, 1986):
        i = k - COH0
        b = 10 * ((C[:, i + 10] - C[:, i]) - (C[:, i] - C[:, i - 10])) / 10
        cg.append({"cohort": k, "bend": q(b)})
    res["cohort_knot_grid"] = cg
    # cohort
    res["cohort"] = summarize(slopes(C, C_SEG, COH0), C_SEG, "logits per decade of birth")
    coh = np.arange(1920, 1996)
    res["cohort"]["rms_departure_1920_1995"] = q(rms_departure(C[:, coh - COH0], coh))
    # age: band mean ages
    ages = cells.groupby("band").age.mean().sort_index().values
    asl = np.stack([10 * (A[:, j + 1] - A[:, j]) / (ages[j + 1] - ages[j]) for j in range(len(ages) - 1)], axis=1)
    res["age"] = {"band_mean_ages": [round(float(a), 1) for a in ages], "slopes_per_decade": [q(asl[:, j]) for j in range(asl.shape[1])],
                  "bends": [{"at": round(float(ages[j + 1]), 1), "slope_change": q(np.diff(asl, axis=1)[:, j])} for j in range(asl.shape[1] - 1)],
                  "rms_departure": q(rms_departure(A, ages)), "unit": "logits per decade of age (curvature only; the linear age slope is g_c)"}
    # the comparison in one line: the largest bend of each curve, in logits per decade
    big = lambda bends: max(abs(b["slope_change"][1]) for b in bends)
    res["largest_bend"] = {"period_global": big(res["period_global"]["bends"]), "period_countries": big(res["period_countries"]["bends"]),
                           "cohort": big(res["cohort"]["bends"]), "age": big(res["age"]["bends"])}
    out = M / f"turning_points_{NAME}.json"
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
