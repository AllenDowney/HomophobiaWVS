"""How much a curve's end follows the latest survey (post 1, "The latest surveys"; planning/post1_brief.md).

    python scripts/late_dips.py

Screens the 55 per-country time fits (scripts/fit_time.py) for curves whose last five years point down
(posterior probability of a decline over 0.55, and a median decline of at least 1 point; Nigeria's 0.3 points,
at 4-7% acceptance, doesn't count). For those (Slovakia, Chile, Peru, Bulgaria), compares three fits:
- the fit to all surveys;
- `--last drop`: without the latest survey, with its curve carried to the latest survey's year along its last
  slope (the RW2's forecast mean, without new curvature);
- `--last repeat`: with a made-up second survey a year after the latest, same program, size and result: a dip
  with two surveys behind it.
All curves are taken at the latest survey's program level, so they can be read against its point. Reports the
latest point, the curve's end with its 90% band, the share of the gap between the no-last-survey projection
and the point that the full curve closes, the survey shock eps the fit gives the latest survey, and the
five-year change at the end with its probability of a decline. Writes data/models/late_dips.json.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, xarray as xr
from ivs.models.time import grid

M = Path("data/models")


def curve(name, evs_level, extend_to=None, draws=False):
    """The accepting share (percent, draws x years) from time_<name>.nc at program level evs_level (0 WVS, 1 EVS),
    optionally carried along its last slope to extend_to. Returns (years, draws) or, with draws=True, also the
    stacked posterior and the cells."""
    ds = xr.open_dataset(M / f"time_{name}.nc")
    c = pd.read_parquet(M / f"time_{name}_cells.parquet")
    s = ds.stack(s=("chain", "draw"))
    a, h = s.alpha.values, s.h.values
    T = s["T"].transpose("s", ...).values
    yrs = grid(c)
    if extend_to and extend_to > yrs[-1]:
        k = extend_to - yrs[-1]
        T = np.hstack([T, T[:, -1:] + (T[:, -1] - T[:, -2])[:, None] * np.arange(1, k + 1)])
        yrs = np.arange(yrs[0], extend_to + 1)
    A = 100 / (1 + np.exp(a[:, None] + T + h[:, None] * (evs_level - 0.5)))
    return (yrs, A, s, c) if draws else (yrs, A)


q = lambda x: [round(float(v), 1) for v in np.percentile(x, [5, 50, 95])]


def screen():
    out = []
    for f in sorted(M.glob("time_*.nc")):
        k = f.stem[5:]
        if k.startswith("Synthetic") or "_sT" in k or k.endswith("last") or "_mode" in k or k.endswith("_wide"):
            continue
        c = pd.read_parquet(M / f"{f.stem}_cells.parquet")
        yrs, A = curve(k, c.loc[c.year.idxmax(), "evs"])
        d5 = A[:, -1] - A[:, -6]
        out.append({"country": k.replace("_", " "), "p_down_5y": round(float((d5 < 0).mean()), 2), "change_5y": q(d5)})
    return sorted(out, key=lambda r: -r["p_down_5y"])


def dip(k):
    c = pd.read_parquet(M / f"time_{k}_cells.parquet")
    i = c.year.idxmax(); L = c.loc[i]; ev, ly = L.evs, int(L.year)
    p = 100 * (1 - L.share)
    yrs, A, s, _ = curve(k, ev, draws=True)
    eps = s.eps.transpose("s", ...).values[:, i]
    y2, A2, _, c2 = curve(f"{k}_droplast", ev, extend_to=ly, draws=True)
    py = int(c2.year.max())
    y3, A3 = curve(f"{k}_repeatlast", ev)
    j = list(y3).index(ly)
    d5, d5r = A[:, -1] - A[:, -6], A3[:, j] - A3[:, j - 5]
    proj = float(np.median(A2[:, -1]))
    diag = {n: json.load(open(M / f"time_{k}{n}_diag.json")) for n in ("", "_droplast", "_repeatlast")}
    return {
        "country": k, "latest": f"{L.program} {ly}", "latest_point": round(float(p), 1), "latest_n_eff": round(float(L.n)),
        "previous": f"{c2.loc[c2.year.idxmax(), 'program']} {py}", "previous_point": round(float(100 * (1 - c2.loc[c2.year.idxmax(), 'share'])), 1),
        "end": q(A[:, -1]), "end_band_width": round(float(np.subtract(*np.percentile(A[:, -1], [95, 5]))), 1),
        "band_width_at_previous": round(float(np.subtract(*np.percentile(A[:, list(yrs).index(py)], [95, 5]))), 1),
        "eps_latest": q(eps), "sigma_surv": q(s.sigma_surv.values),
        "without_latest_at_previous": q(A2[:, list(y2).index(py)]), "without_latest_projected": q(A2[:, -1]),
        "gap_closed": round((float(np.median(A[:, -1])) - proj) / (float(p) - proj), 2),
        "change_5y": q(d5), "p_down_5y": round(float((d5 < 0).mean()), 2),
        "repeat_end": q(A3[:, j]), "repeat_change_5y": q(d5r), "repeat_p_down_5y": round(float((d5r < 0).mean()), 2),
        "fits_pass": {n or "full": round(d["max_rhat"], 3) <= 1.01 and d["min_ess_bulk"] >= 400 and d["div_frac"] < 0.005
                      for n, d in diag.items()},
    }


def main():
    sc = screen()
    dips = [r["country"] for r in sc if r["p_down_5y"] > 0.55 and r["change_5y"][1] <= -1]
    res = {"screen": sc, "dips": [dip(k.replace(" ", "_")) for k in dips]}
    (M / "late_dips.json").write_text(json.dumps(res, indent=1))
    print("screen (top 8):", json.dumps(sc[:8]))
    for r in res["dips"]:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
