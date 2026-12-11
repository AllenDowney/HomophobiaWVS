"""The evidence figure: birth-cohort groups followed across survey years (model_plan.md section 11).

Two views of the same numbers. By calendar year: if change is period change, every cohort's line bends at
the same years. By age: if change is aging, the cohorts' lines line up at the same ages. Descriptive; the
modeled test is in scripts/turning_points.py.

Pooled panel: the 37 countries with a survey in each of four windows (1989-93, 1995-2001, 2005-09,
2017-23), so the mix of countries is the same in every window. Within a country and window, the logits of
its surveys are averaged (WVS and EVS alike); across countries, logits are averaged with equal weights,
then turned back into a share. Cohort = X002 where recorded, else year - age; year = S020 (interview
dates come later). Cells with fewer than 50 respondents are dropped. A country counts for a cohort only if it has the cohort in
every window where the cohort is 18-85, so each line has a fixed set of countries.

Writes figures/evidence_cohorts.png and data/evidence_cohort_cells.csv (gitignored aggregates).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ivs.explore import analysis_frame, ODD_SCALE

WINDOWS = [(1989, 1993), (1995, 2001), (2005, 2009), (2017, 2023)]
COHORTS = list(range(1920, 2000, 10))          # birth decades 1920s ... 1990s
COUNTRIES = ["Spain", "Germany", "Netherlands", "Sweden", "United States", "Japan"]
RAMP = ["#9dc8f7", "#6aabf1", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0e3d7e"]   # blue 200..700
TEXT, TEXT2, GRID = "#1a1a1a", "#5c5c5c", "#e4e4e4"
MIN_N = 50


def cells():
    d = analysis_frame()
    d = d[d.valid & d.age.notna() & ~d.survey.isin(ODD_SCALE)].copy()
    d["coh"] = (d.cohort // 10 * 10).astype(int)
    d = d[d.coh.isin(COHORTS)]
    d["wy"] = d.S017 * d.low
    g = d.groupby(["country", "survey", "year", "coh"])
    s = pd.DataFrame({"w": g.S017.sum(), "wy": g.wy.sum(), "n": g.size(), "age": g.apply(lambda x: np.average(x.age, weights=x.S017), include_groups=False)}).reset_index()
    s = s[s.n >= MIN_N]
    s["p"] = (s.wy / s.w).clip(0.005, 0.995)
    s["lg"] = np.log(s.p / (1 - s.p))
    return s


def windowed(s):
    s = s.copy()
    s["win"] = -1
    for i, (a, b) in enumerate(WINDOWS):
        s.loc[s.year.between(a, b), "win"] = i
    s = s[s.win >= 0]
    keep = [c for c, g in s.groupby("country") if g.win.nunique() == len(WINDOWS)]
    s = s[s.country.isin(keep)]
    by_c = s.groupby(["country", "win", "coh"]).agg(lg=("lg", "mean"), year=("year", "mean"), age=("age", "mean")).reset_index()
    # the same countries at every point of a cohort's line: a country counts for a cohort only if it has the
    # cohort in every window where the cohort is 18-85 at the window's midpoint
    mids = np.array([(a + b) / 2 for a, b in WINDOWS])
    elig = {c: set(np.flatnonzero((mids - (c + 5) >= 18) & (mids - (c + 5) <= 85))) for c in COHORTS}
    by_c = by_c[[w in elig[c] for w, c in zip(by_c.win, by_c.coh)]]
    have = by_c.groupby(["country", "coh"]).win.agg(set)
    ok = {k for k, v in have.items() if v == elig[k[1]]}
    by_c = by_c[[(c, h) in ok for c, h in zip(by_c.country, by_c.coh)]]
    out = by_c.groupby(["coh", "win"]).agg(lg=("lg", "mean"), year=("year", "mean"), age=("age", "mean"), countries=("country", "nunique")).reset_index()
    out["share"] = 100 / (1 + np.exp(-out.lg))
    return out, keep


def draw(ax, t, x, label_last=False):
    for i, c in enumerate(COHORTS):
        g = t[t.coh == c].sort_values(x)
        if len(g) < 2:
            continue
        ax.plot(g[x], g.share, color=RAMP[i], lw=2, marker="o", ms=4, mec="white", mew=0.8)
        if label_last:
            r = g.iloc[-1]
            dy = {1970: 3, 1980: -3}.get(c, 0) if x == "year" else 0
            ax.annotate(f"{c}s", (r[x], r.share), xytext=(4, dy), textcoords="offset points", fontsize=7.5, color=TEXT2, va="center")
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.tick_params(colors=TEXT2, labelsize=8)


def main():
    s = cells()
    pooled, keep = windowed(s)
    s.to_csv("data/evidence_cohort_cells.csv", index=False)
    fig = plt.figure(figsize=(11, 12.5))
    gs = fig.add_gridspec(4, 4, height_ratios=[1.35, 1, 1, 1], hspace=0.55, wspace=0.3, top=0.93, bottom=0.08)
    a1 = fig.add_subplot(gs[0, :2]); a2 = fig.add_subplot(gs[0, 2:], sharey=a1)
    draw(a1, pooled, "year", label_last=True); draw(a2, pooled, "age", label_last=True)
    a1.set_title("By survey year: do the cohorts change at the same time?", fontsize=10, color=TEXT, loc="left")
    a2.set_title("By age: do the cohorts change at the same age?", fontsize=10, color=TEXT, loc="left")
    a1.set_ylabel("% answering 1-4 (never justifiable side)", fontsize=9, color=TEXT)
    a1.set_xlabel("survey year (window mean)", fontsize=9, color=TEXT2); a2.set_xlabel("mean age of the cohort", fontsize=9, color=TEXT2)
    a1.set_ylim(0, 100)
    fig.text(0.07, 0.975, f"Birth cohorts followed across surveys: {len(keep)} countries surveyed in 1989-93, 1995-2001, 2005-09 and 2017-23",
             fontsize=12, color=TEXT, va="top")
    for k, ctry in enumerate(COUNTRIES):
        # five-year bins, so a WVS and an EVS survey a year or two apart make one point (house effects zigzag otherwise)
        sc = s[s.country == ctry].assign(bin=lambda x: x.year // 5 * 5)
        t = sc.groupby(["coh", "bin"]).agg(lg=("lg", "mean"), age=("age", "mean"), year=("year", "mean")).reset_index()
        t["share"] = 100 / (1 + np.exp(-t.lg))
        r, cidx = 1 + k // 2, (k % 2) * 2
        b1 = fig.add_subplot(gs[r, cidx]); b2 = fig.add_subplot(gs[r, cidx + 1], sharey=b1)
        draw(b1, t, "year"); draw(b2, t, "age")
        b1.set_ylim(0, 100)
        b1.set_title(f"{ctry}: by year", fontsize=9, color=TEXT, loc="left"); b2.set_title("by age", fontsize=9, color=TEXT, loc="left")
        plt.setp(b2.get_yticklabels(), visible=False)
    handles = [plt.Line2D([], [], color=RAMP[i], lw=2, marker="o", ms=4, mec="white") for i in range(len(COHORTS))]
    fig.legend(handles, [f"born {c}s" for c in COHORTS], loc="lower center", ncol=8, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.025), labelcolor=TEXT2)
    fig.text(0.07, 0.005, "Share answering 1-4 on the 1-10 scale (1 = never justifiable). Pooled: equal-country average of logits, cells of 50 or more.\n"
             "Countries: surveys averaged within five-year bins (WVS and EVS). Data: World Values Survey and European Values Study.", fontsize=8, color=TEXT2, va="bottom")
    fig.savefig("figures/evidence_cohorts.png", dpi=170, facecolor="white")
    print("wrote figures/evidence_cohorts.png;", len(keep), "countries in the pooled panel")
    print(pooled.pivot(index="coh", columns="win", values="share").round(1).to_string())
    print(pooled.pivot(index="coh", columns="win", values="countries").to_string())


if __name__ == "__main__":
    main()
