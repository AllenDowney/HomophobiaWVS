"""Country-clustered intervals for the sweep: a Bayesian bootstrap over countries on top of the posterior.

For each posterior draw, the countries get Dirichlet(1, ..., 1) weights in place of equal weights, so the
interval adds the uncertainty about which countries were surveyed to the model's own. Point estimates
(medians) stay close to the equal-country ones. Writes data/models/real_sweep_APC_tdhn25_clustered.csv.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from report_real import load, st, ident, M, FS
from ivs.models.sweep import split

NAME = sys.argv[1] if len(sys.argv) > 1 else "APC_real_t4000_ss0_tdhn25"
post, cells, diag = load(NAME)
P, g, C = ident(post)
K = st(post, "K") if "K" in post else None
rng = np.random.default_rng(20261211)
rows, W = [], None
for f in FS:
    s = split(P, g, C, cells, f, K, diag.get("long_series_idx"))
    per = s.pivot(index="draw", columns="ci", values="period").values
    coh = s.pivot(index="draw", columns="ci", values="cohort").values
    if W is None:
        W = rng.dirichlet(np.ones(per.shape[1]), size=per.shape[0])   # the same weights at every f
    pw, cw = (W * per).sum(1), (W * coh).sum(1)
    share = cw / (pw + cw)
    eq = coh.mean(1) / (per.mean(1) + coh.mean(1))
    q = lambda x: np.percentile(x, [5, 50, 95])
    rows.append({"f": f, **dict(zip(("cohort_share_lo", "cohort_share", "cohort_share_hi"), q(share))),
                 **dict(zip(("model_lo", "model_med", "model_hi"), q(eq)))})
out = pd.DataFrame(rows)
out.to_csv(M / f"real_sweep_{NAME.replace('_real_t4000_ss0', '')}_clustered.csv", index=False)
print(out.round(4).to_string(index=False))
