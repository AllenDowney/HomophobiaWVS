"""Fetch the UN World Population Prospects 2024 population by single year of age, for the drift weights.

Source: United Nations, Department of Economic and Social Affairs, Population Division (2024).
World Population Prospects 2024, Online Edition. https://population.un.org/wpp/
Files: WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz (estimates) and
       WPP2024_PopulationBySingleAgeSex_Medium_2024-2100.csv.gz (Medium variant).
Terms: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO); see planning/population_weights.md.

Writes (gitignored, rebuilt by this script):
  data/wpp/<the two files>       the downloads
  data/wpp_pop_single.csv        S003 (= WPP LocID), iso3 (WPP's ISO3_code), year (1981-2060), age (0-100, 100 = 100+), pop (thousands,
                                 both sexes), for the 55 countries
"""
import hashlib, sys, urllib.request
from pathlib import Path
import pandas as pd

BASE = "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
FILES = ["WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz",
         "WPP2024_PopulationBySingleAgeSex_Medium_2024-2100.csv.gz"]
cc = pd.read_csv("planning/coverage_countries.csv")
cc = cc[cc.passes]
parts = []
for f in FILES:
    raw = Path("data/wpp") / f
    if not raw.exists():
        raw.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(BASE + f, raw)
    print(f, "sha256", hashlib.sha256(raw.read_bytes()).hexdigest())
    w = pd.read_csv(raw, usecols=["LocID", "ISO3_code", "Time", "AgeGrpStart", "PopTotal", "Variant"], low_memory=False)
    w = w[w.LocID.isin(cc.S003) & w.Time.between(1981, 2060)]
    print("  variants:", sorted(w.Variant.unique()), "years", w.Time.min(), "-", w.Time.max())
    parts.append(w)
w = pd.concat(parts)
missing = sorted(set(cc.S003) - set(w.LocID))
if missing:
    sys.exit(f"no WPP match for S003 {missing}")
out = w.rename(columns={"LocID": "S003", "ISO3_code": "iso3", "Time": "year", "AgeGrpStart": "age", "PopTotal": "pop"})
out = out.groupby(["S003", "iso3", "year", "age"], as_index=False)["pop"].sum().sort_values(["S003", "year", "age"])
assert out.groupby(["S003", "year"]).size().eq(101).all(), "expected ages 0-100 in every country-year"
out.to_csv("data/wpp_pop_single.csv", index=False)
print(out.S003.nunique(), "countries,", out.year.min(), "-", out.year.max())
