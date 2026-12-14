"""Build the country site from estimates/ alone (planning/country_pages.md).

    python scripts/build_country_pages.py [--out site]

Writes a static site to site/ (gitignored): index.html, methods.html, one page per country named by ISO3
(GBR.html), the estimates' LICENSE, NOTICE and codebook.yaml, and csv/ with every table whole and each country's
rows of the per-country tables. It reads estimates/VERSION, LICENSE, NOTICE, codebook.yaml and tables/*.csv,
and nothing else. Output is deterministic: a rebuild from the same estimates is byte-identical.

Every number taken from a table is written as <data value=... data-src="table|key|column" data-nd=... data-op=...>,
so scripts/check_country_pages.py can check it against the table. Charts are inline SVG with <title> hover text,
in the dataviz reference palette (slot 1 for the trend; slots 1 and 2 for WVS and EVS, with shape as a second
encoding), each with a table beside it.

No ranks, tiers or value-sorted lists: countries appear by name or by group, never in an order of their values.
"""
import argparse
import csv
import html
import io
import math
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EST = ROOT / "estimates"
TAB = EST / "tables"
REPO_URL = "https://github.com/AllenDowney/HomophobiaWVS"
F_SHOWN = [0.0, 0.25, 0.5, 0.75, 1.0]
BANDS = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
PER_COUNTRY = ["trend", "countries", "surveys", "age_latest", "survey_flags", "offsets", "owid_years",
               "gai_comparison"]

# The key columns of each table, for data-src references (shared with scripts/check_country_pages.py).
KEYS = {"countries": ["iso3"], "trend": ["iso3", "year"], "surveys": ["survey"], "age_latest": ["iso3", "age_band"],
        "who_changed": ["scope", "f", "interval", "fit"], "drift": ["scope", "variant", "f", "horizon"],
        "offsets": ["offset", "scope", "method"], "owid_years": ["iso3", "year"], "gai_comparison": ["iso3"],
        "calibration": ["quantity"]}


def load_tables():
    t = {name: pd.read_csv(TAB / f"{name}.csv") for name in KEYS}
    t["survey_flags"] = pd.read_csv(TAB / "survey_flags.csv")
    return t


def key_str(vals):
    return "|".join(str(v) for v in vals)


def index_tables(t):
    idx = {}
    for name, cols in KEYS.items():
        d = t[name].copy()
        d.index = [key_str(r) for r in d[cols].itertuples(index=False)]
        assert d.index.is_unique, f"{name}: key {cols} not unique"
        idx[name] = d
    return idx


# The transforms a data element may apply to its source value (shared with the check).
OPS = {"": lambda v: v, "neg": lambda v: -v, "abs": abs, "x100": lambda v: 100 * v,
       "wvs50": lambda o: 100 / (1 + math.exp(o / 2)), "evs50": lambda o: 100 / (1 + math.exp(-o / 2))}


def fmt(v, nd, signed=False):
    s = f"{v:+.{nd}f}" if signed else f"{v:.{nd}f}"
    if float(s) == 0:            # no "−0" or "+0"
        s = f"{0:.{nd}f}"
    return s.replace("-", "−")


def esc(s):
    return html.escape(str(s))


class Page:
    """Number formatting bound to the indexed tables."""

    def __init__(self, idx):
        self.idx = idx

    def val(self, table, key, col):
        return self.idx[table].loc[key_str(key), col]

    def d(self, table, key, col, nd=0, op="", signed=False, suffix=""):
        v = OPS[op](float(self.val(table, key, col)))
        return (f'<data value="{v:.6g}" data-src="{esc(table)}|{esc(key_str(key))}|{col}" data-nd="{nd}" '
                f'data-op="{op}">{fmt(v, nd, signed)}</data>{suffix}')

    def text(self, table, key, col):
        """A text cell, marked so the check can compare it with its source."""
        return (f'<span data-text="{esc(table)}|{esc(key_str(key))}|{col}">{esc(self.val(table, key, col))}'
                f'</span>')

    def iv(self, table, key, lo, hi, nd=0, op="", signed=False):
        if op == "neg":     # the interval of −x is [−hi, −lo]
            lo, hi = hi, lo
        return f"[{self.d(table, key, lo, nd, op, signed)}, {self.d(table, key, hi, nd, op, signed)}]"


# ---- shared pieces ---------------------------------------------------------------------------------------

CSS = """
:root,.viz-root{color-scheme:light;--surface-1:#ffffff;--surface-2:#f6f6f6;--text-primary:#191919;
--text-secondary:#666666;--grid:#e4e4e4;--series-1:#257de0;--wvs:#257de0;--evs:#f47230;--turn:#999999;
--band-opacity:.18}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])),
:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-1:#191919;--surface-2:#262626;
--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333333;--series-1:#338ced;--wvs:#338ced;--evs:#e76624;
--turn:#777777;--band-opacity:.32}}
body{margin:0;font:16px/1.5 system-ui,sans-serif;background:var(--surface-1);color:var(--text-primary)}
.viz-root{background:var(--surface-1);color:var(--text-primary);max-width:800px;margin:0 auto;padding:16px 24px 48px}
a{color:var(--series-1)} h1{margin-bottom:0} .sub{color:var(--text-secondary);margin-top:4px}
.callout{background:var(--surface-2);border-left:3px solid var(--text-secondary);padding:4px 14px;margin:16px 0}
table{border-collapse:collapse;margin:8px 0 12px;font-size:14px;width:100%}
th,td{text-align:left;padding:4px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
.small{font-size:13px;color:var(--text-secondary)} code{font-size:13px} .formula{text-align:center}
.chart{width:100%;height:auto} .grid{stroke:var(--grid);stroke-width:1}
.tick{fill:var(--text-secondary);font-size:12px} .note{fill:var(--text-secondary);font-size:12px}
.label{fill:var(--text-primary);font-size:13px;font-weight:600}
.band{fill:var(--series-1);opacity:var(--band-opacity)} .line{fill:none;stroke:var(--series-1);stroke-width:2.5}
.surveyed{fill:none;stroke:var(--series-1);stroke-width:1.2;stroke-dasharray:4 3}
.turn{fill:var(--turn)} .ring{fill:none;stroke:var(--text-primary);stroke-width:1.5}
.hover{fill:transparent} .hover:hover{fill:var(--text-secondary);opacity:.12}
.whisker{stroke:var(--series-1);stroke-width:1.5} .dot{fill:var(--series-1)}
.sw{stroke-width:1.5}
nav.toc{font-size:14px} nav.toc a{margin-right:10px}
footer{margin-top:32px;border-top:1px solid var(--grid)} .refs li{font-size:14px;margin-bottom:6px}
"""

BOX = ("<aside class='callout'><p><strong>What this measures.</strong> One survey question: whether homosexuality "
       "“can always be justified, never be justified, or something in between”, on a scale of 1 to 10. Accepting "
       "means answering 5–10, among people who answered. It is not a measure of safety, of legal rights or of how "
       "LGBTI people are treated, and calling something justifiable isn't the same as supporting rights. Where "
       "homosexuality is criminalized or dangerous, fear may lead people to give the expected answer or not to "
       "answer at all.</p></aside>")


def footer(version):
    return f"""<footer>
<h2 id="cite">Cite and reuse</h2>
<p>These estimates are under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
(<a href="LICENSE">licence</a>, <a href="NOTICE">notice</a>). Credit “Allen Downey, Acceptance of homosexuality
in 55 countries: estimates v{version}, from the WVS and EVS trend files”, and cite the two survey files. The survey
data are not here and may not be redistributed: they are under the IVS Conditions of Use (non-profit use, no
redistribution of the data files, a citation wherever results are published). Get them from the publishers.</p>
<ul class="refs">
<li>Downey, Allen. 2026. Acceptance of homosexuality in 55 countries, 1981–2023: estimates from the WVS and
EVS trend files. Version {version}.</li>
<li>EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0,
<a href="https://doi.org/10.4232/1.14021">doi:10.4232/1.14021</a>.</li>
<li>Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris,
E. Ponarin &amp; B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set.
Madrid, Spain &amp; Vienna, Austria: JD Systems Institute &amp; WVSA Secretariat. Version 4.0.0,
<a href="https://doi.org/10.14281/18241.27">doi:10.14281/18241.27</a>. (The file released as v4.1.)</li>
</ul>
<p class="small">How the estimates are made, the pooled figures, and every table to download: the
<a href="methods.html">methods page</a>. The 55 countries are those the WVS and EVS surveyed often enough over a long
enough span; they aren't a sample of the world. Intervals are 90% and model-based. They ignore the surveys'
clustering, so they are too narrow by the design effect, which the files don't allow us to compute. Estimates
version {version}.</p>
</footer>"""


def html_page(title, crumbs, body, version):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style></head>
<body><main class="viz-root">
<p class="small">{crumbs}</p>
{body}
{footer(version)}
</main></body></html>
"""


THE = {"United States", "United Kingdom", "Netherlands", "Philippines"}


def name(country, start=False):
    """The country's name in running text ("the United States")."""
    return (("The " if start else "the ") + country) if country in THE else country


def slug(s):
    return s.replace(" ", "_")


def runs(years):
    years = sorted(int(y) for y in years)
    out = []
    for y in years:
        if out and y == out[-1][1] + 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    return [tuple(r) for r in out]


MODES = {1: "face to face", 2: "face to face", 3: "mail", 4: "web", 6: "face to face", 7: "other self-administered"}


def flag_text(r):
    """Plain wording for a page; the full description and source stay in survey_flags.csv."""
    if r.flag == "survey_shock":
        side = "more" if r.eps_hier_med > 0 else "less"
        return (f"Model flag: reads {side} accepting than the curve through the country's other surveys. That "
                f"doesn't make it wrong.")
    return {"reversed_coding": "The published file has this question's scale reversed. Corrected here, and "
                               "reported to the publisher.",
            "battery_reads_low": "The whole set of “justifiable” questions in this survey reads far less accepting "
                                 "than the country's other surveys around then; the cause is unknown. Kept.",
            "distribution_unusual": "Answers bunch at the two ends of the scale, with almost no difference by age. "
                                    "Kept.",
            "date_conflict": "The dates recorded for this survey are inconsistent in the data file. This affects at "
                             "most where it sits in time.",
            "self_administered": "20% or more answered by web or mail. Not adjusted for mode.",
            "odd_scale": "The question was asked or coded on fewer than ten points, so the survey is left out.",
            }[r.flag]


# ---- country page ----------------------------------------------------------------------------------------

W, H = 720, 400
ML, MR, MT, MB = 48, 40, 34, 60


def trend_svg(P, c, tr, sv, flags, yr):
    Y0, Y1 = yr
    xs = lambda year: ML + (year - Y0) / (Y1 - Y0) * (W - ML - MR)
    ys = lambda v: MT + (100 - v) / 100 * (H - MT - MB)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="trend-title trend-desc" class="chart">',
           f'<title id="trend-title">{esc(c.country)}: percent accepting by year, with 90% band, and each '
           f'survey</title>',
           f'<desc id="trend-desc">Program-neutral trend from {c.first_year} to {c.last_year}, and each survey\'s '
           f'raw share with its interval. The tables after the chart give the values.</desc>']
    for v in range(0, 101, 20):
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ML - 6}" y="{ys(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    for y in range(5 * (Y0 // 5 + 1), Y1 + 1, 5):
        out.append(f'<text x="{xs(y):.1f}" y="{ys(0) + 16:.1f}" class="tick" text-anchor="middle">{y}</text>')
    for a, b in runs(tr[tr.near_turn == 1].year):
        x0, x1 = xs(a - 0.5), xs(b + 0.5)
        out.append(f'<g><title>{a}–{b}: the curve turns sharply here, so its band is too narrow</title>'
                   f'<rect x="{x0:.1f}" y="{MT - 14}" width="{x1 - x0:.1f}" height="6" rx="2" class="turn"/></g>')
    if (tr.near_turn == 1).any():
        out.append(f'<text x="{ML}" y="{MT - 20}" class="note">grey strip: sharp turn, band too narrow</text>')
    yrs = list(tr.year)
    top = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_hi90))
    bot = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs[::-1], list(tr.accept_lo90)[::-1]))
    out.append(f'<polygon points="{top} {bot}" class="band"/>')
    last = tr.iloc[-1]
    if c.program_level != "both":
        pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_surveyed_med))
        out.append(f'<polyline points="{pts}" class="surveyed"/>')
        dy = -8 if last.accept_surveyed_med >= last.accept_med else 14
        out.append(f'<text x="{xs(last.year):.1f}" y="{ys(last.accept_surveyed_med) + dy:.1f}" class="note" '
                   f'text-anchor="end">at {c.program_level} level</text>')
    pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_med))
    out.append(f'<polyline points="{pts}" class="line" data-iso3="{c.iso3}"/>')
    # surveys: raw share with its interval, by program; same-year pairs side by side
    ringed = set(flags[flags.flag.isin(["survey_shock", "battery_reads_low", "distribution_unusual"])].survey)
    plotted = sv[(sv.used == 1) & sv.accept_pct.notna()]
    for year, g in plotted.groupby("year"):
        for k, s in enumerate(g.itertuples()):
            x = xs(s.year) + (k - (len(g) - 1) / 2) * 9
            col = f"var(--{s.program.lower()})"
            fill = "var(--surface-1)" if s.selfadm == 1 else col
            lab = (f"{s.program} {s.year}: {s.accept_pct:.0f}% [{s.accept_lo90:.0f}, {s.accept_hi90:.0f}], "
                   f"{s.respondents} respondents" + (", self-administered" if s.selfadm == 1 else ""))
            y = ys(s.accept_pct)
            shape = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{fill}" stroke="{col}" stroke-width="2"/>'
                     if s.program == "WVS" else
                     f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" fill="{fill}" stroke="{col}" '
                     f'stroke-width="2" transform="rotate(45 {x:.1f} {y:.1f})"/>')
            out.append(f'<g><title>{esc(lab)}</title><line x1="{x:.1f}" x2="{x:.1f}" y1="{ys(s.accept_lo90):.1f}" '
                       f'y2="{ys(s.accept_hi90):.1f}" stroke="{col}" class="sw"/>{shape}'
                       + (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" class="ring"/>' if s.survey in ringed else "")
                       + "</g>")
    # legend with the real glyphs
    ly = H - 14
    lx = ML
    for prog, hol, text, wdt in [("WVS", False, "WVS survey", 98), ("EVS", False, "EVS survey", 96),
                                 ("WVS", True, "self-administered", 132)]:
        col = f"var(--{prog.lower()})"
        fill = "var(--surface-1)" if hol else col
        out.append(f'<circle cx="{lx}" cy="{ly}" r="4.5" fill="{fill}" stroke="{col}" stroke-width="2"/>' if prog ==
                   "WVS" else f'<rect x="{lx - 4}" y="{ly - 4}" width="8" height="8" fill="{fill}" stroke="{col}" '
                   f'stroke-width="2" transform="rotate(45 {lx} {ly})"/>')
        out.append(f'<text x="{lx + 10}" y="{ly + 4}" class="note">{text}</text>')
        lx += wdt
    out.append(f'<circle cx="{lx}" cy="{ly}" r="9" class="ring"/><text x="{lx + 14}" y="{ly + 4}" class="note">'
               f'flagged for its level</text>')
    step = xs(Y0 + 1) - xs(Y0)
    for r in tr.itertuples():
        out.append(f'<rect x="{xs(r.year) - step / 2:.1f}" y="{MT}" width="{step:.1f}" height="{H - MT - MB}" '
                   f'class="hover"><title>{r.year}: trend {r.accept_med:.0f}% accepting [{r.accept_lo90:.0f}, '
                   f'{r.accept_hi90:.0f}]; {r.nearest_survey_years} years to the nearest survey</title></rect>')
    out.append(f'<text x="{xs(last.year) + 6:.1f}" y="{ys(last.accept_med) + 4:.1f}" class="label">'
               f'{last.accept_med:.0f}%</text>')
    out.append("</svg>")
    return "\n".join(out)


def age_svg(ag):
    w, h, ml, mr, mt, mb = 720, 230, 64, 16, 12, 34
    bx = lambda i: ml + (i + 0.5) / len(BANDS) * (w - ml - mr)
    by = lambda v: mt + (100 - v) / 100 * (h - mt - mb)
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="age-title age-desc" class="chart">',
           '<title id="age-title">Percent accepting by age band in the latest survey</title>',
           '<desc id="age-desc">One dot per age band with its 90% interval; the table after the chart gives the '
           'values.</desc>']
    for v in range(0, 101, 25):
        out.append(f'<line x1="{ml}" x2="{w - mr}" y1="{by(v):.1f}" y2="{by(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ml - 6}" y="{by(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    a = ag.set_index("age_band")
    for i, b in enumerate(BANDS):
        out.append(f'<text x="{bx(i):.1f}" y="{h - 12}" class="tick" text-anchor="middle">{b}</text>')
        if b not in a.index:
            out.append(f'<text x="{bx(i):.1f}" y="{by(50):.1f}" class="note" text-anchor="middle">fewer than 30 '
                       f'people</text>')
            continue
        r = a.loc[b]
        x = bx(i)
        out.append(f'<g><title>{b}: {r.accept_pct:.0f}% [{r.accept_lo90:.0f}, {r.accept_hi90:.0f}], '
                   f'{r.respondents} respondents</title>'
                   f'<circle cx="{x:.1f}" cy="{by(r.accept_pct):.1f}" r="3.5" class="dot"/>'
                   f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{by(r.accept_lo90):.1f}" y2="{by(r.accept_hi90):.1f}" '
                   f'class="whisker"/>'
                   f'<line x1="{x - 5:.1f}" x2="{x + 5:.1f}" y1="{by(r.accept_lo90):.1f}" y2="{by(r.accept_lo90):.1f}" '
                   f'class="whisker"/>'
                   f'<line x1="{x - 5:.1f}" x2="{x + 5:.1f}" y1="{by(r.accept_hi90):.1f}" y2="{by(r.accept_hi90):.1f}" '
                   f'class="whisker"/></g>')
    out.append("</svg>")
    return "\n".join(out)


def summary(P, c, tr):
    k = (c.iso3,)
    first, last = tr.iloc[0], tr.iloc[-1]
    kf, kl = (c.iso3, int(first.year)), (c.iso3, int(last.year))
    progs = {"both": f"{c.surveys_wvs} WVS and {c.surveys_evs} EVS", "WVS": "all WVS", "EVS": "all EVS"}
    s = (f"<p>The estimates for {esc(name(c.country))} use {c.surveys} surveys from {c.first_year} to {c.last_year} "
         f"({progs[c.program_level]}). The estimated share who say homosexuality can be justified went from "
         f"{P.d('trend', kf, 'accept_med', suffix='%')} {P.iv('trend', kf, 'accept_lo90', 'accept_hi90')} in "
         f"{first.year} to {P.d('trend', kl, 'accept_med', suffix='%')} "
         f"{P.iv('trend', kl, 'accept_lo90', 'accept_hi90')} in {last.year}")
    if c.program_level != "both":
        s += (f"; at the level the {c.program_level} surveys read, from "
              f"{P.d('trend', kf, 'accept_surveyed_med', suffix='%')} to "
              f"{P.d('trend', kl, 'accept_surveyed_med', suffix='%')}")
    s += ". "
    if c.change_direction in ("rise", "fall"):
        op = "" if c.change_direction == "rise" else "neg"
        s += (f"That is a {c.change_direction} of {P.d('countries', k, 'change_pts_med', op=op)} points "
              f"{P.iv('countries', k, 'change_pts_lo90', 'change_pts_hi90', op=op)}, about "
              f"{P.d('countries', k, 'change_per_decade_med', op=op)} per decade")
        s += (", and how much of it is real rests partly on an assumption about the two programs (see below)."
              if c.programs_overlap == "sequential" else ".")
    else:
        s += (f"Whether it changed is unclear: the change is "
              f"{P.d('countries', k, 'change_pts_med', 1, signed=True)} points, with a 90% interval from "
              f"{P.d('countries', k, 'change_pts_lo90', 1, signed=True)} to "
              f"{P.d('countries', k, 'change_pts_hi90', 1, signed=True)}, which includes zero.")
    return s + "</p>"


def read_notes(P, c, tr, flags):
    n = []
    if c.program_level != "both":
        n.append(f"Only the {c.program_level} surveyed {esc(name(c.country))}. The solid line is the program-neutral "
                 f"level, midway between the two programs, so it rests on an assumed program offset; its band "
                 f"includes that uncertainty. The dashed line is the level the {c.program_level} surveys themselves "
                 f"read, which is the one to compare with the survey points.")
    else:
        n.append("Both programs surveyed this country. EVS surveys tend to read less accepting than WVS ones, so "
                 "EVS points tend to sit below the line, which is drawn midway between the programs, and WVS points "
                 "above it.")
    if c.programs_overlap == "sequential":
        n.append("All its surveys of one program came before all its surveys of the other, so a change between "
                 "the two sets of years can't be told apart from the difference between the programs. The fit "
                 "uses a wide assumption about that difference, and the band and the change carry it.")
    tr_runs = runs(tr[tr.near_turn == 1].year)
    if tr_runs:
        covered = sum(b - a + 1 for a, b in tr_runs)
        where = " and ".join(f"{a}–{b}" for a, b in tr_runs)
        if covered >= 0.75 * (c.last_year - c.first_year + 1):
            n.append(f"The curve changes pace sharply over most of its span ({where}). A smooth curve rounds off "
                     f"such changes, so the band is too narrow over those years.")
        else:
            n.append(f"The curve turns sharply in {where}. A smooth curve rounds off such turns, so the band is "
                     f"too narrow there.")
        n[-1] += (f" In a synthetic test with a sharp turn, the band covered the true curve in "
                  f"{P.d('calibration', ('sharp_turn_band_coverage',), 'value', op='x100', suffix='%')} of years "
                  f"rather than 90%.")
    if c.late_dip == 1:
        n.append("The end of the curve rests on a single latest survey that dips. Until the next survey, the last "
                 "few years are less certain than the band shows.")
    if c.latest_selfadm == 1:
        m = ("mode_selfadm", "all_55", "EVS 2017 parallel samples, fixed effect, adjusted")
        n.append(f"The latest survey was self-administered (20% or more by web or mail). The curve is not adjusted "
                 f"for mode. Within the same surveys, answering by web or mail read "
                 f"{P.d('offsets', m, 'estimate', 2, signed=True)} log-odds "
                 f"{P.iv('offsets', m, 'lo90', 'hi90', 2, signed=True)} more accepting, not clearly different from "
                 f"zero.")
    for r in flags[flags.flag_kind == "model"].itertuples():
        side = "more" if r.eps_hier_med > 0 else "less"
        n.append(f"The {r.program} {r.year} survey reads {side} accepting than the curve through the others (a "
                 f"model flag). The curve leans partly toward it, so nearby years carry part of that error.")
    # The notes column, except where the sequential note above already covers it.
    if isinstance(c.notes, str) and c.programs_overlap != "sequential":
        n.append(esc(c.notes))
    return "<ul>" + "".join(f"<li>{x}</li>" for x in n) + "</ul>"


def trend_table(P, c, tr, sv):
    yrs = sorted(set(sv[sv.used == 1].year) | {tr.year.min(), tr.year.max()})
    own = c.program_level != "both"
    head = f"<th>At the {c.program_level} level, %</th>" if own else ""
    body = ""
    for y in yrs:
        k = (c.iso3, int(y))
        turn = "yes" if P.val("trend", k, "near_turn") == 1 else ""
        body += (f"<tr><td>{y}</td><td>{P.d('trend', k, 'accept_med', 1)}</td><td>"
                 f"{P.iv('trend', k, 'accept_lo90', 'accept_hi90', 1)}</td>"
                 + (f"<td>{P.d('trend', k, 'accept_surveyed_med', 1)}</td>" if own else "")
                 + f"<td>{turn}</td></tr>")
    return ("<details><summary>Table: the trend at the survey years</summary><table><thead><tr><th>Year</th>"
            f"<th>Accepting, %</th><th>90% interval</th>{head}<th>Sharp turn</th></tr></thead><tbody>{body}"
            f"</tbody></table><p class='small'>Every year is in <a href='csv/{c.iso3}_trend.csv'>this country's "
            f"trend rows</a>.</p></details>")


def change_section(P, c):
    k = (c.iso3,)
    rows = [("Change, first to last survey year",
             P.d("countries", k, "change_pts_med", signed=True) + " points",
             P.iv("countries", k, "change_pts_lo90", "change_pts_hi90", signed=True)),
            ("Change per decade", P.d("countries", k, "change_per_decade_med", 1, signed=True) + " points",
             P.iv("countries", k, "change_per_decade_lo90", "change_per_decade_hi90", 1, signed=True))]
    if c.program_level != "both":
        rows.append((f"Change per decade at the {c.program_level} level",
                     P.d("countries", k, "change_per_decade_surveyed_med", 1, signed=True) + " points",
                     P.iv("countries", k, "change_per_decade_surveyed_lo90", "change_per_decade_surveyed_hi90", 1,
                          signed=True)))
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    note = (" Its two programs' surveys came one after the other, so this change rests partly on the assumed "
            "program offset." if c.programs_overlap == "sequential" else "")
    return (f"<table><thead><tr><th></th><th>Estimate</th><th>90% interval</th></tr></thead><tbody>{body}</tbody>"
            f"</table><p class='small'>Per decade is the total change times 10 over the span "
            f"({c.last_year - c.first_year} years): an average, not the pace in any one decade.{note}</p>")


def age_section(P, c, ag):
    assert len(ag) and (ag.survey == c.gap_survey).all(), f"{c.country}: age_latest and gap_survey disagree"
    assert (ag.respondents >= 30).all()
    k = (c.iso3,)
    yr, prog = ag.year.iloc[0], ag.program.iloc[0]
    missing = [b for b in ["18-29", "70+"] if b not in set(ag.age_band)]
    if pd.isna(c.gap_young_old_med):
        which = " and ".join(missing) if missing else "one of the two"
        gap = (f"<p>The gap between the youngest and oldest bands isn't given: in the {prog} {yr} survey "
               f"{esc(c.gap_note)} (the {which} band), and bands that small aren't published.</p>")
    elif c.gap_young_old_lo90 > 0:
        gap = (f"<p>In the {prog} {yr} survey, 18–29-year-olds were {P.d('countries', k, 'gap_young_old_med')} "
               f"points {P.iv('countries', k, 'gap_young_old_lo90', 'gap_young_old_hi90')} more accepting than "
               f"people 70 and over.</p>")
    else:
        gap = (f"<p>In the {prog} {yr} survey, the difference between 18–29-year-olds and people 70 and over was "
               f"{P.d('countries', k, 'gap_young_old_med', signed=True)} points, with a 90% interval from "
               f"{P.d('countries', k, 'gap_young_old_lo90', signed=True)} to "
               f"{P.d('countries', k, 'gap_young_old_hi90', signed=True)}: no clear gap.</p>")
    grad = (f"<p>Across all of {esc(name(c.country))}'s surveys, older people were less accepting: in the project's "
            f"age-period-cohort model, each decade of age lowers the log-odds of accepting by "
            f"{P.d('countries', k, 'age_gradient_med', 2, op='neg')} "
            f"{P.iv('countries', k, 'age_gradient_lo90', 'age_gradient_hi90', 2, op='neg')}. The data can't tell "
            f"how much of that is growing older and how much is belonging to a different generation.</p>")
    body = ""
    for r in ag.itertuples():
        kb = (c.iso3, r.age_band)
        body += (f"<tr><td>{r.age_band}</td><td>{P.d('age_latest', kb, 'accept_pct', 1)}</td><td>"
                 f"{P.iv('age_latest', kb, 'accept_lo90', 'accept_hi90', 1)}</td>"
                 f"<td>{P.d('age_latest', kb, 'respondents')}</td></tr>")
    tbl = ("<details><summary>Table: by age band</summary><table><thead><tr><th>Age</th><th>Accepting, %</th>"
           f"<th>90% interval</th><th>Respondents</th></tr></thead><tbody>{body}</tbody></table><p class='small'>"
           "Weighted; Wilson intervals on the effective sample size. Bands with fewer than 30 respondents are left "
           "out.</p></details>")
    return gap + age_svg(ag) + tbl + grad


def surveys_section(P, c, sv, flags):
    rows = []
    for s in sv.itertuples():
        k = (s.survey,)
        notes = [flag_text(r) for r in flags[(flags.survey == s.survey) & (flags.flag != "self_administered")]
                 .itertuples()]
        if s.not_used_reason == "not_asked" and not notes:
            notes.append("The question wasn't asked, so the survey is left out.")
        mode = MODES.get(int(s.mode_code), "not recorded") if pd.notna(s.mode_code) else "not recorded"
        if s.selfadm == 1 and mode not in ("mail", "web", "other self-administered"):
            mode += "; 20% or more by web or mail"
        acc = (f"{P.d('surveys', k, 'accept_pct', 1)} {P.iv('surveys', k, 'accept_lo90', 'accept_hi90', 1)}"
               if pd.notna(s.accept_pct) else "")
        dk = P.d("surveys", k, "dk_pct", 1) if pd.notna(s.dk_pct) else ""
        n = P.d("surveys", k, "respondents") if s.respondents > 0 else ""
        rows.append(f"<tr><td>{s.year}</td><td>{s.program}</td><td><code>{s.survey}</code></td><td>{mode}</td>"
                    f"<td>{n}</td><td>{acc}</td><td>{dk}</td><td>{'yes' if s.used == 1 else 'no'}</td>"
                    f"<td>{'<br>'.join(notes)}</td></tr>")
    return ("<table><thead><tr><th>Year</th><th>Program</th><th>Survey</th><th>Mode</th><th>Answered</th>"
            "<th>Accepting, % [90%]</th><th>Don't know or no answer, %</th><th>Used</th><th>Notes</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
            "<p class='small'>Raw weighted shares, each at its own program's level, with Wilson intervals on the "
            "effective sample size. Mode is the survey's most common one. Notes come from the publishers' "
            "documentation or this project's issue log, except model flags, which mark a survey that reads off its "
            "country's curve. Where many say \"don't know\" or don't answer, the share among those who answered is "
            f"less certain than its interval shows. The full wording and source of each note are in "
            f"<a href='csv/{c.iso3}_survey_flags.csv'>this country's flag rows</a>.</p>")


def share_cell(P, key):
    if not P.val("who_changed", key, "share_published"):
        return "not shown"
    return (P.d("who_changed", key, "cohort_share_med", op="x100", suffix="%") + " "
            + P.iv("who_changed", key, "cohort_share_lo90", "cohort_share_hi90", op="x100"))


def who_changed_section(P, c):
    level = c.who_changed_level
    scope = c.iso3 if level == "country" else c.region
    n = P.val("who_changed", (scope, 0.0, "model", "dated"), "n_countries")
    head = ""
    if level == "region":
        head = (f"<p class='callout'>Not estimated for {esc(name(c.country))}: in synthetic tests, the model didn't "
                f"recover this split country by country. The figures below are not {esc(name(c.country))}'s. They are the average "
                f"of the {n} countries in its group, <a href='index.html#{slug(c.region)}'>{esc(c.region)}</a>, "
                f"and of all 55, each country weighted equally.</p>")
    body = "".join(f"<tr><td>{f:g}</td><td>{share_cell(P, (scope, f, 'model', 'dated'))}</td>"
                   f"<td>{share_cell(P, ('equal_country_mean_55', f, 'model', 'dated'))}</td></tr>" for f in F_SHOWN)
    return (head +
            "<p>Opinion can change because people change their minds, or because older, less accepting generations "
            "are replaced by younger ones. How the change divides depends on something the data can't settle: f, "
            "the part of the age gap that comes from people growing older rather than from belonging to a different "
            "generation. f is assumed to be the same in every country. The table gives the split at five values of "
            "f, from 0 (the age gap is all generation) to 1 (all aging).</p>"
            f"<table><thead><tr><th>f</th><th>Share of the change from generations replacing each other: "
            f"{esc(scope)}</th><th>All 55</th></tr></thead><tbody>{body}</tbody></table>"
            "<p class='small'>Shares of the change in the log-odds of accepting, not in percentage points. 90% model "
            "intervals. How counting \"don't know\" as accepting changes these figures is on the "
            "<a href='methods.html#who-changed'>methods page</a>.</p>")


def offsets_section(P, c):
    rows = P.idx["offsets"]
    rows = rows[(rows.offset == "program_evs_minus_wvs") & (rows.scope == c.iso3)]
    body, used = "", None
    for r in rows.itertuples():
        k = (r.offset, r.scope, r.method)
        is_used = r.method.startswith(("per-country", "prior"))
        used = k if is_used else used
        body += (f"<tr><td>{esc(r.method)}{' (used for the trend above)' if is_used else ''}</td><td>"
                 f"{P.d('offsets', k, 'estimate', 2, signed=True)} {P.iv('offsets', k, 'lo90', 'hi90', 2, signed=True)}"
                 f"</td></tr>")
    assert used, c.country
    allr = P.idx["offsets"]
    allr = allr[allr.offset.isin(["program_evs_minus_wvs", "program_sigma_h"]) & (allr.scope == "all_55")]
    body2 = ""
    for r in allr.itertuples():
        k = (r.offset, r.scope, r.method)
        if r.offset == "program_sigma_h":
            body2 += (f"<tr><td>spread between countries (standard deviation), {esc(r.method)}</td><td>"
                      f"{P.d('offsets', k, 'estimate', 2)} {P.iv('offsets', k, 'lo90', 'hi90', 2)}</td></tr>")
        else:
            body2 += (f"<tr><td>{esc(r.method)}</td><td>{P.d('offsets', k, 'estimate', 2, signed=True)} "
                      f"{P.iv('offsets', k, 'lo90', 'hi90', 2, signed=True)}</td></tr>")
    return ("<p>EVS surveys tend to read less accepting than WVS surveys of the same country and year. The trend "
            "above is drawn midway between the two programs. To move a value p (in percent) to one program's level, "
            "with o the offset marked “used” below:</p>"
            "<p class='formula'>WVS level = logistic(logit(p) − o/2) &nbsp;&nbsp; EVS level = logistic(logit(p) + "
            "o/2)</p>"
            f"<p>For example, with o = {P.d('offsets', used, 'estimate', 2, signed=True)}, a program-neutral 50% is "
            f"{P.d('offsets', used, 'estimate', 1, op='wvs50', suffix='%')} at the WVS level and "
            f"{P.d('offsets', used, 'estimate', 1, op='evs50', suffix='%')} at the EVS level.</p>"
            f"<table><thead><tr><th>EVS − WVS offset, {esc(c.country)}</th><th>log-odds, 90% interval</th></tr>"
            f"</thead><tbody>{body}</tbody></table>"
            f"<table><thead><tr><th>EVS − WVS offset, all 55</th><th>log-odds, 90% interval</th></tr></thead>"
            f"<tbody>{body2}</tbody></table>")


def comparisons_section(P, c, ow):
    body = ""
    for r in ow.itertuples():
        k = (c.iso3, int(r.year))
        body += (f"<tr><td>{r.year}</td><td>{esc(r.surveys)}</td><td>{P.d('owid_years', k, 'owid_complement_pct', 1)}"
                 f"</td><td>{P.d('owid_years', k, 'raw_corrected_pct', 1)}</td><td>"
                 f"{P.d('owid_years', k, 'trend_surveyed_pct', 1)}</td><td>{P.d('owid_years', k, 'trend_pct_med', 1)}"
                 f"</td></tr>")
    k = (c.iso3,)
    g = P.idx["gai_comparison"].loc[key_str(k)]
    gtxt = (f"<p>For the Williams Institute's Global Acceptance Index (2021 report, Table A.2, 2017–2020 averages, "
            f"where the country is “{esc(g.gai_country)}”): our trend averaged over the {g.years_in_period} years "
            f"of 2017–2020 inside {esc(name(c.country))}'s span is "
            f"{P.d('gai_comparison', k, 'accept_period_mean_med', suffix='%')} "
            f"{P.iv('gai_comparison', k, 'accept_period_mean_lo90', 'accept_period_mean_hi90')}. The index is a "
            f"different measure, a score pooled across surveys and questions, and none of its values are copied "
            f"here.</p>"
            if g.years_in_period > 0 else
            "<p>No year of 2017–2020 falls inside this country's span, so there is no comparison with the Global "
            "Acceptance Index's Table A.2.</p>")
    return ("<p>Our World in Data publishes the raw share for each wave of surveys, at the wave's last year, with "
            "\"don't know\" and no answer counted in the denominator. The table steps from OWID's figure to ours: "
            "leaving out those who didn't answer (and correcting Sweden 1996), smoothing, and moving to the "
            "program-neutral level.</p>"
            "<table><thead><tr><th>OWID year</th><th>Surveys</th><th>OWID: 100 − share answering 1–4</th>"
            "<th>Raw, among those who answered</th><th>Our trend at the surveys' program</th>"
            "<th>Our trend, program-neutral</th></tr></thead>"
            f"<tbody>{body}</tbody></table><p class='small'>Source: <a href='csv/{c.iso3}_owid_years.csv'>this "
            "country's OWID comparison rows</a>. OWID values: Our World in Data, CC BY 4.0.</p>" + gtxt)


def download(c):
    links = ", ".join(f"<a href='csv/{c.iso3}_{x}.csv'><code>{x}</code></a>" for x in PER_COUNTRY)
    return (f"<p>This country's rows of each table: {links}. Every table whole, the codebook and the pooled figures "
            f"are on the <a href='methods.html#download'>methods page</a>.</p>")


def country_page(P, t, c, yr, version):
    tr = t["trend"][t["trend"].iso3 == c.iso3].sort_values("year")
    sv = t["surveys"][t["surveys"].iso3 == c.iso3].sort_values(["year", "program"])
    flags = t["survey_flags"][t["survey_flags"].iso3 == c.iso3]
    ag = t["age_latest"][t["age_latest"].iso3 == c.iso3]
    ow = t["owid_years"][t["owid_years"].iso3 == c.iso3].sort_values("year")
    cap = ("<p class='small'>Solid line: the estimated percent accepting, program-neutral. Shaded: the 90% interval "
           "for that smooth trend. Points: each survey's raw share with its 90% interval, at its own program's "
           "level; single surveys scatter around the trend by more than the band, because each has errors of its "
           "own." + (f" Dashed: the trend at the {c.program_level} level." if c.program_level != "both" else "")
           + " Hover for values. Every country's page has the same axes.</p>")
    sections = [
        ("trend", "Trend", summary(P, c, tr) + trend_svg(P, c, tr, sv, flags, yr) + cap + trend_table(P, c, tr, sv)
         + "<h3>Reading this curve</h3>" + read_notes(P, c, tr, flags)),
        ("change", "Change", change_section(P, c)),
        ("age", "Age in the latest survey", age_section(P, c, ag)),
        ("surveys", "Surveys", surveys_section(P, c, sv, flags)),
        ("who-changed", "Who changed", who_changed_section(P, c)),
        ("offsets", "Program offset", offsets_section(P, c)),
        ("compare", "Comparisons", comparisons_section(P, c, ow)),
        ("download", "Download", download(c)),
    ]
    nav = "".join(f"<a href='#{k}'>{v}</a>" for k, v, _ in sections) + "<a href='#cite'>Cite</a>"
    body = (f"<h1>{esc(c.country)}</h1>\n<p class='sub'>Acceptance of homosexuality, {c.first_year}–{c.last_year}, "
            f"from the World Values Survey and the European Values Study · estimates v{version} · ISO3 {c.iso3}, "
            f"OWID entity “{esc(c.owid_entity)}”</p>\n{BOX}\n<nav class='toc'>{nav}</nav>\n"
            + "\n".join(f"<section id='{k}'><h2>{v}</h2>{s}</section>" for k, v, s in sections))
    crumbs = (f"<a href='index.html'>All 55 countries</a> · <a href='index.html#{slug(c.region)}'>{esc(c.region)}"
              f"</a> · <a href='methods.html'>Methods</a>")
    return html_page(f"{c.country}: acceptance of homosexuality, {c.first_year}–{c.last_year}", crumbs, body, version)


# ---- index and methods -----------------------------------------------------------------------------------

REGIONS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas",
           "Asia and Africa"]


def index_page(t, version):
    c = t["countries"].sort_values("country")
    assert set(c.region) == set(REGIONS)
    link = lambda x: f"<a href='{x.iso3}.html'>{esc(x.country)}</a>"
    letters = " · ".join(f"<a href='#{L}'>{L}</a>" for L in sorted(set(c.country.str[0])))
    alpha = "".join(f"<p id='{L}' class='byname'><strong>{L}</strong> {', '.join(link(x) for x in g.itertuples())}</p>"
                    for L, g in c.groupby(c.country.str[0]))
    reg = ""
    for r in REGIONS:
        g = c[c.region == r]
        rows = "".join(f"<tr><td>{link(x)}</td><td>{x.first_year}–{x.last_year}</td><td>{x.surveys}</td>"
                       f"<td>{x.program_level.replace('both', 'WVS and EVS')}</td></tr>" for x in g.itertuples())
        reg += (f"<h3 id='{slug(r)}'>{esc(r)} ({len(g)})</h3><table class='byregion'><thead><tr><th>Country</th>"
                f"<th>Years</th><th>Surveys</th><th>Programs</th></tr></thead><tbody>{rows}</tbody></table>")
    span = f"{int(t['trend'].year.min())}–{int(t['trend'].year.max())}"
    body = f"""<h1>Acceptance of homosexuality in 55 countries, {span}</h1>
<p class="sub">Country pages from estimates v{version}, built from the World Values Survey and the European Values
Study</p>
{BOX}
<p>One page per country: its trend with uncertainty, how much it changed, the age gap in its latest survey, and the
surveys behind it with what is known about them. The countries are listed by name and by group, not in any order of
their values. The 55 are the countries the WVS and EVS surveyed often enough; they aren't a sample of the world. How
the estimates are made, the figures pooled across countries, and every table to download: the
<a href="methods.html">methods page</a>.</p>
<h2>By name</h2><p>{letters}</p>{alpha}
<h2>By group</h2><p class="small">The four groups used for the group-level figures on each page. Within each,
alphabetical.</p>
{reg}"""
    return html_page("Acceptance of homosexuality in 55 countries: country pages", "<a href='methods.html'>Methods</a>",
                     body, version)


def methods_page(P, t, version):
    cc = t["countries"]
    n_one = int((cc.programs_overlap == "one_program").sum())
    n_seq = int((cc.programs_overlap == "sequential").sum())
    n_dip = int(cc.late_dip.sum())
    span = f"{int(t['trend'].year.min())}–{int(t['trend'].year.max())}"
    wc_rows = ""
    for f in F_SHOWN:
        wc_rows += (f"<tr><td>{f:g}</td>" + "".join(f"<td>{share_cell(P, (r, f, 'model', 'dated'))}</td>"
                                                     for r in REGIONS)
                    + f"<td>{share_cell(P, ('equal_country_mean_55', f, 'model', 'dated'))}</td>"
                    + f"<td>{share_cell(P, ('equal_country_mean_55', f, 'clustered', 'dated'))}</td></tr>")
    ns = "".join(f"<th>{esc(r)} ({P.d('who_changed', (r, 0.0, 'model', 'dated'), 'n_countries')})</th>"
                 for r in REGIONS)
    dk_rows = "".join(f"<tr><td>{f:g}</td><td>{share_cell(P, ('equal_country_mean_55', f, 'clustered', 'survey_year'))}"
                      f"</td><td>{share_cell(P, ('equal_country_mean_55', f, 'clustered', 'survey_year_dk'))}</td></tr>"
                      for f in F_SHOWN)
    S = "equal_country_mean_base2017on"
    drift_rows = ""
    for f in F_SHOWN:
        for h in (10, 20, 30):
            cells = ""
            for v in ("main", "cohort_frozen_1985"):
                k = (S, v, f, h)
                cells += (f"<td>{P.d('drift', k, 'replacement_only_change_pts_med', 1, signed=True)} "
                          f"{P.iv('drift', k, 'replacement_only_change_pts_lo90', 'replacement_only_change_pts_hi90', 1, signed=True)}"
                          f"</td>")
            drift_rows += f"<tr><td>{f:g}</td><td>{h}</td>{cells}</tr>"
    dkb = "".join(f"<tr><td>{f:g}</td><td>"
                  f"{P.d('drift', (S, 'dk_bound', f, 20), 'replacement_only_change_pts_med', 1, signed=True)} "
                  f"{P.iv('drift', (S, 'dk_bound', f, 20), 'replacement_only_change_pts_lo90', 'replacement_only_change_pts_hi90', 1, signed=True)}"
                  f"</td></tr>" for f in F_SHOWN)
    k0 = (S, "main", 0.0, 20)
    mode_rows = ""
    off = P.idx["offsets"]
    for r in off[off.scope == "all_55"].itertuples():
        k = (r.offset, r.scope, r.method)
        name = {"mode_selfadm": "web or mail − interviewer", "program_evs_minus_wvs": "EVS − WVS",
                "program_sigma_h": "EVS − WVS, spread between countries"}[r.offset]
        mode_rows += (f"<tr><td>{name}</td><td>{esc(r.method)}</td><td>"
                      f"{P.d('offsets', k, 'estimate', 2, signed=r.offset != 'program_sigma_h')} "
                      f"{P.iv('offsets', k, 'lo90', 'hi90', 2, signed=r.offset != 'program_sigma_h')}</td><td>"
                      f"{P.text('offsets', k, 'note') if isinstance(r.note, str) else ''}</td></tr>")
    tables = sorted(p.stem for p in TAB.glob("*.csv"))
    dl = "".join(f"<li><a href='csv/{x}.csv'><code>{x}.csv</code></a></li>" for x in tables)
    body = f"""<h1>Methods and pooled figures</h1>
<p class="sub">Acceptance of homosexuality in {len(cc)} countries, {span} · estimates v{version}</p>
{BOX}
<nav class="toc"><a href="#what">What the estimates are</a><a href="#risks">Limits and risks</a>
<a href="#reading">Reading a country page</a><a href="#who-changed">Who changed</a><a href="#drift">Replacement-only
change</a><a href="#offsets">Offsets</a><a href="#download">Download</a><a href="#cite">Cite</a></nav>
<section id="what"><h2>What the estimates are</h2>
<p>The question is item F118 of the World Values Survey (WVS) and the European Values Study (EVS): “Please tell me
whether you think it can always be justified, never be justified, or something in between: homosexuality”, from 1
(never) to 10 (always). Accepting means answering 5–10, among those who answered; “don't know” and refusals are left
out. The data are the WVS Trend File 1981–2022 and the EVS Trend File 1981–2017, combined as the publishers' merge
syntax does. The 55 countries are those with enough surveys over a long enough span. Where a WVS and an EVS survey
duplicate each other, one is used. Shares are weighted.</p>
<p>Each country is fitted on its own with a smooth curve by calendar year of fieldwork, a term for each survey, and
an offset between the two programs. The trend is drawn without the survey terms, midway between the programs. The
full methods are in the estimates' <a href="{REPO_URL}/tree/main/estimates">README</a>, and every column is in the
<a href="codebook.yaml">codebook</a>.</p>
<p>These are measurement for others to use, not a report. There are no ranks, no tiers and no lists of the fastest
or slowest countries.</p></section>
<section id="risks"><h2>Limits and risks</h2><ul>
<li>It is one survey item. It is not a measure of safety, of legal rights or of how LGBTI people are treated.</li>
<li>In countries where homosexuality is criminalized or dangerous, fear and refusal may bias the answers, and “don't
know” is more common. Each country page gives the share who said “don't know” or didn't answer, survey by
survey.</li>
<li>The 55 countries are those the WVS and EVS surveyed often enough. They aren't a sample of the world, and the
averages over the 55 are not world figures.</li>
<li>Saying homosexuality is “justifiable” isn't the same as supporting rights.</li>
<li>Intervals are model-based and ignore clustering, so they are too narrow by the design effect. Near a sharp turn,
a smooth curve's band is too narrow: in a synthetic test it covered the truth in
{P.d('calibration', ('sharp_turn_band_coverage',), 'value', op='x100', suffix='%')} of years.</li>
<li>Who changed and replacement-only change depend on an assumption the data can't check (f, below). They are
always given over the whole range of f.</li></ul></section>
<section id="reading"><h2>Reading a country page</h2><ul>
<li><strong>Program-neutral.</strong> EVS surveys read less accepting than WVS surveys of the same country and year.
The trend is drawn midway. For the {n_one} countries only one program surveyed, the neutral level rests on an assumed
offset, and a dashed line shows the program's own level. For the {n_seq} whose two programs' surveys came one after
the other, the offset can't be told apart from the trend, and the fit uses a wide assumption about it.</li>
<li><strong>Sharp turns.</strong> A grey strip marks years where the curve turns sharply and its band is too
narrow.</li>
<li><strong>Late dips.</strong> {n_dip} curves end on a single survey that dips; their last years are less certain
than the band shows.</li>
<li><strong>Flags.</strong> Documented flags come from the publishers' documentation or this project's issue log;
model flags mark surveys that read off their country's curve, which doesn't make them wrong.</li>
<li><strong>Mode.</strong> Surveys answered by web or mail are not adjusted; the evidence for a mode effect is small
(below).</li></ul></section>
<section id="who-changed"><h2>Who changed</h2>
<p>The change in each country splits into change within generations (people changing their minds) and change from
generations replacing each other. How the age gap divides between growing older and belonging to a different
generation can't be told from the data. f is the part of it that is aging, assumed the same in every country. The
split is estimated for the four groups of countries and for all 55, not for single countries: in synthetic tests,
the model didn't recover it country by country. Shares are of the change in the log-odds of accepting.</p>
<table><thead><tr><th>f</th>{ns}<th>All 55 (model)</th><th>All 55 (clustered over countries)</th></tr></thead>
<tbody>{wc_rows}</tbody></table>
<p class="small">Share of the change from generations replacing each other, with 90% intervals, each country
weighted equally. From the production age-period-cohort fit on interview dates.</p>
<p>Counting “don't know” as accepting changes the split. These two columns come from the fits on survey years, the
only ones with the sensitivity:</p>
<table><thead><tr><th>f</th><th>All 55, among those who answered</th><th>All 55, “don't know” counted as
accepting</th></tr></thead><tbody>{dk_rows}</tbody></table></section>
<section id="drift"><h2>Replacement-only change</h2>
<p>A counterfactual, not a forecast and not a bound: how much acceptance would change over the next 10, 20 and 30
years if no generation changed its views, no new generational change arrived, and the population aged as the UN's
World Population Prospects 2024 projects. It leaves out change within generations, which was most of past change.
It is the average of the {P.d('drift', k0, 'n_countries')} countries whose latest survey is
{P.d('drift', k0, 'base_year_min')} or later, each weighted equally; their average level at their latest survey is
{P.d('drift', k0, 'base_level', suffix='%')}. It is not published for single countries or groups, because synthetic
checks found the model doesn't recover it there.</p>
<p>Two versions are shown side by side, and neither is the headline. The second holds the generations born after
1985 at 1985's terms, because a synthetic check found the model overstates them.</p>
<table><thead><tr><th>f</th><th>Years ahead</th><th>Change in points, main</th><th>Change in points, generations
after 1985 held at 1985</th></tr></thead><tbody>{drift_rows}</tbody></table>
<p>With “don't know” counted as accepting, 20 years ahead:</p>
<table><thead><tr><th>f</th><th>Change in points</th></tr></thead><tbody>{dkb}</tbody></table>
<p class="small">90% intervals. Population data: United Nations, Department of Economic and Social Affairs,
Population Division (2024). World Population Prospects 2024, Online Edition. CC BY 3.0 IGO.</p></section>
<section id="offsets"><h2>Offsets common to the 55</h2>
<p>In log-odds of accepting; positive means the first reads more accepting.</p>
<table><thead><tr><th>Offset</th><th>Method</th><th>Estimate [90%]</th><th>Note</th></tr></thead>
<tbody>{mode_rows}</tbody></table></section>
<section id="download"><h2>Download</h2>
<p>Every table, whole, as CSV, under CC BY 4.0 with the credit and citations below. Each country page links its own
rows. Columns are defined in the <a href="codebook.yaml">codebook</a>. The OWID comparison table includes Our World in
Data's published values (CC BY 4.0); the drift table uses WPP 2024 (CC BY 3.0 IGO); no values from the Global
Acceptance Index are included.</p>
<ul>{dl}</ul></section>"""
    return html_page("Acceptance of homosexuality in 55 countries: methods and pooled figures",
                     "<a href='index.html'>All 55 countries</a>", body, version)


# ---- files -----------------------------------------------------------------------------------------------

def write_csvs(out, t):
    """Whole tables copied byte for byte; per-country rows filtered from the source text, so values are exact."""
    d = out / "csv"
    d.mkdir(parents=True, exist_ok=True)
    for p in sorted(TAB.glob("*.csv")):
        shutil.copyfile(p, d / p.name)
    for name in PER_COUNTRY:
        with open(TAB / f"{name}.csv", newline="") as fh:
            rows = list(csv.reader(fh))
        head, body = rows[0], rows[1:]
        for iso in t["countries"].iso3:
            if name == "offsets":
                sel = [r for r in body if r[head.index("scope")] == iso]
            else:
                sel = [r for r in body if r[head.index("iso3")] == iso]
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(head)
            w.writerows(sel)
            (d / f"{iso}_{name}.csv").write_text(buf.getvalue())


def build(out):
    version = (EST / "VERSION").read_text().strip()
    t = load_tables()
    idx = index_tables(t)
    P = Page(idx)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    yr = (int(t["trend"].year.min()), int(t["trend"].year.max()) + 1)
    for c in t["countries"].sort_values("iso3").itertuples():
        (out / f"{c.iso3}.html").write_text(country_page(P, t, c, yr, version))
    (out / "index.html").write_text(index_page(t, version))
    (out / "methods.html").write_text(methods_page(P, t, version))
    for f in ("LICENSE", "NOTICE", "codebook.yaml"):
        shutil.copyfile(EST / f, out / f)
    write_csvs(out, t)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "site"))
    out = build(Path(ap.parse_args().out))
    print("wrote", out, len(list(out.glob("*.html"))), "pages")
