"""How each option in planning/mode_note.md moves post 1's numbers.

    python scripts/mode_options.py

For each option, over the 55 countries: how many rise (90% interval of the change, first to last survey year,
above 0), the median change per decade, and the United States and Japan endpoints. Options:
- c (as now): the per-country fits (data/models/time_summary.csv, scripts/time_summary.py).
- b: the hierarchical time fit (time_hier.nc) at each country's program level as post 1 draws it (WVS 0, EVS 1,
  0.5 where both surveyed it), without the mode term: so (b) is also at the interviewer level (d).
- a_exp, a_hier: the per-country fits with a mode term, m ~ N(-0.10, 0.07) (the EVS 2017 parallel samples,
  scripts/mode_evidence.py) or N(-0.37, 0.13) (the hierarchical fit), refitted for the 13 countries with a
  self-administered survey (time_<Country>_mode<tag>.nc) and drawn at the interviewer level (d); the other 42
  are unchanged.
Also the per-country fits' survey shocks for the two self-administered surveys inside a series (Finland and
Sweden EVS 2009), which no mode term touches in post 1. Writes data/models/mode_options.json.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, xarray as xr
from ivs.models.time import accept_draws, program_level
from ivs.models.time_hier import accept_draws as hier_draws
from ivs.models.cells import YEAR0

M = Path("data/models")
q = lambda x: np.percentile(x, [5, 50, 95])


def row(country, A, c, yrs=None):
    span = int(c.year.max() - c.year.min())
    if yrs is not None:
        A = A[:, (yrs >= c.year.min()) & (yrs <= c.year.max())]
    ch = A[:, -1] - A[:, 0]
    return {"country": country, "change_lo": q(ch)[0], "per_decade": q(10 * ch / span)[1],
            "first_pct": float(np.median(A[:, 0])), "last_pct": float(np.median(A[:, -1]))}


def summarize(t):
    t = pd.DataFrame(t).set_index("country")
    pick = lambda k: {"first": round(t.loc[k, "first_pct"], 1), "last": round(t.loc[k, "last_pct"], 1),
                      "per_decade": round(t.loc[k, "per_decade"], 1)}
    return {"rise": int((t.change_lo > 0).sum()), "of": len(t), "median_per_decade": round(float(t.per_decade.median()), 2),
            "United States": pick("United States"), "Japan": pick("Japan"), "table": t.round(2).reset_index().to_dict("records")}


def main():
    s = pd.read_csv(M / "time_summary.csv")
    countries = list(s.country)
    out = {"c": summarize(s.rename(columns={})[["country", "change_lo", "per_decade", "first_pct", "last_pct"]].to_dict("records"))}

    hc = pd.read_parquet(M / "time_hier_cells.parquet")
    post = xr.open_dataset(M / "time_hier.nc")
    yrs = np.arange(YEAR0, YEAR0 + post["T"].shape[-1])
    rows = []
    for k in countries:
        c = hc[hc.country == k]
        rows.append(row(k, hier_draws(post, int(c.ci.iloc[0]), program_level(c)), c, yrs))
    out["b"] = summarize(rows)

    for tag in ("exp", "hier"):
        rows, ms = [], {}
        for k in countries:
            f = M / f"time_{k.replace(' ', '_')}_mode{tag}.nc"
            base = M / f"time_{k.replace(' ', '_')}.nc"
            ds = xr.open_dataset(f if f.exists() else base)
            c = pd.read_parquet(M / f"time_{k.replace(' ', '_')}_cells.parquet")
            rows.append(row(k, accept_draws(ds, c), c))
            if f.exists():
                d = json.load(open(M / f"time_{k.replace(' ', '_')}_mode{tag}_diag.json"))
                ms[k] = {"m": [round(float(v), 2) for v in q(ds.m_selfadm.values.ravel())],
                         "passes": round(d["max_rhat"], 3) <= 1.01 and d["min_ess_bulk"] >= 400 and d["div_frac"] < 0.005}
        out[f"a_{tag}"] = summarize(rows) | {"refits": ms}

    shocks = {}
    for k, sv in (("Finland", "EVS:2462009"), ("Sweden", "EVS:7522009")):
        c = pd.read_parquet(M / f"time_{k}_cells.parquet")
        e = xr.open_dataset(M / f"time_{k}.nc").eps.stack(s=("chain", "draw")).transpose("s", ...).values
        shocks[sv] = [round(float(v), 2) for v in q(e[:, int(np.flatnonzero(c.survey == sv)[0])])]
    out["midseries_selfadm_eps_own"] = shocks
    (M / "mode_options.json").write_text(json.dumps(out, indent=1, default=float))
    for k in ("c", "b", "a_exp", "a_hier"):
        o = out[k]
        print(k, o["rise"], "of", o["of"], "median/decade", o["median_per_decade"], "US", o["United States"], "Japan", o["Japan"])
    for tag in ("exp", "hier"):
        print(tag, json.dumps(out[f"a_{tag}"]["refits"]))
    print("mid-series eps (own fits):", shocks)


if __name__ == "__main__":
    main()
