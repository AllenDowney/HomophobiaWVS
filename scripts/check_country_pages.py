"""Check the country site in site/ against estimates/ (planning/site_revision.md, section 5.6).

    python scripts/check_country_pages.py [--site site] [--old-site DIR]

Checks, each printed with its result; exits 1 if any fails:
1. numbers: every <data> element's text equals its source cell in estimates/tables/, read afresh here, after its
   stated transform and rounding; each country page cites only its own rows, its group's or pooled ones; the trend
   line in each chart is the table's accept_med; no stray decimal or percent outside <data> elements, beyond a short
   list of fixed template numbers; every cell of the 0.2.2 tables is unchanged in the current ones; each cell, with
   each transform, is shown with one rounding everywhere on the site, so no two displays of it disagree;
2. jargon: no term of the jargon list, no survey ID and no snake_case word in a country page's visible text (SVG
   titles, descriptions and table headers included), with a mutation test that the check can fail;
3. four parts: each country section has a question heading, a gloss linking to an existing reference-page anchor,
   a result and an interpretation, in that order;
4. same decade: the section on every country page; no stated change for the sequential countries; the two-models
   note and the web-or-mail sentence on exactly the countries listed;
5. no ranking: no ranking words; the index, pooled.html and data.html list countries alphabetically within the
   fixed group order, the index with no value columns and no values;
6. coverage: one page per country in countries.csv, each linked from the index by name and by group;
7. terms: every page carries the box, the licence, both survey citations, the IVS notice, the estimates version and
   the "not a sample of the world" sentence; the OWID and WPP credits where their values are;
8. links: every internal href and src resolves, anchors included, and the fixed list of live ids still resolves;
9. rebuild: building again into a temporary folder gives byte-identical files.

With --old-site, a one-off comparison: every source cell on the old site is on the new site or in the list of
cells the revision drops (site_revision.md, 5.4).
"""
import argparse
import io
import math
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "estimates" / "tables"
sys.path.insert(0, str(ROOT / "scripts"))

KEYS = {"countries": ["iso3"], "trend": ["iso3", "year"], "surveys": ["survey"], "age_latest": ["iso3", "age_band"],
        "who_changed": ["scope", "f", "interval", "fit"], "drift": ["scope", "variant", "f", "horizon"],
        "offsets": ["offset", "scope", "method"], "owid_years": ["iso3", "year"], "gai_comparison": ["iso3"],
        "calibration": ["quantity"], "within_cohort": ["scope"], "cohorts": ["iso3", "birth_decade", "year"],
        "two_models": ["iso3", "year"], "period_turn": ["quantity", "year_start"], "survey_details": ["survey"]}
OPS = {"": lambda v: v, "neg": lambda v: -v, "abs": abs, "x100": lambda v: 100 * v,
       "absx100": lambda v: abs(100 * v),
       "wvs50": lambda o: 100 / (1 + math.exp(o / 2)), "evs50": lambda o: 100 / (1 + math.exp(-o / 2))}
REGIONS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas",
           "Asia and Africa"]
GSLUG = {r: r.lower().replace(" ", "-") for r in REGIONS}
RANK_WORDS = re.compile(r"\b(rank\w*|tier\w*|fastest|slowest|highest|lowest|top \d+|bottom \d+|best|worst|leaders?|"
                        r"laggards?|most accepting|least accepting|(?:more|less) accepting than (?!WVS|EVS)"
                        r"(?-i:[A-Z])\w+)\b", re.I)
# Fixed numbers in the template text (not from the tables), allowed outside <data>.
TEMPLATE_NUMBERS = {"90%", "20%", "50%", "100%", "0%", "25%", "75%", "40%", "60%", "80%", "10%", "4.0", "3.0",
                    "4.1", "3.0.0", "4.0.0", "1.14021", "18241.27", "10.4232", "10.14281", "1.0", "0.0",
                    "0.25", "0.5", "0.75",                      # the fixed grid of f
                    (ROOT / "estimates" / "VERSION").read_text().strip()}
# The one sentence allowed to name ranking words, because it says there are none.
DISCLAIMER = "There are no ranks, no tiers and no lists of the fastest or slowest countries."

# Terms that may not appear in a country page's visible text (site_revision.md, 5.6).
JARGON_TERMS = ["program offset", "offset", "program-neutral", "neutral level", "logit", "log-odds", "logistic", "RW2",
                "random walk", "prior", "posterior", "hierarchical", "per-country fit", "synthetic",
                "age-period-cohort", "APC", "design effect", "effective sample size", "ISO3", "OWID entity",
                "flagged for its level", "self-administered", "Kish", "Wilson", "Newcombe", "cohort", "trajectory",
                "sweep", "within-cohort"]
JARGON = re.compile(r"\b(?:" + "|".join(re.escape(x) for x in JARGON_TERMS) + r")s?\b|\bf =|σ|h \+ u|"
                    r"\b(?:WVS|EVS):\d+|\b[a-z]+_[a-z_]+\b", re.I)
# The snake_case and survey-ID patterns are case-sensitive in intent; re.I only widens [a-z] to capitals,
# which no plain word with an underscore escapes either.

# 0.2.2, the last release before 0.3.0, whose cells 0.3.0 must leave unchanged (period_cohort.md, 7.3).
BASE_022 = "1619b4f"
# Live ids that must keep resolving (site_revision.md, 5.1 and 5.6).
OLD_IDS_METHODS = ["what", "risks", "reading", "who-changed", "drift", "offsets", "download", "cite"]
OLD_IDS_COUNTRY = ["trend", "change", "age", "surveys", "who-changed", "offsets", "compare", "download", "cite",
                   "certainty", "same-decade", "limits"]
POOLED_IDS = list(GSLUG.values()) + ["all-55", "who-changed", "drift", "offsets"]
# The countries with the two-models note: the late dips plus the R2 list (period_cohort.md, 10.4).
TWO_MODELS_EXTRA = {"USA", "GBR", "ESP"}

failures = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


class Scan(HTMLParser):
    """Collects <data> elements, hrefs, ids, polylines, the text outside <data>, <svg>, <style> and <code>, and the
    visible text (everything but <style> and attribute values)."""

    def __init__(self):
        super().__init__()
        self.data, self.texts, self.hrefs, self.ids, self.lines, self.text = [], [], [], set(), [], []
        self.visible = []
        self.stack = []
        self.cur = None
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if k in a:
                self.hrefs.append(a[k])
        if tag == "polyline" and a.get("class") == "line":
            self.lines.append(a)
        if tag == "style":
            self.in_style = True
        if tag == "data" or (tag == "span" and "data-text" in a):
            self.cur = dict(a, text="", tag=tag)
        if tag in ("svg", "style", "code", "data", "title") or (tag == "span" and "data-text" in a):
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "polyline" and a.get("class") == "line":
            self.lines.append(a)

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False
        if self.cur is not None and tag == self.cur["tag"]:
            (self.data if tag == "data" else self.texts).append(self.cur)
            self.cur = None
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, d):
        if not self.in_style:
            self.visible.append(d)
        if self.cur is not None:
            self.cur["text"] += d
        elif not self.stack:
            self.text.append(d)


def scan(path):
    s = Scan()
    s.feed(path.read_text())
    s.text = " ".join(s.text)
    s.visible = re.sub(r"\s+", " ", " ".join(s.visible))
    return s


def load():
    t = {}
    for name, cols in KEYS.items():
        d = pd.read_csv(TAB / f"{name}.csv")
        d.index = ["|".join(str(v) for v in r) for r in d[cols].itertuples(index=False)]
        t[name] = d
    return t


def is_country(p):
    return re.fullmatch(r"[A-Z]{3}", p.stem) is not None


def own_key(table, key, iso, iso_of_survey):
    """True if a key on a country page belongs to that country or to a pooled figure."""
    k = key.split("|")
    if table in ("countries", "trend", "age_latest", "owid_years", "gai_comparison", "cohorts", "two_models",
                 "within_cohort"):
        return k[0] == iso
    if table == "surveys":
        return iso_of_survey.get(k[0]) == iso
    if table == "offsets":
        return k[1] in (iso, "all_55")
    if table == "who_changed":
        return k[0] in REGIONS + ["equal_country_mean_55", iso]
    return table == "calibration"


def check_numbers(site, t, pages):
    bad, foreign, stray, lines_bad, n = [], [], [], [], 0
    iso_of_survey = dict(zip(t["surveys"].survey, t["surveys"].iso3))
    region = dict(zip(t["countries"].iso3, t["countries"].region))
    for p, s in pages.items():
        iso = p.stem if p.stem in region else None
        for d in s.data:
            n += 1
            parts = d["data-src"].split("|")
            table, col, key = parts[0], parts[-1], "|".join(parts[1:-1])
            try:
                v = float(t[table].loc[key, col])
                if "data-minus" in d:            # a difference of two cells, each rounded first if data-round
                    m = d["data-minus"].split("|")
                    w = float(t[m[0]].loc["|".join(m[1:-1]), m[-1]])
                    if d.get("data-round"):
                        r = int(d["data-round"])
                        v, w = float(f"{v:.{r}f}"), float(f"{w:.{r}f}")
                    v -= w
            except KeyError:
                bad.append(f"{p.name}: no source {d['data-src']}")
                continue
            want = OPS[d["data-op"]](v)
            nd = int(d["data-nd"])
            text = d["text"].replace("−", "-").replace("+", "").rstrip("%")
            if float(text) != float(f"{want:.{nd}f}"):
                bad.append(f"{p.name}: {d['data-src']} shows {d['text']}, table gives {want:.{nd}f}")
            if iso and not own_key(table, key, iso, iso_of_survey):
                foreign.append(f"{p.name}: {d['data-src']}")
            if iso and table == "who_changed" and key.split("|")[0] in REGIONS and key.split("|")[0] != region[iso]:
                foreign.append(f"{p.name}: another group's who-changed row {d['data-src']}")
        for m in re.finditer(r"[−+-]?\d+(?:\.\d+)+%?|\b\d+%", s.text):
            if m.group().lstrip("−+-") not in TEMPLATE_NUMBERS:
                stray.append(f"{p.name}: '{m.group()}' in '{s.text[max(0, m.start() - 40):m.end() + 10]}'")
        if iso:
            tr = t["trend"][t["trend"].iso3 == iso].sort_values("year")
            pts = [tuple(map(float, xy.split(","))) for xy in s.lines[0]["points"].split()]
            ys = [100 - (y - 34) / (400 - 34 - 60) * 100 for _, y in pts]
            if len(s.lines) != 1 or len(ys) != len(tr) or max(abs(a - b) for a, b in zip(ys, tr.accept_med)) > 0.2:
                lines_bad.append(p.name)
    check(f"numbers: {n} values equal their source cells", not bad, "; ".join(bad[:5]))
    tbad, nt = [], 0
    for p, s in pages.items():
        for d in s.texts:
            nt += 1
            parts = d["data-text"].split("|")
            if str(t[parts[0]].loc["|".join(parts[1:-1]), parts[-1]]) != d["text"]:
                tbad.append(f"{p.name}: {d['data-text']}")
    check(f"numbers: {nt} text cells equal their source cells", not tbad, "; ".join(tbad[:5]))
    check("numbers: country pages cite only their own rows, their group's, or pooled ones", not foreign,
          "; ".join(foreign[:5]))
    check("numbers: no stray decimals or percents outside <data>", not stray, "; ".join(stray[:5]))
    check("numbers: each chart's trend line is the table's accept_med", not lines_bad, ", ".join(lines_bad[:5]))
    shown = {}
    for p, s in pages.items():
        for d in s.data:
            shown.setdefault((d["data-src"], d.get("data-minus", ""), d["data-op"]), set()).add(d["text"].replace("+", ""))
    split = [f"{k[0]} {k[1]} ({k[2] or 'as is'}): {sorted(v)}" for k, v in shown.items() if len(v) > 1]
    check(f"numbers: each of {len(shown)} cells is shown the same way everywhere it appears", not split,
          "; ".join(split[:5]))


def check_base(t):
    """Every cell of the 0.2.2 tables, as text, is unchanged in the current tables."""
    names = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", f"{BASE_022}:estimates/tables"],
                           capture_output=True, text=True, check=True).stdout.split()
    moved, n = [], 0
    for f in names:
        old = pd.read_csv(io.StringIO(subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{BASE_022}:estimates/tables/{f}"], capture_output=True, text=True,
            check=True).stdout), dtype=str, keep_default_na=False)
        new = pd.read_csv(TAB / f, dtype=str, keep_default_na=False)
        missing = [c for c in old.columns if c not in new.columns]
        cols = KEYS.get(f[:-4])
        if cols and len(new) > len(old):      # a table that gained rows (calibration): match the old rows by key
            new = new.set_index(cols, drop=False)
            keys = [k[0] if len(cols) == 1 else k for k in old[cols].itertuples(index=False, name=None)]
            if missing or not all(k in new.index for k in keys):
                moved.append(f"{f}: columns {missing} or rows lost")
                continue
            new = new.loc[keys].reset_index(drop=True)
        if missing or len(old) != len(new):
            moved.append(f"{f}: columns {missing} or rows {len(old)} -> {len(new)}")
            continue
        diff = (old != new[old.columns]).to_numpy().sum()
        n += old.size
        if diff:
            moved.append(f"{f}: {diff} cells")
    check(f"numbers: the {n} cells of the 0.2.2 tables ({len(names)} tables) are unchanged", not moved,
          "; ".join(moved[:5]))


def jargon_hits(text):
    return sorted({m.group() for m in JARGON.finditer(text)})


def check_jargon(pages):
    hits = [f"{p.name}: {jargon_hits(s.visible)}" for p, s in pages.items() if is_country(p) and jargon_hits(s.visible)]
    check("jargon: no listed term, survey ID or snake_case word on a country page", not hits, "; ".join(hits[:5]))
    p0, s0 = next((p, s) for p, s in pages.items() if is_country(p))
    mutated = [jargon_hits(s0.visible + " " + x) for x in ("the program offset", "a cohort", "WVS:8401999",
                                                           "accept_med", "at f = 0")]
    check("jargon: mutation test (each added term is caught)", all(mutated), str(mutated))


SECTION = re.compile(r"<section id='([^']+)'><h2>(.*?)</h2>(.*?)</section>", re.S)


def check_four_parts(site, pages):
    ref_ids = {f: pages[site / f].ids for f in ("methods.html", "pooled.html", "data.html")}
    bad, n = [], 0
    for p in pages:
        if not is_country(p):
            continue
        secs = SECTION.findall(p.read_text())
        if [s[0] for s in secs] != ["trend", "certainty", "surveys", "age", "same-decade", "who-changed", "limits",
                                    "compare"]:
            bad.append(f"{p.name}: sections {[s[0] for s in secs]}")
            continue
        for sid, h2, body in secs:
            n += 1
            g, r, i = body.find("<p class='gloss'>"), body.find("<div class='result'>"), body.find("<div class='interp'>")
            gloss = body[g:body.find("</p>", g)] if g >= 0 else ""
            links = re.findall(r"href='(methods|pooled|data)\.html#([^']+)'", gloss)
            result = body[r:i] if 0 <= r < i else ""
            interp = re.sub(r"<[^>]+>", "", body[i:]).strip() if i >= 0 else ""
            ok = (h2.strip().endswith("?") and 0 <= g < r < i and links
                  and all(a in ref_ids[f"{f}.html"] for f, a in links)
                  and re.search(r"<svg|<table|<ul|<data", result) and len(interp) > 20)
            if not ok:
                bad.append(f"{p.name}#{sid}")
    check(f"four parts: {n} country sections have question, gloss with a reference link, result and interpretation",
          not bad, "; ".join(bad[:5]))


def check_same_decade(site, t, pages):
    c = t["countries"]
    seq = set(c[c.programs_overlap == "sequential"].iso3)
    want_tm = set(t["two_models"].iso3)
    want_mode = set(c[c.latest_selfadm == 1].iso3)
    have_tm, have_mode, bad = set(), set(), []
    for iso in c.iso3:
        html = (site / f"{iso}.html").read_text()
        m = re.search(r"<section id='same-decade'>(.*?)</section>", html, re.S)
        if not m:
            bad.append(f"{iso}: no section")
            continue
        sec = m.group(1)
        if "class='two-models'" in sec:
            have_tm.add(iso)
        if "class='mode-note'" in sec:
            have_mode.add(iso)
        stated = "class='statement'" in sec
        direction = re.search(r"became (?:more|less) accepting as the years|No clear change", sec)
        if iso in seq and (stated or direction or "We don't state a change here." not in sec):
            bad.append(f"{iso}: a change is stated")
        if iso not in seq and not (stated and direction):
            bad.append(f"{iso}: no statement or direction")
    check("same decade: every page has it; no stated change for the five sequential countries, a statement elsewhere",
          not bad and len(seq) == 5, "; ".join(bad[:5]))
    rose = set(t["within_cohort"].loc[[i for i in seq if i in t["within_cohort"].index]]
               .query("change_direction == 'rise'").index)
    why = [i for i in seq if ("The lines rise, but part of that rise may be the switch" in
                              (site / f"{i}.html").read_text()) != (i in rose)]
    check("same decade: the sequential countries whose lines rise say why the rise isn't stated", not why, str(why))
    one = set(c[c.program_level != "both"].iso3)
    head = [i for i in c.iso3 if (bool(re.search(r"These figures are midway between the two survey programs, so "
                                                 r"countries can be compared\. \S+ \S+'s own surveys read about "
                                                 r"<data [^>]*data-minus=\"trend\|[^\"]*\|accept_med\" data-round=\"0\"",
                                                 (site / f"{i}.html").read_text())) != (i in one))]
    check(f"trend: the midway clause, with its difference from the table, on exactly the {len(one)} single-program "
          f"pages", not head, str(head[:5]))
    both = [i for i in c[c.program_level == "both"].iso3 if "These figures are midway between the two survey programs, "
            "so countries can be compared: EVS surveys" not in (site / f"{i}.html").read_text()]
    check("trend: the midway clause on every two-program page", not both, str(both[:5]))
    tr, sv, fl = t["trend"], t["surveys"], pd.read_csv(TAB / "survey_flags.csv")
    model = set(fl[fl.flag_kind == "model"].survey)
    want = {}
    for s_ in sv[(sv.used == 1) & sv.accept_pct.notna()].itertuples():
        b = tr[(tr.iso3 == s_.iso3) & (tr.year == s_.year)].iloc[0]
        if s_.survey not in model and (s_.accept_lo90 > b.accept_hi90 or s_.accept_hi90 < b.accept_lo90):
            want[s_.iso3] = want.get(s_.iso3, 0) + 1
    have = {i: (site / f"{i}.html").read_text().count("<span class='outside'>") for i in c.iso3}
    bad = [i for i in c.iso3 if have[i] != want.get(i, 0)]
    check(f"surveys: the outside-the-band note on exactly the {sum(want.values())} unflagged surveys whose interval "
          f"misses the band", not bad, str(bad[:5]))
    late = set(c[c.late_dip == 1].iso3)
    check("same decade: the two-models note on exactly the late dips and the R2 list",
          have_tm == want_tm == late | TWO_MODELS_EXTRA, f"pages {sorted(have_tm)}, table {sorted(want_tm)}")
    check("same decade: the web-or-mail sentence on exactly the 11 countries", have_mode == want_mode and
          len(want_mode) == 11, f"pages {sorted(have_mode)}, table {sorted(want_mode)}")


def check_ranking(site, t, pages):
    hits = [f"{p.name}: '{m.group()}'" for p, s in pages.items()
            for m in RANK_WORDS.finditer(re.sub(r"\s+", " ", s.text).replace(DISCLAIMER, ""))]
    check("no ranking words", not hits, "; ".join(hits[:5]))
    idx = (site / "countries.html").read_text()
    c = t["countries"]
    name_of = dict(zip(c.iso3, c.country))
    region_of = dict(zip(c.iso3, c.region))
    byname = re.findall(r"class='byname'>(.*?)</p>", idx)
    names = [name_of[i] for blk in byname for i in re.findall(r"href='(\w{3})\.html'", blk)]
    check("index: by name is alphabetical and complete", names == sorted(c.country) and len(names) == len(c))
    heads = re.findall(r"<h3 id='[^']*'>(.*?) \(\d+\)</h3>", idx)
    check("index: groups in the fixed order", [h.replace("&amp;", "&") for h in heads] == REGIONS, str(heads))
    ok = True
    for blk in re.findall(r"<table class='byregion'>(.*?)</table>", idx):
        cols = re.findall(r"<th>(.*?)</th>", blk)
        rows = [name_of[i] for i in re.findall(r"href='(\w{3})\.html'", blk)]
        ok &= cols == ["Country", "Years", "Surveys", "Programs"] and rows == sorted(rows)
    check("index: group tables alphabetical, with no value columns", ok)
    check("index: no values from the estimates", not pages[site / "countries.html"].data)
    pooled = (site / "pooled.html").read_text()
    secs = re.findall(r'<section id="([^"]+)"><h2>.*?<p class="small">Countries: (.*?)</p></section>', pooled, re.S)
    ok = [s for s, _ in secs] == list(GSLUG.values()) + ["all-55"]
    for sid, blk in secs:
        isos = re.findall(r"href='(\w{3})\.html'", blk)
        names = [name_of[i] for i in isos]
        ok &= names == sorted(names)
        ok &= set(isos) == ({i for i in c.iso3 if GSLUG[region_of[i]] == sid} if sid != "all-55" else set(c.iso3))
    check("pooled: groups in the fixed order, each group's countries alphabetical and complete", ok)
    data = (site / "data.html").read_text()
    keys = re.search(r'<section id="keys">(.*?)</section>', data, re.S).group(1)
    rows = re.findall(r"<tr><td><a href='(\w{3})\.html'>", keys)
    want = [i for r in REGIONS for i in sorted(c[c.region == r].iso3, key=lambda x: name_of[x])]
    check("data: identifiers by group in the fixed order, alphabetical within each, with no values",
          rows == want and not re.search(r"<data", keys))


def check_coverage(site, t, pages):
    isos = set(t["countries"].iso3)
    have = {p.stem for p in pages if is_country(p)}
    check(f"coverage: one page per country ({len(isos)})", have == isos and len(isos) == 55,
          f"missing {isos - have}, extra {have - isos}")
    idx = (site / "countries.html").read_text()
    counts = {i: len(re.findall(rf"href='{i}\.html'", idx)) for i in isos}
    check("coverage: each country linked from the index by name and by group", set(counts.values()) == {2},
          str({k: v for k, v in counts.items() if v != 2}))


def check_terms(site, pages):
    version = (ROOT / "estimates" / "VERSION").read_text().strip()
    need = ["What this measures.", "criminalized or dangerous", "isn't the same as supporting rights",
            "creativecommons.org/licenses/by/4.0", "doi:10.4232/1.14021", "doi:10.14281/18241.27",
            "IVS Conditions of Use", "may not be redistributed", f"v{version}", f"Version {version}",
            "aren't a sample of the world"]
    miss = [f"{p.name}: {x}" for p in pages for x in need if x not in re.sub(r"\s+", " ", p.read_text())]
    check("terms: box, licence, both citations, IVS notice, version and the sample sentence on every page", not miss,
          "; ".join(miss[:5]))
    owid = [p.name for p in pages if (is_country(p) or p.name == "data.html")
            and "Our World in Data, CC BY 4.0" not in p.read_text()]
    wpp = [f for f in ("pooled.html", "data.html") if not ("World Population Prospects 2024" in
                                                           (site / f).read_text() and "CC BY 3.0 IGO" in
                                                           (site / f).read_text())]
    check("terms: OWID credit with each OWID table, WPP credit on pooled.html and data.html", not owid and not wpp,
          f"{owid[:5]} {wpp}")
    for f in ("LICENSE", "NOTICE"):
        check(f"terms: {f} shipped unchanged",
              (site / f).read_bytes() == (ROOT / "estimates" / f).read_bytes())


# The home page and the summary post, which MyST builds around the country pages (build_country_pages.MYST_LINKS).
MYST_TARGETS = {"./", "acceptance-most/"}


def check_links(site, pages):
    bad, external = [], 0
    for p, s in pages.items():
        for h in s.hrefs:
            if h.startswith(("http://", "https://", "mailto:")):
                external += 1
                continue
            if h in MYST_TARGETS:
                continue  # built by MyST, not into site/; scripts/assemble_site.py checks them in the combined build
            path, _, anchor = h.partition("#")
            target = (p.parent / path) if path else p
            if not target.exists():
                bad.append(f"{p.name} -> {h}")
            elif anchor and target.suffix == ".html":
                ids = pages[target].ids if target in pages else scan(target).ids
                if anchor not in ids:
                    bad.append(f"{p.name} -> {h} (no anchor)")
    check(f"links: every internal link resolves ({external} external links not checked)", not bad,
          "; ".join(bad[:5]))
    miss = [f"methods.html#{i}" for i in OLD_IDS_METHODS if i not in pages[site / "methods.html"].ids]
    miss += [f"pooled.html#{i}" for i in POOLED_IDS if i not in pages[site / "pooled.html"].ids]
    miss += [f"{p.name}#{i}" for p, s in pages.items() if is_country(p) for i in OLD_IDS_COUNTRY if i not in s.ids]
    check("links: the fixed list of live ids resolves", not miss, "; ".join(miss[:5]))


# Cells the revision takes off the pages (site_revision.md, 5.4): (table, column pattern, key test).
DROPPED = [("countries", r"age_gradient_(med|lo90|hi90)", lambda k: True),
           ("offsets", r"estimate|lo90|hi90", lambda k: k[0] == "program_evs_minus_wvs" and k[1] != "all_55"),
           ("owid_years", r"trend_surveyed_pct", lambda k: True)]


def check_old_site(old, new_pages):
    new = {d["data-src"] for s in new_pages.values() for d in s.data}
    lost = []
    for p in sorted(old.glob("*.html")):
        for d in scan(p).data:
            src = d["data-src"]
            if src in new:
                continue
            parts = src.split("|")
            table, col, key = parts[0], parts[-1], parts[1:-1]
            if not any(table == tb and re.fullmatch(pat, col) and test(key) for tb, pat, test in DROPPED):
                lost.append(f"{p.name}: {src}")
    check(f"old site: every source cell of {old} is on the new site or in the dropped list", not lost,
          f"{len(lost)} lost, e.g. " + "; ".join(lost[:5]))


def check_rebuild(site):
    import build_country_pages as b
    check("shared tables: the check's keys and transforms match the build's",
          b.KEYS == KEYS and set(b.OPS) == set(OPS))
    with tempfile.TemporaryDirectory() as d:
        out = b.build(Path(d) / "site")
        a = {p.relative_to(site): p.read_bytes() for p in site.rglob("*") if p.is_file()}
        c = {p.relative_to(out): p.read_bytes() for p in out.rglob("*") if p.is_file()}
        diff = sorted(str(k) for k in set(a) | set(c) if a.get(k) != c.get(k))
    check(f"rebuild: byte-identical ({len(a)} files)", not diff, ", ".join(diff[:5]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "site"))
    ap.add_argument("--old-site", default=None, help="a copy of the previous site, for the one-off comparison")
    args = ap.parse_args()
    site = Path(args.site)
    t = load()
    pages = {p: scan(p) for p in sorted(site.glob("*.html"))}
    check_numbers(site, t, pages)
    check_base(t)
    check_jargon(pages)
    check_four_parts(site, pages)
    check_same_decade(site, t, pages)
    check_ranking(site, t, pages)
    check_coverage(site, t, pages)
    check_terms(site, pages)
    check_links(site, pages)
    if args.old_site:
        check_old_site(Path(args.old_site), pages)
    check_rebuild(site)
    print(f"\n{len(failures)} failed" if failures else "\nall checks pass")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
