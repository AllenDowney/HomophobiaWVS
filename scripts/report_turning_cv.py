"""Grouped 10-fold CV by survey for the shared-bends test (model_plan.md section 11.3): the production APC fit
("base") against APC with period curvature by age group ("pba"), on the real data and on S1 (or the datasets named on the command line, e.g. S10, the power check).
Prints the held-out log score difference, pba minus base, with its SE over surveys."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

M = Path("data/models")
for data in (sys.argv[1:] or ("real", "S1")):
    per = {}
    for tag in ("base", "pba"):
        rows = []
        for k in range(10):
            f = M / f"APC_{data}{'_s0' if data != 'real' else ''}_t4000_ss0_{tag}_cv{k}of10_diag.json"
            if not f.exists():
                print("missing", f.name); continue
            c = json.loads(f.read_text())["cv"]
            rows += list(zip(c["held_surveys"], c["per_survey"]))
        per[tag] = pd.Series(dict(rows))
    d = (per["pba"] - per["base"]).dropna()
    print(f"{data}: {len(d)} surveys; pba - base = {d.sum():+.1f} (SE {d.std() * np.sqrt(len(d)):.1f}); surveys favoring pba {100 * (d > 0).mean():.0f}%")
