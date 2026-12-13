"""Per-country review figures for researcher review, not the blog (review/countries/; Task 95, 2026-12-12).

    python scripts/make_review_figures.py [Country ...]       (no argument: all 55 and the index)

One page per country, review/countries/<Country>.png, for flipping through with an image viewer:
- every survey's accepting (5-10) share, colored by program (WVS blue, EVS orange), with a 90% Wilson interval on
  its Kish effective sample size (data/cells_time.parquet);
- two models, each drawn at the WVS level and at the EVS level in the program colors, so every point is read
  against its own program's curve:
    solid, shaded 90% band: the per-country time fit (scripts/fit_time.py, data/models/time_<Country>.nc), the
      curves behind post 1;
    dashed, band edges dotted: the hierarchical time model (scripts/fit_time_hier.py, data/models/time_hier.nc),
      the global trend plus the country's deviation, with its own program offset.
  A program that never surveyed the country is drawn thin and without a band: an extrapolation by the offset.
  Neither curve includes the self-administered shift (hierarchical model: m_selfadm) or the survey shocks.
- squares: self-administered surveys; circles: interviewer-administered.
- a black ring: a survey flagged for its level (FLAGS); date-only notes are listed under the plot, not ringed.
- Sweden 1996 twice: as corrected (used) and as published (hollow), joined by a thin line.
- a label on any survey with a large shock: |posterior median eps_s| above SHOCK_K times the hierarchical model's
  posterior median sigma_surv, in either model. eps > 0 means the survey reads less accepting than its curve.
Same axes on every page: 0-100%, 1981-2023.

The index, review/countries/00_index.png and review/index.csv: one row per country with its surveys, the trend
per decade from both models (first to last survey, at the country's program level, as scripts/time_summary.py),
the largest gap between the two models' median curves (over the country's span, at its program level), the
largest |eps_s| in each model with its survey, and the flags.
"""
import os
os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, xarray as xr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ivs.models.cells import YEAR0, YEAR1, POST_COMMUNIST
from ivs.models import time_hier

M = Path("data/models")
OUT = Path("review/countries")
WVS_C, EVS_C = "#257de0", "#f47230"          # dataviz categorical slots 1 and 2
PCOL = {"WVS": WVS_C, "EVS": EVS_C}
TEXT, TEXT2, GRID = "#1a1a1a", "#5c5c5c", "#e4e4e4"
SHOCK_K = 2.0
Z = 1.645

# Surveys flagged for their level (ringed), and date-only notes (listed, not ringed); planning/issues.md and the
# pdt-wvs / pdt-evs notes on F118.
FLAGS = {
    "WVS:7521996": "Sweden WVS 1996: reverse-coded in the 2026 re-issue; corrected here (issue 1)",
    "EVS:3481999": "Hungary EVS 1999: the whole justifiability battery reads less accepting, cause unknown (issue 6)",
    "EVS:3481991": "Hungary EVS 1991: answers bunched at 1 and 10, almost no age gradient (issue 6)",
    "WVS:1001997": "Bulgaria WVS 1997: 12 points above the EVS survey two years later (late-dips check, 2026-12-12)",
    "WVS:1002006": "Bulgaria WVS 2006: 17 points above the EVS survey two years later (late-dips check, 2026-12-12)",
}
DATE_NOTES = {
    "WVS:1522012": "Chile WVS 2012: interview dates in Dec 2011, fieldwork months 2012; plotted at 2012 (issue 7)",
    "WVS:2031991": "Czechia WVS 1991: fieldwork in Sept 1990 (issue 7); plotted at S020's 1991",
    "EVS:2501990": "France EVS 1990: fieldwork start typed 1999 (issue 8); no effect here",
    "EVS:8261990": "United Kingdom EVS 1990: fieldwork start typed 1999 (issue 8); no effect here",
}
COUNTRY_NOTES = {
    "Italy": "EVS 2008 isn't in the trend file: its item asked about homosexual behaviour (EVS note on F118).",
    "India": "India 2001 and 2006 are left out (five-point scales, issue 4); their item asked about physical relations "
             "between people of the same sex. The wording of the surveys shown isn't documented in the notes.",
    "South Korea": "South Korea 1990 is left out (codes 1, 6 and 10 only, issue 4).",
    "Albania": "The WVS (1998, 2002) and EVS (2008, 2018) surveys never overlap: the rise and the offset can't be separated.",
    "Hungary": "Hungary 1982 has no ages (issue 5); it counts for trends only.",
    "Finland": "Finland 1981 has no ages (issue 5); it counts for trends only.",
}
REGION = pd.read_csv(Path(__file__).resolve().parents[1] / "planning" / "coverage_countries.csv").set_index("country").region.to_dict()


def q(x, axis=0):
    return np.percentile(x, [5, 50, 95], axis=axis)


def wilson(p, n):
    mid = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * np.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return mid - half, mid + half


def own_curves(country):
    """Per-country fit: years, {level: draws x years} at WVS (0) and EVS (1), eps (draws x surveys), its cells."""
    k = country.replace(" ", "_")
    ds = xr.open_dataset(M / f"time_{k}.nc")
    c = pd.read_parquet(M / f"time_{k}_cells.parquet")
    extra = pd.read_parquet("data/cells_time.parquet").set_index("survey")[["selfadm", "share_published"]]
    c = c.drop(columns=[x for x in extra.columns if x in c.columns]).join(extra, on="survey")
    s = ds.stack(s=("chain", "draw"))
    a, h = s.alpha.values, s.h.values
    T = s["T"].transpose("s", ...).values
    yrs = np.arange(int(c.year.min()), int(c.year.max()) + 1)
    A = {lv: 100 / (1 + np.exp(a[:, None] + T + h[:, None] * (lv - 0.5))) for lv in (0, 1)}
    return yrs, A, s.eps.transpose("s", ...).values, c, a, T, h


def level_of(c):
    progs = set(c.program)
    return 0.5 if len(progs) > 1 else float(progs == {"EVS"})


class Hier:
    def __init__(self):
        self.post = xr.open_dataset(M / "time_hier.nc")
        self.cells = pd.read_parquet(M / "time_hier_cells.parquet")
        s = self.post.stack(s=("chain", "draw"))
        self.eps = s.eps.transpose("s", ...).values
        self.sigma_surv = float(np.median(s.sigma_surv.values))
        self.h = s.h.values
        self.u = s.u.transpose("s", ...).values
        self.ci = self.cells.drop_duplicates("country").set_index("country").ci.to_dict()
        self.years = np.arange(YEAR0, YEAR1 + 1)
        self.s = s
        self.m_lo, self.m, self.m_hi = np.percentile(s.m_selfadm.values, [5, 50, 95])

    def curves(self, country, yrs):
        i = self.ci[country]
        j = yrs - YEAR0
        return {lv: time_hier.accept_draws(self.post, i, lv)[:, j] for lv in (0, 1)}

    def eta_base(self, country, yrs):
        i = self.ci[country]
        st = lambda v: self.s[v].transpose("s", ...).values
        return (st("alpha")[:, i, None] + st("T") + st("D")[:, i, :])[:, yrs - YEAR0], self.h + self.u[:, i]

    def eps_for(self, country):
        idx = self.cells.index[self.cells.country == country]
        return self.cells.loc[idx, "survey"].values, self.eps[:, idx]


def per_decade(A_first_last, span):
    d = A_first_last
    return 10 * d / span


def country_page(country, H, thresh):
    yrs, A, eps_own, c, a, T, h = own_curves(country)
    Ah = H.curves(country, yrs)
    present = {"WVS": (c.program == "WVS").any(), "EVS": (c.program == "EVS").any()}
    fig, ax = plt.subplots(figsize=(10, 6.6))
    for lv, prog in ((0, "WVS"), (1, "EVS")):
        col, here = PCOL[prog], present[prog]
        lo, med, hi = q(A[lv])
        hlo, hmed, hhi = q(Ah[lv])
        if here:
            ax.fill_between(yrs, lo, hi, color=col, alpha=0.13, lw=0, zorder=1)
            ax.plot(yrs, hlo, color=col, lw=0.7, ls=(0, (1, 1.5)), zorder=2)
            ax.plot(yrs, hhi, color=col, lw=0.7, ls=(0, (1, 1.5)), zorder=2)
        ax.plot(yrs, med, color=col, lw=2 if here else 0.9, alpha=1 if here else 0.6, zorder=3)
        ax.plot(yrs, hmed, color=col, lw=1.6 if here else 0.8, ls=(0, (5, 2.5)), alpha=1 if here else 0.6, zorder=3)
    # points
    p = 1 - c.share.values
    lo_, hi_ = wilson(p, c.n.values)
    hs, he = H.eps_for(country)
    heps = dict(zip(hs, np.median(he, axis=0)))
    oeps = dict(zip(c.survey, np.median(eps_own, axis=0)))
    notes, labels = [], []
    for r, pp, l, u in zip(c.itertuples(), p, lo_, hi_):
        col = PCOL[r.program]
        mk = "s" if r.selfadm == 1 else "o"
        ax.plot([r.year, r.year], [100 * l, 100 * u], color=col, lw=1.3, zorder=4)
        ax.plot(r.year, 100 * pp, mk, ms=7, color=col, mec="white", mew=1.2, zorder=5)
        if r.survey in FLAGS:
            ax.plot(r.year, 100 * pp, "o", ms=15, mfc="none", mec=TEXT, mew=1.3, zorder=6)
            notes.append("ringed: " + FLAGS[r.survey])
        if r.survey in DATE_NOTES:
            notes.append("date: " + DATE_NOTES[r.survey])
        if r.survey == "WVS:7521996":
            pub = 100 * (1 - r.share_published)
            ax.plot([r.year, r.year], [100 * pp, pub], color=TEXT2, lw=0.8, zorder=4)
            ax.plot(r.year, pub, mk, ms=7, mfc="white", mec=col, mew=1.5, zorder=5)
            ax.annotate(f"as published\n{pub:.0f}%", (r.year, pub), xytext=(8, 0), textcoords="offset points",
                        fontsize=8.5, color=TEXT2, va="center")
        eo, eh = oeps.get(r.survey, np.nan), heps.get(r.survey, np.nan)
        if max(abs(eo), abs(eh)) > thresh:
            labels.append(r.survey)
            ax.annotate(f"eps {eh:+.2f} hier\n{eo:+.2f} own", (r.year, 100 * pp), xytext=(0, 14 if pp < 0.8 else -30),
                        textcoords="offset points", fontsize=8, color=TEXT, ha="center",
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=GRID, alpha=0.9), zorder=7)
    ax.set(xlim=(YEAR0 - 0.5, YEAR1 + 0.5), ylim=(0, 100))
    ax.set_yticks(range(0, 101, 10)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 10)], fontsize=9, color=TEXT2)
    ax.set_xticks(range(1985, 2021, 5)); ax.tick_params(axis="x", labelsize=9, colors=TEXT2); ax.tick_params(axis="y", colors=TEXT2)
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(color=GRID, lw=0.7); ax.set_axisbelow(True)
    ax.set_ylabel("accepting (5-10 on the 1-10 scale)", fontsize=10, color=TEXT)
    nW, nE = int(present["WVS"] and (c.program == "WVS").sum()), int((c.program == "EVS").sum())
    pc = " (post-communist)" if country in POST_COMMUNIST and country != "China" else ""
    ax.set_title(f"{country}: {len(c)} surveys ({nW} WVS, {nE} EVS); {REGION.get(country, '?')}{pc}",
                 fontsize=13, color=TEXT, loc="left")
    from matplotlib.lines import Line2D
    hl = [Line2D([], [], color=TEXT2, lw=2, label="per-country fit, 90% band shaded"),
          Line2D([], [], color=TEXT2, lw=1.6, ls=(0, (5, 2.5)), label="hierarchical fit, 90% band dotted"),
          Line2D([], [], color=WVS_C, lw=3, label="WVS level / survey"), Line2D([], [], color=EVS_C, lw=3, label="EVS level / survey"),
          Line2D([], [], ls="", marker="o", color=TEXT2, label="interviewer"), Line2D([], [], ls="", marker="s", color=TEXT2, label="self-administered")]
    ax.legend(handles=hl, loc="upper left", fontsize=8.5, frameon=False, ncol=3, labelcolor=TEXT2)
    if (c.selfadm == 1).any():
        notes.append(f"Squares: the hierarchical fit expects self-administered surveys to read more accepting than its curve "
                     f"(m_selfadm {H.m:+.2f} logits, 90% [{H.m_lo:+.2f}, {H.m_hi:+.2f}]); the per-country fit has no mode term, so its curve bends toward them. "
                     "Caveat: m mostly reflects the pooled curve lagging recent change in these countries, not the mode itself; in the EVS 2017 "
                     "parallel samples the face-to-face respondents alone sit about as far from the curve, and the mode effect is -0.07 to -0.13 "
                     "(planning/mode_note.md).")
    if country in COUNTRY_NOTES:
        notes.append(COUNTRY_NOTES[country])
    foot = [f"Points: 90% Wilson intervals on the Kish effective n. Labels: |median eps| > {thresh:.2f} "
            f"({SHOCK_K:g} x the hierarchical sigma_surv) in either model; eps > 0 reads less accepting than the curve."
            + ("" if all(present.values()) else " Thin curves: a program that never surveyed the country.")] + notes
    import textwrap
    txt = "\n".join(textwrap.fill(t, 150) for t in foot)
    fig.text(0.01, 0.01, txt, fontsize=7.8, color=TEXT2, va="bottom")
    nl = txt.count("\n") + 1
    fig.tight_layout(rect=(0, 0.02 + 0.022 * nl, 1, 1))
    out = OUT / f"{country.replace(' ', '_')}.png"
    fig.savefig(out, dpi=110, facecolor="white"); plt.close(fig)

    # index row
    lv = level_of(c)
    span = int(c.year.max() - c.year.min())
    eta_o = a[:, None] + T + h[:, None] * (lv - 0.5)
    Ao = 100 / (1 + np.exp(eta_o))
    base, house = H.eta_base(country, yrs)
    Ahl = 100 / (1 + np.exp(base + house[:, None] * lv))
    to, th = per_decade(Ao[:, -1] - Ao[:, 0], span), per_decade(Ahl[:, -1] - Ahl[:, 0], span)
    gg = np.abs(np.median(Ao, 0) - np.median(Ahl, 0))          # at the program level, as post 1 draws the curves
    gmax, gyr = gg.max(), yrs[gg.argmax()]
    so = max(oeps, key=lambda k: abs(oeps[k])); sh = max(heps, key=lambda k: abs(heps[k]))
    fl = [FLAGS[s].split(":")[0] for s in c.survey if s in FLAGS] + [DATE_NOTES[s].split(":")[0] + " (date)" for s in c.survey if s in DATE_NOTES]
    fmt = lambda x: f"{np.median(x):+.1f} [{np.percentile(x, 5):+.1f}, {np.percentile(x, 95):+.1f}]"
    return {"country": country, "region": REGION.get(country, "") + pc, "surveys": len(c), "wvs": nW, "evs": nE,
            "first": int(c.year.min()), "last": int(c.year.max()),
            "trend_own": fmt(to), "trend_hier": fmt(th),
            "trend_own_med": round(float(np.median(to)), 2), "trend_hier_med": round(float(np.median(th)), 2),
            "max_gap_points": round(float(gmax), 1), "max_gap_year": int(gyr),
            "max_eps_own": round(float(oeps[so]), 2), "max_eps_own_survey": so,
            "max_eps_hier": round(float(heps[sh]), 2), "max_eps_hier_survey": sh,
            "shock_labels": " ".join(labels), "flags": "; ".join(fl)}


def index_page(rows, thresh, H):
    t = pd.DataFrame(rows)
    t.to_csv("review/index.csv", index=False)
    cols = [("country", "country", 0.13), ("region", "region", 0.13), ("surveys", "n (W/E)", 0.05), ("span", "span", 0.06),
            ("trend_own", "own /decade", 0.11), ("trend_hier", "hier /decade", 0.11), ("gap", "max gap", 0.08),
            ("eps_own", "max |eps| own", 0.1), ("eps_hier", "max |eps| hier", 0.1), ("flags", "flags", 0.13)]
    fig = plt.figure(figsize=(17, 2 + 0.27 * len(t)))
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98]); ax.axis("off")
    n = len(t) + 1
    xs = np.cumsum([0] + [w for _, _, w in cols])
    yy = lambda i: 1 - (i + 2.5) / (n + 3)
    ax.text(0, 1 - 0.7 / (n + 3), f"Review index, {len(t)} countries. own: the per-country time fit (post 1); hier: the hierarchical time fit. "
            "Trends: points per decade, first to last survey, median [90% interval].\n"
            "Trends and max gap are at the country's program level (WVS, EVS, or midway where both surveyed it). Max gap: largest |own - hier| "
            f"between the median curves, in points. eps: posterior median survey shock in logits (> 0 reads less accepting); bold over {thresh:.2f}.",
            fontsize=9, color=TEXT, va="center")
    for (k, lab, w), x in zip(cols, xs):
        ax.text(x, yy(-0.9), lab, fontsize=8.5, fontweight="bold", color=TEXT, va="center")
    for i, r in enumerate(t.itertuples()):
        if i % 2 == 0:
            ax.add_patch(plt.Rectangle((0, yy(i) - 0.5 / (n + 3)), 1, 1 / (n + 3), color="#f4f4f4", lw=0, zorder=0))
        vals = {"country": r.country, "region": r.region, "surveys": f"{r.surveys} ({r.wvs}/{r.evs})", "span": f"{r.first}-{str(r.last)[2:]}",
                "trend_own": r.trend_own, "trend_hier": r.trend_hier, "gap": f"{r.max_gap_points:.1f} in {r.max_gap_year}",
                "eps_own": f"{r.max_eps_own:+.2f} {r.max_eps_own_survey[:3]} {r.max_eps_own_survey[-4:]}",
                "eps_hier": f"{r.max_eps_hier:+.2f} {r.max_eps_hier_survey[:3]} {r.max_eps_hier_survey[-4:]}", "flags": r.flags}
        for (k, lab, w), x in zip(cols, xs):
            bold = (k == "eps_own" and abs(r.max_eps_own) > thresh) or (k == "eps_hier" and abs(r.max_eps_hier) > thresh)
            ax.text(x, yy(i), vals[k][:60], fontsize=7.6, color=TEXT, va="center", fontweight="bold" if bold else "normal")
    fig.savefig(OUT / "00_index.png", dpi=110, facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    H = Hier()
    thresh = SHOCK_K * H.sigma_surv
    countries = sys.argv[1:] or sorted(pd.read_parquet("data/cells_time.parquet").country.unique())
    rows = []
    for k in countries:
        rows.append(country_page(k, H, thresh)); print("wrote", k)
    if not sys.argv[1:]:
        index_page(rows, thresh, H)
        print(f"wrote index; hierarchical sigma_surv median {H.sigma_surv:.3f}, threshold {thresh:.2f}")
