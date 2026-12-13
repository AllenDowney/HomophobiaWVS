"""Mock-ups of the one-page-per-country site (planning/country_pages.md), generated from estimates/ alone.

    python scripts/mock_country_pages.py [Country ...]      (no argument: the four mock countries and the index)

Writes static HTML to review/country_pages_mock/: one page per country and an index. The pages are mock-ups for
review, not the site; the site's generator is planned in planning/country_pages.md, section 3.

Reads only estimates/ (tables/*.csv, VERSION), with commented workarounds for what estimates/ lacks:
- the survey list: rebuilt from owid_years.csv (the surveys OWID pools in each wave cell, with their fieldwork
  years) minus the surveys survey_flags.csv marks unused, and checked against trend.csv and countries.csv;
- the region of each country: post 1's four groups, rebuilt from planning/coverage_countries.csv by the rule in
  ivs/drift.py (region4), because countries.csv has no region column; checked against who_changed.n_countries;
- a few numbers that are in estimates/README.md but in no table (CONSTANTS).
Each is reported to the coordinator; delete the workaround when estimates/ gains what it stands in for.

Charts are inline SVG with <title> tooltips (hover), drawn with the dataviz reference palette: series slot 1 for
the trend, slots 1 and 2 for WVS and EVS, with shape as a second encoding. Every chart has a table with it.
"""
import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EST = ROOT / "estimates"
TAB = EST / "tables"
OUT = ROOT / "review" / "country_pages_mock"
MOCK = ["United Kingdom", "China", "Albania", "Slovakia"]
F_SHOWN = [0, 0.25, 0.5, 0.75, 1]
REGIONS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas",
           "Asia and Africa"]

VERSION = (EST / "VERSION").read_text().strip()

# WORKAROUND (reported to the coordinator): numbers stated in estimates/README.md but in no table. Tied to the
# version, so a new estimates version stops here until they are checked or published in a machine-readable file.
CONSTANTS = {"0.1.0": {"turn_coverage": 71,           # README "Sharp turns": synthetic band coverage, whole series
                       "dk_share_f0": (51, 44)}}      # README "Who changed": f = 0 share, valid vs DK as accepting,
                                                      # the second from the earlier fit on survey years
assert VERSION in CONSTANTS, f"check the README constants for estimates {VERSION}"
K = CONSTANTS[VERSION]


def esc(s):
    return html.escape(str(s))


def slug(country):
    return country.replace(" ", "_")


def minus(s):
    return str(s).replace("-", "−")


def signed(x, nd=0):
    return minus(f"{x:+.{nd}f}")


def iv(lo, hi, fmt="{:.0f}"):
    return minus(f"[{fmt.format(lo)}, {fmt.format(hi)}]")


def pct(x):
    return f"{x:.0f}%"


# ---- load ------------------------------------------------------------------------------------------------

def load():
    t = {name: pd.read_csv(TAB / f"{name}.csv") for name in
         ["countries", "trend", "age_latest", "who_changed", "drift", "offsets", "survey_flags", "owid_years",
          "gai_comparison"]}
    t["countries"]["region"] = regions(t)
    t["surveys"] = survey_list(t)
    t["countries"]["no_overlap"] = t["countries"].iso3.map(no_overlap(t["surveys"])).fillna(False)
    return t


def regions(t):
    # WORKAROUND (reported to the coordinator): countries.csv has no region column, though who_changed.csv has
    # regional rows. This copies ivs/drift.py's region4() rule and its inputs: post 1's four groups, from the OWID
    # region in planning/coverage_countries.csv and the post-communist list in ivs/models/cells.py (China
    # excepted). Delete when estimates/ publishes the region.
    post_communist = {"Albania", "Armenia", "Belarus", "Bosnia and Herzegovina", "Bulgaria", "Czechia",
                      "Estonia", "Georgia", "Hungary", "Latvia", "Lithuania", "North Macedonia", "Poland",
                      "Romania", "Russia", "Serbia", "Slovakia", "Slovenia", "Ukraine"}
    cc = pd.read_csv(ROOT / "planning" / "coverage_countries.csv").set_index("country")["region"]

    def r4(c):
        if c in post_communist:
            return REGIONS[1]
        if cc[c] in ("Europe", "Oceania"):
            return REGIONS[0]
        if cc[c] in ("North America", "South America"):
            return REGIONS[2]
        return REGIONS[3]
    reg = pd.Series([r4(c) for c in t["countries"].country])
    n = t["who_changed"].query("level == 'region'").groupby("scope").n_countries.first()
    assert reg.value_counts().sort_index().equals(n.sort_index().rename("count").rename_axis(None)), \
        "region membership disagrees with who_changed.n_countries"
    return reg.to_numpy()


def survey_list(t):
    # WORKAROUND (reported to the coordinator): estimates/ has no table of surveys. owid_years.csv lists the surveys
    # pooled in each OWID wave cell with their fieldwork years; drop the ones survey_flags.csv marks unused (the
    # odd-scale surveys), then check years against trend.csv and program counts against countries.csv. Delete
    # when estimates/ publishes surveys.csv, and check per survey then.
    rows = []
    for r in t["owid_years"].itertuples():
        if pd.isna(r.surveys):
            continue
        for s, y in zip(r.surveys.split(), str(r.fieldwork_years).split()):
            rows.append({"iso3": r.iso3, "country": r.country, "survey": s, "program": s.split(":")[0],
                         "year": int(y)})
    s = pd.DataFrame(rows).drop_duplicates("survey")
    unused = set(t["survey_flags"].query("used == 0").survey)
    s["used"] = ~s.survey.isin(unused)
    s["selfadm"] = s.survey.isin(set(t["survey_flags"].query("flag == 'self_administered'").survey))
    used = s[s.used].groupby(["iso3", "year"]).size()
    tr = t["trend"].set_index(["iso3", "year"]).surveys_in_year
    assert used.sort_index().equals(tr[tr > 0].sort_index().rename(None)), "survey years disagree with trend.csv"
    n = s[s.used].groupby(["iso3", "program"]).size().unstack(fill_value=0)
    c = t["countries"].set_index("iso3")
    assert (n.WVS == c.surveys_wvs).all() and (n.EVS == c.surveys_evs).all(), "program counts disagree"
    return s.sort_values(["iso3", "year", "program"]).reset_index(drop=True)


def no_overlap(sv):
    """Countries surveyed by both programs whose WVS and EVS years never interleave and are never within a year
    of each other: the program offset, and so the program-neutral level, rests mostly on its prior."""
    out = {}
    for iso, g in sv[sv.used].groupby("iso3"):
        w, e = g[g.program == "WVS"].year, g[g.program == "EVS"].year
        if len(w) and len(e):
            apart = w.max() < e.min() or e.max() < w.min()
            close = min(abs(a - b) for a in w for b in e) <= 1
            out[iso] = apart and not close
    return out


def runs(years):
    years = np.asarray(sorted(years))
    return [(r[0], r[-1]) for r in np.split(years, np.where(np.diff(years) != 1)[0] + 1)] if len(years) else []


# ---- flags in plain language -----------------------------------------------------------------------------

def flag_text(r):
    """Plain wording for a page. The full description and its source stay in survey_flags.csv."""
    if r.flag == "survey_shock":
        side = "more" if r.eps_hier_med > 0 else "less"
        return (f"Model flag: reads {side} accepting than the curve through the country's other surveys. That "
                f"doesn't make it wrong.")
    return {"reversed_coding": "The published file has this question's scale reversed. Corrected here, and "
                               "reported to the publisher.",
            "battery_reads_low": "The whole set of “justifiable” questions in this survey reads far less "
                                 "accepting than the country's other surveys around then; the cause is unknown. "
                                 "Kept.",
            "date_conflict": "The dates recorded for this survey are inconsistent in the data file. This affects "
                             "at most where it sits in time.",
            "self_administered": "20% or more answered by web or mail. Not adjusted for mode.",
            "odd_scale": "The question was asked or coded on fewer than ten points, so the survey is left out.",
            }[r.flag]


# ---- charts ----------------------------------------------------------------------------------------------

W, H = 720, 400
ML, MR, MT, MB = 48, 40, 34, 84


def axis_years(t):
    y0, y1 = int(t["trend"].year.min()), int(t["trend"].year.max())
    return y0, y1 + 1


def trend_svg(c, tr, sv, flags, yr):
    Y0, Y1 = yr
    xs = lambda year: ML + (year - Y0) / (Y1 - Y0) * (W - ML - MR)
    ys = lambda v: MT + (100 - v) / 100 * (H - MT - MB)
    yrs = tr.year.to_numpy()
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="trend-title trend-desc" class="chart">',
           f'<title id="trend-title">{esc(c.country)}: percent accepting by year, with 90% band</title>',
           f'<desc id="trend-desc">Program-neutral trend from {c.first_year} to {c.last_year}, with survey '
           f'markers below the axis. The table after the chart gives the values at the survey years.</desc>']
    for v in range(0, 101, 20):
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ML - 6}" y="{ys(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    for y in range(5 * (Y0 // 5 + 1), Y1 + 1, 5):
        out.append(f'<text x="{xs(y):.1f}" y="{ys(0) + 16:.1f}" class="tick" text-anchor="middle">{y}</text>')
    # near_turn runs: a strip above the plot, one per run
    for a, b in runs(tr[tr.near_turn == 1].year):
        x0, x1 = xs(a - 0.5), xs(b + 0.5)
        out.append(f'<g class="hit"><title>{a}–{b}: the curve turns sharply here, so its band is too narrow'
                   f'</title><rect x="{x0:.1f}" y="{MT - 14}" width="{x1 - x0:.1f}" height="6" rx="2" '
                   f'class="turn"/></g>')
    if tr.near_turn.eq(1).any():
        out.append(f'<text x="{ML}" y="{MT - 20}" class="note">grey strip: sharp turn, band too narrow</text>')
    top = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_hi90))
    bot = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs[::-1], tr.accept_lo90.to_numpy()[::-1]))
    out.append(f'<polygon points="{top} {bot}" class="band"/>')
    last = tr.iloc[-1]
    if c.program_level != "both":
        pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_surveyed_med))
        out.append(f'<polyline points="{pts}" class="surveyed"/>')
        dy = -8 if last.accept_surveyed_med >= last.accept_med else 14
        out.append(f'<text x="{xs(last.year):.1f}" y="{ys(last.accept_surveyed_med) + dy:.1f}" class="note" '
                   f'text-anchor="end">at {c.program_level} level</text>')
    pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_med))
    out.append(f'<polyline points="{pts}" class="line"/>')
    # surveys: a rug below the year labels; color and shape by program; same-year pairs side by side
    ringed = set(flags[flags.flag.isin(["survey_shock", "battery_reads_low"])].survey)
    yrug = ys(0) + 34
    for (year, _), g in sv.groupby(["year", "iso3"]):
        for k, s in enumerate(g.itertuples()):
            x = xs(s.year) + (k - (len(g) - 1) / 2) * 11
            lab = f"{s.program} {s.year}" + (" (self-administered)" if s.selfadm else "")
            f = flags[flags.survey == s.survey]
            if len(f):
                lab += ": " + " ".join(flag_text(r) for r in f.itertuples() if r.flag != "self_administered")
            out.append(marker(s.program, x, yrug, s.selfadm, not s.used, lab))
            if s.survey in ringed:
                out.append(f'<circle cx="{x:.1f}" cy="{yrug:.1f}" r="9" class="ring"/>')
    # legend with the real glyphs
    ly = H - 14
    out.append(f'<text x="{ML}" y="{ly + 4}" class="note">Surveys:</text>')
    lx = ML + 58
    for prog, hol, exc, text, wdt in [("WVS", False, False, "WVS", 54), ("EVS", False, False, "EVS", 54),
                                       ("WVS", True, False, "self-administered", 122),
                                       ("WVS", False, True, "left out", 66)]:
        out.append(marker(prog, lx, ly, hol, exc, text))
        out.append(f'<text x="{lx + 10}" y="{ly + 4}" class="note">{text}</text>')
        lx += wdt
    out.append(f'<circle cx="{lx}" cy="{ly}" r="9" class="ring"/><text x="{lx + 14}" y="{ly + 4}" class="note">'
               f'flagged for its level</text>')
    # hover targets, one per year
    step = xs(Y0 + 1) - xs(Y0)
    for r in tr.itertuples():
        out.append(f'<rect x="{xs(r.year) - step / 2:.1f}" y="{MT}" width="{step:.1f}" height="{H - MT - MB}" '
                   f'class="hover"><title>{r.year}: {r.accept_med:.0f}% accepting {iv(r.accept_lo90, r.accept_hi90)}'
                   f'; {r.nearest_survey_years} years to the nearest survey</title></rect>')
    out.append(f'<text x="{xs(last.year) + 6:.1f}" y="{ys(last.accept_med) + 4:.1f}" class="label">'
               f'{last.accept_med:.0f}%</text>')
    out.append("</svg>")
    return "\n".join(out)


def marker(program, x, y, hollow, excluded, label):
    col = f"var(--{program.lower()})"
    if excluded:
        shape = (f'<path d="M{x - 4:.1f},{y - 4:.1f} L{x + 4:.1f},{y + 4:.1f} M{x - 4:.1f},{y + 4:.1f} '
                 f'L{x + 4:.1f},{y - 4:.1f}" stroke="{col}" stroke-width="2"/>')
    elif program == "WVS":
        shape = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{"var(--surface-1)" if hollow else col}" '
                 f'stroke="{col}" stroke-width="2"/>')
    else:
        shape = (f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" fill="{"var(--surface-1)" if hollow else col}" '
                 f'stroke="{col}" stroke-width="2" transform="rotate(45 {x:.1f} {y:.1f})"/>')
    return f'<g class="hit"><title>{esc(label)}</title>{shape}</g>'


def age_svg(c, ag):
    bands = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    w, h, ml, mr, mt, mb = 720, 230, 64, 16, 12, 34
    bx = lambda i: ml + (i + 0.5) / len(bands) * (w - ml - mr)
    by = lambda v: mt + (100 - v) / 100 * (h - mt - mb)
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="age-title age-desc" class="chart">',
           '<title id="age-title">Percent accepting by age band in the latest survey</title>',
           '<desc id="age-desc">One dot per age band with its 90% interval; the table after the chart gives the '
           'values.</desc>']
    for v in range(0, 101, 25):
        out.append(f'<line x1="{ml}" x2="{w - mr}" y1="{by(v):.1f}" y2="{by(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ml - 6}" y="{by(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    a = ag.set_index("age_band")
    for i, b in enumerate(bands):
        out.append(f'<text x="{bx(i):.1f}" y="{h - 12}" class="tick" text-anchor="middle">{b}</text>')
        if b not in a.index:
            out.append(f'<text x="{bx(i):.1f}" y="{by(50):.1f}" class="note" text-anchor="middle">'
                       f'fewer than 30 people</text>')
            continue
        r = a.loc[b]
        out.append(f'<g class="hit"><title>{b}: {r.accept_pct:.0f}% {iv(r.accept_lo90, r.accept_hi90)}, '
                   f'{r.respondents} respondents</title>'
                   f'<circle cx="{bx(i):.1f}" cy="{by(r.accept_pct):.1f}" r="3.5" class="dot"/>'
                   f'<line x1="{bx(i):.1f}" x2="{bx(i):.1f}" y1="{by(r.accept_lo90):.1f}" '
                   f'y2="{by(r.accept_hi90):.1f}" class="whisker"/>'
                   f'<line x1="{bx(i) - 5:.1f}" x2="{bx(i) + 5:.1f}" y1="{by(r.accept_lo90):.1f}" '
                   f'y2="{by(r.accept_lo90):.1f}" class="whisker"/>'
                   f'<line x1="{bx(i) - 5:.1f}" x2="{bx(i) + 5:.1f}" y1="{by(r.accept_hi90):.1f}" '
                   f'y2="{by(r.accept_hi90):.1f}" class="whisker"/></g>')
    out.append("</svg>")
    return "\n".join(out)


# ---- page sections ---------------------------------------------------------------------------------------

def summary(c, tr):
    first, last = tr.iloc[0], tr.iloc[-1]
    progs = {"both": f"{c.surveys_wvs} WVS and {c.surveys_evs} EVS", "WVS": "all WVS", "EVS": "all EVS"}
    s = (f"<p>The estimates for {esc(c.country)} use {c.surveys} surveys from {c.first_year} to {c.last_year} "
         f"({progs[c.program_level]}). The estimated share who say homosexuality can be justified went from "
         f"{pct(first.accept_med)} {iv(first.accept_lo90, first.accept_hi90)} in {first.year} to "
         f"{pct(last.accept_med)} {iv(last.accept_lo90, last.accept_hi90)} in {last.year}")
    if c.program_level != "both":
        s += (f"; at the level the {c.program_level} surveys read, from {pct(first.accept_surveyed_med)} to "
              f"{pct(last.accept_surveyed_med)}")
    s += ". "
    if c.change_direction in ("rise", "fall"):
        s += (f"That is a {c.change_direction} of {abs(c.change_pts_med):.0f} points "
              f"{iv(c.change_pts_lo90, c.change_pts_hi90)}, about {abs(c.change_per_decade_med):.0f} per decade")
        s += (", though how much rests on an assumption about the two programs (see below)." if c.no_overlap
              else ".")
    else:
        s += (f"The change is unclear: its 90% interval, {signed(c.change_pts_lo90)} to "
              f"{signed(c.change_pts_hi90)} points, includes zero.")
    return s + "</p>"


def read_notes(c, tr, flags, off):
    """The caveats that apply to this country's curve, from countries.csv, trend.csv and survey_flags.csv."""
    n = []
    if c.program_level != "both":
        n.append(f"Only the {c.program_level} surveyed {esc(c.country)}. The solid line is the program-neutral "
                 f"level, midway between the two programs, so it rests on an assumed program offset; its band "
                 f"includes that uncertainty. The dashed line is the level the {c.program_level} surveys "
                 f"themselves read, which is the one to compare with the survey figures.")
    if c.no_overlap:
        w = sorted(tr.year[(tr.surveys_in_year > 0)])
        n.append(f"Its WVS and EVS surveys never overlap in time, so any change between the two sets of years "
                 f"coincides with the switch of program. The program offset can't be told apart from that "
                 f"change, so it rests mostly on its prior, and so do the change and the program-neutral level. "
                 + (esc(c.notes) if isinstance(c.notes, str) and "switch" in c.notes else ""))
    tr_runs = runs(tr[tr.near_turn == 1].year)
    if tr_runs:
        span = c.last_year - c.first_year
        covered = sum(b - a + 1 for a, b in tr_runs)
        where = " and ".join(f"{a}–{b}" for a, b in tr_runs)
        if covered >= 0.75 * (span + 1):
            n.append(f"The curve changes pace sharply over most of its span ({where}). A smooth curve rounds off "
                     f"such changes, so the band is too narrow over those years.")
        else:
            n.append(f"The curve turns sharply in {where}. A smooth curve rounds off such turns, so the band is "
                     f"too narrow there.")
        n[-1] += (f" In a synthetic test with a sharp turn, the band covered the true curve in "
                  f"{K['turn_coverage']}% of years rather than 90%.")
    if c.late_dip == 1:
        n.append("The end of the curve rests on a single latest survey that dips. Until the next survey, "
                 "the last few years are less certain than the band shows.")
    if c.latest_selfadm == 1:
        m = off[(off.offset == "mode_selfadm") & off.method.str.contains("fixed effect, adjusted")].iloc[0]
        n.append(f"The latest survey was self-administered (20% or more by web or mail). The curve is not "
                 f"adjusted for mode. Within the same surveys, answering by web or mail read "
                 f"{signed(m.estimate, 2)} log-odds {iv(m.lo90, m.hi90, '{:+.2f}')} more accepting, not clearly "
                 f"different from zero.")
    for r in flags[flags.flag_kind == "model"].itertuples():
        side = "more" if r.eps_hier_med > 0 else "less"
        n.append(f"The {r.program} {r.year} survey reads {side} accepting than the curve through the others "
                 f"(a model flag). The curve leans partly toward it, so nearby years carry part of that error.")
    if isinstance(c.notes, str) and "excluded" in c.notes:
        n.append(esc(c.notes))
    if not n:
        return "<p>No caveats beyond those on every page.</p>"
    return "<ul>" + "".join(f"<li>{x}</li>" for x in n) + "</ul>"


def trend_table(c, tr, sv):
    yrs = sorted(set(sv[sv.used].year) | {tr.year.min(), tr.year.max()})
    rows = tr[tr.year.isin(yrs)]
    own = c.program_level != "both"
    head = f"<th>At the {c.program_level} level, %</th>" if own else ""
    body = "".join(f"<tr><td>{r.year}</td><td>{r.accept_med:.1f}</td><td>{r.accept_lo90:.1f}–{r.accept_hi90:.1f}"
                   f"</td>{f'<td>{r.accept_surveyed_med:.1f}</td>' if own else ''}"
                   f"<td>{'yes' if r.near_turn == 1 else ''}</td></tr>" for r in rows.itertuples())
    return ("<details><summary>Table: the trend at the survey years</summary><table><thead><tr><th>Year</th>"
            f"<th>Accepting, %</th><th>90% interval</th>{head}<th>Sharp turn</th>"
            f"</tr></thead><tbody>{body}</tbody></table><p class='small'>Every year is in the "
            "<a href='#download'>trend table</a>.</p></details>")


def change_section(c):
    rows = [("Change, first to last survey year", f"{signed(c.change_pts_med)} points",
             iv(c.change_pts_lo90, c.change_pts_hi90)),
            ("Change per decade", f"{signed(c.change_per_decade_med, 1)} points",
             iv(c.change_per_decade_lo90, c.change_per_decade_hi90, "{:.1f}"))]
    if c.program_level != "both":
        rows.append((f"Change per decade at the {c.program_level} level",
                     f"{signed(c.change_per_decade_surveyed_med, 1)} points",
                     iv(c.change_per_decade_surveyed_lo90, c.change_per_decade_surveyed_hi90, "{:.1f}")))
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    note = (" Its WVS and EVS surveys never overlap, so this change rests partly on the assumed program offset."
            if c.no_overlap else "")
    return (f"<table><thead><tr><th></th><th>Estimate</th><th>90% interval</th></tr></thead><tbody>{body}"
            f"</tbody></table><p class='small'>Per decade is the total change times 10 over the span "
            f"({c.last_year - c.first_year} years): an average, not the pace in any one decade.{note}</p>")


def age_section(c, ag):
    assert len(ag) and (ag.survey == c.gap_survey).all(), f"{c.country}: age_latest and gap_survey disagree"
    yr, prog = ag.year.iloc[0], ag.program.iloc[0]
    missing = [b for b in ["18-29", "70+"] if b not in set(ag.age_band)]
    if pd.isna(c.gap_young_old_med):
        which = " and ".join(missing) if missing else "one of the two bands"
        gap = (f"<p>The gap between the youngest and oldest bands isn't given: in the {prog} {yr} survey "
               f"{esc(c.gap_note)} (the {which} band), and bands that small aren't published.</p>")
    elif c.gap_young_old_lo90 > 0:
        gap = (f"<p>In the {prog} {yr} survey, 18–29-year-olds were {c.gap_young_old_med:.0f} points "
               f"{iv(c.gap_young_old_lo90, c.gap_young_old_hi90)} more accepting than people 70 and over.</p>")
    else:
        gap = (f"<p>In the {prog} {yr} survey, the difference between 18–29-year-olds and people 70 and over "
               f"was {signed(c.gap_young_old_med)} points, with a 90% interval from "
               f"{signed(c.gap_young_old_lo90)} to {signed(c.gap_young_old_hi90)}: no clear gap.</p>")
    grad = (f"<p>Across all of {esc(c.country)}'s surveys, older people were less accepting: in the project's "
            f"age-period-cohort model, each decade of age lowers the log-odds of accepting by "
            f"{abs(c.age_gradient_med):.2f} {iv(-c.age_gradient_hi90, -c.age_gradient_lo90, '{:.2f}')}. The data "
            f"can't tell how much of that is growing older and how much is belonging to a different "
            f"generation.</p>")
    body = "".join(f"<tr><td>{r.age_band}</td><td>{r.accept_pct:.1f}</td><td>{r.accept_lo90:.1f}–"
                   f"{r.accept_hi90:.1f}</td><td>{r.respondents}</td></tr>" for r in ag.itertuples())
    tbl = ("<details><summary>Table: by age band</summary><table><thead><tr><th>Age</th><th>Accepting, %</th>"
           "<th>90% interval</th><th>Respondents</th></tr></thead>"
           f"<tbody>{body}</tbody></table><p class='small'>Weighted; Wilson intervals on the effective sample "
           "size. Bands with fewer than 30 respondents are left out.</p></details>")
    return gap + age_svg(c, ag) + tbl + grad


def surveys_section(sv, flags):
    rows = []
    for s in sv.itertuples():
        f = flags[(flags.survey == s.survey) & (flags.flag != "self_administered")]
        notes = [flag_text(r) for r in f.itertuples()]
        mode = "web or mail (20% or more)" if s.selfadm else "not flagged"
        rows.append(f"<tr><td>{s.year}</td><td>{s.program}</td><td><code>{s.survey}</code></td><td>{mode}</td>"
                    f"<td>{'yes' if s.used else 'no'}</td><td>{'<br>'.join(notes)}</td></tr>")
    return ("<table><thead><tr><th>Year</th><th>Program</th><th>Survey</th><th>Self-administered</th>"
            f"<th>Used</th><th>Notes</th></tr></thead><tbody>{''.join(rows)}</tbody></table>"
            "<p class='small'>Notes come from the publishers' documentation or this project's issue log, except "
            "model flags, which mark a survey that reads off its country's curve. The full wording and the "
            "source of each are in the <a href='#download'>survey flags table</a>.</p>")


def who_changed_section(c, wc):
    # Driven by countries.who_changed_level, so country rows slot in when the support checks pass.
    level = c.who_changed_level
    scope = c.iso3 if level == "country" else c.region
    rows = wc[(wc.scope == scope) & (wc.interval == "model")].set_index("f")
    pooled = wc[(wc.scope == "equal_country_mean_55") & (wc.interval == "model")].set_index("f")
    head = ""
    if level == "region":
        head = (f"<p class='callout'>Not estimated for {esc(c.country)}: in synthetic tests, the model didn't "
                f"recover this split country by country. The figures below are not {esc(c.country)}'s. They "
                f"are the average of the {rows.n_countries.iloc[0]} countries in its group, "
                f"<a href='index.html#{slug(c.region)}'>{esc(c.region)}</a>, and of all 55, each country "
                f"weighted equally.</p>")

    def cell(r):
        return (f"{100 * r.cohort_share_med:.0f}% {iv(100 * r.cohort_share_lo90, 100 * r.cohort_share_hi90)}"
                if r.share_published else "not shown")
    body = "".join(f"<tr><td>{f:g}</td><td>{cell(rows.loc[f])}</td><td>{cell(pooled.loc[f])}</td></tr>"
                   for f in F_SHOWN)
    a, b = K["dk_share_f0"]
    return (head +
            "<p>Opinion can change because people change their minds, or because older, less accepting "
            "generations are replaced by younger ones. How the change divides depends on something the data "
            "can't settle: f, the part of the age gap that comes from people growing older rather than from "
            "belonging to a different generation. f is assumed to be the same in every country. The table "
            "gives the split at five values of f, from 0 (the age gap is all generation) to 1 (all aging).</p>"
            f"<table><thead><tr><th>f</th><th>Share of the change from generations replacing each other: "
            f"{esc(scope)}</th><th>All 55</th></tr></thead><tbody>{body}</tbody></table>"
            "<p class='small'>Shares of the change in the log-odds of accepting, not in percentage points. 90% "
            f"model intervals. Counting \"don't know\" as accepting moves the 55-country share at f = 0 from "
            f"{a}% to about {b}% (from an earlier fit). Source: the <a href='#download'>who-changed table</a>."
            "</p>")


def offsets_section(c, off):
    o = off[(off.offset == "program_evs_minus_wvs") & (off.scope == c.iso3)]

    def used(m):
        if m.startswith("prior"):
            return " (used for the trend above)"
        if m.startswith("per-country"):
            return (" (used for the trend above; close to its prior, as the programs never overlap)"
                    if c.no_overlap else " (used for the trend above)")
        return ""
    body = "".join(f"<tr><td>{esc(r.method)}{used(r.method)}</td><td>{signed(r.estimate, 2)} "
                   f"{iv(r.lo90, r.hi90, '{:+.2f}')}</td></tr>" for r in o.itertuples())
    allc = off[(off.offset.isin(["program_evs_minus_wvs", "program_sigma_h"])) & (off.scope == "all_55")]
    lab = lambda r: ("spread between countries (SD), hierarchical time fit" if r.offset == "program_sigma_h"
                     else esc(r.method))
    body2 = "".join(f"<tr><td>{lab(r)}</td><td>{signed(r.estimate, 2) if r.offset != 'program_sigma_h' else f'{r.estimate:.2f}'} "
                    f"{iv(r.lo90, r.hi90, '{:+.2f}' if r.offset != 'program_sigma_h' else '{:.2f}')}</td></tr>"
                    for r in allc.itertuples())
    u = o[o.method.str.startswith(("per-country", "prior"))].iloc[0]
    p = 50.0
    lo = lambda x: np.log(x / (100 - x))
    ex = lambda x: 100 / (1 + np.exp(-x))
    return ("<p>EVS surveys tend to read less accepting than WVS surveys of the same country and year. The "
            "trend above is drawn midway between the two programs. To move a value p (in percent) to one "
            "program's level, with o the offset marked “used” below:</p>"
            "<p class='formula'>WVS level = logistic(logit(p) − o/2) &nbsp;&nbsp; EVS level = "
            "logistic(logit(p) + o/2)</p>"
            f"<p>For example, with o = {signed(u.estimate, 2)}, a program-neutral {p:.0f}% is "
            f"{ex(lo(p) - u.estimate / 2):.1f}% at the WVS level and {ex(lo(p) + u.estimate / 2):.1f}% at the EVS "
            f"level.</p>"
            f"<table><thead><tr><th>EVS − WVS offset, {esc(c.country)}</th><th>log-odds, 90% interval</th></tr>"
            f"</thead><tbody>{body}</tbody></table>"
            f"<table><thead><tr><th>EVS − WVS offset, all 55</th><th>log-odds, 90% interval</th></tr>"
            f"</thead><tbody>{body2}</tbody></table>")


def comparisons_section(c, ow, gai):
    def dk(r):
        d = 100 * (1 - r.owid_reject_pct / (100 - r.raw_published_pct))
        return f"{max(d, 0):.0f}"
    body = "".join(f"<tr><td>{r.year}</td><td>{esc(r.surveys)}</td><td>{r.owid_complement_pct:.1f}</td>"
                   f"<td>{dk(r)}</td><td>{r.raw_corrected_pct:.1f}</td><td>{r.trend_surveyed_pct:.1f}</td>"
                   f"<td>{r.trend_pct_med:.1f}</td></tr>" for r in ow.itertuples())
    g = gai.iloc[0]
    gtxt = (f"<p>For the Williams Institute's Global Acceptance Index (2021 report, Table A.2, 2017–2020 "
            f"averages, where the country is “{esc(g.gai_country)}”): our trend averaged over the "
            f"{g.years_in_period} years of 2017–2020 inside {esc(c.country)}'s span is "
            f"{g.accept_period_mean_med:.0f}% {iv(g.accept_period_mean_lo90, g.accept_period_mean_hi90)}. The "
            f"index is a different measure, a score pooled across surveys and questions, and none of its values "
            f"are copied here.</p>"
            if g.years_in_period > 0 else
            "<p>No year of 2017–2020 falls inside this country's span, so there is no comparison with the "
            "Global Acceptance Index's Table A.2.</p>")
    return ("<p>Our World in Data publishes the raw share for each wave of surveys, at the wave's last year, "
            "with \"don't know\" and no answer counted in the denominator. The table steps from OWID's figure "
            "to ours: leaving out those who didn't answer, smoothing, and moving to the program-neutral level.</p>"
            "<table><thead><tr><th>OWID year</th><th>Surveys</th><th>OWID: 100 − share answering 1–4</th>"
            "<th>Don't know or no answer, % (approx.)</th><th>Raw, among those who answered</th>"
            "<th>Our trend at the surveys' program</th><th>Our trend, program-neutral</th></tr></thead>"
            f"<tbody>{body}</tbody></table><p class='small'>The don't-know share is worked out from the two raw "
            "figures, 1 − OWID's share answering 1–4 / (100 − our raw share), so it is approximate; where it is "
            "high, the raw shares are less certain than their intervals show. Source: the "
            "<a href='#download'>OWID comparison table</a>, which also separates the Sweden 1996 correction. "
            "OWID values: Our World in Data, CC BY 4.0.</p>" + gtxt)


def standing_box():
    return ("<aside class='callout'><p><strong>What this measures.</strong> One survey question: whether "
            "homosexuality “can always be justified, never be justified, or something in between”, on a scale "
            "of 1 to 10. Accepting means answering 5–10, among people who answered. It is not a measure of "
            "safety, of legal rights or of how LGBTI people are treated, and calling something justifiable "
            "isn't the same as supporting rights. Where homosexuality is criminalized or dangerous, fear may "
            "lead people to give the expected answer or not to answer at all.</p></aside>")


def download(c):
    tabs = ["trend", "countries", "age_latest", "survey_flags", "offsets", "owid_years", "gai_comparison"]
    links = ", ".join(f"<a href='csv/{c.iso3}_{x}.csv'><code>{x}</code></a>" for x in tabs)
    return (f"<p>This country's rows of each table: {links}. The pooled tables, who-changed and drift, and the "
            "codebook are on the methods page. (Links are placeholders in the mock-up.)</p>")


def cite_footer():
    return f"""<footer>
<h2 id="cite">Cite and reuse</h2>
<p>These estimates are under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
(<a href="LICENSE">licence</a>, <a href="NOTICE">notice</a>). Credit “Allen Downey, Acceptance of homosexuality
in 55 countries: estimates v{VERSION}, from the WVS and EVS trend files”, and cite the two survey files. The survey
data are not here and may not be redistributed: they are under the IVS Conditions of Use (non-profit use, no
redistribution of the data files, a citation wherever results are published). Get them from the publishers.</p>
<ul class="refs">
<li>Downey, Allen. 2026. Acceptance of homosexuality in 55 countries, 1981–2023: estimates from the WVS and
EVS trend files. Version {VERSION}.</li>
<li>EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0,
<a href="https://doi.org/10.4232/1.14021">doi:10.4232/1.14021</a>.</li>
<li>Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris,
E. Ponarin &amp; B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set.
Madrid, Spain &amp; Vienna, Austria: JD Systems Institute &amp; WVSA Secretariat. Version 4.0.0,
<a href="https://doi.org/10.14281/18241.27">doi:10.14281/18241.27</a>. (The file released as v4.1.)</li>
</ul>
<p class="small">Methods, the full tables and the codebook: the <a href="methods.html">methods page</a>. The 55
countries are those the WVS and EVS surveyed often enough over a long enough span; they aren't a sample of the
world. Intervals are 90% and model-based. They ignore the surveys' clustering, so they are too narrow by the
design effect, which the files don't allow us to compute.</p>
</footer>"""


CSS = """
:root,.viz-root{color-scheme:light;--surface-1:#ffffff;--surface-2:#f6f6f6;--text-primary:#191919;
--text-secondary:#666666;--grid:#e4e4e4;--series-1:#257de0;--wvs:#257de0;--evs:#f47230;--turn:#999999;
--band-opacity:.18}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])),
:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-1:#191919;--surface-2:#262626;
--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333333;--series-1:#338ced;--wvs:#338ced;--evs:#e76624;
--turn:#777777;--band-opacity:.32}}
body{margin:0;font:16px/1.5 system-ui,sans-serif;background:var(--surface-1);color:var(--text-primary)}
.viz-root{background:var(--surface-1);color:var(--text-primary);max-width:780px;margin:0 auto;padding:16px 24px 48px}
a{color:var(--series-1)} h1{margin-bottom:0} .sub{color:var(--text-secondary);margin-top:4px}
.callout{background:var(--surface-2);border-left:3px solid var(--text-secondary);padding:4px 14px;margin:16px 0}
.mockbanner{background:#fff3cd;color:#5c4400;padding:6px 12px;font-size:14px}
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
nav.toc{font-size:14px} nav.toc a{margin-right:10px}
footer{margin-top:32px;border-top:1px solid var(--grid)} .refs li{font-size:14px;margin-bottom:6px}
"""


def page(t, country, yr):
    c = t["countries"].set_index("country").loc[country].copy()
    c["country"] = country
    tr = t["trend"][t["trend"].country == country].sort_values("year")
    sv = t["surveys"][t["surveys"].country == country]
    flags = t["survey_flags"][t["survey_flags"].country == country]
    ag = t["age_latest"][t["age_latest"].country == country]
    ow = t["owid_years"][t["owid_years"].country == country]
    gai = t["gai_comparison"][t["gai_comparison"].country == country]
    sections = [
        ("trend", "Trend", summary(c, tr) + trend_svg(c, tr, sv, flags, yr) +
         "<p class='small'>Solid line: the estimated percent accepting, program-neutral. Shaded: the 90% "
         "interval for that smooth trend. Single surveys scatter around it by more than the band, because each "
         "survey has errors of its own."
         + (f" Dashed: the same trend at the {c.program_level} level." if c.program_level != "both" else "")
         + " Hover for values. Every country's page has the same axes.</p>" + trend_table(c, tr, sv) +
         "<h3>Reading this curve</h3>" + read_notes(c, tr, flags, t["offsets"])),
        ("change", "Change", change_section(c)),
        ("age", "Age in the latest survey", age_section(c, ag)),
        ("surveys", "Surveys", surveys_section(sv, flags)),
        ("who-changed", "Who changed", who_changed_section(c, t["who_changed"])),
        ("offsets", "Program offset", offsets_section(c, t["offsets"])),
        ("compare", "Comparisons", comparisons_section(c, ow, gai)),
        ("download", "Download", download(c)),
    ]
    nav = "".join(f"<a href='#{k}'>{v}</a>" for k, v, _ in sections) + "<a href='#cite'>Cite</a>"
    body = "".join(f"<section id='{k}'><h2>{v}</h2>{s}</section>" for k, v, s in sections)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(country)}: acceptance of homosexuality, {c.first_year}–{c.last_year}</title><style>{CSS}</style></head>
<body><div class="mockbanner">Mock-up for review (planning/country_pages.md). Not published.</div>
<main class="viz-root">
<p class="small"><a href="index.html">All 55 countries</a> · <a href="index.html#{slug(c.region)}">{esc(c.region)}</a></p>
<h1>{esc(country)}</h1>
<p class="sub">Acceptance of homosexuality, {c.first_year}–{c.last_year}, from the World Values Survey and the
European Values Study · estimates v{VERSION} · ISO3 {c.iso3}, OWID entity “{esc(c.owid_entity)}”</p>
{standing_box()}
<nav class="toc">{nav}</nav>
{body}
{cite_footer()}
</main></body></html>"""


def index(t):
    c = t["countries"].sort_values("country")
    link = lambda x: f"<a href='{slug(x)}.html'>{esc(x)}</a>" if x in MOCK else esc(x)
    letters = " · ".join(f"<a href='#{L}'>{L}</a>" for L in sorted(set(c.country.str[0])))
    alpha = "".join(f"<p id='{L}'><strong>{L}</strong> {', '.join(link(x) for x in g.country)}</p>"
                    for L, g in c.groupby(c.country.str[0]))
    reg = ""
    for r in REGIONS:
        g = c[c.region == r]
        rows = "".join(f"<tr><td>{link(x.country)}</td><td>{x.first_year}–{x.last_year}</td><td>{x.surveys}</td>"
                       f"<td>{x.program_level.replace('both', 'WVS and EVS')}</td></tr>" for x in g.itertuples())
        reg += (f"<h3 id='{slug(r)}'>{esc(r)} ({len(g)})</h3><table><thead><tr><th>Country</th><th>Years</th>"
                f"<th>Surveys</th><th>Programs</th></tr></thead><tbody>{rows}</tbody></table>")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Acceptance of homosexuality in 55 countries: country pages</title><style>{CSS}</style></head>
<body><div class="mockbanner">Mock-up for review (planning/country_pages.md). Only the linked pages exist.</div>
<main class="viz-root">
<h1>Acceptance of homosexuality in 55 countries, 1981–2023</h1>
<p class="sub">Country pages from estimates v{VERSION}, built from the World Values Survey and the European
Values Study</p>
{standing_box()}
<p>One page per country: its trend with uncertainty, how much it changed, the age gap in its latest survey,
and the surveys behind it with what is known about them. The countries are listed by name and by group, not in
any order of their values. The 55 are the countries the WVS and EVS surveyed often enough; they aren't a sample
of the world. How the estimates are made, and the tables to download: the <a href="methods.html">methods
page</a>.</p>
<h2>By name</h2><p>{letters}</p>{alpha}
<h2>By group</h2><p class="small">The four groups used for the group-level figures on each page. Within each,
alphabetical.</p>
{reg}
{cite_footer()}
</main></body></html>"""


def main(countries):
    t = load()
    yr = axis_years(t)
    OUT.mkdir(parents=True, exist_ok=True)
    for country in countries:
        (OUT / f"{slug(country)}.html").write_text(page(t, country, yr))
        print("wrote", OUT / f"{slug(country)}.html")
    (OUT / "index.html").write_text(index(t))
    print("wrote", OUT / "index.html")


if __name__ == "__main__":
    main(sys.argv[1:] or MOCK)
