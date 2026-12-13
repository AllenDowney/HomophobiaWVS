"""Mock-ups of the one-page-per-country site (planning/country_pages.md), generated from estimates/ alone.

    python scripts/mock_country_pages.py [Country ...]      (no argument: the three mock countries and the index)

Writes static HTML to review/country_pages_mock/: one page per country and an index. The pages are mock-ups for
review, not the site; the site's generator is planned in planning/country_pages.md, section 3.

Reads only estimates/ (tables/*.csv, VERSION), with two commented workarounds for what estimates/ lacks:
- the survey list: rebuilt from owid_years.csv (the surveys OWID pools in each wave cell, with their fieldwork
  years) minus the surveys survey_flags.csv marks unused, and checked against trend.csv's surveys_in_year;
- the region of each country: post 1's four groups, rebuilt from planning/coverage_countries.csv by the rule in
  ivs/drift.py (region4), because countries.csv has no region column.
Both are reported to the coordinator; when estimates/ gains a surveys table and a region column, delete them.

Charts are inline SVG with <title> tooltips (hover), drawn with the dataviz reference palette: series slot 1 for
the trend, slots 1 and 2 for WVS and EVS, with shape as a second encoding. Every chart has a table beside it.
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
MOCK = ["United Kingdom", "China", "Albania"]
Y0, Y1 = 1981, 2023
F_SHOWN = [0, 0.25, 0.5, 0.75, 1]

VERSION = (EST / "VERSION").read_text().strip()


def esc(s):
    return html.escape(str(s))


def slug(country):
    return country.replace(" ", "_")


# ---- load ------------------------------------------------------------------------------------------------

def load():
    t = {name: pd.read_csv(TAB / f"{name}.csv") for name in
         ["countries", "trend", "age_latest", "who_changed", "drift", "offsets", "survey_flags", "owid_years",
          "gai_comparison"]}
    t["countries"]["region"] = regions(t["countries"])
    t["surveys"] = survey_list(t)
    return t


def regions(countries):
    # WORKAROUND (reported to the coordinator, 2026-12-13): countries.csv has no region column, though
    # who_changed.csv has regional rows. This copies ivs/drift.py's region4() rule and its inputs: post 1's
    # four groups, from the OWID region in planning/coverage_countries.csv and the post-communist list in
    # ivs/models/cells.py. Delete when estimates/ publishes the region.
    post_communist = {"Albania", "Armenia", "Belarus", "Bosnia and Herzegovina", "Bulgaria", "Czechia",
                      "Estonia", "Georgia", "Hungary", "Latvia", "Lithuania", "North Macedonia", "Poland",
                      "Romania", "Russia", "Serbia", "Slovakia", "Slovenia", "Ukraine"}
    cc = pd.read_csv(ROOT / "planning" / "coverage_countries.csv").set_index("country")["region"]

    def r4(c):
        if c in post_communist:
            return "Post-communist Europe and the Caucasus"
        if cc[c] in ("Europe", "Oceania"):
            return "Western Europe and Oceania"
        if cc[c] in ("North America", "South America"):
            return "The Americas"
        return "Asia and Africa"
    return [r4(c) for c in countries.country]


def survey_list(t):
    # WORKAROUND (reported to the coordinator, 2026-12-13): estimates/ has no table of surveys. owid_years.csv
    # lists the surveys pooled in each OWID wave cell with their fieldwork years; drop the ones survey_flags.csv
    # marks unused (the odd-scale surveys), then check the years against trend.csv's surveys_in_year.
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
    selfadm = set(t["survey_flags"].query("flag == 'self_administered'").survey)
    s["selfadm"] = s.survey.isin(selfadm)
    used = s[s.used].groupby(["iso3", "year"]).size()
    tr = t["trend"].set_index(["iso3", "year"]).surveys_in_year
    tr = tr[tr > 0]
    assert used.sort_index().equals(tr.sort_index().rename(None)), "survey list disagrees with trend.csv"
    return s.sort_values(["iso3", "year", "program"]).reset_index(drop=True)


# ---- formatting ------------------------------------------------------------------------------------------

def pct(x):
    return f"{x:.0f}%"


def iv(lo, hi, fmt="{:.0f}"):
    return f"[{fmt.format(lo)}, {fmt.format(hi)}]"


def signed(x, nd=0):
    return f"{x:+.{nd}f}".replace("-", "−")


# ---- charts ----------------------------------------------------------------------------------------------

W, H = 720, 380
ML, MR, MT, MB = 48, 16, 34, 64


def xs(year):
    return ML + (year - Y0) / (Y1 - Y0) * (W - ML - MR)


def ys(v):
    return MT + (100 - v) / 100 * (H - MT - MB)


def marker(program, x, y, hollow, label):
    fill = "none" if hollow else f"var(--{program.lower()})"
    stroke = f"var(--{program.lower()})"
    if program == "WVS":
        shape = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    else:
        shape = (f'<rect x="{x - 4.5:.1f}" y="{y - 4.5:.1f}" width="9" height="9" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="2" transform="rotate(45 {x:.1f} {y:.1f})"/>')
    return f'<g class="hit"><title>{esc(label)}</title>{shape}</g>'


def trend_svg(c, tr, sv, flags):
    yrs = tr.year.to_numpy()
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="trend-title trend-desc" class="chart">',
           f'<title id="trend-title">{esc(c.country)}: percent accepting by year, with 90% band</title>',
           f'<desc id="trend-desc">Program-neutral trend from {c.first_year} to {c.last_year}. '
           f'The table below the chart gives the same values.</desc>']
    # grid and axes
    for v in range(0, 101, 20):
        out.append(f'<line x1="{ML}" x2="{W - MR}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ML - 6}" y="{ys(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    for yr in range(1985, 2025, 5):
        out.append(f'<text x="{xs(yr):.1f}" y="{H - MB + 16}" class="tick" text-anchor="middle">{yr}</text>')
    # near_turn years: a strip above the plot
    nt = tr[tr.near_turn == 1].year.to_numpy()
    for run in np.split(nt, np.where(np.diff(nt) != 1)[0] + 1) if len(nt) else []:
        x0, x1 = xs(run[0] - 0.5), xs(run[-1] + 0.5)
        out.append(f'<g class="hit"><title>{run[0]}–{run[-1]}: the curve turns sharply here, so its band is '
                   f'too narrow</title><rect x="{x0:.1f}" y="{MT - 14}" width="{x1 - x0:.1f}" height="6" rx="2" '
                   f'class="turn"/></g>')
    if len(nt):
        out.append(f'<text x="{xs(nt[0] - 0.5):.1f}" y="{MT - 18}" class="note">sharp turn: band too narrow</text>')
    # band and median (program-neutral)
    top = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_hi90))
    bot = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs[::-1], tr.accept_lo90[::-1]))
    out.append(f'<polygon points="{top} {bot}" class="band"/>')
    if c.program_level != "both":
        pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_surveyed_med))
        out.append(f'<polyline points="{pts}" class="surveyed"/>')
        last = tr.iloc[-1]
        out.append(f'<text x="{xs(last.year) + 4:.1f}" y="{ys(last.accept_surveyed_med) - 6:.1f}" class="note" '
                   f'text-anchor="end">at {c.program_level} level</text>')
    pts = " ".join(f"{xs(y):.1f},{ys(v):.1f}" for y, v in zip(yrs, tr.accept_med))
    out.append(f'<polyline points="{pts}" class="line"/>')
    # surveys: a rug along the bottom of the plot, shape and color by program
    flagged = set(flags.survey)
    # ring only flags about a survey's level, not date-only or mode notes (mode is the hollow marker)
    ringed = set(flags[flags.flag.isin(["survey_shock", "battery_reads_low", "reversed_coding"])].survey)
    for s in sv.itertuples():
        y = ys(0) + 22
        lab = f"{s.program} {s.year}" + (" (self-administered)" if s.selfadm else "") + \
              ("" if s.used else " (excluded)")
        if s.survey in flagged:
            lab += ": " + "; ".join(flags[flags.survey == s.survey].description)
        out.append(marker(s.program, xs(s.year), y, s.selfadm or not s.used, lab))
        if s.survey in ringed and s.used:
            out.append(f'<circle cx="{xs(s.year):.1f}" cy="{y:.1f}" r="9" class="ring"/>')
    out.append(f'<text x="{ML}" y="{H - 8}" class="note">Surveys: ● WVS  ◆ EVS; hollow = self-administered; '
               f'ringed = flagged for its level (see Surveys)</text>')
    # hover targets, one per year
    step = xs(Y0 + 1) - xs(Y0)
    for r in tr.itertuples():
        out.append(f'<rect x="{xs(r.year) - step / 2:.1f}" y="{MT}" width="{step:.1f}" height="{H - MT - MB}" '
                   f'class="hover"><title>{r.year}: {r.accept_med:.0f}% accepting [{r.accept_lo90:.0f}, '
                   f'{r.accept_hi90:.0f}]; {r.nearest_survey_years} years to the nearest survey</title></rect>')
    # direct label at the end of the line
    last = tr.iloc[-1]
    out.append(f'<text x="{xs(last.year) + 6:.1f}" y="{ys(last.accept_med) + 4:.1f}" class="label">'
               f'{last.accept_med:.0f}%</text>')
    out.append("</svg>")
    return "\n".join(out)


def age_svg(c, ag):
    bands = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    w, h, ml, mr, mt, mb = 720, 230, 64, 16, 12, 34
    bx = lambda i: ml + (i + 0.5) / len(bands) * (w - ml - mr)
    by = lambda v: mt + (100 - v) / 100 * (h - mt - mb)
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Percent accepting by age band in the latest '
           f'survey" class="chart">']
    for v in range(0, 101, 25):
        out.append(f'<line x1="{ml}" x2="{w - mr}" y1="{by(v):.1f}" y2="{by(v):.1f}" class="grid"/>')
        out.append(f'<text x="{ml - 6}" y="{by(v) + 4:.1f}" class="tick" text-anchor="end">{v}%</text>')
    a = ag.set_index("age_band")
    for i, b in enumerate(bands):
        out.append(f'<text x="{bx(i):.1f}" y="{h - 12}" class="tick" text-anchor="middle">{b}</text>')
        if b not in a.index:
            out.append(f'<text x="{bx(i):.1f}" y="{by(50):.1f}" class="note" text-anchor="middle">'
                       f'fewer than 30</text>')
            continue
        r = a.loc[b]
        out.append(f'<g class="hit"><title>{b}: {r.accept_pct:.0f}% [{r.accept_lo90:.0f}, {r.accept_hi90:.0f}], '
                   f'{r.respondents} respondents</title>'
                   f'<line x1="{bx(i):.1f}" x2="{bx(i):.1f}" y1="{by(r.accept_lo90):.1f}" '
                   f'y2="{by(r.accept_hi90):.1f}" class="whisker"/>'
                   f'<circle cx="{bx(i):.1f}" cy="{by(r.accept_pct):.1f}" r="5" class="dot"/></g>')
    out.append("</svg>")
    return "\n".join(out)


# ---- page sections ---------------------------------------------------------------------------------------

def summary(c, tr):
    first, last = tr.iloc[0], tr.iloc[-1]
    progs = {"both": f"{c.surveys_wvs} WVS and {c.surveys_evs} EVS", "WVS": "all WVS", "EVS": "all EVS"}
    s = (f"<p>{esc(c.country)} was surveyed {c.surveys} times between {c.first_year} and {c.last_year} "
         f"({progs[c.program_level]}). ")
    s += (f"The estimated share who say homosexuality can be justified went from {pct(first.accept_med)} "
          f"{iv(first.accept_lo90, first.accept_hi90)} in {first.year} to {pct(last.accept_med)} "
          f"{iv(last.accept_lo90, last.accept_hi90)} in {last.year}. ")
    if c.change_direction == "rise":
        s += (f"That is a rise of about {c.change_per_decade_med:.0f} points per decade "
              f"{iv(c.change_per_decade_lo90, c.change_per_decade_hi90)}.")
    elif c.change_direction == "fall":
        s += (f"That is a fall of about {-c.change_per_decade_med:.0f} points per decade "
              f"{iv(c.change_per_decade_lo90, c.change_per_decade_hi90)}.")
    else:
        s += (f"The change is unclear: its 90% interval, {signed(c.change_pts_lo90)} to "
              f"{signed(c.change_pts_hi90)} points, includes zero.")
    return s + "</p>"


def read_notes(c, tr, flags):
    """The caveats that apply to this country's curve, from countries.csv and survey_flags.csv."""
    n = []
    if c.program_level != "both":
        n.append(f"Only the {c.program_level} surveyed {esc(c.country)}. The solid line is the program-neutral "
                 f"level, midway between the programs, so it rests on an assumed program offset; its band "
                 f"includes that uncertainty. The thin line is the level the {c.program_level} surveys themselves "
                 f"read, which is what to compare with the raw survey figures.")
    if isinstance(c.notes, str) and "switch" in c.notes:
        n.append(esc(c.notes))
    if c.sharp_turn == 1:
        yrs = tr[tr.near_turn == 1].year
        n.append(f"The curve turns sharply around {yrs.min()}–{yrs.max()}. A smooth curve rounds off such turns, "
                 f"so the band is too narrow there (in a synthetic test, it covered the truth in 71% of years "
                 f"rather than 90%).")
    if c.late_dip == 1:
        n.append("The end of the curve rests on a single latest survey that dips. Until the next survey, "
                 "the last few years are less certain than the band shows.")
    if c.latest_selfadm == 1:
        n.append("The latest survey was self-administered (20% or more by web or mail). The curve is not "
                 "adjusted for mode; the evidence puts the effect at about 0.1 logits toward acceptance, not "
                 "clearly different from zero.")
    mf = flags[flags.flag_kind == "model"]
    for r in mf.itertuples():
        side = "more" if r.eps_hier_med > 0 else "less"
        n.append(f"The {r.program} {r.year} survey reads {side} accepting than the curve through the others "
                 f"(a model flag). The curve leans partly toward it, and nearby years carry that error.")
    if isinstance(c.notes, str) and "excluded" in c.notes:
        n.append(esc(c.notes))
    if not n:
        return "<p>No flags or caveats beyond those on every page.</p>"
    return "<ul>" + "".join(f"<li>{x}</li>" for x in n) + "</ul>"


def trend_table(tr, sv):
    yrs = sorted(set(sv[sv.used].year) | {tr.year.min(), tr.year.max()})
    rows = tr[tr.year.isin(yrs)]
    body = "".join(f"<tr><td>{r.year}</td><td>{r.accept_med:.1f}</td><td>{r.accept_lo90:.1f}–{r.accept_hi90:.1f}"
                   f"</td><td>{r.accept_surveyed_med:.1f}</td><td>{'yes' if r.near_turn == 1 else ''}</td></tr>"
                   for r in rows.itertuples())
    return ("<details><summary>Table: the trend at the survey years</summary><table><thead><tr><th>Year</th>"
            "<th>Accepting, %</th><th>90% interval</th><th>At own program's level, %</th><th>Sharp turn</th>"
            f"</tr></thead><tbody>{body}</tbody></table><p class='small'>Every year is in "
            "<code>trend.csv</code>.</p></details>")


def change_section(c):
    rows = [("Change, first to last survey year", f"{signed(c.change_pts_med)} points",
             iv(c.change_pts_lo90, c.change_pts_hi90)),
            ("Change per decade", f"{signed(c.change_per_decade_med, 1)} points",
             iv(c.change_per_decade_lo90, c.change_per_decade_hi90, "{:.1f}"))]
    if c.program_level != "both":
        rows.append((f"Change per decade at the {c.program_level} level", f"{signed(c.change_per_decade_surveyed_med, 1)} points",
                     iv(c.change_per_decade_surveyed_lo90, c.change_per_decade_surveyed_hi90, "{:.1f}")))
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    return (f"<table><thead><tr><th></th><th>Estimate</th><th>90% interval</th></tr></thead><tbody>{body}"
            f"</tbody></table><p class='small'>Per decade is the total change times 10 over the span "
            f"({c.last_year - c.first_year} years), an average, not the pace in any one decade.</p>")


def age_section(c, ag):
    yr = ag.year.iloc[0]
    prog = ag.program.iloc[0]
    if pd.isna(c.gap_young_old_med):
        gap = (f"<p>The gap between the youngest and oldest bands isn't given: the 70+ band of the {prog} {yr} "
               f"survey has fewer than 30 respondents, and bands that small aren't published.</p>")
    elif c.gap_young_old_lo90 > 0:
        gap = (f"<p>In the {prog} {yr} survey, 18–29-year-olds were {c.gap_young_old_med:.0f} points "
               f"{iv(c.gap_young_old_lo90, c.gap_young_old_hi90)} more accepting than people 70 and over.</p>")
    else:
        gap = (f"<p>In the {prog} {yr} survey, the difference between 18–29-year-olds and people 70 and over "
               f"was {signed(c.gap_young_old_med)} points, with a 90% interval from "
               f"{signed(c.gap_young_old_lo90)} to {signed(c.gap_young_old_hi90)}: no clear gap.</p>")
    grad = (f"<p>Over all of {esc(c.country)}'s surveys, the model's age gradient is "
            f"{signed(c.age_gradient_med, 2)} logits per decade of age "
            f"{iv(c.age_gradient_lo90, c.age_gradient_hi90, '{:.2f}')}: older people less accepting. The data "
            f"can't tell how much of that is aging and how much is generation.</p>")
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
        f = flags[flags.survey == s.survey]
        notes = []
        for r in f.itertuples():
            kind = "Documented" if r.flag_kind == "documented" else "Model"
            notes.append(f"{kind}: {esc(r.description)} <span class='small'>({esc(r.source)})</span>")
        rows.append(f"<tr><td>{s.year}</td><td>{s.program}</td><td><code>{s.survey}</code></td>"
                    f"<td>{'self-administered' if s.selfadm else 'interviewer'}</td>"
                    f"<td>{'yes' if s.used else 'no'}</td><td>{'<br>'.join(notes)}</td></tr>")
    return ("<table><thead><tr><th>Year</th><th>Program</th><th>Survey</th><th>Mode</th><th>Used</th>"
            f"<th>Flags</th></tr></thead><tbody>{''.join(rows)}</tbody></table>"
            "<p class='small'>Documented flags come from the publishers' documentation or this project's issue "
            "log. Model flags mark a survey that reads off its country's curve, which doesn't make it wrong. "
            "Mode is shown only where 20% or more answered by web or mail; other surveys are listed as "
            "interviewer-administered.</p>")


def who_changed_section(c, wc):
    # Built from countries.who_changed_level, so country rows slot in when the support checks pass.
    level = c.who_changed_level
    scope = c.iso3 if level == "country" else c.region
    rows = wc[(wc.scope == scope) & (wc.interval == "model")].set_index("f")
    pooled = wc[(wc.scope == "equal_country_mean_55") & (wc.interval == "clustered")].set_index("f")
    head = ""
    if level == "region":
        head = (f"<p class='callout'>Not estimated for {esc(c.country)} alone: in synthetic tests the model "
                f"didn't recover the split country by country. The figures are for the {rows.n_countries.iloc[0]} "
                f"countries of its region, <a href='index.html#{slug(c.region)}'>{esc(c.region)}</a>, "
                f"averaged with equal weight.</p>")
    body = ""
    for f in F_SHOWN:
        r, p = rows.loc[f], pooled.loc[f]
        sh = f"{100 * r.cohort_share_med:.0f}% [{100 * r.cohort_share_lo90:.0f}, {100 * r.cohort_share_hi90:.0f}]" \
            if r.share_published else "not shown"
        ps = f"{100 * p.cohort_share_med:.0f}% [{100 * p.cohort_share_lo90:.0f}, {100 * p.cohort_share_hi90:.0f}]"
        body += f"<tr><td>{f:g}</td><td>{sh}</td><td>{ps}</td></tr>"
    return (head +
            "<p>Opinion can change because people change their minds, or because older, less accepting "
            "generations are replaced by younger ones. How much is each depends on an assumption the data "
            "can't check: f, the share of the age gap that is people growing older rather than belonging to "
            "a different generation. So the split is given for every f.</p>"
            f"<table><thead><tr><th>f (share of the age gap that is aging)</th><th>Share of change from "
            f"generations replacing each other: {esc(scope)}</th><th>All 55, equal weight</th></tr></thead>"
            f"<tbody>{body}</tbody></table>"
            "<p class='small'>90% intervals: model intervals for the region, clustered over countries for the "
            "55. Counting \"don't know\" as accepting moves the 55-country figure at f = 0 from 51% to 44%. "
            "Source: <code>who_changed.csv</code>.</p>")


def offsets_section(c, off):
    o = off[(off.offset == "program_evs_minus_wvs") & (off.scope == c.iso3)]
    used = lambda m: " (used for the trend above)" if m.startswith(("per-country", "prior")) else ""
    body = "".join(f"<tr><td>{esc(r.method)}{used(r.method)}</td><td>{signed(r.estimate, 2)} "
                   f"{iv(r.lo90, r.hi90, '{:+.2f}').replace('-', '−')}</td></tr>" for r in o.itertuples())
    allc = off[(off.offset == "program_evs_minus_wvs") & (off.scope == "all_55")]
    body2 = "".join(f"<tr><td>{esc(r.method)}</td><td>{signed(r.estimate, 2)} "
                    f"{iv(r.lo90, r.hi90, '{:+.2f}').replace('-', '−')}</td></tr>" for r in allc.itertuples())
    return ("<p>EVS surveys tend to read less accepting than WVS surveys of the same country and year. The "
            "trend above is drawn midway between the two. To put it at one program's level, add or subtract "
            "half the offset, in log-odds.</p>"
            f"<table><thead><tr><th>EVS − WVS offset, {esc(c.country)}</th><th>log-odds, 90% interval</th></tr>"
            f"</thead><tbody>{body}</tbody></table>"
            f"<table><thead><tr><th>EVS − WVS offset, common to the 55</th><th>log-odds, 90% interval</th></tr>"
            f"</thead><tbody>{body2}</tbody></table>")


def comparisons_section(c, ow, gai):
    body = "".join(f"<tr><td>{r.year}</td><td>{esc(r.surveys)}</td><td>{r.owid_complement_pct:.1f}</td>"
                   f"<td>{r.raw_corrected_pct:.1f}</td><td>{r.trend_pct_med:.1f}</td></tr>"
                   for r in ow.itertuples())
    g = gai.iloc[0]
    gtxt = (f"<p>For the Williams Institute's Global Acceptance Index (2021 report, Table A.2, 2017–2020 "
            f"averages, listed as “{esc(g.gai_country)}”): our trend averaged over the {g.years_in_period} years of "
            f"2017–2020 inside {esc(c.country)}'s span is {g.accept_period_mean_med:.0f}% "
            f"{iv(g.accept_period_mean_lo90, g.accept_period_mean_hi90)}. The index is a different measure, a "
            f"latent score pooled across surveys and items, and none of its values are copied here.</p>"
            if g.years_in_period > 0 else
            "<p>No years of 2017–2020 fall inside this country's span, so there is no comparison with the "
            "Global Acceptance Index's Table A.2.</p>")
    return ("<p>Our World in Data publishes the raw share of each wave, at the wave's last year, with "
            "\"don't know\" counted in the denominator. The table steps from OWID's figure to ours.</p>"
            "<table><thead><tr><th>OWID year</th><th>Surveys</th><th>100 − OWID's share answering 1–4</th>"
            "<th>Raw, among valid answers</th><th>Our trend, program-neutral</th></tr></thead>"
            f"<tbody>{body}</tbody></table><p class='small'>Source: <code>owid_years.csv</code>, which also "
            "separates the Sweden 1996 correction and the smoothing. OWID values: Our World in Data, "
            "CC BY 4.0.</p>" + gtxt)


def standing_box():
    return ("<aside class='callout'><p><strong>What this measures.</strong> One survey question: whether "
            "homosexuality “can always be justified, never be justified, or something in between”, on a scale "
            "of 1 to 10. Accepting means answering 5–10, among people who answered. It is not a measure of "
            "safety, of legal rights or of how LGBTI people are treated, and calling something justifiable "
            "isn't the same as supporting rights. Where homosexuality is criminalized or dangerous, fear may "
            "lead people to give the expected answer or not to answer at all.</p></aside>")


def cite_footer():
    return f"""<footer>
<h2 id="cite">Cite and reuse</h2>
<p>These estimates are under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Credit
“Allen Downey, Acceptance of homosexuality in 55 countries: estimates v{VERSION}, from the WVS and EVS trend
files”, and cite the two survey files. The survey data are not here and may not be redistributed: they are
under the IVS Conditions of Use (non-profit use, no redistribution of the data files, a citation wherever
results are published). Get them from the publishers.</p>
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
<p class="small">Methods, the full tables and the codebook: the estimates' README (link). The 55 countries are
those the WVS and EVS surveyed often enough over a long enough span; they aren't a sample of the world.
Intervals are 90%, model-based, and ignore the surveys' clustering, so they are somewhat too narrow.</p>
</footer>"""


CSS = """
.viz-root{color-scheme:light;--surface-1:#ffffff;--surface-2:#f6f6f6;--text-primary:#191919;
--text-secondary:#666666;--grid:#e4e4e4;--series-1:#257de0;--wvs:#257de0;--evs:#f47230;--turn:#999999}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;
--surface-1:#191919;--surface-2:#242424;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#333333;
--series-1:#338ced;--wvs:#338ced;--evs:#e76624;--turn:#777777}}
body{margin:0;font:16px/1.5 system-ui,sans-serif}
.viz-root{background:var(--surface-1);color:var(--text-primary);max-width:780px;margin:0 auto;padding:16px 24px 48px}
a{color:var(--series-1)} h1{margin-bottom:0} .sub{color:var(--text-secondary);margin-top:4px}
.callout{background:var(--surface-2);border-left:3px solid var(--text-secondary);padding:4px 14px;margin:16px 0}
.mockbanner{background:#fff3cd;color:#5c4400;padding:6px 12px;font-size:14px}
table{border-collapse:collapse;margin:8px 0 12px;font-size:14px;width:100%}
th,td{text-align:left;padding:4px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
.small{font-size:13px;color:var(--text-secondary)} code{font-size:13px}
.chart{width:100%;height:auto} .grid{stroke:var(--grid);stroke-width:1}
.tick{fill:var(--text-secondary);font-size:12px} .note{fill:var(--text-secondary);font-size:12px}
.label{fill:var(--text-primary);font-size:13px;font-weight:600}
.band{fill:var(--series-1);opacity:.18} .line{fill:none;stroke:var(--series-1);stroke-width:2.5}
.surveyed{fill:none;stroke:var(--series-1);stroke-width:1;stroke-dasharray:4 3}
.turn{fill:var(--turn)} .ring{fill:none;stroke:var(--text-primary);stroke-width:1.5}
.hover{fill:transparent} .hover:hover{fill:var(--text-secondary);opacity:.12}
.whisker{stroke:var(--series-1);stroke-width:2} .dot{fill:var(--series-1);stroke:var(--surface-1);stroke-width:2}
nav.toc{font-size:14px} nav.toc a{margin-right:10px}
footer{margin-top:32px;border-top:1px solid var(--grid)} .refs li{font-size:14px;margin-bottom:6px}
"""


def page(t, country):
    c = t["countries"].set_index("country").loc[country]
    c = c.copy(); c["country"] = country
    tr = t["trend"][t["trend"].country == country].sort_values("year")
    sv = t["surveys"][t["surveys"].country == country]
    flags = t["survey_flags"][t["survey_flags"].country == country]
    ag = t["age_latest"][t["age_latest"].country == country]
    ow = t["owid_years"][t["owid_years"].country == country]
    gai = t["gai_comparison"][t["gai_comparison"].country == country]
    sections = [
        ("trend", "Trend", summary(c, tr) + trend_svg(c, tr, sv, flags) +
         "<p class='small'>Solid line: the estimated percent accepting, program-neutral. Shaded: 90% interval. "
         "Hover for values. Same axes on every country's page.</p>" + trend_table(tr, sv) +
         "<h3>Reading this curve</h3>" + read_notes(c, tr, flags)),
        ("change", "Change", change_section(c)),
        ("age", "Age in the latest survey", age_section(c, ag)),
        ("surveys", "Surveys", surveys_section(sv, flags)),
        ("who-changed", "Who changed", who_changed_section(c, t["who_changed"])),
        ("offsets", "Program offset", offsets_section(c, t["offsets"])),
        ("compare", "Comparisons", comparisons_section(c, ow, gai)),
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
<p class="small">Download: this country's rows of <code>trend.csv</code>, <code>countries.csv</code>,
<code>age_latest.csv</code> and <code>survey_flags.csv</code> (links in the site).</p>
{cite_footer()}
</main></body></html>"""


def index(t):
    c = t["countries"].sort_values("country")
    letters = " · ".join(f"<a href='#{L}'>{L}</a>" for L in sorted(set(c.country.str[0])))
    alpha = ""
    for L, g in c.groupby(c.country.str[0]):
        items = ", ".join(f"<a href='{slug(x)}.html'>{esc(x)}</a>" if x in MOCK else esc(x) for x in g.country)
        alpha += f"<p id='{L}'><strong>{L}</strong> {items}</p>"
    reg = ""
    for r in ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas",
              "Asia and Africa"]:
        g = c[c.region == r]
        rows = "".join(f"<tr><td>{f'<a href={chr(39)}{slug(x.country)}.html{chr(39)}>' + esc(x.country) + '</a>' if x.country in MOCK else esc(x.country)}"
                       f"</td><td>{x.first_year}–{x.last_year}</td><td>{x.surveys}</td>"
                       f"<td>{x.program_level.replace('both', 'WVS and EVS')}</td></tr>" for x in g.itertuples())
        reg += (f"<h3 id='{slug(r)}'>{esc(r)} ({len(g)})</h3><table><thead><tr><th>Country</th><th>Years</th>"
                f"<th>Surveys</th><th>Programs</th></tr></thead><tbody>{rows}</tbody></table>")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Acceptance of homosexuality in 55 countries: country pages</title><style>{CSS}</style></head>
<body><div class="mockbanner">Mock-up for review (planning/country_pages.md). Only the three linked pages exist.</div>
<main class="viz-root">
<h1>Acceptance of homosexuality in 55 countries, 1981–2023</h1>
<p class="sub">Country pages from estimates v{VERSION}, built from the World Values Survey and the European
Values Study</p>
{standing_box()}
<p>One page per country: its trend with uncertainty, how fast it changed, the age gap in its latest survey,
the surveys behind it and what is known about them. The countries are listed by name and by region, not in any
order of their values. The 55 are the countries the WVS and EVS surveyed often enough; they aren't a sample of
the world.</p>
<h2>By name</h2><p>{letters}</p>{alpha}
<h2>By region</h2><p class="small">The four groups used for the regional figures. Within each, alphabetical.</p>
{reg}
{cite_footer()}
</main></body></html>"""


def main(countries):
    t = load()
    OUT.mkdir(parents=True, exist_ok=True)
    for country in countries:
        (OUT / f"{slug(country)}.html").write_text(page(t, country))
        print("wrote", OUT / f"{slug(country)}.html")
    (OUT / "index.html").write_text(index(t))
    print("wrote", OUT / "index.html")


if __name__ == "__main__":
    main(sys.argv[1:] or MOCK)
