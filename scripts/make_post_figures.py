"""Figures for the posts (the diagnostic versions stay with scripts/report_real.py).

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


if __name__ == "__main__":
    sweep_figure(*sys.argv[1:])
