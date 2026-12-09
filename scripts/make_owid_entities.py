"""Write planning/owid_entities.csv: S003 code -> the labels it has -> OWID's entity name.

OWID's do-file exports S003's value labels, which the publishers' merge syntax defines
(`lab def S003`); OWID's meadow step strips trailing spaces and its garden step maps the
names through countries.json. So the merge syntax's label, through countries.json, is OWID's
entity. The pdt-wvs and pdt-evs labels come from each repo's S003 page (docs/variables/S003.html),
the only place the codes' labels are published (planning/issues.md, 2026-12-09).

Inputs, all read only: the merge-syntax zip in ~/pdt-wvs/data/raw, OWID's countries.json at
owid/etl 59cc3b8 (data/owid_etl_59cc3b8/), and the two repos' pages.
"""
import csv, html, json, re, zipfile
from pathlib import Path

HOME = Path.home()
ROOT = Path(__file__).resolve().parents[1]
ZIP = HOME / "pdt-wvs/data/raw/F00011423-EVS_WVS_Merge_Syntax_stata.zip"
COUNTRIES = ROOT / "data/owid_etl_59cc3b8/integrated_values_surveys.countries.json"


def merge_labels():
    with zipfile.ZipFile(ZIP) as z:
        name = next(n for n in z.namelist() if n.endswith(".do"))
        text = z.read(name).decode("utf-8").replace("\r", "")
    block = re.search(r"lab def\s+S003\s*\n(.*?);", text, re.S).group(1)
    return {int(c): lab.rstrip() for c, lab in re.findall(r'^\s*(\d+)\s+"([^"]*)"', block, re.M)}


def site_labels(repo):
    t = (HOME / repo / "docs/variables/S003.html").read_text()
    t = re.search(r"<table.*?</table>", t, re.S).group(0)      # the first table is the codes and labels
    out = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cells = [html.unescape(re.sub("<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) >= 2 and cells[0].lstrip("-").isdigit():
            out[int(cells[0])] = cells[1]
    return out


def main():
    ml, wvs, evs = merge_labels(), site_labels("pdt-wvs"), site_labels("pdt-evs")
    owid = json.loads(COUNTRIES.read_text())
    codes = sorted(set(ml) | {c for c in wvs if c > 0} | {c for c in evs if c > 0})
    with open(ROOT / "planning/owid_entities.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["S003", "merge_syntax_label", "wvs_label", "evs_label", "owid_entity"])
        for c in codes:
            m = ml.get(c, "")
            w.writerow([c, m, wvs.get(c, ""), evs.get(c, ""), owid.get(m, owid.get(m.strip(), ""))])
    print(len(codes), "codes")


if __name__ == "__main__":
    main()
