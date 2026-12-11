"""The prior-anchored headline (model_plan.md section 11): the cohort share of the decline with a stated prior on
f, the aging fraction of the age gradient, in place of a single assumed f.

Within a posterior draw the total decline doesn't depend on f, so the cohort share is exactly linear in f:
share(f) = share(0) + f * (share(1) - share(0)). Each posterior draw gets an f from the prior and, for the
clustered version, Dirichlet(1, ..., 1) country weights (as in scripts/sweep_clustered.py).
Writes data/models/headline_prior_<name>.json.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from report_real import load, st, ident, M
from ivs.models.sweep import split

NAME = sys.argv[1] if len(sys.argv) > 1 else "APC_real_t4000_ss0_tdhn25"
def _beta(a, b):
    return lambda rng, n: rng.beta(a, b, n)


def _trunc_normal(m, sd, lo, hi):
    def draw(rng, n):
        x = rng.normal(m, sd, 4 * n)
        x = x[(x >= lo) & (x <= hi)]
        while len(x) < n:
            y = rng.normal(m, sd, 4 * n); x = np.concatenate([x, y[(y >= lo) & (y <= hi)]])
        return x[:n]
    return draw


# f < 0 means people become more accepting as they age (review finding 6): the evidence cited doesn't rule it out
PRIORS = {"Beta(1, 4) (proposed)": _beta(1, 4), "Beta(1, 2)": _beta(1, 2), "Beta(1, 9)": _beta(1, 9),
          "uniform on [0, 1]": _beta(1, 1),
          "Normal(0.1, 0.2) on [-0.3, 0.7]": _trunc_normal(0.1, 0.2, -0.3, 0.7),
          "uniform on [-0.3, 0.7]": lambda rng, n: rng.uniform(-0.3, 0.7, n)}
REP = 20
q = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]


def main():
    post, cells, diag = load(NAME)
    P, g, C = ident(post)
    K = st(post, "K") if "K" in post else None
    parts = {}
    for f in (0.0, 1.0):
        s = split(P, g, C, cells, f, K, diag.get("long_series_idx"))
        parts[f] = (s.pivot(index="draw", columns="ci", values="period").values, s.pivot(index="draw", columns="ci", values="cohort").values)
    nd, nc = parts[0.0][0].shape
    rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 20261211)
    W = rng.dirichlet(np.ones(nc), size=nd)
    res = {"fit": NAME}
    for label, w in (("equal-country", np.full((nd, nc), 1 / nc)), ("clustered by country", W)):
        sh = {}
        for f, (per, coh) in parts.items():
            pw, cw = (w * per).sum(1), (w * coh).sum(1)
            sh[f] = cw / (pw + cw)
        r = {}
        for name, draw in PRIORS.items():
            # REP draws of f per posterior draw: with one, the median moved by about 1.5 points between seeds
            fs = draw(rng, nd * REP)
            share = np.tile(sh[0.0], REP) + fs * np.tile(sh[1.0] - sh[0.0], REP)
            r[name] = {"f_prior_90": [float(x) for x in np.percentile(draw(rng, 200000), [5, 50, 95])], "cohort_share": q(share)}
        r["f = 0"] = {"cohort_share": q(sh[0.0])}
        res[label] = r
    (M / f"headline_prior_{NAME}.json").write_text(json.dumps(res, indent=1))
    for label in ("equal-country", "clustered by country"):
        print(label)
        for k, v in res[label].items():
            fp = v.get("f_prior_90")
            print(f"  {k:32s} share {100 * v['cohort_share'][1]:5.1f}% [{100 * v['cohort_share'][0]:5.1f}, {100 * v['cohort_share'][2]:5.1f}]"
                  + (f"   f prior 5/50/95%: {fp[0]:.2f} {fp[1]:.2f} {fp[2]:.2f}" if fp else ""))


if __name__ == "__main__":
    main()
