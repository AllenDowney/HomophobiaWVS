"""Check the country site in site/ against estimates/ (planning/country_pages.md, "Built").

    python scripts/check_country_pages.py [--site site]

Checks, each printed with its result; exits 1 if any fails:
1. numbers: every <data> element's text equals its source cell in estimates/tables/, read afresh here, after its
   stated transform and rounding; each country page cites only its own rows or pooled ones; the trend line in
   each chart is the table's accept_med; no stray decimal or percent outside <data> elements, beyond a short list
   of fixed template numbers;
2. no ranking: no ranking words; the index lists countries alphabetically, within the fixed group order, with no
   value columns and no <data> values;
3. coverage: one page per country in countries.csv, each linked from the index by name and by group;
4. terms: every page carries the box, the licence, both survey citations, the IVS notice and the estimates version;
5. links: every internal href and src resolves, anchors included;
6. rebuild: building again into a temporary folder gives byte-identical files.
"""
import argparse
import math
import re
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
        "calibration": ["quantity"]}
OPS = {"": lambda v: v, "neg": lambda v: -v, "abs": abs, "x100": lambda v: 100 * v,
       "wvs50": lambda o: 100 / (1 + math.exp(o / 2)), "evs50": lambda o: 100 / (1 + math.exp(-o / 2))}
REGIONS = ["Western Europe and Oceania", "Post-communist Europe and the Caucasus", "The Americas",
           "Asia and Africa"]
RANK_WORDS = re.compile(r"\b(rank\w*|tier\w*|fastest|slowest|highest|lowest|top \d+|bottom \d+|best|worst|leaders?|"
                        r"laggards?|most accepting|least accepting|more accepting than (?!people|the curve|WVS|"
                        r"interviewer)[A-Z]\w+)\b", re.I)
# Fixed numbers in the template text (not from the tables), allowed outside <data>.
TEMPLATE_NUMBERS = {"90%", "20%", "50%", "100%", "0%", "25%", "75%", "40%", "60%", "80%", "4.0", "3.0", "4.1",
                    "3.0.0", "4.0.0", "1.14021", "18241.27", "10.4232", "10.14281", "1.0", "0.0",
                    "0.25", "0.5", "0.75",                      # the fixed grid of f
                    (ROOT / "estimates" / "VERSION").read_text().strip()}
# The one sentence allowed to name ranking words, because it says there are none.
DISCLAIMER = "There are no ranks, no tiers and no lists of the fastest or slowest countries."

failures = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


class Scan(HTMLParser):
    """Collects <data> elements, hrefs, ids, polylines and the text outside <data>, <svg>, <style> and <code>."""

    def __init__(self):
        super().__init__()
        self.data, self.texts, self.hrefs, self.ids, self.lines, self.text = [], [], [], set(), [], []
        self.stack = []
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if k in a:
                self.hrefs.append(a[k])
        if tag == "polyline" and a.get("class") == "line":
            self.lines.append(a)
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
        if self.cur is not None and tag == self.cur["tag"]:
            (self.data if tag == "data" else self.texts).append(self.cur)
            self.cur = None
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, d):
        if self.cur is not None:
            self.cur["text"] += d
        elif not self.stack:
            self.text.append(d)


def scan(path):
    s = Scan()
    s.feed(path.read_text())
    s.text = " ".join(s.text)
    return s


def load():
    t = {}
    for name, cols in KEYS.items():
        d = pd.read_csv(TAB / f"{name}.csv")
        d.index = ["|".join(str(v) for v in r) for r in d[cols].itertuples(index=False)]
        t[name] = d
    return t


def own_key(table, key, iso, iso_of_survey):
    """True if a key on a country page belongs to that country or to a pooled figure."""
    k = key.split("|")
    if table in ("countries", "trend", "age_latest", "owid_years", "gai_comparison"):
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
            if len(ys) != len(tr) or max(abs(a - b) for a, b in zip(ys, tr.accept_med)) > 0.2:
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


def check_ranking(site, t, pages):
    hits = [f"{p.name}: '{m.group()}'" for p, s in pages.items()
            for m in RANK_WORDS.finditer(re.sub(r"\s+", " ", s.text).replace(DISCLAIMER, ""))]
    check("no ranking words", not hits, "; ".join(hits[:5]))
    idx = (site / "index.html").read_text()
    c = t["countries"]
    name_of = dict(zip(c.iso3, c.country))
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
    check("index: no values from the estimates", not pages[site / "index.html"].data)


def check_coverage(site, t, pages):
    isos = set(t["countries"].iso3)
    have = {p.stem for p in pages if re.fullmatch(r"[A-Z]{3}", p.stem)}
    check(f"coverage: one page per country ({len(isos)})", have == isos and len(isos) == 55,
          f"missing {isos - have}, extra {have - isos}")
    idx = (site / "index.html").read_text()
    counts = {i: len(re.findall(rf"href='{i}\.html'", idx)) for i in isos}
    check("coverage: each country linked from the index by name and by group", set(counts.values()) == {2},
          str({k: v for k, v in counts.items() if v != 2}))


def check_terms(site, pages):
    version = (ROOT / "estimates" / "VERSION").read_text().strip()
    need = ["What this measures.", "creativecommons.org/licenses/by/4.0", "doi:10.4232/1.14021",
            "doi:10.14281/18241.27", "IVS Conditions of Use", "may not be redistributed", f"v{version}",
            f"Version {version}", "aren't a sample of the world"]
    miss = [f"{p.name}: {x}" for p in pages for x in need if x not in p.read_text()]
    check("terms: box, licence, both citations, IVS notice and version on every page", not miss, "; ".join(miss[:5]))
    m = (site / "methods.html").read_text()
    check("terms: WPP credit with the drift, OWID credit with the OWID table",
          "World Population Prospects 2024" in m and "CC BY 3.0 IGO" in m and
          all("Our World in Data, CC BY 4.0" in p.read_text() for p in pages if re.fullmatch(r"[A-Z]{3}", p.stem)))
    for f in ("LICENSE", "NOTICE"):
        check(f"terms: {f} shipped unchanged",
              (site / f).read_bytes() == (ROOT / "estimates" / f).read_bytes())


def check_links(site, pages):
    bad, external = [], 0
    for p, s in pages.items():
        for h in s.hrefs:
            if h.startswith(("http://", "https://", "mailto:")):
                external += 1
                continue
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


def check_rebuild(site):
    import build_country_pages as b
    with tempfile.TemporaryDirectory() as d:
        out = b.build(Path(d) / "site")
        a = {p.relative_to(site): p.read_bytes() for p in site.rglob("*") if p.is_file()}
        c = {p.relative_to(out): p.read_bytes() for p in out.rglob("*") if p.is_file()}
        diff = sorted(str(k) for k in set(a) | set(c) if a.get(k) != c.get(k))
    check(f"rebuild: byte-identical ({len(a)} files)", not diff, ", ".join(diff[:5]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "site"))
    site = Path(ap.parse_args().site)
    t = load()
    pages = {p: scan(p) for p in sorted(site.glob("*.html"))}
    check_numbers(site, t, pages)
    check_ranking(site, t, pages)
    check_coverage(site, t, pages)
    check_terms(site, pages)
    check_links(site, pages)
    check_rebuild(site)
    print(f"\n{len(failures)} failed" if failures else "\nall checks pass")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
