"""Per-country fits of the 15 longest series against the pooled production fit (model_plan.md sections 3 and 11.3).

In the pooled fit a country's period curve is the global trend plus a deviation shrunk toward zero, so it
inherits the global 1998 bend unless its data say otherwise (review finding 10). Here each country is fitted
alone (`fit_binary.py --only-country`, slurm/per_country.txt): its period curve is its own T. For each
country and prior scale this reports the 1998 bend (slope 1998-2007 minus slope 1990-98, logits per
decade) with its 90% interval, and the same from the pooled fit. Also the country's surveys inside
1990-2007, since with four to ten surveys a bend rests on very few points.
Also the equal-country average of the countries' own bends, without pooling.
Writes data/models/per_country.json and prints a table.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from report_real import load, st, M
from ivs.models.cells import YEAR0

POOLED = "APC_real_t4000_ss0_dated"
COUNTRIES = ["Netherlands", "United Kingdom", "Japan", "Canada", "Italy", "Spain", "Germany", "Mexico", "France",
             "Australia", "Denmark", "Sweden", "Norway", "United States", "Iceland"]
SCALES = ("02", "05")
q = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]


def bend98(P):
    """P (draws, years): slope per decade 1998-2007 minus 1990-98."""
    s1 = 10 * (P[:, 1998 - YEAR0] - P[:, 1990 - YEAR0]) / 8
    s2 = 10 * (P[:, 2007 - YEAR0] - P[:, 1998 - YEAR0]) / 9
    return s2 - s1


def passes(d):
    n = d["draws"] * d["chains"]
    return round(max(d["max_rhat_key"], d["max_rhat_eta"]), 3) <= 1.01 and min(d["min_ess_bulk_key"], d["min_ess_bulk_eta"]) >= 400 and d["divergences"] / n < 0.005


def main():
    post, cells, _ = load(POOLED)
    P = st(post, "T")[:, None, :] + st(post, "D")
    idx = cells.drop_duplicates("ci").set_index("country").ci
    rows = []
    for ctry in COUNTRIES:
        b = bend98(P[:, idx[ctry], :])
        cs = cells[cells.country == ctry].drop_duplicates("survey")
        r = {"country": ctry, "surveys": int(cs.survey.nunique()),
             "surveys_1990_2007": int(cs.year.between(1990, 2007).sum()),
             "pooled": q(b), "pooled_p_pos": float((b > 0).mean())}
        for s in SCALES:
            name = f"APC_real_t4000_ss0_pc{s}_{ctry.replace(' ', '_')}"
            if not (M / f"{name}.nc").exists():
                continue
            p1, _, d = load(name)
            bb = bend98(st(p1, "T"))
            r[f"alone_{s}"] = q(bb); r[f"alone_{s}_p_pos"] = float((bb > 0).mean())
            r[f"alone_{s}_passes"] = passes(d); r[f"alone_{s}_div"] = d["divergences"]
            r[f"alone_{s}_rhat"] = round(max(d["max_rhat_key"], d["max_rhat_eta"]), 3)
        rows.append(r)
    summ = {}
    for s in SCALES:
        k = f"alone_{s}"
        have = [r for r in rows if k in r]
        summ[s] = {"fits": len(have), "passing": sum(r[f"{k}_passes"] for r in have),
                   "interval_above_0": sum(r[k][0] > 0 for r in have), "interval_below_0": sum(r[k][2] < 0 for r in have),
                   "median_above_0": sum(r[k][1] > 0 for r in have)}
    # the equal-country average of the independent fits' bends, with no pooling: 1,000 draws from each fit,
    # shuffled, averaged across countries draw by draw (the fits are independent)
    rng = np.random.default_rng(1)
    for s in SCALES:
        B = []
        for ctry in COUNTRIES:
            p1, _, _ = load(f"APC_real_t4000_ss0_pc{s}_{ctry.replace(' ', '_')}")
            B.append(rng.permutation(bend98(st(p1, "T")))[:1000])
        avg = np.mean(B, axis=0)
        summ[s]["average_bend"] = q(avg); summ[s]["average_p_pos"] = float((avg > 0).mean())
    out = {"pooled_fit": POOLED, "countries": rows, "summary": summ}
    (M / "per_country.json").write_text(json.dumps(out, indent=1))
    f = lambda v: f"{v[1]:+.2f} [{v[0]:+.2f}, {v[2]:+.2f}]"
    print(f"{'country':15s} {'surveys':>7s} {'90-07':>5s}  {'pooled':22s}  {'alone, sigma_T 0.02':26s}  {'alone, sigma_T 0.05':26s}")
    for r in rows:
        line = f"{r['country']:15s} {r['surveys']:7d} {r['surveys_1990_2007']:5d}  {f(r['pooled']):22s}"
        for s in SCALES:
            k = f"alone_{s}"
            line += f"  {f(r[k]) + ('' if r[k + '_passes'] else ' *'):26s}" if k in r else f"  {'(missing)':26s}"
        print(line)
    print("* fails the bar (R-hat, ESS or divergences)")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
