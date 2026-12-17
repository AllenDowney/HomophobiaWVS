"""Figures for the posts (the diagnostic versions stay with scripts/report_real.py).

    python scripts/make_post_figures.py [trends] [regions] [age] [sweep]     (no argument: post 1's and 2's)
    python scripts/make_post_figures.py summary_trends summary_age summary_generations summary_sweep

The summary post's four figures (summary_*) read only estimates/tables (0.3.0), not the fits or the survey cells.

Post 1 (planning/post1_brief.md): the accepting share (5-10 on the 1-10 scale), the complement of the 1-4 share.
figures/post1_trends.png: every country's curve from its own time fit (scripts/fit_time.py, data/models/time_*.nc)
in grey, six named countries in color (brief, option C).
figures/post1_regions.png: the same curves in four region groups, each group in color over the rest in grey (option A).
figures/post1_age.png: the accepting share by age band in the six named countries' latest surveys (data/cells_binary.parquet).

Post 2:

figures/post_sweep.png: how much of the decline is generations replacing each other, by the assumed
aging share f, from the production APC fit, on interview dates (data/models/real_sweep_APC_dated_clustered.csv, written
by scripts/sweep_clustered.py). The curve is linear in f by construction (the sweep reallocates the
linear terms), so it is drawn as a line; the dashed lines are the 90% interval at a given f, clustered
by country (a Bayesian bootstrap over countries on top of the posterior).
Each figure is also copied to jb/figs/, where the posts in the Jupyter Book read it. The descriptive accounting (39-44%) goes in a footnote of the post, not here (planning/model_results.md).
"""
import shutil, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

BLUE, ORANGE = "#257de0", "#f47230"            # categorical slots 1 and 2 (dataviz reference palette)
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]   # slots 1-6, validated (light); labels on every line
NAMED = ["United States", "Japan", "Spain", "Sweden", "Russia", "Nigeria"]   # the brief's highlighted countries, in slot order
COLOR = dict(zip(NAMED, SLOTS))
GREY = "#c9c9c9"
SOURCE = "Data: World Values Survey and European Values Study, 1981-2023."
M = Path("data/models")
JB_FIGS = Path(__file__).resolve().parents[1] / "jb" / "figs"
TEXT, TEXT2, GRID = "#1a1a1a", "#5c5c5c", "#e4e4e4"


def sweep_figure(src="data/models/real_sweep_APC_dated_clustered.csv", out="figures/post_sweep.png"):
    s = pd.read_csv(src)
    f, y = s.f.values, 100 * s.cohort_share.values
    lo, hi = 100 * s.cohort_share_lo.values, 100 * s.cohort_share_hi.values
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.fill_between(f, 0, y, color=BLUE, alpha=0.16, lw=0)
    ax.fill_between(f, y, 100, color=ORANGE, alpha=0.13, lw=0)
    ax.plot(f, lo, color=BLUE, lw=0.8, ls=(0, (3, 2)), label="90% interval for a given f")
    ax.plot(f, hi, color=BLUE, lw=0.8, ls=(0, (3, 2)))
    ax.plot(f, y, color=BLUE, lw=2)
    for x in (0.0, 0.5, 1.0):
        i = int(np.argmin(np.abs(f - x)))
        ax.plot(f[i], y[i], "o", ms=7, color=BLUE, mec="white", mew=1.5, zorder=5, clip_on=False)
        off = {0.0: (9, 3), 0.5: (8, 3), 1.0: (-9, 3)}[x]
        ax.annotate(f"{y[i]:.0f}%", (f[i], y[i]), xytext=off, textcoords="offset points",
                    ha="right" if x == 1.0 else "left", va="bottom", fontsize=10, color=TEXT, fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    ax.text(0.97, 78, "everyone changing\n(period)", ha="right", va="center", fontsize=11, color=TEXT)
    ax.text(0.03, 17, "generations replacing\neach other (cohort)", ha="left", va="center", fontsize=11, color=TEXT)
    ax.set(xlim=(0, 1), ylim=(0, 100))
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0\nviews don't\nchange with age", "0.25", "0.5", "0.75", "1\nthe whole age gap\nis aging"], fontsize=9, color=TEXT2)
    ax.set_yticks(range(0, 101, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)], fontsize=9, color=TEXT2)
    ax.set_xlabel("f: assumed share of the age gap that is aging", fontsize=10, color=TEXT)
    ax.set_ylabel("share of the decline", fontsize=10, color=TEXT)
    ax.set_title("How much of the decline is generations replacing each other?", fontsize=12, color=TEXT, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9, loc="upper right", bbox_to_anchor=(1, 0.62), labelcolor=TEXT2)
    fig.text(0.01, 0.01, "The surveys show where change bends (in the same years at every age), but not how a steady age gap splits\n"
             "between aging and generations. The headline assumes little aging (f near 0); the line shows what happens if there's\n"
             "more. Dashed lines: 90% interval for a given f, allowing for which countries were surveyed (the survey files don't\n"
             "identify sampling clusters). The decline is measured on the log-odds scale, in the share answering 1-4 on a 1-10 scale\n"
             "where 1 means homosexuality is never justifiable; 55 countries weighted equally, 1981-2023.\n"
             "Data: World Values Survey and European Values Study.",
             fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.17, 1, 1))
    fig.savefig(out, dpi=200, facecolor="white")
    print("wrote", out)
    to_book(out)


def to_book(out):
    """Copy a post figure to jb/figs/ for the Jupyter Book."""
    dest = JB_FIGS / Path(out).name
    shutil.copyfile(out, dest)
    print("copied to", dest)


def region(country, post_communist):
    """The brief's four groups: post-communist (the cells' flag, China excepted) and the Caucasus; Western Europe
    and Oceania; the Americas; Asia and Africa."""
    if country in post_communist and country != "China":
        return "Post-communist Europe and the Caucasus"
    r = REGION_OWID[country]
    if r in ("Europe", "Oceania"):
        return "Western Europe and Oceania"
    if r in ("North America", "South America"):
        return "The Americas"
    return "Asia and Africa"


GROUPS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas", "Asia and Africa"]
REGION_OWID = pd.read_csv(Path(__file__).resolve().parents[1] / "planning" / "coverage_countries.csv").set_index("country").region.to_dict()


def curves():
    """Each country's accepting share by year from its own time fit: median and 90% band, in percent."""
    import xarray as xr
    from ivs.models.time import accept_draws
    out = {}
    for f in sorted(M.glob("time_*.nc")):
        k = f.stem[len("time_"):]
        name = k.replace("_", " ")
        if k.startswith("Synthetic") or "_sT" in k or k.endswith("last") or "_mode" in k or k.endswith("_wide"):
            continue
        c = pd.read_parquet(M / f"{f.stem}_cells.parquet")
        A = accept_draws(xr.open_dataset(f), c)
        yrs = np.arange(int(c.year.min()), int(c.year.max()) + 1)
        lo, med, hi = np.percentile(A, [5, 50, 95], axis=0)
        out[name] = pd.DataFrame({"year": yrs, "med": med, "lo": lo, "hi": hi})
    return out


def _style(ax, ylabel=True):
    ax.set(ylim=(0, 100), xlim=(1980, 2024))
    ax.set_yticks(range(0, 101, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)], fontsize=9, color=TEXT2)
    ax.set_xticks(range(1980, 2021, 10)); ax.tick_params(axis="x", labelsize=9, colors=TEXT2)
    ax.tick_params(axis="y", colors=TEXT2)
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel("accepting (5-10 on a 1-10 scale)", fontsize=10, color=TEXT)


def _end_labels(ax, items, fontsize=9, gap=3.2):
    """items: (y, text, color) at the right end; nudged apart vertically so they don't collide."""
    items = sorted(items)
    ys = [y for y, _, _ in items]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + gap)
    for (y0, txt, col), y in zip(items, ys):
        ax.annotate(txt, (2023.3, y), xytext=(0, 0), textcoords="offset points", fontsize=fontsize, color=TEXT,
                    va="center", ha="left", annotation_clip=False)
        ax.plot([2023.3 - 0.9, 2023.3 - 0.2], [y, y], color=col, lw=2, clip_on=False, solid_capstyle="round")


def trends_figure(out="figures/post1_trends.png"):
    cv = curves()
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for k, d in cv.items():
        if k not in COLOR:
            ax.plot(d.year, d.med, color=GREY, lw=0.9, zorder=1)
    labels = []
    for k in NAMED:
        d = cv[k]
        ax.fill_between(d.year, d.lo, d.hi, color=COLOR[k], alpha=0.12, lw=0, zorder=2)
        ax.plot(d.year, d.med, color=COLOR[k], lw=2, zorder=3, solid_capstyle="round")
        labels.append((d.med.iloc[-1], k, COLOR[k]))
    _style(ax)
    ax.set_xlim(1980, 2023)
    _end_labels(ax, labels)
    fig.text(0.01, 0.01, f"Each line is one country's smooth trend, fitted to its own surveys; grey: the other {len(cv) - len(NAMED)} countries.\n"
             f"Bands: 90% intervals for the named countries. {SOURCE}", fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.07, 0.86, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)
    return cv


def regions_figure(out="figures/post1_regions.png"):
    from ivs.models.cells import POST_COMMUNIST
    cv = curves()
    grp = {k: region(k, POST_COMMUNIST) for k in cv}
    fig, axs = plt.subplots(2, 2, figsize=(9.5, 7.6), sharex=True, sharey=True)
    for ax, g, col in zip(axs.flat, GROUPS, SLOTS[:4]):
        for k, d in cv.items():
            if grp[k] != g:
                ax.plot(d.year, d.med, color="#e3e3e3", lw=0.8, zorder=1)
        mine = {k: d for k, d in cv.items() if grp[k] == g}
        for k, d in mine.items():
            ax.plot(d.year, d.med, color=col, lw=1.3, zorder=2, alpha=0.85)
        # label the highest three and lowest two at their latest survey, plus any named country, in a margin
        # to the right of the data, nudged apart and joined to the line's end
        last = sorted(((d.med.iloc[-1], k) for k, d in mine.items()), reverse=True)
        pick = {k for _, k in last[:3]} | {k for _, k in last[-2:]} | (set(mine) & set(NAMED))
        items = sorted((mine[k].med.iloc[-1], k) for k in pick)
        ys = [y for y, _ in items]
        for i in range(1, len(ys)):
            ys[i] = max(ys[i], ys[i - 1] + 4.6)
        over = max(0.0, ys[-1] - 98)
        ys = [y - over for y in ys]
        for (y0, k), y in zip(items, ys):
            d = mine[k]
            x0 = d.year.iloc[-1]
            ax.plot(x0, y0, "o", ms=3.2, color=col, zorder=3)
            ax.plot([x0 + 0.4, 2024.2], [y0, y], color=TEXT2, lw=0.5, zorder=3)
            ax.annotate(k, (2024.6, y), fontsize=7.5, color=TEXT, ha="left", va="center", annotation_clip=False)
        _style(ax, ylabel=False)
        ax.set_xlim(1980, 2036); ax.spines["bottom"].set_bounds(1980, 2023)
        ax.set_title(f"{g} ({len(mine)})", fontsize=10.5, color=TEXT, loc="left")
    for ax in axs[:, 0]:
        ax.set_ylabel("accepting (5-10)", fontsize=10, color=TEXT)
    fig.text(0.01, 0.01, "Each line is one country's smooth trend, fitted to its own surveys; grey: the countries in the other panels.\n"
             "Labels: each group's three highest and two lowest at their latest survey, and the countries named in the text.\n"
             f"{SOURCE}",
             fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)
    return grp


def age_figure(out="figures/post1_age.png"):
    c = pd.read_parquet("data/cells_binary.parquet")
    bands = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    labels, rows = [], []
    for k in NAMED:
        s = c[c.country == k]
        last = s[s.year == s.year.max()]
        sv = last.groupby("survey").n.sum().idxmax()             # if two programs share the latest year, the larger
        d = last[last.survey == sv].sort_values("band")
        p = 1 - d.y.values / d.n.values
        se = np.sqrt(p * (1 - p) / d.n.values)
        x = d.band.values
        ax.fill_between(x, np.clip(100 * (p - 1.645 * se), 0, 100), np.clip(100 * (p + 1.645 * se), 0, 100), color=COLOR[k], alpha=0.12, lw=0)
        ax.plot(x, 100 * p, color=COLOR[k], lw=2, marker="o", ms=5, mec="white", mew=1, solid_capstyle="round")
        prog, yr = d.program.iloc[0], int(d.year.iloc[0])
        labels.append((100 * p[-1], f"{k} ({prog} {yr})", COLOR[k]))
        rows.append((k, prog, yr, *(np.round(100 * p, 1))))
    ax.set_xticks(range(6)); ax.set_xticklabels(bands, fontsize=9, color=TEXT2)
    ax.set_xlabel("age", fontsize=10, color=TEXT)
    ax.set(ylim=(0, 100), xlim=(-0.2, 5.2))
    ax.set_yticks(range(0, 101, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)], fontsize=9, color=TEXT2)
    ax.set_ylabel("accepting (5-10 on a 1-10 scale)", fontsize=10, color=TEXT)
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    items = sorted(labels); ys = [y for y, _, _ in items]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + 4.2)
    for (y0, txt, col), y in zip(items, ys):
        ax.annotate(txt, (5.3, y), fontsize=9, color=TEXT, va="center", ha="left", annotation_clip=False)
    fig.text(0.01, 0.01, f"Each country's latest survey; bands: 90% intervals from the sample size, without the design effect.\n{SOURCE}",
             fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.07, 0.8, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)
    print(pd.DataFrame(rows, columns=["country", "program", "year", *bands]).to_string(index=False))


DIPS = ["Slovakia", "Chile", "Peru", "Bulgaria"]   # the curves whose last five years point down (P > 0.55, median decline 1 point or more); scripts/late_dips.py


def latest_figure(out="figures/post1_latest.png"):
    """The four curves that end in a dip, with each survey's estimate on the same axes. The curve and its 90% band
    are drawn at the level of the latest survey's program, so the end can be read against the last point; surveys
    from the other program are hollow (EVS surveys read a few points less accepting than WVS ones). The dashed
    line is the curve from a fit without the latest survey (scripts/fit_time.py --last drop). Points: the
    accepting share with a 90% Wilson interval on the Kish effective sample size."""
    from late_dips import curve
    z = 1.645
    fig, axs = plt.subplots(2, 2, figsize=(9.5, 7.2), sharey=False)
    for ax, k in zip(axs.flat, DIPS):
        c = pd.read_parquet(M / f"time_{k}_cells.parquet").sort_values("year")
        last = c.iloc[-1]
        yrs, A = curve(k, last.evs)
        lo, med, hi = np.percentile(A, [5, 50, 95], axis=0)
        ax.fill_between(yrs, lo, hi, color=BLUE, alpha=0.14, lw=0)
        ax.plot(yrs, med, color=BLUE, lw=2, solid_capstyle="round", label="smooth trend and 90% band")
        y2, A2 = curve(f"{k}_droplast", last.evs)
        ax.plot(y2, np.median(A2, axis=0), color=TEXT2, lw=1.2, ls=(0, (3, 2)), label="trend without the latest survey")
        p, n = 1 - c.share.values, c.n.values
        mid = (p + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        same = (c.evs.values == last.evs)
        for mask, fc, lab in ((same, TEXT, f"{last.program} survey"), (~same, "white", f"{'WVS' if last.program == 'EVS' else 'EVS'} survey")):
            if mask.any():
                ax.errorbar(c.year.values[mask], 100 * p[mask], yerr=100 * np.abs(np.vstack([p - (mid - half), (mid + half) - p]))[:, mask],
                            fmt="o", ms=6, mfc=fc, mec=TEXT, mew=1.2, ecolor=TEXT, elinewidth=1, capsize=0, zorder=4, label=lab)
        ax.annotate(f"{100 * p[-1]:.0f}%", (last.year, 100 * p[-1]), xytext=(7, -2), textcoords="offset points",
                    fontsize=9, color=TEXT, va="top")
        ax.text(0.99, 0.99, f"trend ends at {med[-1]:.0f}%\n90% band {lo[-1]:.0f}-{hi[-1]:.0f}%", transform=ax.transAxes,
                fontsize=8.5, color=TEXT2, ha="right", va="top")
        top = 20 * np.ceil((max(hi.max(), 100 * (mid + half).max()) + 12) / 20)
        _style(ax, ylabel=False)
        ax.set(xlim=(1988, 2024), ylim=(0, min(100, top)))
        ax.set_yticks(range(0, int(min(100, top)) + 1, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, int(min(100, top)) + 1, 20)], fontsize=9, color=TEXT2)
        ax.set_title(f"{k} (latest: {last.program} {int(last.year)})", fontsize=10.5, color=TEXT, loc="left")
    for ax in axs[:, 0]:
        ax.set_ylabel("accepting (5-10)", fontsize=10, color=TEXT)
    h, l = axs.flat[0].get_legend_handles_labels()
    order = [l.index(x) for x in ("smooth trend and 90% band", "trend without the latest survey", "WVS survey", "EVS survey")]
    fig.legend([h[i] for i in order], ["smooth trend and 90% band", "trend without the latest survey", "survey from the latest survey's program",
               "survey from the other program"], loc="upper center", ncol=2, frameon=False, fontsize=9, labelcolor=TEXT2)
    fig.text(0.01, 0.01, "Points: each survey's estimate with a 90% interval from its effective sample size. The trend is drawn at the level of the\n"
             "latest survey's program; surveys from the other program (hollow) are expected to sit a few points off it (WVS above,\n"
             "EVS below). Dashed: the trend fitted without the latest survey.\n"
             f"{SOURCE}", fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.08, 1, 0.93))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)


# ---- the summary post (planning/summary_post_brief.md): drawn from estimates/ 0.3.0 only ---------------------

TAB = Path(__file__).resolve().parents[1] / "estimates" / "tables"
SOURCE_EST = "Data: World Values Survey and European Values Study, 1981-2023; estimates v0.3.0."


def summary_trends_figure(out="figures/summary_trends.png"):
    """Figure 1: every country's trend (accept_med, midway between the two programs) in grey, six named in color."""
    c = pd.read_csv(TAB / "countries.csv").set_index("country")
    tr = pd.read_csv(TAB / "trend.csv")
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for k in c.index:
        if k not in COLOR:
            d = tr[tr.iso3 == c.loc[k, "iso3"]].sort_values("year")
            ax.plot(d.year, d.accept_med, color=GREY, lw=0.9, zorder=1)
    labels = []
    for k in NAMED:
        d = tr[tr.iso3 == c.loc[k, "iso3"]].sort_values("year")
        ax.fill_between(d.year, d.accept_lo90, d.accept_hi90, color=COLOR[k], alpha=0.12, lw=0, zorder=2)
        ax.plot(d.year, d.accept_med, color=COLOR[k], lw=2, zorder=3, solid_capstyle="round")
        labels.append((d.accept_med.iloc[-1], k, COLOR[k]))
    _style(ax)
    ax.set_xlim(1980, 2023)
    _end_labels(ax, labels)
    fig.text(0.01, 0.01, f"Each line is one country's smooth trend, fitted to its own surveys and drawn midway between the two survey\n"
             f"programs; grey: the other {len(c) - len(NAMED)} countries. Bands: 90% intervals for the named countries.\n{SOURCE_EST}",
             fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.09, 0.86, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)


def summary_age_figure(out="figures/summary_age.png"):
    """Figure 2: the accepting share by age band in the six named countries' latest surveys (age_latest)."""
    c = pd.read_csv(TAB / "countries.csv").set_index("country")
    ag = pd.read_csv(TAB / "age_latest.csv")
    bands = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    labels = []
    for k in NAMED:
        d = ag[ag.iso3 == c.loc[k, "iso3"]].set_index("age_band").reindex(bands)
        x = np.arange(6)
        ok = d.accept_pct.notna().values
        ax.fill_between(x[ok], d.accept_lo90[ok], d.accept_hi90[ok], color=COLOR[k], alpha=0.12, lw=0)
        ax.plot(x[ok], d.accept_pct[ok], color=COLOR[k], lw=2, marker="o", ms=5, mec="white", mew=1, solid_capstyle="round")
        prog, yr = d.program.dropna().iloc[0], int(d.year.dropna().iloc[0])
        labels.append((d.accept_pct[ok].iloc[-1], f"{k} ({prog} {yr})", COLOR[k]))
    ax.set_xticks(range(6)); ax.set_xticklabels(bands, fontsize=9, color=TEXT2)
    ax.set_xlabel("age", fontsize=10, color=TEXT)
    ax.set(ylim=(0, 100), xlim=(-0.2, 5.2))
    ax.set_yticks(range(0, 101, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)], fontsize=9, color=TEXT2)
    ax.set_ylabel("accepting (5-10 on a 1-10 scale)", fontsize=10, color=TEXT)
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    items = sorted(labels); ys = [y for y, _, _ in items]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + 4.2)
    for (y0, txt, col), y in zip(items, ys):
        ax.annotate(txt, (5.3, y), fontsize=9, color=TEXT, va="center", ha="left", annotation_clip=False)
    fig.text(0.01, 0.01, "Each country's latest survey; bands: 90% intervals. Nigeria's survey had too few people 70 and over to show.\n"
             f"{SOURCE_EST}", fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.07, 0.8, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)


def summary_generations_figure(out="figures/summary_generations.png", iso3="POL"):
    """Figure 3: people born in the same decade, followed over the years, in one country (cohorts).
    Poland (decision 6, reopened after the cold read, Allen 2026-12-17): its programs agree, with no flags or mode switch."""
    c = pd.read_csv(TAB / "countries.csv").set_index("iso3")
    co = pd.read_csv(TAB / "cohorts.csv")
    co = co[co.iso3 == iso3]
    ramp = ["#0e3d7e", "#0f4a96", "#1757ac", "#1b64be", "#257de0", "#519ced", "#84b9f3"]   # oldest darkest
    fig, ax = plt.subplots(figsize=(7.5, 5))
    ends = []
    for (d, g), col in zip(co.groupby("birth_decade"), ramp):
        g = g.sort_values("year")
        ax.plot(g.year, g.accept_med, color=col, lw=2, solid_capstyle="round")
        m = g[g.marker == 1]
        ax.plot(m.year, m.accept_med, "o", ms=5, color=col, mec="white", mew=1)
        ends.append([g.year.iloc[-1], g.accept_med.iloc[-1], f"{d}s", col])
    _style(ax)
    first = co.year.min()
    ax.set_xlim(first - 1, co.year.max() + 6)
    # labels at the line ends; where two ends nearly meet, spread them and add a short leader
    for x in sorted({e[0] for e in ends}):
        grp = sorted([e for e in ends if e[0] == x], key=lambda e: e[1])
        ys = [e[1] for e in grp]
        for i in range(1, len(ys)):
            ys[i] = max(ys[i], ys[i - 1] + 3.6)
        for (x0, y0, txt, col), y in zip(grp, ys):
            if abs(y - y0) > 0.5:
                ax.plot([x0 + 0.3, x0 + 1.1], [y0, y], color=col, lw=0.8)
            ax.annotate(txt, (x0 + 1.3, y), fontsize=9, color=col, va="center", ha="left", fontweight="bold")
    ax.text(first, 92, "each line: people born in one decade", fontsize=9, color=TEXT2, va="top")
    ax.set_ylim(0, 100)
    fig.text(0.01, 0.01, f"{c.loc[iso3, 'country']}: dots mark surveys with 30 or more people born in that decade.\n"
             "The lines come from a model fitted to all 55 countries and share one path over time, so their similar\n"
             f"shapes come from the model. {SOURCE_EST}", fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)


def summary_sweep_figure(out="figures/summary_sweep.png"):
    """Figure 4: the share of the rise from generations replacing each other, by the share of the age gap that is
    aging (who_changed, all 55, interview dates, intervals clustered over countries)."""
    w = pd.read_csv(TAB / "who_changed.csv")
    s = w[(w.scope == "equal_country_mean_55") & (w.fit == "dated") & (w.interval == "clustered")].sort_values("f")
    f, y = s.f.values, 100 * s.cohort_share_med.values
    lo, hi = 100 * s.cohort_share_lo90.values, 100 * s.cohort_share_hi90.values
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.fill_between(f, 0, y, color=BLUE, alpha=0.16, lw=0)
    ax.fill_between(f, y, 100, color=ORANGE, alpha=0.13, lw=0)
    ax.plot(f, lo, color=BLUE, lw=0.8, ls=(0, (3, 2)), label="90% interval")
    ax.plot(f, hi, color=BLUE, lw=0.8, ls=(0, (3, 2)))
    ax.plot(f, y, color=BLUE, lw=2)
    for i, x in enumerate(f):
        if x in (0.0, 0.5, 1.0):
            ax.plot(x, y[i], "o", ms=7, color=BLUE, mec="white", mew=1.5, zorder=5, clip_on=False)
            txt = "about 1%" if x == 1.0 else f"{y[i]:.0f}%"
            off = {0.0: (9, 3), 0.5: (8, 3), 1.0: (-9, 6)}[x]
            ax.annotate(txt, (x, y[i]), xytext=off, textcoords="offset points", ha="right" if x == 1.0 else "left",
                        va="bottom", fontsize=10, color=TEXT, fontweight="bold",
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    ax.text(0.97, 78, "people changing\ntheir minds", ha="right", va="center", fontsize=11, color=TEXT)
    ax.text(0.03, 17, "younger generations\nreplacing older ones", ha="left", va="center", fontsize=11, color=TEXT)
    ax.set(xlim=(0, 1), ylim=(0, 100))
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["none\n(views don't\nchange with age)", "a quarter", "half", "three quarters", "all"], fontsize=9, color=TEXT2)
    ax.set_yticks(range(0, 101, 20)); ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)], fontsize=9, color=TEXT2)
    ax.set_xlabel("how much of the age gap comes from growing older", fontsize=10, color=TEXT)
    ax.set_ylabel("share of the rise", fontsize=10, color=TEXT)
    ax.spines[["top", "right"]].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.legend(loc="upper right", bbox_to_anchor=(1, 0.62), frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "The typical country: the 55 averaged with equal weight. Intervals allow for which countries were surveyed.\n"
             "Counting \"don't know\" as accepting gives about 44% at the left end.\n" + SOURCE_EST, fontsize=8, color=TEXT2, va="bottom")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(out, dpi=200, facecolor="white"); print("wrote", out); to_book(out)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    which = sys.argv[1:] or ["trends", "regions", "age", "latest", "sweep"]
    for w in which:
        {"trends": trends_figure, "regions": regions_figure, "age": age_figure, "latest": latest_figure, "sweep": sweep_figure,
         "summary_trends": summary_trends_figure, "summary_age": summary_age_figure,
         "summary_generations": summary_generations_figure, "summary_sweep": summary_sweep_figure}[w]()
