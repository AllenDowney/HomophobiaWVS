"""Read Table A.2 of the Global Acceptance Index 2021 report into data/gai/ (gitignored), for a local check only.

    python scripts/gai_table_a2.py data/gai/gai2021.pdf

The report (Flores, A. R. 2021. Social Acceptance of LGBTI People in 175 Countries and Locations, 1981 to 2020.
Williams Institute, UCLA) has no licence, and the site says "All content copyright (c) The Williams Institute".
So no GAI value is published from this repo (planning/estimates_v01.md, section 9, finding 14). Table A.2 (2017-2020
averages, 0-10) is read here only so build_estimates.py can state the rank correlation with our trend.
Fetched 2026-12-13 from https://williamsinstitute.law.ucla.edu/wp-content/uploads/Global-Acceptance-Index-LGBTI-Nov-2021.pdf
(SHA-256 842734ae8300168cb9ed52eeb79959eec4b3fb3576c1debc995dbd71f651f465). Needs pdftotext (poppler).
Writes data/gai/gai2021_tableA2.csv: gai_rank, gai_country, gai_2017_2020.
"""
import re, subprocess, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# names the layout wraps over two lines, by rank (read from the page)
WRAPPED = {38: "Czech Republic", 45: "Northern Cyprus", 65: "Dominican Republic", 73: "Trinidad and Tobago",
           98: "Saint Kitts and Nevis", 108: "Saudi Arabia", 114: "Antigua and Barbuda", 127: "Republic of the Congo",
           132: "Sao Tome and Principe", 133: "North Macedonia", 144: "Bosnia and Herzegovina", 157: "(wrapped, unread)",
           158: "Nagorno-Karabakh"}


def main(pdf):
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout.splitlines()
    i = next(k for k, l in enumerate(txt) if l.startswith("Table A.2."))
    ent = {}
    for l in txt[i:i + 170]:
        for m in re.finditer(r"(?:(?<=\s)|^)(\d{1,3})\s{2,}(\S.*?)??\s*(\d\.\d{1,2}|\d)(?=\s{2,}|\s*$)", l):
            ent[int(m.group(1))] = ((m.group(2) or "").strip(), float(m.group(3)))
    assert sorted(ent) == list(range(1, 176)), "Table A.2 should rank 175 countries"
    for k, v in WRAPPED.items():
        ent[k] = (v, ent[k][1])
    out = ROOT / "data" / "gai" / "gai2021_tableA2.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([(k, n, v) for k, (n, v) in sorted(ent.items())], columns=["gai_rank", "gai_country", "gai_2017_2020"]).to_csv(out, index=False)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1])
