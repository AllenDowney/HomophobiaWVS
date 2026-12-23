"""Put the country pages into the MyST build and check the combined site (jb/myst.yml explains the two parts).

    python scripts/assemble_site.py

Run by jb/Makefile after `jupyter-book build`. Reads site/ (from scripts/build_country_pages.py), jb/myst.yml and
jb/_build/html; copies site/ into jb/_build/html; then checks that:
  - no file from site/ replaces a file MyST wrote (MyST owns index.html; the country list is countries.html);
  - every file of site/ is in the build, byte-identical;
  - every url entry in the toc names a page in the build, and the toc lists each of the 78 countries once (the 55
    in countries.csv and the 23 in countries_more.csv);
  - the MyST pages exist: the home page and the post;
  - no author notes are left in the build.
Exits 1 on any failure.
"""
import filecmp
import shutil
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
OUT = ROOT / "jb" / "_build" / "html"
FAILS = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f": {detail}"))
    if not ok:
        FAILS.append(name)


def toc_entries(entries):
    for e in entries:
        yield e
        yield from toc_entries(e.get("children", []))


def main():
    if not SITE.is_dir() or not OUT.is_dir():
        sys.exit("build site/ and jb/_build/html first (make build in jb/)")
    ours = sorted(p.relative_to(SITE) for p in SITE.rglob("*") if p.is_file())
    clash = [str(p) for p in ours if (OUT / p).exists()]
    check("no country-site file replaces a file MyST wrote", not clash, ", ".join(clash[:10]))
    if FAILS:
        sys.exit(1)
    shutil.copytree(SITE, OUT, dirs_exist_ok=True)
    (OUT / ".nojekyll").touch()

    same = all(filecmp.cmp(SITE / p, OUT / p, shallow=False) for p in ours)
    check(f"every file of site/ is in the build, byte-identical ({len(ours)})", same)

    toc = yaml.safe_load((ROOT / "jb" / "myst.yml").read_text())["project"]["toc"]
    entries = list(toc_entries(toc))
    raw = [e["url"] for e in entries if "url" in e]
    check("the toc's url entries start with '/', so the theme adds BASE_URL and they don't resolve under the post's "
          "folder", all(u.startswith("/") and not u.startswith("/HomophobiaWVS/") for u in raw))
    urls = [u.lstrip("/") for u in raw]
    missing = [u for u in urls if not (OUT / u).is_file()]
    check(f"every url entry in the toc is a page in the build ({len(urls)})", not missing, ", ".join(missing))
    tab = ROOT / "estimates" / "tables"
    isos = sorted(list(pd.read_csv(tab / "countries.csv").iso3) + list(pd.read_csv(tab / "countries_more.csv").iso3))
    listed = sorted(u[:-5] for u in urls if len(u) == 8 and u[:3].isupper())
    check("the toc lists each of the 78 countries once (the 55 and the 23 more)", listed == isos and len(isos) == 78,
          f"missing {set(isos) - set(listed)}, extra {set(listed) - set(isos)}")
    check("the toc's country entries open in the same tab", all(e.get("open_in_same_tab") for e in entries if "url" in e))

    # The country pages link to these two (build_country_pages.MYST_LINKS); check_country_pages.py skips them.
    pages = {"home page": OUT / "index.html", "post": OUT / "acceptance-most" / "index.html"}
    for name, p in pages.items():
        check(f"MyST built the {name} ({p.relative_to(OUT)})", p.is_file())
    # MyST keeps HTML comments in the built page's source and its .json, though readers don't see them, so a
    # post's author notes would be published with it.
    noted = sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.suffix in {".html", ".json"}
                   and "remove before publishing" in p.read_text(errors="ignore"))
    check("no author notes in the build (\"remove before publishing\")", not noted, ", ".join(noted))
    print("\nall checks pass" if not FAILS else f"\n{len(FAILS)} failed")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
