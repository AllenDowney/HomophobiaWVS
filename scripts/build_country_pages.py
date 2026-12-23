"""Build the country site from estimates/ alone (planning/site_revision.md, section 5).

    python scripts/build_country_pages.py [--out site]

Writes a static site to site/ (gitignored): countries.html, the list of countries (the home page, index.html,
comes from the jb site that jb/Makefile builds around these pages); one page per country named by ISO3 (GBR.html);
three reference pages, methods.html (how the estimates are made), pooled.html (figures for the four groups and all 55)
and data.html (downloads, identifiers, comparisons, citation); the estimates' LICENSE, NOTICE and codebook.yaml;
and csv/ with every table whole and each country's rows of the per-country tables. It reads estimates/VERSION,
LICENSE, NOTICE, codebook.yaml and tables/*.csv, and nothing else. Output is deterministic: a rebuild from the
same estimates is byte-identical.

Every number taken from a table is written as <data value=... data-src="table|key|column" data-nd=... data-op=...>,
so scripts/check_country_pages.py can check it against the table. Charts are inline SVG with <title> hover text,
in the dataviz reference palette, each with a table beside it.

Each country section has the four parts of site_revision.md section 3, marked by class: the question as its <h2>,
a gloss (p.gloss) linking to a reference page, the result (div.result) and the interpretation (div.interp).

No ranks, tiers or value-sorted lists: countries appear by name or by group, never in an order of their values.

Since estimates 0.4, the 23 more countries (the _more tables) get pages too (more_country_page): trend, how sure,
surveys, age and limits, with no generation or group sections and no sentence keyed to their number of surveys. The
55's pages are built by the same code as before; scripts/check_country_pages.py --base-site proves them unchanged.
The estimates' title comes from estimates/dataset.yaml.
"""
import argparse
import csv
import html
import io
import math
import re
import shutil
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
EST = ROOT / "estimates"
TAB = EST / "tables"
REPO_URL = "https://github.com/AllenDowney/HomophobiaWVS"
# The dataset's title, from its metadata, with an en dash in the year range as elsewhere on the site.
TITLE = re.sub(r"(?<=\d)-(?=\d)", "–", yaml.safe_load((EST / "dataset.yaml").read_text())["title"])
F_SHOWN = [0.0, 0.25, 0.5, 0.75, 1.0]
F_WORDS = {0.0: "none of it (all generation)", 0.25: "a quarter of it", 0.5: "half of it",
           0.75: "three quarters of it", 1.0: "all of it"}
BANDS = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
# Per-country CSV files, with the plain link text the country page's footer uses.
PER_COUNTRY = {"trend": "the trend", "countries": "the summary", "surveys": "the surveys",
               "age_latest": "the age bands", "survey_flags": "the survey notes",
               "cohorts": "the lines by birth decade", "within_cohort": "the same-decade change",
               "two_models": "where the two models differ", "offsets": "how the two survey programs compare",
               "owid_years": "the comparison with Our World in Data",
               "gai_comparison": "the comparison with the Global Acceptance Index"}

# The key columns of each table, for data-src references (shared with scripts/check_country_pages.py).
KEYS = {"countries": ["iso3"], "trend": ["iso3", "year"], "surveys": ["survey"], "age_latest": ["iso3", "age_band"],
        "countries_more": ["iso3"], "trend_more": ["iso3", "year"], "surveys_more": ["survey"],
        "age_latest_more": ["iso3", "age_band"],
        "who_changed": ["scope", "f", "interval", "fit"], "drift": ["scope", "variant", "f", "horizon"],
        "offsets": ["offset", "scope", "method"], "owid_years": ["iso3", "year"], "gai_comparison": ["iso3"],
        "calibration": ["quantity"], "within_cohort": ["scope"], "cohorts": ["iso3", "birth_decade", "year"],
        "two_models": ["iso3", "year"], "period_turn": ["quantity", "year_start"], "survey_details": ["survey"]}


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


# The transforms a data element may apply to its source value (shared with the check). Every display of a cell
# uses one rounding across the site (the check enforces it), so no transform rounds.
OPS = {"": lambda v: v, "neg": lambda v: -v, "abs": abs, "x100": lambda v: 100 * v,
       "absx100": lambda v: abs(100 * v),
       "wvs50": lambda o: 100 / (1 + math.exp(o / 2)), "evs50": lambda o: 100 / (1 + math.exp(-o / 2))}


def fmt(v, nd, signed=False):
    s = f"{v:+.{nd}f}" if signed else f"{v:.{nd}f}"
    if float(s) == 0:            # no "−0" or "+0"
        s = f"{0:.{nd}f}"
    return s.replace("-", "−")


def auto_nd(v):
    """Whole numbers, except one decimal where the whole number would read 0 (site_revision.md, 5.2)."""
    return 1 if v != 0 and abs(v) < 0.5 else 0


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

    def diff(self, table, key, col, mtable, mkey, mcol, op="abs", nd=None, rounded=None, suffix=""):
        """The difference of two cells, table|key|col − mtable|mkey|mcol, then op; whole numbers by auto_nd unless nd
        is given. rounded: each cell is first rounded to that many decimals, as the page shows it, so the difference
        matches the displayed values. The check reads both cells (data-minus, data-round)."""
        a, b = float(self.val(table, key, col)), float(self.val(mtable, mkey, mcol))
        if rounded is not None:
            a, b = float(f"{a:.{rounded}f}"), float(f"{b:.{rounded}f}")
        v = OPS[op](a - b)
        nd = auto_nd(v) if nd is None else nd
        return (f'<data value="{v:.6g}" data-src="{esc(table)}|{esc(key_str(key))}|{col}" '
                f'data-minus="{esc(mtable)}|{esc(key_str(mkey))}|{mcol}" data-round="{'' if rounded is None else rounded}" '
                f'data-nd="{nd}" data-op="{op}">{fmt(v, nd)}</data>{suffix}')

    def n(self, table, key, col, op="", signed=False, suffix=""):
        """A whole number, or one decimal where it would round to 0."""
        nd = auto_nd(OPS[op](float(self.val(table, key, col))))
        return self.d(table, key, col, nd, op, signed, suffix)

    def text(self, table, key, col):
        """A text cell, marked so the check can compare it with its source."""
        return (f'<span data-text="{esc(table)}|{esc(key_str(key))}|{col}">{esc(self.val(table, key, col))}'
                f'</span>')

    def iv(self, table, key, lo, hi, nd=0, op="", signed=False):
        if op == "neg":     # the interval of −x is [−hi, −lo]
            lo, hi = hi, lo
        return f"[{self.d(table, key, lo, nd, op, signed)}, {self.d(table, key, hi, nd, op, signed)}]"

    def ivn(self, table, key, lo, hi, op="", signed=False):
        if op == "neg":
            lo, hi = hi, lo
        return f"[{self.n(table, key, lo, op, signed)}, {self.n(table, key, hi, op, signed)}]"


# ---- shared pieces ---------------------------------------------------------------------------------------

# Birth decades, oldest darkest on light and lightest on dark: one hue, ordinal steps of the reference blue ramp.
DECADES = [1920, 1930, 1940, 1950, 1960, 1970, 1980]
DEC_LIGHT = ["#0e3d7e", "#0f4a96", "#1757ac", "#1b64be", "#257de0", "#519ced", "#84b9f3"]
DEC_DARK = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac"]

CSS = ("""
:root,.viz-root{color-scheme:light;--surface-1:#ffffff;--surface-2:#f6f6f6;--text-primary:#191919;
--text-secondary:#666666;--grid:#e4e4e4;--series-1:#257de0;--wvs:#257de0;--evs:#f47230;--turn:#999999;
--band-opacity:.18;""" + "".join(f"--d{d}:{c};" for d, c in zip(DECADES, DEC_LIGHT)) + """}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])),
:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-1:#191919;--surface-2:#262626;
--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333333;--series-1:#338ced;--wvs:#338ced;--evs:#e76624;
--turn:#777777;--band-opacity:.32;""" + "".join(f"--d{d}:{c};" for d, c in zip(DECADES, DEC_DARK)) + """}}
body{margin:0;font:16px/1.5 system-ui,sans-serif;background:var(--surface-1);color:var(--text-primary)}
.viz-root{background:var(--surface-1);color:var(--text-primary);max-width:800px;margin:0 auto;padding:16px 24px 48px}
a{color:var(--series-1)} h1{margin-bottom:0} .sub{color:var(--text-secondary);margin-top:4px}
h2{font-size:1.3em;margin-top:2em} .gloss{color:var(--text-secondary);font-size:15px}
.interp{border-left:3px solid var(--series-1);padding-left:12px}
.callout{background:var(--surface-2);border-left:3px solid var(--text-secondary);padding:4px 14px;margin:16px 0}
table{border-collapse:collapse;margin:8px 0 12px;font-size:14px;width:100%}
th,td{text-align:left;padding:4px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
.small{font-size:13px;color:var(--text-secondary)} code{font-size:13px} .formula{text-align:center}
.chart{width:100%;height:auto} .grid{stroke:var(--grid);stroke-width:1}
.tick{fill:var(--text-secondary);font-size:12px} .note{fill:var(--text-secondary);font-size:12px}
.label{fill:var(--text-primary);font-size:13px;font-weight:600}
.band{fill:var(--series-1);opacity:var(--band-opacity)} .line{fill:none;stroke:var(--series-1);stroke-width:2.5}
.surveyed{fill:none;stroke:var(--series-1);stroke-width:1.2;stroke-dasharray:4 3}
.cohort{fill:none;stroke-width:2} .faint{fill:none;stroke:var(--text-secondary);stroke-width:1.5;opacity:.6}
.turn{fill:var(--turn)} .ring{fill:none;stroke:var(--text-primary);stroke-width:1.5}
.hover{fill:transparent} .hover:hover{fill:var(--text-secondary);opacity:.12}
.whisker{stroke:var(--series-1);stroke-width:1.5} .dot{fill:var(--series-1)}
.sw{stroke-width:1.5}
nav.toc{font-size:14px} nav.toc a{margin-right:10px}
footer{margin-top:32px;border-top:1px solid var(--grid)} .refs li{font-size:14px;margin-bottom:6px}
""")

BOX = ("<aside class='callout'><p><strong>What this measures.</strong> One survey question: whether homosexuality "
       "can be justified, on a scale from 1 to 10. Accepting means answering 5 to 10, among people who answered. "
       "It doesn't measure safety, legal rights or how LGBTI people are treated, and calling something justifiable "
       "isn't the same as supporting rights. Where homosexuality is criminalized or dangerous, fear may lead people "
       "to give the expected answer or not to answer at all.</p></aside>")

SAMPLE = ("The 55 countries are those the WVS and EVS surveyed often enough over a long enough span; they aren't a "
          "sample of the world.")


def footer(version, extra="", sample=SAMPLE):
    return f"""<footer>
<h2 id="cite">Cite and reuse</h2>
<p>These estimates are under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
(<a href="LICENSE">licence</a>, <a href="NOTICE">notice</a>). Credit “Allen Downey, {TITLE}, version
{version}”, and cite the two survey files. The survey
data are not here and may not be redistributed: they are under the IVS Conditions of Use (non-profit use, no
redistribution of the data files, a citation wherever results are published). Get them from the publishers.</p>
<ul class="refs">
<li>Downey, Allen. 2026. {TITLE}.
Version {version}.</li>
<li>EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0,
<a href="https://doi.org/10.4232/1.14021">doi:10.4232/1.14021</a>.</li>
<li>Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris,
E. Ponarin &amp; B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set.
Madrid, Spain &amp; Vienna, Austria: JD Systems Institute &amp; WVSA Secretariat. Version 4.0.0,
<a href="https://doi.org/10.14281/18241.27">doi:10.14281/18241.27</a>. (The file released as v4.1.)</li>
</ul>
{extra}<p class="small">How the estimates are made: <a href="methods.html">methods</a>. Figures for the four groups
and all 55: <a href="pooled.html">groups and all 55</a>. Every table, the codebook and the country identifiers:
<a href="data.html">data</a>. {sample} Estimates version {version}.</p>
</footer>"""


# Links to the two pages MyST builds around these (jb/myst.yml): the site's home page and the summary post. They
# don't exist in site/ alone; scripts/check_country_pages.py skips them and scripts/assemble_site.py checks them
# in the combined build.
MYST_LINKS = "<a href='./'>Home</a> · <a href='acceptance-most/'>Summary of the results</a>"


def html_page(title, crumbs, body, version, pre_footer="", footer_extra="", sample=SAMPLE):
    crumbs = f"{MYST_LINKS} · {crumbs}"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style></head>
<body><main class="viz-root">
<p class="small">{crumbs}</p>
{body}
{pre_footer}
{footer(version, footer_extra, sample)}
</main></body></html>
"""


THE = {"United States", "United Kingdom", "Netherlands", "Philippines"}


def name(country, start=False):
    """The country's name in running text ("the United States")."""
    return (("The " if start else "the ") + country) if country in THE else country


def gname(region, start=False):
    """A group's name in running text ("the Americas")."""
    if region == "The Americas" and not start:
        return "the Americas"
    return region


def slug(s):
    """The index's group anchors, live since 0.2.2."""
    return s.replace(" ", "_")


def gslug(s):
    """pooled.html's group anchors."""
    return "all-55" if s == "equal_country_mean_55" else s.lower().replace(" ", "-")


def runs(years):
    years = sorted(int(y) for y in years)
    out = []
    for y in years:
        if out and y == out[-1][1] + 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    return [tuple(r) for r in out]


def years_text(years):
    ys = sorted(set(int(y) for y in years))
    if len(ys) == 1:
        return str(ys[0])
    if len(ys) == 2:
        return f"{ys[0]} and {ys[1]}"
    return f"{ys[0]} to {ys[-1]}"


def and_list(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def mode_words(mode_code, selfadm):
    """'interview', 'mostly web or mail', 'partly web or mail' or 'not recorded'."""
    web = pd.notna(mode_code) and int(mode_code) in (3, 4, 7)
    if selfadm == 1:
        return "mostly web or mail" if web else "partly web or mail"
    if pd.isna(mode_code):
        return "not recorded"
    return "mostly web or mail" if web else "interview"


def switch_year(sv):
    """The first survey of the final run of web-or-mail surveys (period_cohort.md, section 2.1)."""
    used = sv[sv.used == 1].sort_values("year")
    run = []
    for r in used.itertuples():
        run = run + [r.year] if r.selfadm == 1 else []
    assert run, "no final run of web or mail surveys"
    return int(run[0])


PROGRAM = {"WVS": "the WVS", "EVS": "the EVS"}

# One plain clause per survey flag, for the Surveys section; model flags as in How sure.
FLAG_CLAUSE = {
    "reversed_coding": "the published file has this question's scale reversed; it is corrected here and reported to "
                       "the publisher",
    "battery_reads_low": "the whole set of “justifiable” questions reads far less accepting than in the country's "
                         "other surveys around then, for a reason that isn't known; it is kept",
    "distribution_unusual": "answers bunch at the two ends of the scale, with almost no difference by age; it is "
                            "kept",
    "date_conflict": "the dates recorded for it are inconsistent in the data file, which affects at most where it "
                     "sits in time",
    "odd_scale": "the question was asked or coded on fewer than ten points, so it is left out",
}


def flag_clause(r, sv):
    if r.flag == "survey_shock":
        side = "more" if r.eps_hier_med > 0 else "less"
        return f"it reads {side} accepting than the trend through the others; that doesn't make it wrong"
    if r.flag == "self_administered":
        s = sv[sv.survey == r.survey].iloc[0]
        return f"answered {mode_words(s.mode_code, 1).split()[0]} by web or mail; not adjusted for that"
    return FLAG_CLAUSE[r.flag]


def tb(c, name):
    """The table a country's rows are in: the 23 more countries (0.4) have their own, named with _more."""
    return f"{name}_more" if hasattr(c, "coverage") else name


def cap(s):
    return s[0].upper() + s[1:]


def section(sid, question, gloss, result, interp):
    return (f"<section id='{sid}'><h2>{question}</h2>\n<p class='gloss'>{gloss}</p>\n<div class='result'>{result}"
            f"</div>\n<div class='interp'>{interp}</div></section>")


def M(anchor, text):
    return f"<a href='methods.html#{anchor}'>{text}</a>"


# ---- charts ----------------------------------------------------------------------------------------------

W, H = 720, 400
ML, MR, MT, MB = 48, 40, 34, 60


def axes(out, xs, ys, Y0, Y1):
    for v in range(0, 101, 20):
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ML - 6}" y="{ys(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    for y in range(5 * (Y0 // 5 + 1), Y1 + 1, 5):
        out.append(f'<text x="{xs(y):.1f}" y="{ys(0) + 16:.1f}" class="tick" text-anchor="middle">{y}</text>')


def trend_svg(c, tr, sv, flags, yr):
    Y0, Y1 = yr
    xs = lambda year: ML + (year - Y0) / (Y1 - Y0) * (W - ML - MR)
    ys = lambda v: MT + (100 - v) / 100 * (H - MT - MB)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="trend-title trend-desc" class="chart">',
           f'<title id="trend-title">{esc(c.country)}: percent accepting by year, with 90% band, and each '
           f'survey</title>',
           f'<desc id="trend-desc">The smooth trend from {c.first_year} to {c.last_year}, and each survey\'s '
           f'share with its interval. The tables after the chart give the values.</desc>']
    axes(out, xs, ys, Y0, Y1)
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
                   f'text-anchor="end">{c.program_level} level</text>')
    pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_med))
    out.append(f'<polyline points="{pts}" class="line" data-iso3="{c.iso3}"/>')
    ringed = set(flags[flags.flag.isin(["survey_shock", "battery_reads_low", "distribution_unusual"])].survey)
    plotted = sv[(sv.used == 1) & sv.accept_pct.notna()]
    for year, g in plotted.groupby("year"):
        for k, s in enumerate(g.itertuples()):
            x = xs(s.year) + (k - (len(g) - 1) / 2) * 9
            col = f"var(--{s.program.lower()})"
            fill = "var(--surface-1)" if s.selfadm == 1 else col
            lab = (f"{s.program} {s.year}: {s.accept_pct:.0f}% [{s.accept_lo90:.0f}, {s.accept_hi90:.0f}], "
                   f"{s.respondents} people" + (f", {mode_words(s.mode_code, 1)}" if s.selfadm == 1 else ""))
            y = ys(s.accept_pct)
            shape = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{fill}" stroke="{col}" stroke-width="2"/>'
                     if s.program == "WVS" else
                     f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" fill="{fill}" stroke="{col}" '
                     f'stroke-width="2" transform="rotate(45 {x:.1f} {y:.1f})"/>')
            out.append(f'<g><title>{esc(lab)}</title><line x1="{x:.1f}" x2="{x:.1f}" y1="{ys(s.accept_lo90):.1f}" '
                       f'y2="{ys(s.accept_hi90):.1f}" stroke="{col}" class="sw"/>{shape}'
                       + (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" class="ring"/>' if s.survey in ringed else "")
                       + "</g>")
    ly, lx = H - 14, ML
    for prog, hol, text, wdt in [("WVS", False, "WVS survey", 98), ("EVS", False, "EVS survey", 96),
                                 ("WVS", True, "by web or mail", 120)]:
        col = f"var(--{prog.lower()})"
        fill = "var(--surface-1)" if hol else col
        out.append(f'<circle cx="{lx}" cy="{ly}" r="4.5" fill="{fill}" stroke="{col}" stroke-width="2"/>' if prog ==
                   "WVS" else f'<rect x="{lx - 4}" y="{ly - 4}" width="8" height="8" fill="{fill}" stroke="{col}" '
                   f'stroke-width="2" transform="rotate(45 {lx} {ly})"/>')
        out.append(f'<text x="{lx + 10}" y="{ly + 4}" class="note">{text}</text>')
        lx += wdt
    out.append(f'<circle cx="{lx}" cy="{ly}" r="9" class="ring"/><text x="{lx + 14}" y="{ly + 4}" class="note">'
               f'survey that reads off the trend (see How sure)</text>')
    step = xs(Y0 + 1) - xs(Y0)
    for r in tr.itertuples():
        k = int(r.nearest_survey_years)
        near = "a survey year" if k == 0 else f"{k} year{'s' if k != 1 else ''} from the nearest survey"
        out.append(f'<rect x="{xs(r.year) - step / 2:.1f}" y="{MT}" width="{step:.1f}" height="{H - MT - MB}" '
                   f'class="hover"><title>{r.year}: {r.accept_med:.0f}% accepting [{r.accept_lo90:.0f}, '
                   f'{r.accept_hi90:.0f}]; {near}</title></rect>')
    out.append(f'<text x="{xs(last.year) + 6:.1f}" y="{ys(last.accept_med) + 4:.1f}" class="label">'
               f'{last.accept_med:.0f}%</text>')
    out.append("</svg>")
    return "\n".join(out)


def cohort_svg(c, co, yr):
    Y0, Y1 = yr
    xs = lambda year: ML + (year - Y0) / (Y1 - Y0) * (W - ML - MR)
    ys = lambda v: MT + (100 - v) / 100 * (H - MT - MB)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="gen-title gen-desc" class="chart">',
           f'<title id="gen-title">{esc(c.country)}: percent accepting among people born in each decade, by '
           f'year</title>',
           '<desc id="gen-desc">One line per decade of birth, from the first survey with 30 or more people born in '
           'that decade to the last; dots mark those surveys. The table after the chart gives the values.</desc>']
    axes(out, xs, ys, Y0, Y1)
    labels = []
    for d, g in co.groupby("birth_decade"):
        g = g.sort_values("year")
        col = f"var(--d{d})"
        pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(g.year, g.accept_med))
        out.append(f'<polyline points="{pts}" class="cohort" stroke="{col}" data-decade="{d}"/>')
        for r in g[g.marker == 1].itertuples():
            out.append(f'<g><title>Born in the {d}s, {r.year}: {r.accept_med:.0f}% [{r.accept_lo90:.0f}, '
                       f'{r.accept_hi90:.0f}], {int(r.respondents)} people in the surveys</title>'
                       f'<circle cx="{xs(r.year):.1f}" cy="{ys(r.accept_med):.1f}" r="4" fill="{col}" '
                       f'stroke="var(--surface-1)" stroke-width="2"/></g>')
        last = g.iloc[-1]
        labels.append([xs(last.year) + 7, ys(last.accept_med) + 4, f"{d}s"])
    labels.sort(key=lambda l: (round(l[0]), l[1]))
    for i in range(1, len(labels)):
        for j in range(i):
            if abs(labels[i][0] - labels[j][0]) < 40 and labels[i][1] - labels[j][1] < 13:
                labels[i][1] = labels[j][1] + 13
    for x, y, text in labels:
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" class="label">{text}</text>')
    out.append(f'<text x="{ML}" y="{H - 14}" class="note">Each line: people born in that decade. Dots: surveys '
               f'with 30 or more of them.</text>')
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
                   f'{r.respondents} people</title>'
                   f'<circle cx="{x:.1f}" cy="{by(r.accept_pct):.1f}" r="3.5" class="dot"/>'
                   f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{by(r.accept_lo90):.1f}" y2="{by(r.accept_hi90):.1f}" '
                   f'class="whisker"/>'
                   f'<line x1="{x - 5:.1f}" x2="{x + 5:.1f}" y1="{by(r.accept_lo90):.1f}" y2="{by(r.accept_lo90):.1f}" '
                   f'class="whisker"/>'
                   f'<line x1="{x - 5:.1f}" x2="{x + 5:.1f}" y1="{by(r.accept_hi90):.1f}" y2="{by(r.accept_hi90):.1f}" '
                   f'class="whisker"/></g>')
    out.append("</svg>")
    return "\n".join(out)


def sweep_svg(wc, scope):
    """The share of the change from generations replacing each other, over f, with the all-55 line faint."""
    w, h, ml, mr, mt, mb = 720, 260, 56, 24, 16, 50
    fx = lambda f: ml + f * (w - ml - mr)
    sy = lambda v: mt + (100 - v) / 100 * (h - mt - mb)
    rows = lambda s: wc[(wc.scope == s) & (wc.interval == "model") & (wc.fit == "dated")].sort_values("f")
    g = rows(scope)
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" class="chart"><title>Share of the change from generations '
           f'replacing each other, by the part of the age gap that is aging, with 90% band</title>']
    for v in range(0, 101, 25):
        out.append(f'<line x1="{ml}" x2="{w - mr}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ml - 6}" y="{sy(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    for f in (0, 0.5, 1):
        out.append(f'<text x="{fx(f):.1f}" y="{h - 30}" class="tick" text-anchor="middle">{f:g}</text>')
    out.append(f'<text x="{(ml + w - mr) / 2:.1f}" y="{h - 10}" class="note" text-anchor="middle">part of the age '
               f'gap that comes from growing older (f): 0 = none, 1 = all</text>')
    if scope != "equal_country_mean_55":
        a = rows("equal_country_mean_55")
        pts = " ".join(f"{fx(f):.1f},{sy(100 * v):.1f}" for f, v in zip(a.f, a.cohort_share_med))
        out.append(f'<polyline points="{pts}" class="faint"/>')
        out.append(f'<text x="{fx(0) + 6:.1f}" y="{sy(100 * a.cohort_share_med.iloc[0]) - 6:.1f}" '
                   f'class="note">all 55</text>')
    top = " ".join(f"{fx(f):.1f},{sy(100 * v):.1f}" for f, v in zip(g.f, g.cohort_share_hi90))
    bot = " ".join(f"{fx(f):.1f},{sy(100 * v):.1f}" for f, v in zip(g.f[::-1], g.cohort_share_lo90[::-1]))
    out.append(f'<polygon points="{top} {bot}" class="band"/>')
    pts = " ".join(f"{fx(f):.1f},{sy(100 * v):.1f}" for f, v in zip(g.f, g.cohort_share_med))
    out.append(f'<polyline points="{pts}" class="sweep" style="fill:none;stroke:var(--series-1);stroke-width:2.5"/>')
    for r in g.itertuples():
        out.append(f'<g><title>f = {r.f:g}: {100 * r.cohort_share_med:.0f}% [{100 * r.cohort_share_lo90:.0f}, '
                   f'{100 * r.cohort_share_hi90:.0f}]</title><circle cx="{fx(r.f):.1f}" '
                   f'cy="{sy(100 * r.cohort_share_med):.1f}" r="4" class="dot"/></g>')
    out.append("</svg>")
    return "\n".join(out)


# ---- country page sections -------------------------------------------------------------------------------

def little_change(c):
    return c.change_direction == "unclear" and abs(c.change_pts_lo90) <= 5 and abs(c.change_pts_hi90) <= 5


def trend_section(P, c, tr, sv, flags, yr):
    T = lambda name: tb(c, name)
    k = (c.iso3,)
    first, last = tr.iloc[0], tr.iloc[-1]
    kf, kl = (c.iso3, int(first.year)), (c.iso3, int(last.year))
    levels = (f"In {first.year}, about {P.n(T('trend'), kf, 'accept_med', suffix='%')} "
              f"{P.ivn(T('trend'), kf, 'accept_lo90', 'accept_hi90')} of people said homosexuality can be justified, "
              f"and in {last.year} about {P.n(T('trend'), kl, 'accept_med', suffix='%')} "
              f"{P.ivn(T('trend'), kl, 'accept_lo90', 'accept_hi90')}")
    if c.change_direction in ("rise", "fall"):
        op = "" if c.change_direction == "rise" else "neg"
        verb = "rose" if c.change_direction == "rise" else "fell"
        s = (f"Acceptance {verb}. {levels}: a {c.change_direction} of {P.n(T('countries'), k, 'change_pts_med', op=op)} "
             f"points {P.ivn(T('countries'), k, 'change_pts_lo90', 'change_pts_hi90', op=op)}, about "
             f"{P.n(T('countries'), k, 'change_per_decade_med', op=op)} a decade on average.")
    elif little_change(c):
        s = (f"Acceptance changed little, if at all. {levels}. The change is between "
             f"{P.n(T('countries'), k, 'change_pts_lo90', signed=True)} and "
             f"{P.n(T('countries'), k, 'change_pts_hi90', signed=True)} points.")
    else:
        s = (f"We can't tell whether acceptance changed. {levels}. The change is estimated at "
             f"{P.n(T('countries'), k, 'change_pts_med', signed=True)} points, but its 90% interval, "
             f"{P.n(T('countries'), k, 'change_pts_lo90', signed=True)} to "
             f"{P.n(T('countries'), k, 'change_pts_hi90', signed=True)}, includes no change.")
    shown = lambda v: float(f"{v:.{auto_nd(v)}f}")
    if c.change_direction in ("rise", "fall") and (shown(last.accept_med) - shown(first.accept_med)
                                                   != (1 if c.change_direction == "rise" else -1)
                                                   * shown(abs(c.change_pts_med))):
        s += " (The change is estimated directly, not from the two rounded levels, so it can differ from their difference by a point or two.)"
    if c.programs_overlap == "sequential":
        s += (" Part of this change rests on an assumption about the two survey programs: see "
              "<a href='#certainty'>How sure</a>.")
    if c.program_level == "both":
        s += (" These figures are midway between the two survey programs, so countries can be compared: EVS surveys "
              "here tend to read below the line and WVS surveys above it; see <a href='#certainty'>How sure</a>.")
    if c.program_level != "both":
        a, b = P.n(T('trend'), kf, 'accept_surveyed_med', suffix='%'), P.n(T('trend'), kl, 'accept_surveyed_med', suffix='%')
        side = "higher" if round(last.accept_surveyed_med) > round(last.accept_med) else "lower"
        ends = (f"about {a} in {first.year} and {b} in {last.year}"
                if a.split(">")[1].split("<")[0] == b.split(">")[1].split("<")[0] else f"from about {a} to {b}")
        s += (f" These figures are midway between the two survey programs, so countries can be compared. "
              f"{cap(PROGRAM[c.program_level])}'s own surveys read about "
              f"{P.diff(T('trend'), kl, 'accept_surveyed_med', T('trend'), kl, 'accept_med', rounded=0)} points {side} in {last.year} (the dashed "
              f"line: {ends}); see <a href='#certainty'>How sure</a>.")
    legend = ("<p class='small'>Line: the trend. Shaded: its 90% credible interval. Points: each survey, with its "
              "90% interval; circles are WVS surveys, diamonds EVS, hollow ones answered partly or mostly by web or "
              "mail." + (f" Dashed: the trend at the level the {c.program_level} surveys read." if
                         c.program_level != "both" else "")
              + f" Every country's page has the same axes. Why single surveys scatter more than the band: "
                f"{M('intervals', 'intervals')}.</p>")
    result = trend_svg(c, tr, sv, flags, yr) + legend + trend_table(P, c, tr, sv) + change_rows(P, c)
    gloss = ("The line is a smooth trend through this country's surveys, estimated with a Bayesian model; the shaded "
             f"band is its 90% credible interval, a range that holds the true value with 90% probability, given the "
             f"model. How: {M('trend', 'the trend')}, {M('intervals', 'intervals')}.")
    return section("trend", "How many people here say homosexuality can be justified, and has that changed?",
                   gloss, result, f"<p>{s}</p>")


def trend_table(P, c, tr, sv):
    T = lambda name: tb(c, name)
    yrs = sorted(set(sv[sv.used == 1].year) | {tr.year.min(), tr.year.max()})
    own = c.program_level != "both"
    head = f"<th>At the {c.program_level} level, %</th>" if own else ""
    body = ""
    for y in yrs:
        k = (c.iso3, int(y))
        turn = "yes" if P.val(T("trend"), k, "near_turn") == 1 else ""
        body += (f"<tr><td>{y}</td><td>{P.n(T('trend'), k, 'accept_med')}</td><td>"
                 f"{P.ivn(T('trend'), k, 'accept_lo90', 'accept_hi90')}</td>"
                 + (f"<td>{P.n(T('trend'), k, 'accept_surveyed_med')}</td>" if own else "")
                 + f"<td>{turn}</td></tr>")
    return ("<details><summary>Table: the trend in the survey years</summary><table><thead><tr><th>Year</th>"
            f"<th>Accepting, %</th><th>90% interval</th>{head}<th>Sharp turn</th></tr></thead><tbody>{body}"
            f"</tbody></table><p class='small'>Sharp turn: a year where the trend changes pace quickly, so its band "
            f"is too narrow there ({M('sharp-turns', 'sharp turns')}). Every year is in "
            f"<a href='csv/{c.iso3}_{T('trend')}.csv'>this country's "
            f"trend file</a>.</p></details>")


def change_rows(P, c):
    T = lambda name: tb(c, name)
    k = (c.iso3,)
    rows = [("Change, first to last year", P.n(T("countries"), k, "change_pts_med", signed=True) + " points",
             P.ivn(T("countries"), k, "change_pts_lo90", "change_pts_hi90", signed=True)),
            ("Change per decade", P.n(T("countries"), k, "change_per_decade_med", signed=True) + " points",
             P.ivn(T("countries"), k, "change_per_decade_lo90", "change_per_decade_hi90", signed=True))]
    if c.program_level != "both":
        rows.append((f"Change per decade at the {c.program_level} level",
                     P.n(T("countries"), k, "change_per_decade_surveyed_med", signed=True) + " points",
                     P.ivn(T("countries"), k, "change_per_decade_surveyed_lo90", "change_per_decade_surveyed_hi90",
                           signed=True)))
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    return (f"<div id='change'><table><thead><tr><th>Change</th><th>Estimate</th><th>90% interval</th></tr></thead>"
            f"<tbody>{body}</tbody></table><p class='small'>Per decade is an average over the whole span "
            f"({c.first_year}–{c.last_year}), not the pace in any one decade: {M('trend', 'the trend')}.</p></div>")


def certainty_section(P, c, tr, sv, flags):
    T = lambda name: tb(c, name)
    k = (c.iso3,)
    cty, Cty = name(c.country), name(c.country, start=True)
    items, main = [], None       # (sentence, id) in the order of site_revision.md 5.2, Section 2
    if c.programs_overlap == "sequential":
        used = sv[sv.used == 1]
        order = used.groupby("program").year.min().sort_values().index.tolist()
        p1, p2 = order
        items.append((f"{cap(PROGRAM[p1])} surveyed {esc(cty)} in {years_text(used[used.program == p1].year)}, and "
                      f"{PROGRAM[p2]} in {years_text(used[used.program == p2].year)}. The two programs read "
                      f"differently, and a change across that switch can't be told apart from the difference "
                      f"between them, so part of the change rests on an assumption about how they compare. The band "
                      f"includes that assumption's uncertainty. {M('programs', 'The two programs')}.", "offsets"))
        main = main or "Part of the change rests on an assumption about how the two survey programs compare."
    if c.program_level == "both" and c.programs_overlap != "sequential":
        items.append((f"Both programs surveyed {esc(cty)}. They read differently, EVS surveys less accepting than WVS "
                      f"surveys of the same country and year, so the line is drawn midway between them: EVS surveys "
                      f"tend to sit below it and WVS surveys above. Because both programs surveyed it over the same "
                      f"years, the change rests little on that difference. {M('programs', 'The two programs')}.",
                      "offsets"))
    if c.program_level != "both":
        items.append((f"Only {PROGRAM[c.program_level]} surveyed {esc(cty)}. The two survey programs read differently, "
                      f"EVS surveys less accepting than WVS surveys of the same country and year, and the line is "
                      f"drawn midway between them, so its level rests partly on an assumption about that difference. "
                      f"The change rests on it much less. The dashed line is the level the {c.program_level} "
                      f"surveys read. {M('programs', 'The two programs')}.", "offsets"))
        main = main or ("The level rests partly on an assumption about how the two survey programs compare; the "
                        "change much less.")
    tr_runs = runs(tr[tr.near_turn == 1].year)
    if tr_runs:
        covered = sum(b - a + 1 for a, b in tr_runs)
        where = and_list([f"{a}–{b}" if a != b else str(a) for a, b in tr_runs])
        cov = P.d('calibration', ('sharp_turn_band_coverage',), 'value', op='x100', suffix='%')
        if covered >= 0.75 * (c.last_year - c.first_year + 1):
            s = (f"The curve changes pace sharply over most of its span ({where}). A smooth curve rounds off sharp "
                 f"turns, so the band is too narrow there")
        else:
            s = f"The curve turns sharply in {where}. A smooth curve rounds off sharp turns, so the band is too narrow there"
        items.append((s + f": in a test on simulated data, it held the true curve in {cov} of years, not 90%. "
                      f"{M('sharp-turns', 'Sharp turns')}.", None))
    late_dip = getattr(c, "late_dip", 0) == 1     # not a column of countries_more: no late dips among the 23
    if late_dip:
        items.append(("The curve ends on a single survey that reads lower than the ones before it. Until the next "
                      "survey, the last few years are less certain than the band shows. "
                      f"{M('sharp-turns', 'Late dips')}.", None))
    if late_dip:
        main = main or ("But the curve ends on a single survey that dips, so its last years are less certain than "
                        "the band shows.")
    if tr_runs:
        main = main or "But the band is too narrow where the curve turns sharply."
    fl = flags[(flags.flag_kind == "model") | flags.flag.isin(["battery_reads_low", "distribution_unusual"])]
    for r in fl.sort_values("year").itertuples():
        if r.flag == "survey_shock":
            side = "more" if r.eps_hier_med > 0 else "less"
            items.append((f"The {r.program} {r.year} survey reads {side} accepting than the trend through the others. "
                          f"The curve leans toward it, so nearby years carry part of that difference. See "
                          f"<a href='#surveys'>Surveys</a>; {M('flags', 'survey notes')}.", None))
        else:
            items.append((f"The {r.program} {r.year} survey: {FLAG_CLAUSE[r.flag]}. See <a href='#surveys'>Surveys</a>; "
                          f"{M('flags', 'survey notes')}.", None))
    if len(fl):
        main = main or "But one survey reads off the trend, and nearby years lean toward it."
    if c.latest_selfadm == 1:
        latest = sv[sv.used == 1].sort_values("year").iloc[-1]
        how = mode_words(latest.mode_code, 1).split()[0]
        items.append((f"The latest survey was answered {how} by web or mail. The curve isn't adjusted for that; "
                      f"within the same surveys, answering that way read slightly more accepting, by an amount not "
                      f"clearly different from zero. {M('mode', 'Web and mail')}.", None))
        main = main or (f"The latest survey was answered {how} by web or mail, which may read slightly more "
                        f"accepting.")
    gap = tr.loc[tr.nearest_survey_years.idxmax()]
    # The 23 get no sentence keyed to their number of surveys: their intervals carry it (Allen, 2026-12-23).
    if not hasattr(c, "coverage") and (c.surveys <= 4 or gap.nearest_survey_years >= 5):
        s = f"The trend rests on {P.d(T('countries'), k, 'surveys')} surveys"
        if gap.nearest_survey_years >= 5:
            s += (f", and some years are {P.d(T('trend'), (c.iso3, int(gap.year)), 'nearest_survey_years')} years from "
                  f"the nearest one")
        items.append((s + "; between surveys, the line is the model's smooth path from one to the next. "
                      f"{M('trend', 'The trend')}.", None))
        main = main or f"It rests on only {P.d(T('countries'), k, 'surveys')} surveys."
    items.append(("All intervals here are somewhat too narrow, because they leave out the surveys' clustering, which "
                  f"the files don't record. {M('intervals', 'Intervals')}.", None))
    main = main or ("Beyond the band, the only known gap is the surveys' clustering, which makes every interval "
                    "somewhat too narrow.")
    has_off = any(i == "offsets" for _, i in items)
    lis = "".join(f"<li{' id=' + chr(39) + i + chr(39) if i else ''}>{s}</li>" for s, i in items)
    if c.change_direction in ("rise", "fall"):
        bound = (P.n(T("countries"), k, "change_pts_lo90") if c.change_direction == "rise"
                 else P.n(T("countries"), k, "change_pts_hi90", op="abs"))
        opening = f"The {c.change_direction} is clear: the end of its interval nearest zero is {bound} points."
    elif little_change(c):
        opening = "Acceptance changed little, if at all, and the level is known to within its band."
    else:
        opening = "The level is known roughly; whether it changed isn't."
    interp = f"{opening} {main}"
    last = tr.iloc[-1]
    width = tr.accept_hi90 - tr.accept_lo90
    if last.accept_hi90 - last.accept_lo90 > 20:
        kl = (c.iso3, int(last.year))
        which = "the least certain" if width.iloc[-1] >= width.max() else "uncertain"
        interp += (f" The latest level is {which}: {P.n(T('trend'), kl, 'accept_lo90', suffix='%')} to "
                   f"{P.n(T('trend'), kl, 'accept_hi90', suffix='%')}.")
    gid = "" if has_off else " id='offsets'"
    gloss = (f"<span{gid}>The 90% credible intervals include the uncertainty from the surveys' samples and from the "
             f"model's assumptions; the list below says what they rest on, and what they leave out.</span> "
             f"{M('intervals', 'Intervals')}.")
    return section("certainty", "How sure are those numbers?", gloss, f"<ul>{lis}</ul>", f"<p>{interp}</p>")


def outside_band(sv, tr, flags):
    """Used surveys whose 90% interval misses the trend's band as drawn, and that have no model flag."""
    band = tr.set_index("year")
    model = set(flags[flags.flag_kind == "model"].survey)
    return {s.survey for s in sv[(sv.used == 1) & sv.accept_pct.notna()].itertuples() if s.survey not in model and
            (s.accept_lo90 > band.loc[s.year, "accept_hi90"] or s.accept_hi90 < band.loc[s.year, "accept_lo90"])}


def surveys_section(P, c, sv, flags, tr):
    T = lambda name: tb(c, name)
    rows = []
    out = outside_band(sv, tr, flags) if tr is not None else set()     # no band for the two-survey countries
    for s in sv.itertuples():
        k = (s.survey,)
        notes = [cap(flag_clause(r, sv)) + "." for r in flags[flags.survey == s.survey].itertuples()
                 if r.flag != "self_administered"]
        if s.survey in out:
            notes.append(f"<span class='outside'>This survey sits outside the band but isn't flagged; see "
                         f"{M('flags', 'how flags are judged')}.</span>")
        if s.not_used_reason == "not_asked" and not notes:
            notes.append("The question wasn't asked, so the survey is left out.")
        acc = (f"{P.d(T('surveys'), k, 'accept_pct', 1)} {P.iv(T('surveys'), k, 'accept_lo90', 'accept_hi90', 1)}"
               if pd.notna(s.accept_pct) else "")
        dk = P.d(T("surveys"), k, "dk_pct", 1) if pd.notna(s.dk_pct) else ""
        n = P.d(T("surveys"), k, "respondents") if s.respondents > 0 else ""
        rows.append(f"<tr><td>{s.year}</td><td>{s.program}</td><td>{mode_words(s.mode_code, s.selfadm)}</td>"
                    f"<td>{n}</td><td>{acc}</td><td>{dk}</td><td>{'yes' if s.used == 1 else 'no'}</td>"
                    f"<td>{'<br>'.join(notes)}</td></tr>")
    result = ("<table><thead><tr><th>Year</th><th>Program</th><th>How answered</th><th>Answered</th>"
              "<th>Accepting, % [90%]</th><th>Don't know or no answer, %</th><th>Used</th><th>Notes</th></tr>"
              f"</thead><tbody>{''.join(rows)}</tbody></table>"
              + ("<p class='small'>Each survey at its own program's level.</p>" if hasattr(c, "coverage") else
                 f"<p class='small'>Each survey at its own program's level. The full wording and source of each note: "
                 f"<a href='csv/{c.iso3}_survey_flags.csv'>this country's survey notes</a>.</p>"))
    used = sv[sv.used == 1]
    if len(used) == len(sv) == 2:
        s = "Both surveys are used."
    elif len(used) == len(sv):
        s = f"All {len(sv)} surveys are used."
    else:
        why = {"not_asked": "the question wasn't asked",
               "odd_scale": "the question was asked or coded on fewer than ten points"}
        reasons = and_list(sorted({why[x] for x in sv[sv.used == 0].not_used_reason}))
        s = f"{len(used)} of {len(sv)} surveys are used; for the rest, {reasons}."
    fl = flags.sort_values(["year", "program", "flag"])
    if fl.empty:
        s += " None has a known problem."
    else:
        s += "".join(f" {r.program} {r.year}: {flag_clause(r, sv)}." for r in fl.itertuples())
    gloss = ("Each survey's weighted share accepting, among those who answered, with its 90% interval; notes come "
             "from the publishers' documentation, this project's checks, or the model finding a survey off the "
             f"trend. {M('surveys', 'The surveys')}, {M('flags', 'survey notes')}.")
    return section("surveys", "Which surveys is this built on, and is anything known to be wrong with them?", gloss,
                   result, f"<p>{s}</p>")


def age_section(P, c, ag, sd, sv, flags):
    assert len(ag) and (ag.survey == c.gap_survey).all(), f"{c.country}: age_latest and gap_survey disagree"
    assert (ag.respondents >= 30).all()
    assert c.age_gradient_hi90 < 0, f"{c.country}: the age gradient's interval reaches 0; reword Section 4"
    k = (c.iso3,)
    yr, prog = ag.year.iloc[0], ag.program.iloc[0]
    have = set(ag.age_band)
    if pd.isna(c.gap_young_old_med):
        who = {("70+",): "people 70 and over", ("18-29",): "people 18 to 29"}.get(
            tuple(b for b in ["18-29", "70+"] if b not in have), "young or old people")
        s = f"The {prog} {yr} survey, the latest, had too few {who} to say."
    elif c.gap_young_old_lo90 > 0:
        s = (f"Yes. In the {prog} {yr} survey, 18–29-year-olds were {P.n('countries', k, 'gap_young_old_med')} points "
             f"{P.ivn('countries', k, 'gap_young_old_lo90', 'gap_young_old_hi90')} more accepting than people 70 "
             f"and over.")
    else:
        s = (f"Not clearly, in the {prog} {yr} survey: the gap is "
             f"{P.n('countries', k, 'gap_young_old_med', signed=True)} points, with an interval from "
             f"{P.n('countries', k, 'gap_young_old_lo90', signed=True)} to "
             f"{P.n('countries', k, 'gap_young_old_hi90', signed=True)}.")
    fl = flags[(flags.survey == c.gap_survey) & flags.flag.isin(["survey_shock", "battery_reads_low",
                                                                  "distribution_unusual", "self_administered"])]
    s += "".join(f" A note on this survey: {flag_clause(r, sv)}; see <a href='#surveys'>Surveys</a>."
                 for r in fl.itertuples())
    g = sd[sd.age_gradient_pts_per_10y.notna()].sort_values(["year", "program"])
    neg = g.age_gradient_pts_per_10y < 0
    cty = esc(name(c.country))
    if neg.all():
        s += f" In all {len(g)} of {cty}'s surveys, older people were less accepting."
    else:
        ex = g[~neg]
        which = and_list([f"the {r.program} {r.year} survey" + (", the latest" if r.survey == c.gap_survey else "")
                          for r in ex.itertuples()])
        s += (f" In {int(neg.sum())} of {cty}'s {len(g)} surveys, older people were less accepting; the "
              f"exception{'s are' if len(ex) > 1 else ' is'} {which}.")
    s += (f" A gap by age can come "
          f"from people growing older or from younger generations differing; one survey can't tell which. "
          f"<a href='#same-decade'>Same decade</a> follows people born in the same decade across surveys.")
    body = ""
    for r in ag.itertuples():
        kb = (c.iso3, r.age_band)
        body += (f"<tr><td>{r.age_band}</td><td>{P.d('age_latest', kb, 'accept_pct', 1)}</td><td>"
                 f"{P.iv('age_latest', kb, 'accept_lo90', 'accept_hi90', 1)}</td>"
                 f"<td>{P.d('age_latest', kb, 'respondents')}</td></tr>")
    tbl = ("<details><summary>Table: by age band</summary><table><thead><tr><th>Age</th><th>Accepting, %</th>"
           f"<th>90% interval</th><th>People</th></tr></thead><tbody>{body}</tbody></table><p class='small'>"
           "Weighted. Bands with fewer than 30 people are left out.</p></details>")
    gloss = ("From the latest survey alone: the share accepting in each age band, with 90% intervals, and the gap "
             f"between 18–29-year-olds and people 70 and over. {M('age', 'Age')}.")
    return section("age", "Are younger people more accepting than older people?", gloss, age_svg(ag) + tbl,
                   f"<p>{s}</p>")


def same_decade_section(P, c, co, sv, tm, yr):
    k = (c.iso3,)
    n_lines = int(P.val("within_cohort", k, "n_trajectories"))
    assert co.birth_decade.nunique() == n_lines, f"{c.country}: cohorts and within_cohort disagree"
    stated = int(P.val("within_cohort", k, "change_stated")) == 1
    assert stated == (c.programs_overlap != "sequential"), c.country
    result = cohort_svg(c, co, yr)
    if stated:
        direction = P.val("within_cohort", k, "change_direction")
        if direction in ("rise", "fall"):
            op, word = ("neg", "less") if direction == "fall" else ("", "more")
            result += (f"<p class='statement'>On average over the {P.d('within_cohort', k, 'n_trajectories')} "
                       f"decades shown, people born in the same decade became "
                       f"{P.n('within_cohort', k, 'change_per_decade_pts_med', op=op)} points a decade "
                       f"{P.ivn('within_cohort', k, 'change_per_decade_pts_lo90', 'change_per_decade_pts_hi90', op=op)}"
                       f" {word} accepting between surveys.</p>")
        else:
            result += (f"<p class='statement'>On average over the {P.d('within_cohort', k, 'n_trajectories')} "
                       f"decades shown, the change between surveys among people born in the same decade was "
                       f"{P.n('within_cohort', k, 'change_per_decade_pts_med', signed=True)} points a decade, with "
                       f"a 90% interval from {P.n('within_cohort', k, 'change_per_decade_pts_lo90', signed=True)} to "
                       f"{P.n('within_cohort', k, 'change_per_decade_pts_hi90', signed=True)}.</p>")
    if c.latest_selfadm == 1:
        result += (f"<p class='mode-note'>{'This includes' if stated else 'The lines include'} the switch to web or "
                   f"mail surveys in {switch_year(sv)}.</p>")
    if len(tm):
        yrs = [int(y) for y in tm.year]
        diffs = and_list([f"{P.d('two_models', (c.iso3, y), 'diff_pts', op='abs')} points "
                          f"{'higher' if P.val('two_models', (c.iso3, y), 'diff_pts') > 0 else 'lower'} near {y}"
                          for y in yrs])
        those = "that survey" if len(yrs) == 1 else "those surveys"
        result += (f"<p class='two-models'>This chart's level is {diffs} than the trend above. The trend is fitted to this country alone and follows {those} "
                   f"closely; this chart comes from one model of all 55 countries, which smooths single surveys more "
                   f"({M('generations', 'two models')}).</p>")
    rows = ""
    used_years = set(sv[sv.used == 1].year)
    for d, g in co.groupby("birth_decade"):
        g = g.set_index("year")
        y0, y1 = g.index.min(), g.index.max()
        for y in sorted(set(g.index[g.marker == 1]) | {u for u in used_years if y0 <= u <= y1}):
            kk = (c.iso3, int(d), int(y))
            n = (P.d("cohorts", kk, "respondents") if g.loc[y, "marker"] == 1 else "fewer than 30")
            rows += (f"<tr><td>{d}s</td><td>{y}</td><td>{P.d('cohorts', kk, 'accept_med', 1)}</td>"
                     f"<td>{P.iv('cohorts', kk, 'accept_lo90', 'accept_hi90', 1)}</td><td>{n}</td></tr>")
    result += ("<details><summary>Table: by decade of birth, in the survey years</summary><table><thead><tr>"
               "<th>Born in the</th><th>Year</th><th>Accepting, %</th><th>90% interval</th><th>People in the surveys"
               f"</th></tr></thead><tbody>{rows}</tbody></table><p class='small'>Every year is in "
               f"<a href='csv/{c.iso3}_cohorts.csv'>this country's lines by birth decade</a>.</p></details>")
    if not stated:
        used = sv[sv.used == 1]
        order = used.groupby("program").year.min().sort_values()
        p1, p2, y2 = PROGRAM[order.index[0]], PROGRAM[order.index[1]], int(order.iloc[1])
        if P.val("within_cohort", k, "change_direction") == "rise":
            interp = (f"We don't state a change here. The lines rise, but part of that rise may be the switch from "
                      f"{p1} to {p2} in {y2} rather than people changing their views, and the model can't yet tell "
                      f"the two apart.")
        else:
            interp = (f"We don't state a change here. {esc(name(c.country, start=True))}'s surveys switched from "
                      f"{p1} to {p2} in {y2}, and the model can't yet tell that switch apart from change within "
                      f"generations.")
    elif P.val("within_cohort", k, "change_direction") == "fall":
        interp = "People who were already adults became less accepting as the years passed."
    elif P.val("within_cohort", k, "change_direction") == "rise":
        interp = "People who were already adults became more accepting as the years passed."
    else:
        interp = (f"No clear change within generations here. With {P.d('countries', k, 'surveys')} surveys over "
                  f"{c.last_year - c.first_year} years, there may be too little data to tell.")
    gloss = ("We follow people born in the same decade from survey to survey, using a model fitted to all 55 "
             "countries together. The lines share one path over time, so their similar shapes come from the model. "
             f"90% credible intervals. {M('generations', 'Following generations')}.")
    return section("same-decade", "Did people born in the same decade become more accepting over the years?",
                   gloss, result, f"<p>{interp}</p>")


def share_cell(P, key):
    if not P.val("who_changed", key, "share_published"):
        return "not shown"
    return (P.d("who_changed", key, "cohort_share_med", op="x100", suffix="%") + " "
            + P.iv("who_changed", key, "cohort_share_lo90", "cohort_share_hi90", op="x100"))


def who_sentence(P, scope, where):
    """The f = 0 and f = 1 sentence, the same words on country pages and pooled.html."""
    k0, k1 = (scope, 0.0, "model", "dated"), (scope, 1.0, "model", "dated")
    s = (f"If people's views don't change as they age, about "
         f"{P.d('who_changed', k0, 'cohort_share_med', op='x100', suffix='%')} of the change {where} came from "
         f"younger generations replacing older ones, and the rest from people changing their minds.")
    lo, hi = P.val("who_changed", k1, "cohort_share_lo90"), P.val("who_changed", k1, "cohort_share_hi90")
    if lo >= -0.05 and hi <= 0.05:
        s += " If the whole age gap is aging, almost none of it did."
    else:
        s += (f" If the whole age gap is aging, about "
              f"{P.d('who_changed', k1, 'cohort_share_med', op='x100', suffix='%')} of it did.")
    return s


def who_changed_section(P, c):
    assert c.who_changed_level == "region", "country-level who-changed rows need their own wording"
    r = c.region
    n = P.d("who_changed", (r, 0.0, "model", "dated"), "n_countries")
    body = "".join(f"<tr><td>{F_WORDS[f]}</td><td>{share_cell(P, (r, f, 'model', 'dated'))}</td>"
                   f"<td>{share_cell(P, ('equal_country_mean_55', f, 'model', 'dated'))}</td></tr>" for f in F_SHOWN)
    result = (f"<table><thead><tr><th>How much of the age gap comes from growing older</th><th>Share of the change from younger generations "
              f"replacing older ones: {esc(gname(r))}</th><th>All 55</th></tr></thead><tbody>{body}</tbody></table>"
              f"<p class='small'>“None of it” means people's views don't change as they age, so the whole age "
              f"gap is generation; “all of it” means the whole age gap is aging. A share below zero means "
              f"generations replacing each other worked slightly against the change. Shares of the change in the odds of accepting (the "
              f"model's scale), so they don't convert directly to percentage points; 90% credible intervals "
              f"({M('who-changed', 'who changed')}). The 55 aren't a sample of the world.</p>")
    interp = (f"<p class='callout'>These figures are for {esc(gname(r))}, not for {esc(name(c.country))}: the model "
              f"can't split the change country by country, so they are the average of the {n} countries in the "
              f"group, each weighted equally.</p><p>{who_sentence(P, r, 'in the group')} The surveys can't tell "
              f"which is true, and the same assumption is made for every country.</p>")
    if c.change_direction == "unclear":
        own = (f"{esc(name(c.country, True))}'s own acceptance changed little, if at all" if little_change(c) else
               f"We can't tell whether {esc(name(c.country))}'s own acceptance changed")
        interp += f"<p>The group's figures describe the change across its countries. {own}, so they say little about it.</p>"
    gloss = ("We split the change in each group of countries into the part from younger generations replacing older "
             "ones and the part from people changing their minds. The split depends on an assumption the surveys "
             "can't check, how much of the age gap comes from growing older, and the same assumption is made for "
             f"every country, so the result is shown over its whole range. {M('who-changed', 'Who changed')}; "
             f"<a href='pooled.html#{gslug(r)}'>{esc(gname(r))}</a>.")
    return section("who-changed", "Did acceptance change because people changed their minds, or because younger "
                   "generations replaced older ones?", gloss, result, interp)


def limits_section(P, c, sv):
    T = lambda name: tb(c, name)
    s = sv[(sv.used == 1) & sv.dk_pct.notna()]
    top = s.loc[s.dk_pct.idxmax()]
    k = (top.survey,)
    dk = P.d(T("surveys"), k, "dk_pct", 1, suffix="%")
    result = (f"<p>The largest share who said “don't know” or didn't answer, in any survey used here: {dk}, in the "
              f"{top.program} {top.year} survey. Every survey's share is in the <a href='#surveys'>Surveys</a> "
              f"table.</p>")
    interp = ("<p>This is what people say about one question in a survey. It doesn't measure safety, legal rights or "
              "how LGBTI people are treated, and calling something justifiable isn't the same as supporting "
              "rights.</p>")
    if top.dk_pct >= 10:
        interp += (f"<p>In the {top.program} {top.year} survey, {dk} said “don't know” or didn't answer. Where many "
                   f"don't answer, the share among those who did is less certain than its interval shows, and where "
                   f"homosexuality is criminalized or dangerous, it may lean toward the expected answer.</p>")
    else:
        interp += (f"<p>In every survey here, fewer than 10% said “don't know” or didn't answer; the most was {dk}, "
                   f"in the {top.program} {top.year} survey.</p>")
    gloss = (f"The estimates rest on one survey question, answered by people willing to answer it. "
             f"{M('measure', 'The question')}, {M('limits', 'limits')}.")
    return section("limits", "What doesn't this tell me?", gloss, result, interp)


def fieldwork(fy):
    ys = str(fy).split()
    return ("our survey of " if len(ys) == 1 else "our surveys of ") + and_list(ys)


def comparisons_section(P, c, ow):
    body = ""
    for r in ow.itertuples():
        k = (c.iso3, int(r.year))
        body += (f"<tr><td>{r.year}</td><td>{esc(and_list(str(r.fieldwork_years).split()))}</td>"
                 f"<td>{P.d('owid_years', k, 'owid_complement_pct', 1)}</td>"
                 f"<td>{P.d('owid_years', k, 'raw_corrected_pct', 1)}</td>"
                 f"<td>{P.d('owid_years', k, 'trend_pct_med', 1)}</td></tr>")
    k = (c.iso3,)
    g = P.idx["gai_comparison"].loc[key_str(k)]
    gtxt = (f"<p>The Williams Institute's Global Acceptance Index (2021 report, 2017–2020 averages) is a different "
            f"measure, a score pooled across surveys and questions, so none of its values are copied here. For "
            f"comparison, our trend averaged over the {g.years_in_period} year{'s' if g.years_in_period != 1 else ''} "
            f"of 2017–2020 inside "
            f"{esc(name(c.country))}'s span is {P.d('gai_comparison', k, 'accept_period_mean_med', suffix='%')} "
            f"{P.iv('gai_comparison', k, 'accept_period_mean_lo90', 'accept_period_mean_hi90')}.</p>"
            if g.years_in_period > 0 else
            "<p>No year of 2017–2020 falls inside this country's span, so there is no comparison with the Global "
            "Acceptance Index.</p>")
    result = ("<details><summary>Table: OWID's figure and ours, by OWID wave</summary><table><thead><tr>"
              "<th>OWID year</th><th>Our survey years</th><th>OWID: 100 − share answering 1–4, %</th>"
              "<th>The surveys, among those who answered, %</th><th>Our trend, %</th></tr></thead>"
              f"<tbody>{body}</tbody></table><p class='small'>Every step between the two: "
              f"<a href='csv/{c.iso3}_owid_years.csv'>this country's OWID comparison</a> and "
              "<a href='data.html#owid'>how they differ</a>. OWID values: Our World in Data, CC BY 4.0.</p>"
              "</details>" + gtxt)
    o = ow.copy()
    o["diff"] = (o.owid_complement_pct - o.trend_pct_med).abs()
    latest = o.loc[o.year.idxmax()]
    big = o.loc[o["diff"].idxmax()]
    kl, kb = (c.iso3, int(latest.year)), (c.iso3, int(big.year))
    s = (f"In OWID's latest wave, {latest.year} ({fieldwork(latest.fieldwork_years)}), its figure is "
         f"{P.d('owid_years', kl, 'owid_complement_pct', 1, suffix='%')} and ours is "
         f"{P.d('owid_years', kl, 'trend_pct_med', 1, suffix='%')}.")
    if big.year != latest.year:
        s += (f" The two differ most in its {big.year} wave ({fieldwork(big.fieldwork_years)}): "
              f"{P.d('owid_years', kb, 'owid_complement_pct', 1, suffix='%')} against "
              f"{P.d('owid_years', kb, 'trend_pct_med', 1, suffix='%')}.")
    side = "higher" if big.owid_complement_pct > big.trend_pct_med else "lower"
    s += (f" There, OWID's figure is "
          f"{P.diff('owid_years', kb, 'owid_complement_pct', 'owid_years', kb, 'trend_pct_med', nd=1, rounded=1)} points "
          f"{side}. People who said “don't know” or didn't answer add "
          f"{P.diff('owid_years', kb, 'owid_complement_pct', 'owid_years', kb, 'raw_corrected_pct', nd=1, rounded=1)} points "
          f"to OWID's figure; smoothing and our line being midway between the two survey programs account for the "
          f"rest.")
    gloss = ("OWID publishes the share who answered 1 to 4 out of everyone asked, including people who said “don't "
             "know” or didn't answer; its figure here is 100 minus that share, so those people count as not "
             "rejecting, which raises it. Ours is the share answering 5 to 10 among those who answered, smoothed "
             "across surveys and drawn midway between the two survey programs. "
             "<a href='data.html#owid'>Our figures and OWID's</a>.")
    return section("compare", "Why don't these numbers match Our World in Data's?", gloss, result, f"<p>{s}</p>")


def download_line(c):
    links = ", ".join(f"<a href='csv/{c.iso3}_{x}.csv'>{t}</a>" for x, t in PER_COUNTRY.items())
    return (f"<p id='download' class='small'>This country's data, as CSV: {links}. Every table whole, and what each "
            f"column means: <a href='data.html#download'>data</a>.</p>")


NAV = [("trend", "Trend"), ("certainty", "How sure"), ("surveys", "Surveys"), ("age", "Age"),
       ("same-decade", "Same decade"), ("who-changed", "Who changed"), ("limits", "Limits"),
       ("compare", "Comparisons"), ("download", "Data"), ("cite", "Cite")]


def country_page(P, t, c, yr, version):
    tr = t["trend"][t["trend"].iso3 == c.iso3].sort_values("year")
    sv = t["surveys"][t["surveys"].iso3 == c.iso3].sort_values(["year", "program"])
    flags = t["survey_flags"][t["survey_flags"].iso3 == c.iso3]
    ag = t["age_latest"][t["age_latest"].iso3 == c.iso3]
    ow = t["owid_years"][t["owid_years"].iso3 == c.iso3].sort_values("year")
    co = t["cohorts"][t["cohorts"].iso3 == c.iso3]
    tm = t["two_models"][t["two_models"].iso3 == c.iso3].sort_values("year")
    sd = t["survey_details"][t["survey_details"].iso3 == c.iso3]
    sections = [trend_section(P, c, tr, sv, flags, yr), certainty_section(P, c, tr, sv, flags),
                surveys_section(P, c, sv, flags, tr), age_section(P, c, ag, sd, sv, flags),
                same_decade_section(P, c, co, sv, tm, yr), who_changed_section(P, c),
                limits_section(P, c, sv), comparisons_section(P, c, ow)]
    nav = "".join(f"<a href='#{k}'>{v}</a>" for k, v in NAV)
    body = (f"<h1>{esc(c.country)}</h1>\n<p class='sub'>Acceptance of homosexuality, {c.first_year}–{c.last_year}, "
            f"from the World Values Survey and the European Values Study</p>\n{BOX}\n<nav class='toc'>{nav}</nav>\n"
            + "\n".join(sections))
    crumbs = (f"<a href='countries.html'>All 55 countries</a> · <a href='pooled.html#{gslug(c.region)}'>"
              f"{esc(c.region)}</a> · <a href='methods.html'>Methods</a>")
    body = re.sub(r"(>[−+]?1</data>) points", r"\1 point", body)
    return html_page(f"{c.country}: acceptance of homosexuality, {c.first_year}–{c.last_year}", crumbs, body,
                     version, pre_footer=download_line(c))


# ---- the 23 more countries (estimates 0.4) ------------------------------------------------------------------
# Allen's decisions (2026-12-23): each gets its own page; the 17 with coverage "trend" get the trend chart with its
# band and every survey as a point with its interval; the 6 with "two_survey" get every survey as a point with its
# interval and the change between them, with no curve. All get the latest level and the age gap. No generation
# sections, no group figures, and no sentence keyed to the number of surveys: the intervals carry the uncertainty.

SAMPLE_MORE = ("The 23 more countries are those the WVS and EVS surveyed at least twice, 10 or more years apart; with "
               "the 55, they aren't a sample of the world.")


def points_svg(c, sv, yr):
    """Every survey as a point with its interval, on the same axes as the trend charts, with no curve."""
    Y0, Y1 = yr
    xs = lambda year: ML + (year - Y0) / (Y1 - Y0) * (W - ML - MR)
    ys = lambda v: MT + (100 - v) / 100 * (H - MT - MB)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="trend-title trend-desc" class="chart">',
           f'<title id="trend-title">{esc(c.country)}: percent accepting in each survey</title>',
           f'<desc id="trend-desc">Each survey\'s share with its 90% interval, {c.first_year} and {c.last_year}. '
           f'The table after the chart gives the values.</desc>']
    axes(out, xs, ys, Y0, Y1)
    plotted = sv[(sv.used == 1) & sv.accept_pct.notna()]
    for s in plotted.itertuples():
        x, y = xs(s.year), ys(s.accept_pct)
        col = f"var(--{s.program.lower()})"
        fill = "var(--surface-1)" if s.selfadm == 1 else col
        lab = f"{s.program} {s.year}: {s.accept_pct:.0f}% [{s.accept_lo90:.0f}, {s.accept_hi90:.0f}], {s.respondents} people"
        shape = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{fill}" stroke="{col}" stroke-width="2"/>'
                 if s.program == "WVS" else
                 f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" fill="{fill}" stroke="{col}" '
                 f'stroke-width="2" transform="rotate(45 {x:.1f} {y:.1f})"/>')
        out.append(f'<g><title>{esc(lab)}</title><line x1="{x:.1f}" x2="{x:.1f}" y1="{ys(s.accept_lo90):.1f}" '
                   f'y2="{ys(s.accept_hi90):.1f}" stroke="{col}" class="sw"/>{shape}</g>')
        out.append(f'<text x="{x + 8:.1f}" y="{y - 8:.1f}" class="label">{s.accept_pct:.0f}%</text>')
    ly, lx = H - 14, ML
    for prog in sorted(set(plotted.program), key=["WVS", "EVS"].index):
        col = f"var(--{prog.lower()})"
        out.append(f'<circle cx="{lx}" cy="{ly}" r="4.5" fill="{col}" stroke="{col}" stroke-width="2"/>' if prog ==
                   "WVS" else f'<rect x="{lx - 4}" y="{ly - 4}" width="8" height="8" fill="{col}" stroke="{col}" '
                   f'stroke-width="2" transform="rotate(45 {lx} {ly})"/>')
        out.append(f'<text x="{lx + 10}" y="{ly + 4}" class="note">{prog} survey, with its 90% interval</text>')
        lx += 250
    out.append("</svg>")
    return "\n".join(out)


def direction_sentence(P, c, levels):
    """The trend section's opening for the 23, worded as for the 55."""
    k = (c.iso3,)
    if c.change_direction in ("rise", "fall"):
        op = "" if c.change_direction == "rise" else "neg"
        verb = "rose" if c.change_direction == "rise" else "fell"
        return (f"Acceptance {verb}. {levels}: a {c.change_direction} of "
                f"{P.n('countries_more', k, 'change_pts_med', op=op)} points "
                f"{P.ivn('countries_more', k, 'change_pts_lo90', 'change_pts_hi90', op=op)}, about "
                f"{P.n('countries_more', k, 'change_per_decade_med', op=op)} a decade on average.")
    if little_change(c):
        return (f"Acceptance changed little, if at all. {levels}. The change is between "
                f"{P.n('countries_more', k, 'change_pts_lo90', signed=True)} and "
                f"{P.n('countries_more', k, 'change_pts_hi90', signed=True)} points.")
    return (f"We can't tell whether acceptance changed. {levels}. The change is estimated at "
            f"{P.n('countries_more', k, 'change_pts_med', signed=True)} points, but its 90% interval, "
            f"{P.n('countries_more', k, 'change_pts_lo90', signed=True)} to "
            f"{P.n('countries_more', k, 'change_pts_hi90', signed=True)}, includes no change.")


def two_survey_section(P, c, sv, yr):
    """The trend section of a two-survey country: the two surveys and the change between them."""
    k = (c.iso3,)
    used = sv[sv.used == 1].sort_values("year")
    assert len(used) == 2 and c.program_level != "both", c.country
    a, b = used.iloc[0], used.iloc[-1]
    assert int(b.year) == c.latest_year and abs(b.accept_pct - c.latest_accept_med) < 0.051, c.country
    ka, kb = (a.survey,), (b.survey,)
    levels = (f"In the {a.program} {a.year} survey, {P.d('surveys_more', ka, 'accept_pct', 1, suffix='%')} "
              f"{P.iv('surveys_more', ka, 'accept_lo90', 'accept_hi90', 1)} of people said homosexuality can be "
              f"justified, and in the {b.program} {b.year} survey "
              f"{P.d('surveys_more', kb, 'accept_pct', 1, suffix='%')} "
              f"{P.iv('surveys_more', kb, 'accept_lo90', 'accept_hi90', 1)}")
    s = direction_sentence(P, c, levels)
    s += (" The change is measured midway between the two survey programs, as every country's trend is, so it can "
          "differ from the difference between the two surveys' own shares; see <a href='#certainty'>How sure</a>.")
    rows = [("Change, first to last survey", P.n("countries_more", k, "change_pts_med", signed=True) + " points",
             P.ivn("countries_more", k, "change_pts_lo90", "change_pts_hi90", signed=True)),
            ("Change per decade", P.n("countries_more", k, "change_per_decade_med", signed=True) + " points",
             P.ivn("countries_more", k, "change_per_decade_lo90", "change_per_decade_hi90", signed=True))]
    body = "".join(f"<tr><td>{x}</td><td>{y}</td><td>{z}</td></tr>" for x, y, z in rows)
    change = (f"<div id='change'><table><thead><tr><th>Change</th><th>Estimate</th><th>90% interval</th></tr>"
              f"</thead><tbody>{body}</tbody></table><p class='small'>Per decade is the change over the "
              f"{c.first_year}–{c.last_year} span, divided by its length in decades.</p></div>")
    legend = ("<p class='small'>Points: each survey, with its 90% interval; circles are WVS surveys, diamonds EVS. "
              "Every country's page has the same axes. The survey values are in the "
              "<a href='#surveys'>Surveys</a> table.</p>")
    gloss = ("Each survey's share accepting, with its 90% interval, and the change between them, with its 90% "
             f"interval. How: {M('more', 'the 23 more countries')}, {M('intervals', 'intervals')}.")
    return section("trend", "How many people here say homosexuality can be justified, and has that changed?",
                   gloss, points_svg(c, sv, yr) + legend + change, f"<p>{s}</p>")


def two_survey_certainty(P, c, sv):
    k = (c.iso3,)
    cty = name(c.country)
    items = [(f"The change's 90% interval allows for each survey's sampling error and for a whole survey reading "
              f"higher or lower than its year's true level, by as much as surveys typically do in the 55 countries "
              f"with long series. That is why it is wider than the two surveys' own intervals. "
              f"{M('more', 'The 23 more countries')}.", None),
             (f"Only {PROGRAM[c.program_level]} surveyed {esc(cty)}. The change is measured midway between the two "
              f"survey programs, so it rests a little on an assumption about how they compare; each survey's share "
              f"is at {PROGRAM[c.program_level]}'s own level. {M('programs', 'The two programs')}.", "offsets"),
             ("All intervals here are somewhat too narrow, because they leave out the surveys' clustering, which "
              f"the files don't record. {M('intervals', 'Intervals')}.", None)]
    if c.change_direction in ("rise", "fall"):
        bound = (P.n("countries_more", k, "change_pts_lo90") if c.change_direction == "rise"
                 else P.n("countries_more", k, "change_pts_hi90", op="abs"))
        interp = f"The {c.change_direction} is clear: the end of its interval nearest zero is {bound} points."
    elif little_change(c):
        interp = "Acceptance changed little, if at all."
    else:
        interp = "Each survey's level is known closely; whether acceptance changed between them isn't."
    lis = "".join(f"<li{' id=' + chr(39) + i + chr(39) if i else ''}>{x}</li>" for x, i in items)
    gloss = ("The 90% intervals include the uncertainty from the surveys' samples and from the method's "
             f"assumptions; the list below says what they rest on, and what they leave out. {M('intervals', 'Intervals')}.")
    return section("certainty", "How sure are those numbers?", gloss, f"<ul>{lis}</ul>", f"<p>{interp}</p>")


def latest_sentence(P, c):
    """The latest level, from countries_more (the curve's last year for the 17, the latest survey for the 6)."""
    k = (c.iso3,)
    return (f"The latest level, in {c.latest_year}, is {P.n('countries_more', k, 'latest_accept_med', suffix='%')} "
            f"{P.ivn('countries_more', k, 'latest_accept_lo90', 'latest_accept_hi90')}.")


def more_age_section(P, c, ag):
    assert len(ag) and (ag.survey == c.gap_survey).all(), f"{c.country}: age_latest_more and gap_survey disagree"
    assert (ag.respondents >= 30).all()
    k = (c.iso3,)
    yr, prog = ag.year.iloc[0], ag.program.iloc[0]
    have = set(ag.age_band)
    if pd.isna(c.gap_young_old_med):
        who = {("70+",): "people 70 and over", ("18-29",): "people 18 to 29"}.get(
            tuple(b for b in ["18-29", "70+"] if b not in have), "young or old people")
        s = f"The {prog} {yr} survey, the latest, had too few {who} to say."
    elif c.gap_young_old_lo90 > 0:
        s = (f"Yes. In the {prog} {yr} survey, 18–29-year-olds were "
             f"{P.n('countries_more', k, 'gap_young_old_med')} points "
             f"{P.ivn('countries_more', k, 'gap_young_old_lo90', 'gap_young_old_hi90')} more accepting than people "
             f"70 and over.")
    else:
        assert c.gap_young_old_hi90 >= 0, f"{c.country}: older people clearly more accepting; reword"
        s = (f"Not clearly, in the {prog} {yr} survey: the gap is "
             f"{P.n('countries_more', k, 'gap_young_old_med', signed=True)} points, with an interval from "
             f"{P.n('countries_more', k, 'gap_young_old_lo90', signed=True)} to "
             f"{P.n('countries_more', k, 'gap_young_old_hi90', signed=True)}.")
    s += (" A gap by age can come from people growing older or from younger generations differing; one survey "
          "can't tell which.")
    body = ""
    for r in ag.itertuples():
        kb = (c.iso3, r.age_band)
        body += (f"<tr><td>{r.age_band}</td><td>{P.d('age_latest_more', kb, 'accept_pct', 1)}</td><td>"
                 f"{P.iv('age_latest_more', kb, 'accept_lo90', 'accept_hi90', 1)}</td>"
                 f"<td>{P.d('age_latest_more', kb, 'respondents')}</td></tr>")
    tbl = ("<details><summary>Table: by age band</summary><table><thead><tr><th>Age</th><th>Accepting, %</th>"
           f"<th>90% interval</th><th>People</th></tr></thead><tbody>{body}</tbody></table><p class='small'>"
           "Weighted. Bands with fewer than 30 people are left out.</p></details>")
    gloss = ("From the latest survey alone: the share accepting in each age band, with 90% intervals, and the gap "
             f"between 18–29-year-olds and people 70 and over. {M('age', 'Age')}.")
    return section("age", "Are younger people more accepting than older people?", gloss, age_svg(ag) + tbl,
                   f"<p>{s}</p>")


# Per-country CSV files of the 23, with the link text the page's footer uses.
PER_COUNTRY_MORE = {"countries_more": "the summary", "trend_more": "the trend", "surveys_more": "the surveys",
                    "age_latest_more": "the age bands"}
NAV_MORE = [("trend", "Trend"), ("certainty", "How sure"), ("surveys", "Surveys"), ("age", "Age"),
            ("limits", "Limits"), ("download", "Data"), ("cite", "Cite")]


def more_country_page(P, t, c, yr, version):
    sv = t["surveys_more"][t["surveys_more"].iso3 == c.iso3].sort_values(["year", "program"])
    ag = t["age_latest_more"][t["age_latest_more"].iso3 == c.iso3]
    flags = t["survey_flags"][t["survey_flags"].iso3 == c.iso3]
    assert flags.empty, f"{c.country}: survey flags for one of the 23 need their wording"
    if c.coverage == "trend":
        tr = t["trend_more"][t["trend_more"].iso3 == c.iso3].sort_values("year")
        assert tr.year.min() == c.first_year and tr.year.max() == c.last_year == c.latest_year
        first, cert = trend_section(P, c, tr, sv, flags, yr), certainty_section(P, c, tr, sv, flags)
        surveys = surveys_section(P, c, sv, flags, tr)
    else:
        assert c.coverage == "two_survey"
        first, cert = two_survey_section(P, c, sv, yr), two_survey_certainty(P, c, sv)
        surveys = surveys_section(P, c, sv, flags, None)
    sections = [first, cert, surveys, more_age_section(P, c, ag), limits_section(P, c, sv)]
    nav = "".join(f"<a href='#{k}'>{v}</a>" for k, v in NAV_MORE)
    body = (f"<h1>{esc(c.country)}</h1>\n<p class='sub'>Acceptance of homosexuality, {c.first_year}–{c.last_year}, "
            f"from the World Values Survey and the European Values Study</p>\n{BOX}\n<nav class='toc'>{nav}</nav>\n"
            f"<p>{esc(name(c.country, start=True))} is one of the 23 more countries, which are in none of the group "
            f"figures; <a href='methods.html#more'>why</a>.</p>\n" + "\n".join(sections))
    crumbs = ("<a href='countries.html'>All countries</a> · <a href='countries.html#more'>23 more countries</a> · "
              "<a href='methods.html'>Methods</a>")
    body = re.sub(r"(>[−+]?1</data>) points", r"\1 point", body)
    links = ", ".join(f"<a href='csv/{c.iso3}_{x}.csv'>{w}</a>" for x, w in PER_COUNTRY_MORE.items()
                      if x != "trend_more" or c.coverage == "trend")
    dl = (f"<p id='download' class='small'>This country's data, as CSV: {links}. Every table whole, and what each "
          f"column means: <a href='data.html#download'>data</a>.</p>")
    return html_page(f"{c.country}: acceptance of homosexuality, {c.first_year}–{c.last_year}", crumbs, body,
                     version, pre_footer=dl, sample=SAMPLE_MORE)


# ---- index -----------------------------------------------------------------------------------------------

REGIONS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas",
           "Asia and Africa"]

REF_LINKS = ("<a href='methods.html'>How the estimates are made</a> · <a href='pooled.html'>Figures for groups and "
             "all 55</a> · <a href='data.html'>Data, comparisons and citation</a>")


def index_page(t, version):
    c = t["countries"].sort_values("country")
    assert set(c.region) == set(REGIONS)
    more = t["countries_more"].sort_values("country")
    every = pd.concat([c[["iso3", "country"]], more[["iso3", "country"]]]).sort_values("country")
    link = lambda x: f"<a href='{x.iso3}.html'>{esc(x.country)}</a>"
    letters = " · ".join(f"<a href='#{L}'>{L}</a>" for L in sorted(set(every.country.str[0])))
    alpha = "".join(f"<p id='{L}' class='byname'><strong>{L}</strong> {', '.join(link(x) for x in g.itertuples())}</p>"
                    for L, g in every.groupby(every.country.str[0]))
    reg = ""
    for r in REGIONS:
        g = c[c.region == r]
        rows = "".join(f"<tr><td>{link(x)}</td><td>{x.first_year}–{x.last_year}</td><td>{x.surveys}</td>"
                       f"<td>{x.program_level.replace('both', 'WVS and EVS')}</td></tr>" for x in g.itertuples())
        reg += (f"<h3 id='{slug(r)}'>{esc(r)} ({len(g)})</h3><p class='small'><a href='pooled.html#{gslug(r)}'>"
                f"Figures for this group</a></p><table class='byregion'><thead><tr><th>Country</th>"
                f"<th>Years</th><th>Surveys</th><th>Programs</th></tr></thead><tbody>{rows}</tbody></table>")
    rows = "".join(f"<tr><td>{link(x)}</td><td>{x.first_year}–{x.last_year}</td><td>{x.surveys}</td>"
                   f"<td>{x.program_level.replace('both', 'WVS and EVS')}</td></tr>" for x in more.itertuples())
    reg += (f"<h3 id='more'>{len(more)} more countries</h3><p class='small'>Countries the WVS and EVS surveyed at "
            f"least twice, 10 or more years apart, that don't meet the rule for the 55. They have their own pages "
            f"and are in none of the group figures (<a href='methods.html#more'>how they were chosen and "
            f"estimated</a>).</p><table class='bymore'><thead><tr><th>Country</th><th>Years</th><th>Surveys</th>"
            f"<th>Programs</th></tr></thead><tbody>{rows}</tbody></table>")
    span = f"{int(t['trend'].year.min())}–{int(t['trend'].year.max())}"
    n_all = len(every)
    body = f"""<h1>Acceptance of homosexuality in {n_all} countries, {span}</h1>
<p class="sub">Country pages from estimates v{version}, built from the World Values Survey and the European Values
Study</p>
{BOX}
<p>One page per country: how many people say homosexuality can be justified and how that changed, how sure the
numbers are, the surveys behind them, the gap between young and old, and, for the 55 countries with long series,
whether people born in the same decade changed their views. The pages of the {len(more)} more countries have the
trend, or the change between their two surveys, the surveys and the age gap. The countries are listed by name and
by group, not in any order of their values. {SAMPLE} {SAMPLE_MORE}</p>
<p>{REF_LINKS}</p>
<h2>By name</h2><p>{letters}</p>{alpha}
<h2>By group</h2><p class="small">The four groups of the 55, used for the group figures, and then the {len(more)}
more countries. Within each, alphabetical.</p>
{reg}"""
    return html_page(f"Acceptance of homosexuality in {n_all} countries: country pages", REF_LINKS, body, version)


# ---- methods ---------------------------------------------------------------------------------------------

def methods_page(P, t, version):
    cc = t["countries"]
    n_one = int((cc.programs_overlap == "one_program").sum())
    n_seq = int((cc.programs_overlap == "sequential").sum())
    seq = and_list(sorted(cc[cc.programs_overlap == "sequential"].country))
    dips = and_list(sorted(cc[cc.late_dip == 1].country))
    span = f"{int(t['trend'].year.min())}–{int(t['trend'].year.max())}"
    cal = lambda q, nd=0, op="x100", suffix="%": P.d("calibration", (q,), "value", nd, op=op, suffix=suffix)
    pt = lambda q, y, nd=2, signed=False: (P.d("period_turn", (q, y), "per_decade_med", nd, signed=signed) + " "
                                            + P.iv("period_turn", (q, y), "per_decade_lo90", "per_decade_hi90", nd,
                                                   signed=signed))
    ko = ("program_evs_minus_wvs", "all_55", "production APC fit on interview dates")
    tm = t["two_models"]
    mo = t["countries_more"].sort_values("country")
    tr17, two6 = mo[mo.coverage == "trend"], mo[mo.coverage == "two_survey"]
    seq_more = and_list(list(tr17[tr17.programs_overlap == "sequential"].country))
    assert set(two6.program_level) == {"WVS"}, "the two-survey wording assumes one program"
    more = f"""<section id="more"><h2>The {len(mo)} more countries</h2>
<p>Since estimates version 0.4, {len(mo)} countries that don't meet the rule for the 55 have pages too: those the
WVS and EVS surveyed at least twice, 10 or more years apart. They have the same kinds of numbers as the 55's pages, worked out from their own surveys:</p>
<ul><li>The {len(tr17)} with three or more surveys ({and_list(list(tr17.country))}) are each fitted alone with the
same model as the 55, at the same settings, and their trend, change and direction are worked out the same way
(<a href="#trend">the trend</a>). {seq_more} were surveyed by both programs, one after the other, so they get the
wider assumption about how the programs compare, as the {n_seq} such countries of the 55 do.</li>
<li>The {len(two6)} with two surveys ({and_list(list(two6.country))}) get the change from the first survey to the
second, with no curve. Its 90% interval allows for each survey's sampling error and for a whole survey reading higher
or lower than its year's true level, by as much as surveys typically do in the 55 countries. Like the trends, the
change is measured midway between the two programs. All {len(two6)} were surveyed only by the WVS.</li>
<li>All {len(mo)} get the gap between 18–29-year-olds and people 70 and over in their latest survey, under the same
rule as the 55 (<a href="#age">age</a>).</li></ul>
<p>The {len(mo)} are in none of the group figures, the comparisons or the results on generations, which cover the 55
only. Their numbers come only from their own surveys, plus two things taken from the 55: the typical size of a
survey's own error and the assumption about how the two programs compare. Before they were added, the method was
tested on short simulated series; the results are the rows of the calibration table whose names start with
“short_series” (<a href="data.html#download">data</a>). The rules are in the estimates'
<a href="{REPO_URL}/tree/main/estimates">README</a>.</p></section>"""
    body = f"""<h1>How the estimates are made</h1>
<p class="sub">Acceptance of homosexuality in {len(cc) + len(mo)} countries, {span} · estimates v{version}</p>
{BOX}
<p>Each method is explained once, here; the country pages link to these sections. Results that belong to no
single country are on <a href="pooled.html">figures for groups and all 55</a>; downloads, identifiers and the
comparisons with other sources on <a href="data.html">data</a>.</p>
<nav class="toc"><a href="#measure">The question</a><a href="#countries">Countries</a><a href="#trend">Trend</a>
<a href="#intervals">Intervals</a><a href="#programs">Two programs</a><a href="#sharp-turns">Sharp turns</a>
<a href="#mode">Web and mail</a><a href="#surveys">Surveys</a><a href="#flags">Survey notes</a><a href="#age">Age</a>
<a href="#who-changed">Who changed</a><a href="#generations">Following generations</a><a href="#limits">Limits</a>
<a href="#more">The {len(mo)} more countries</a></nav>
<section id="measure"><span id="what"></span><h2>The question</h2>
<p>The question is item F118 of the World Values Survey (WVS) and the European Values Study (EVS): “Please tell me
whether you think it can always be justified, never be justified, or something in between: homosexuality”, from 1
(never) to 10 (always). Accepting means answering 5 to 10, among those who answered. “Don't know” and refusals are
left out, so where many don't answer, the share among those who did rests on fewer people and may lean toward the
answer people think is expected. Each country page gives the share who didn't answer, survey by survey. Shares are
weighted with the surveys' weights.</p></section>
<section id="countries"><h2>Countries</h2>
<p>The data are the WVS Trend File 1981–2022 and the EVS Trend File 1981–2017, combined as the publishers' merge
syntax does. The 55 countries are those with enough surveys over a long enough span; they aren't a sample of the
world, and averages over them are not world figures. Where a WVS and an EVS survey of the same country and year
duplicate each other, one of them is used. The rules are in the estimates'
<a href="{REPO_URL}/tree/main/estimates">README</a>. Since version 0.4, {len(mo)} more countries have
pages of their own (<a href="#more">below</a>).</p></section>
<section id="trend"><h2>The trend</h2>
<p>Each country is fitted on its own with a Bayesian model: a smooth curve by calendar year of fieldwork through
the country's surveys, with each survey allowed an error of its own, and a term for the difference between the two
survey programs (below). The trend is the curve without the survey errors. Between surveys it is the model's smooth
path from one to the next, so years far from any survey are less certain.</p>
<p>Change per decade is the change from the first year to the last, times 10, over the span: an average, not the
pace in any one decade. A change is called a rise or a fall when its 90% interval excludes zero, and unclear
otherwise.</p>
<p class="small">Technical: a second-order random walk on the log-odds of answering 1–4, a normal shock for each
survey, and an EVS − WVS offset with prior <code>N(0.35, 0.15)</code>, or <code>N(0.35, 0.34)</code> for the
{n_seq} countries whose programs came one after the other. Each country's fit is in <code>trend_fit</code>.</p>
</section>
<section id="intervals"><span id="reading"></span><h2>Intervals</h2>
<p>Every interval is a 90% credible interval from the model: given the model and the data, the value is inside it
with 90% probability. The shaded band on a country's chart is for the smooth trend. Single surveys scatter around it
by more than the band, because each survey has errors of its own; each survey's own interval is drawn with it.</p>
<p>The intervals leave out three things. The surveys' clustering isn't recorded in the files, so every interval is
somewhat too narrow. Near a sharp turn the band is too narrow (<a href="#sharp-turns">sharp turns</a>). And the last
years of a curve rest on the latest survey, so they are less certain than the band shows until the next one.</p>
</section>
<section id="programs"><span id="offsets"></span><h2>The two survey programs</h2>
<p>EVS surveys tend to read less accepting than WVS surveys of the same country and year. The trend is drawn midway
between the two programs, so countries surveyed by different programs can be read on one scale. For all 55, the
production fit puts the EVS − WVS difference at {P.d('offsets', ko, 'estimate', 2, signed=True)} on the log-odds
scale {P.iv('offsets', ko, 'lo90', 'hi90', 2, signed=True)}; the other estimates, by method, are on
<a href="pooled.html#offsets">the pooled page</a>, and each country's own in its <code>offsets</code> file.</p>
<ul><li>For the {n_one} countries only one program surveyed, the midway level rests on an assumption about that
difference, and the band includes its uncertainty. A dashed line shows the level the program's own surveys read.
The change rests on the assumption much less.</li>
<li>For the {n_seq} countries whose two programs' surveys came one after the other ({seq}), a change across the
switch can't be told apart from the difference between the programs, so part of the change rests on the assumption.
The fit uses a wide assumption, and the band carries it.</li></ul>
<p>To move a value p (in percent) on the midway trend to one program's level, with o the EVS − WVS offset:</p>
<p class="formula"><code>WVS level = logistic(logit(p) − o/2)    EVS level = logistic(logit(p) + o/2)</code></p>
<p>For example, with o = {P.d('offsets', ko, 'estimate', 2, signed=True)}, a midway 50% is
{P.d('offsets', ko, 'estimate', 1, op='wvs50', suffix='%')} at the WVS level and
{P.d('offsets', ko, 'estimate', 1, op='evs50', suffix='%')} at the EVS level.</p></section>
<section id="sharp-turns"><h2>Sharp turns and late dips</h2>
<p>A smooth curve rounds off a sharp turn, so its band is too narrow there: in a simulated country with a sharp turn
and 10 surveys, the band held the true curve in {cal('sharp_turn_band_coverage')} of years, not 90%. A grey strip on
the chart marks the years where the curve's slope changes sharply.</p>
<p>The curves of {dips} end on a single latest survey that reads lower than the ones before it. Until the next survey,
their last few years are less certain than the band shows.</p></section>
<section id="mode"><h2>Web and mail surveys</h2>
<p>Some recent surveys were answered by web or mail rather than in an interview. The curves aren't adjusted for this.
A survey is “mostly” web or mail where that was its most common mode, and “partly” where 20% or more answered that way
but it wasn't the most common. Within the same surveys, answering by web or mail read slightly more accepting, by an
amount not clearly different from zero; the estimates are on <a href="pooled.html#offsets">the pooled page</a>.</p>
</section>
<section id="surveys"><h2>The survey table</h2>
<p>Each survey's row gives its weighted share accepting among those who answered, at its own program's level, with a
90% interval (Wilson's, on the Kish effective sample size), the number who answered, and the share who said “don't
know” or didn't answer. Surveys are left out where the question wasn't asked, or was asked or coded on fewer than
ten points.</p></section>
<section id="flags"><h2>Survey notes</h2>
<p>A note comes from one of two places. Documented notes come from the publishers' documentation, the dataset
repositories' notes, or this project's issue log, each with its source in <code>survey_flags.csv</code>. Model notes
mark a survey that reads well off its country's curve: the probability that its own error is more than twice the
typical size is at least 90%. That gap is judged relative to the level, on the log-odds scale, so a few points near
0% or 100% count for more than the same points near 50%. The United States' WVS 1999 survey read
{P.d('surveys', ('WVS:8401999',), 'accept_pct', 1, suffix='%')} against a trend of
{P.n('trend', ('USA', 1999), 'accept_med', suffix='%')} and has no note; China's WVS 2001 survey read
{P.d('surveys', ('WVS:1562001',), 'accept_pct', 1, suffix='%')} against
{P.n('trend', ('CHN', 2001), 'accept_surveyed_med', suffix='%')} at the WVS level, a smaller gap in points, and has
one. A model note doesn't make a survey wrong. Notes that bear on a survey's level (a model
note, a set of questions that reads low, answers bunched at the two ends) are ringed on the chart; the curve leans
partly toward such a survey, so nearby years carry part of its difference.</p></section>
<section id="age"><h2>Age</h2>
<p>The age gap is the share accepting at 18–29 minus the share at 70 and over, in the country's latest survey, with a
90% interval (Newcombe's, on the effective sample sizes). It isn't given where either band has fewer than 30 people.
Each country page also counts the surveys in which older people were less accepting, from each survey's own age
gradient (<code>survey_details.csv</code>: a weighted straight-line fit within the survey over ages 18–79). Across all
of a country's surveys together, the age gradient (in <code>countries.csv</code>) is the change in the log-odds of
accepting per decade of age, from the project's model of all 55 countries; it is negative in every country, so older
people were less accepting everywhere. A gap by age can come from growing older or from belonging to a different
generation; one survey can't tell which.</p></section>
<section id="who-changed"><h2>Who changed</h2>
<p>The change in a group of countries splits into change within generations (people changing their minds, or any
change that comes with age) and change from younger generations replacing older ones. How the age gap divides between
growing older and belonging to a different generation can't be told from the surveys. f is the part of it that is
growing older, assumed the same in every country. At f = 0, people's views don't change as they age, and the whole
gap is generation; at f = 1, the whole gap is aging, and replacement explains almost none of the change. Because no
check can pin f down, the split is always shown over the whole range, from 0 to 1.</p>
<p>The split is estimated for the four groups of countries and for all 55, each country weighted equally, not for
single countries: in tests on simulated data, the model didn't recover it country by country. Shares are of the
change in the log-odds of accepting. The figures are on <a href="pooled.html#who-changed">the pooled page</a>.</p>
<p>The model of all 55 countries has a common curve over time, the part of the change shared by every country in a
year (period or survey-wide). It rose {pt('slope', 1990)} on the log-odds scale per decade over 1990–98, then
{pt('slope', 1998)} over 1998–2007 and {pt('slope', 2007)} over 2007–18. Its largest change of slope, at 1999, is
{pt('largest_bend', 1999, signed=True)}: change in the 1990s was about twice as fast as after. No single country
resolves this turn alone. Its curve for the generations born after 1990 also bends, and the bend goes away when
“don't know” is counted as accepting.</p></section>
<section id="generations"><h2>Following generations</h2>
<p>A country's “same decade” chart follows people born in the same decade, the 1920s to the 1980s, from survey to
survey: the share accepting among them, read off the model of all 55 countries in every year between the decade's
first and last survey. A decade is shown in a year only if all ten of its birth years are aged 18 to 85; the cap keeps
the effect of mortality small. A line needs at least two surveys with 30 or more people born in the decade, at least 8
years apart. People move in and out of a country, so a decade's members aren't the same people from survey to
survey. The levels are midway between the two programs, like the trend's. In the 11 countries whose surveys switched
to web or mail for good, the lines include that switch.</p>
<p>A country's change within generations is the mean, over its decades, of each line's change per decade from its
first survey to its last. It doesn't depend on f: it is the f = 0 “people changing their minds” part, in points. The
decades in a country share one path over time, so their similar shapes come from the model, not from separate
evidence for each generation. For the {n_seq} countries whose programs came one after the other, the lines cross the
switch, which the model can't yet tell apart from change within generations, so no change is stated.</p>
<p>How well it works, from tests on simulated data with known truths (one seed per scenario, so these are rough):
the country's 90% interval covered the truth in {cal('within_cohort_country_coverage_min')} to
{cal('within_cohort_country_coverage_max')} of countries, so the intervals may be slightly narrow; differences between
countries are overstated by about a sixth to a fifth (a calibration slope of
{cal('within_cohort_country_slope_min', 2, '', '')} to {cal('within_cohort_country_slope_max', 2, '', '')}); the
direction was wrong in at most {cal('within_cohort_country_wrong_sign_max', 1)} of countries; where no country
changed, a rise or fall was stated in {cal('within_cohort_country_false_claim_s2', 1)} of them; and the group means
covered the truth in {cal('within_cohort_group_coverage')} of cases, so they are well calibrated. The simulated truths
are smooth and share the model's structure, so real data may do worse.</p>
<p>The trend comes from each country's own fit; the lines from a model of all 55. The two can differ near a single
survey. Each country page says so where they differ most: the latest survey of the countries whose curves end on a
dip, and the surveys where the lines' level falls outside the trend's band, {len(tm)} surveys in all, listed in
<code>two_models.csv</code>.</p></section>
<section id="limits"><span id="risks"></span><h2>Limits and risks</h2><ul>
<li>It is one survey item. It is not a measure of safety, of legal rights or of how LGBTI people are treated.</li>
<li>In countries where homosexuality is criminalized or dangerous, fear and refusal may bias the answers, and “don't
know” is more common.</li>
<li>The 55 countries are those the WVS and EVS surveyed often enough. They aren't a sample of the world, and the
averages over the 55 are not world figures.</li>
<li>Saying homosexuality is “justifiable” isn't the same as supporting rights.</li>
<li>Intervals are model-based and leave out the surveys' clustering, so they are too narrow. Near a sharp turn, a
smooth curve's band is too narrow.</li>
<li>Who changed depends on an assumption the data can't check (f). It is always given over the whole range.</li>
</ul></section>
{more}
<section id="drift"><h2>Replacement-only change</h2><p>Moved to <a href="pooled.html#drift">the pooled page</a>.</p>
</section>
<section id="download"><h2>Download</h2><p>Moved to <a href="data.html#download">data</a>.</p></section>"""
    return html_page(f"How the estimates are made: acceptance of homosexuality in {len(cc) + len(mo)} countries",
                     "<a href='countries.html'>All countries</a> · " + REF_LINKS, body, version)


# ---- pooled ----------------------------------------------------------------------------------------------

def pooled_page(P, t, version):
    cc = t["countries"]
    wc = t["who_changed"]
    span = f"{int(t['trend'].year.min())}–{int(t['trend'].year.max())}"
    groups = ""
    for r in REGIONS + ["equal_country_mean_55"]:
        is55 = r == "equal_country_mean_55"
        k = (r,)
        title = "All 55 countries" if is55 else r
        n = P.d("within_cohort", k, "n_countries")
        where = f"these {n} countries"
        wcs = (f"On average across {where}, people born in the same decade became "
               f"{P.d('within_cohort', k, 'change_per_decade_pts_med', 1)} points a decade "
               f"{P.iv('within_cohort', k, 'change_per_decade_pts_lo90', 'change_per_decade_pts_hi90', 1)} more "
               f"accepting between surveys.")
        wo = (f"Some of this is the switch to web or mail surveys in the countries that made it, since answering by "
              f"web or mail reads a little more accepting. With the model's estimate of that effect taken out: "
              f"{P.d('within_cohort', k, 'change_per_decade_pts_excl_mode_med', 1)} "
              f"{P.iv('within_cohort', k, 'change_per_decade_pts_excl_mode_lo90', 'change_per_decade_pts_excl_mode_hi90', 1)}.")
        rows = "".join(f"<tr><td>{F_WORDS[f]} (f = {f:g})</td><td>{share_cell(P, (r, f, 'model', 'dated'))}</td>"
                       + ("" if is55 else f"<td>{share_cell(P, ('equal_country_mean_55', f, 'model', 'dated'))}</td>")
                       + "</tr>" for f in F_SHOWN)
        dkint = "clustered" if is55 else "model"
        ka, kb = (r, 0.0, dkint, "survey_year"), (r, 0.0, dkint, "survey_year_dk")
        dk_word = "lowered" if P.val("who_changed", kb, "cohort_share_med") < P.val("who_changed", ka,
                                                                                      "cohort_share_med") else "raised"
        dk_shift = P.diff("who_changed", ka, "cohort_share_med", "who_changed", kb, "cohort_share_med", op="absx100")
        members = cc[cc.region == r] if not is55 else cc
        if not members.latest_selfadm.any():
            wo = ""
        sq = members[members.programs_overlap == "sequential"].sort_values("country")
        if len(sq):
            wo += (f" The mean includes {and_list([esc(name(x)) for x in sq.country])}, whose own pages state no "
                   f"change: their surveys switched from one program to the other, and the model can't yet tell "
                   f"that switch apart from change within generations. Their lines enter the mean as they are.")
        names = ", ".join(f"<a href='{x.iso3}.html'>{esc(x.country)}</a>" for x in members.sort_values("country")
                          .itertuples())
        groups += f"""<section id="{gslug(r)}"><h2>{esc(title)}</h2>
<h3>Did people born in the same decade become more accepting over the years?</h3>
<p class="gloss">Each country's lines by decade of birth, averaged over its decades, then over the countries, each
weighted equally. It doesn't depend on the assumption about aging below. <a href="methods.html#generations">Following
generations</a>.</p>
<p>{wcs} {wo}</p>
<h3>How much of the change came from generations replacing each other, and how much from everyone changing?</h3>
<p class="gloss">The split rests on an assumption the surveys can't check: how much of the age gap comes from growing
older (f). So it is shown over the whole range. <a href="methods.html#who-changed">Who changed</a>.</p>
<p>On average across {where}, {who_sentence(P, r, 'here')[0].lower()}{who_sentence(P, r, 'here')[1:]}</p>
{sweep_svg(wc, r)}
<table><thead><tr><th>How much of the age gap comes from growing older</th><th>Share of the change from generations
replacing each other: {esc(title)}</th>{'' if is55 else '<th>All 55</th>'}</tr></thead><tbody>{rows}</tbody></table>
<h3>What this doesn't tell you</h3>
<p>The split depends on f, which no check can pin down. It also depends on how “don't know” is counted: in an
earlier pair of fits, which date each survey by its year rather than by each interview's date, counting “don't know”
as accepting {dk_word} the share at f = 0 by about {dk_shift} points. Those fits' own shares are in the
<a href="#dk-f0">table of those fits</a>. These are averages over the {'55' if is55 else 'group’s'}
countries, each weighted equally, and aren't any one country's figures. {SAMPLE}</p>
<p class="small">Countries: {names}.</p></section>
"""
    who_rows = ""
    for f in F_SHOWN:
        who_rows += (f"<tr><td>{f:g}</td>" + "".join(f"<td>{share_cell(P, (r, f, 'model', 'dated'))}</td>"
                                                     for r in REGIONS)
                     + f"<td>{share_cell(P, ('equal_country_mean_55', f, 'model', 'dated'))}</td>"
                     + f"<td>{share_cell(P, ('equal_country_mean_55', f, 'clustered', 'dated'))}</td></tr>")
    ns = "".join(f"<th>{esc(r)} ({P.d('who_changed', (r, 0.0, 'model', 'dated'), 'n_countries')})</th>"
                 for r in REGIONS)
    dk_rows = "".join(f"<tr><td>{f:g}</td><td>{share_cell(P, ('equal_country_mean_55', f, 'clustered', 'survey_year'))}"
                      f"</td><td>{share_cell(P, ('equal_country_mean_55', f, 'clustered', 'survey_year_dk'))}</td></tr>"
                      for f in F_SHOWN)
    dk_groups = "".join(f"<tr><td>{esc(g)}</td><td>{share_cell(P, (g, 0.0, 'model', 'survey_year'))}</td>"
                        f"<td>{share_cell(P, (g, 0.0, 'model', 'survey_year_dk'))}</td></tr>" for g in REGIONS)
    dk_groups += (f"<tr><td>All 55 (clustered over countries)</td>"
                  f"<td>{share_cell(P, ('equal_country_mean_55', 0.0, 'clustered', 'survey_year'))}</td>"
                  f"<td>{share_cell(P, ('equal_country_mean_55', 0.0, 'clustered', 'survey_year_dk'))}</td></tr>")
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
    off_rows = ""
    off = P.idx["offsets"]
    for r in off[off.scope == "all_55"].itertuples():
        k = (r.offset, r.scope, r.method)
        nm = {"mode_selfadm": "web or mail − interviewer", "program_evs_minus_wvs": "EVS − WVS",
              "program_sigma_h": "EVS − WVS, spread between countries"}[r.offset]
        off_rows += (f"<tr><td>{nm}</td><td>{esc(r.method)}</td><td>"
                     f"{P.d('offsets', k, 'estimate', 2, signed=r.offset != 'program_sigma_h')} "
                     f"{P.iv('offsets', k, 'lo90', 'hi90', 2, signed=r.offset != 'program_sigma_h')}</td><td>"
                     f"{P.text('offsets', k, 'note') if isinstance(r.note, str) else ''}</td></tr>")
    gnav = "".join(f"<a href='#{gslug(r)}'>{esc(r)}</a>" for r in REGIONS)
    body = f"""<h1>Figures for groups and all 55</h1>
<p class="sub">Acceptance of homosexuality in {len(cc)} countries, {span} · estimates v{version}</p>
{BOX}
<p>Results that belong to no single country: for each of the four groups of countries and for all 55, each
country weighted equally. The groups are listed in a fixed order, and their countries alphabetically. How each figure
is made is on the <a href="methods.html">methods page</a>.</p>
<nav class="toc">{gnav}<a href="#all-55">All 55</a><a href="#who-changed">Who changed, all groups</a>
<a href="#drift">Replacement-only change</a><a href="#offsets">The two programs and web or mail</a></nav>
{groups}
<section id="who-changed"><h2>Who changed, all groups</h2>
<p>Share of the change from generations replacing each other, with 90% intervals, by f, the part of the age gap that
comes from growing older (<a href="methods.html#who-changed">who changed</a>). From the model of all 55 countries on
interview dates.</p>
<table><thead><tr><th>f</th>{ns}<th>All 55 (model)</th><th>All 55 (clustered over countries)</th></tr></thead>
<tbody>{who_rows}</tbody></table>
<p>Counting “don't know” as accepting changes the split. These two columns come from the fits on survey years, the
only ones with that sensitivity:</p>
<table><thead><tr><th>f</th><th>All 55, among those who answered</th><th>All 55, “don't know” counted as
accepting</th></tr></thead><tbody>{dk_rows}</tbody></table>
<p id="dk-f0">The same earlier fits, by group, at f = 0 (people's views don't change as they age). These are not the
main figures above, which come from the fit on interview dates:</p>
<table><thead><tr><th>Group</th><th>Among those who answered</th><th>“Don't know” counted as accepting</th></tr></thead>
<tbody>{dk_groups}</tbody></table></section>
<section id="drift"><h2>Replacement-only change</h2>
<p>A counterfactual, not a forecast and not a bound: how much acceptance would change over the next 10, 20 and 30
years if no generation changed its views, no new generational change arrived, and the population aged as the UN's
World Population Prospects 2024 projects. It leaves out change within generations, which was most of past change.
It is the average of the {P.d('drift', k0, 'n_countries')} countries whose latest survey is
{P.d('drift', k0, 'base_year_min')} or later, each weighted equally; their average level at their latest survey is
{P.d('drift', k0, 'base_level', suffix='%')}. It is not published for single countries or groups, because checks on
simulated data found the model doesn't recover it there.</p>
<p>Two versions are shown side by side, and neither is the headline. The second holds the generations born after
1985 at 1985's terms, because a check on simulated data found the model overstates them.</p>
<table><thead><tr><th>f</th><th>Years ahead</th><th>Change in points, main</th><th>Change in points, generations
after 1985 held at 1985</th></tr></thead><tbody>{drift_rows}</tbody></table>
<p>With “don't know” counted as accepting, 20 years ahead:</p>
<table><thead><tr><th>f</th><th>Change in points</th></tr></thead><tbody>{dkb}</tbody></table>
<p class="small">90% intervals. Population data: United Nations, Department of Economic and Social Affairs,
Population Division (2024). World Population Prospects 2024, Online Edition. CC BY 3.0 IGO.</p></section>
<section id="offsets"><h2>The two programs and web or mail, all 55</h2>
<p>On the log-odds scale; positive means the first reads more accepting. Explained at
<a href="methods.html#programs">the two survey programs</a> and <a href="methods.html#mode">web and mail</a>.</p>
<table><thead><tr><th>Difference</th><th>Method</th><th>Estimate [90%]</th><th>Note</th></tr></thead>
<tbody>{off_rows}</tbody></table></section>"""
    return html_page("Figures for groups and all 55: acceptance of homosexuality", "<a href='countries.html'>All 55 "
                     "countries</a> · " + REF_LINKS, body, version)


# ---- data ------------------------------------------------------------------------------------------------

def data_page(P, t, version):
    cc = t["countries"]
    g = t["gai_comparison"].set_index("iso3")
    tables = sorted(p.stem for p in TAB.glob("*.csv"))
    dl = "".join(f"<li><a href='csv/{x}.csv'><code>{x}.csv</code></a></li>" for x in tables)
    keys = ""
    for r in REGIONS:
        for x in cc[cc.region == r].sort_values("country").itertuples():
            keys += (f"<tr><td><a href='{x.iso3}.html'>{esc(x.country)}</a></td><td>{x.iso3}</td>"
                     f"<td>{esc(x.owid_entity)}</td><td>{esc(g.loc[x.iso3, 'gai_country'])}</td><td>{esc(r)}</td></tr>")
    mo = t["countries_more"].sort_values("country")
    keys_more = "".join(f"<tr><td><a href='{x.iso3}.html'>{esc(x.country)}</a></td><td>{x.iso3}</td>"
                        f"<td>{esc(x.owid_entity)}</td></tr>" for x in mo.itertuples())
    per = ", ".join(f"<code>{x}</code>" for x in PER_COUNTRY)
    per_more = ", ".join(f"<code>{x}</code>" for x in PER_COUNTRY_MORE)
    extra = ("<p class='small'>Our World in Data's values in the OWID comparison: Our World in Data, CC BY 4.0. "
             "Population data in the replacement-only change: United Nations, Department of Economic and Social "
             "Affairs, Population Division (2024). World Population Prospects 2024, Online Edition. CC BY 3.0 IGO. "
             "Get the survey files themselves from the publishers, GESIS (EVS) and the WVS Association.</p>\n")
    body = f"""<h1>Data, comparisons and citation</h1>
<p class="sub">Acceptance of homosexuality in {len(cc) + len(mo)} countries · estimates v{version}</p>
{BOX}
<nav class="toc"><a href="#download">Download</a><a href="#keys">Country identifiers</a><a href="#owid">Our World in
Data</a><a href="#gai">Global Acceptance Index</a><a href="#versions">Versions</a><a href="#cite">Cite</a></nav>
<section id="download"><h2>Download</h2>
<p>Every table, whole, as CSV, under CC BY 4.0 with the credit and citations below. Columns are defined in the
<a href="codebook.yaml">codebook</a>; the licence is in <a href="LICENSE">LICENSE</a> and the notice in
<a href="NOTICE">NOTICE</a>. No values from the Global Acceptance Index are included.</p>
<ul>{dl}</ul>
<p>Each country's rows of the per-country tables are in <code>csv/ISO3_table.csv</code>, for example
<a href="csv/USA_trend.csv"><code>csv/USA_trend.csv</code></a>, for the tables {per}. For the {len(mo)} more countries, whose rows are in the tables ending in
<code>_more</code>, the same holds for {per_more}. Each country page links its own.</p></section>
<section id="keys"><h2>Country identifiers</h2>
<p>The name used here, the ISO 3166 alpha-3 code that names the files, Our World in Data's entity name, the name in the
Global Acceptance Index's Table A.2, and the group. No values. By group, in a fixed order, and alphabetically within
each.</p>
<table><thead><tr><th>Country</th><th>ISO3</th><th>OWID entity</th><th>Global Acceptance Index name</th>
<th>Group</th></tr></thead><tbody>{keys}</tbody></table>
<p>The {len(mo)} more countries, alphabetically. They are in no group, and the Global Acceptance Index comparison
covers the 55 only.</p>
<table class='keys-more'><thead><tr><th>Country</th><th>ISO3</th><th>OWID entity</th></tr></thead>
<tbody>{keys_more}</tbody></table></section>
<section id="owid"><h2>Our figures and Our World in Data's</h2>
<p>OWID publishes the share answering 1–4 out of everyone asked, so “don't know” and no answer are in the
denominator, for each wave of surveys, at the wave's last year, pooling a WVS and an EVS survey in the same wave. The
pages compare ours with 100 minus OWID's share (<code>owid_complement_pct</code>), which counts people who didn't answer
as not rejecting, so it reads higher than a share among those who answered. <code>owid_years.csv</code> takes
each of its values for the 55 countries and steps from OWID's figure to ours:</p>
<ol><li>“Don't know”: the raw share among those who answered, from the same surveys (<code>raw_corrected_pct</code>;
the difference is largest where many don't answer);</li>
<li>the correction of Sweden 1996's reversed coding (<code>raw_published_pct</code> against
<code>raw_corrected_pct</code>);</li>
<li>smoothing: our curve at each survey's fieldwork year and program (<code>trend_surveyed_pct</code>);</li>
<li>the two programs: the midway level (<code>trend_pct_med</code>).</li></ol>
<p><code>owid_ready.csv</code> gives our trend in OWID's layout, for its grapher. The medians of each step are in the
estimates' <a href="{REPO_URL}/tree/main/estimates">README</a>.</p></section>
<section id="gai"><h2>The Global Acceptance Index</h2>
<p>The Williams Institute's 2021 report gives 2017–2020 averages for 175 countries in its Table A.2. The report has no
licence, so <code>gai_comparison.csv</code> copies none of its values. It gives our trend averaged over the years of
2017–2020 inside each country's span, with the report's country name for joining. The two measure different things:
the index is a score pooled across surveys and questions. How closely they agree is in the estimates'
<a href="{REPO_URL}/tree/main/estimates">README</a>.</p></section>
<section id="versions"><h2>Versions</h2>
<p>These pages are built from estimates version {version}. What changed in each version is in the
<a href="{REPO_URL}/blob/main/estimates/CHANGELOG.md">changelog</a>.</p></section>"""
    return html_page(f"Data, comparisons and citation: acceptance of homosexuality in {len(cc) + len(mo)} countries",
                     "<a href='countries.html'>All countries</a> · " + REF_LINKS, body, version, footer_extra=extra)


# ---- files -----------------------------------------------------------------------------------------------

def write_csvs(out, t):
    """Whole tables copied byte for byte; per-country rows filtered from the source text, so values are exact."""
    d = out / "csv"
    d.mkdir(parents=True, exist_ok=True)
    for p in sorted(TAB.glob("*.csv")):
        shutil.copyfile(p, d / p.name)
    for nm in PER_COUNTRY:
        with open(TAB / f"{nm}.csv", newline="") as fh:
            rows = list(csv.reader(fh))
        head, body = rows[0], rows[1:]
        col = head.index("scope") if nm in ("offsets", "within_cohort") else head.index("iso3")
        for iso in t["countries"].iso3:
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(head)
            w.writerows(r for r in body if r[col] == iso)
            (d / f"{iso}_{nm}.csv").write_text(buf.getvalue())
    for nm in PER_COUNTRY_MORE:
        with open(TAB / f"{nm}.csv", newline="") as fh:
            rows = list(csv.reader(fh))
        head, body = rows[0], rows[1:]
        col = head.index("iso3")
        for iso in t["countries_more"].iso3:
            mine = [r for r in body if r[col] == iso]
            if not mine:
                continue            # trend_more has rows for the 17 only
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(head)
            w.writerows(mine)
            (d / f"{iso}_{nm}.csv").write_text(buf.getvalue())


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
    assert not set(t["countries_more"].iso3) & set(t["countries"].iso3)
    assert t["trend_more"].year.min() >= yr[0] and t["trend_more"].year.max() < yr[1], "the 23 must fit the 55's axes"
    for c in t["countries_more"].sort_values("iso3").itertuples():
        (out / f"{c.iso3}.html").write_text(more_country_page(P, t, c, yr, version))
    (out / "countries.html").write_text(index_page(t, version))
    (out / "methods.html").write_text(methods_page(P, t, version))
    (out / "pooled.html").write_text(pooled_page(P, t, version))
    (out / "data.html").write_text(data_page(P, t, version))
    for f in ("LICENSE", "NOTICE", "codebook.yaml"):
        shutil.copyfile(EST / f, out / f)
    write_csvs(out, t)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "site"))
    out = build(Path(ap.parse_args().out))
    print("wrote", out, len(list(out.glob("*.html"))), "pages")
