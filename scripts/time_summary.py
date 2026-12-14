"""Per-country numbers for post 1 from the time fits (scripts/fit_time.py): for each country, the accepting share
at its first and last survey year (at the country's program level, ivs/models/time.py), the change per decade, and its 90% interval. Writes data/models/time_summary.csv
and prints the counts the post quotes."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, xarray as xr
from ivs.models.time import accept_draws

M = Path("data/models")
rows = []
for f in sorted(M.glob("time_*.nc")):
    k = f.stem[5:]
    if k.startswith("Synthetic") or "_sT" in k or k.endswith("last") or "_mode" in k or k.endswith("_wide"):
        continue
    c = pd.read_parquet(M / f"time_{k}_cells.parquet")
    d = json.load(open(M / f"time_{k}_diag.json"))
    A = accept_draws(xr.open_dataset(f), c)
    span = int(c.year.max() - c.year.min())
    ch = A[:, -1] - A[:, 0]
    pd_ = 10 * ch / span
    q = lambda x: np.percentile(x, [5, 50, 95])
    rows.append({"country": k.replace("_", " "), "surveys": len(c), "first": int(c.year.min()), "last": int(c.year.max()),
                 "first_pct": np.median(A[:, 0]), "last_pct": np.median(A[:, -1]),
                 "change": q(ch)[1], "change_lo": q(ch)[0], "change_hi": q(ch)[2],
                 "per_decade": q(pd_)[1], "per_decade_lo": q(pd_)[0], "per_decade_hi": q(pd_)[2],
                 "passes": round(d["max_rhat"], 3) <= 1.01 and d["min_ess_bulk"] >= 400 and d["div_frac"] < 0.005})
s = pd.DataFrame(rows).round(2)
s.to_csv(M / "time_summary.csv", index=False)
up, down = s.change_lo > 0, s.change_hi < 0
print(f"{len(s)} countries; all pass: {s.passes.all()} (failing: {list(s.country[~s.passes])})")
print(f"rise (90% interval above 0): {up.sum()}; fall: {down.sum()} {list(s.country[down])}; unclear: {(~up & ~down).sum()} {list(s.country[~up & ~down])}")
print(f"median change per decade {s.per_decade.median():.1f} points; median total {s.change.median():.1f}")
print(s.sort_values("per_decade", ascending=False)[["country", "first", "last", "first_pct", "last_pct", "per_decade", "per_decade_lo", "per_decade_hi"]].to_string(index=False))
