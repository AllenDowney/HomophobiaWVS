"""Fetch UN World Population Prospects 2024 and derive adult population by country and year.

Source: United Nations, Department of Economic and Social Affairs, Population Division (2024).
World Population Prospects 2024, Online Edition. https://population.un.org/wpp/
File: WPP2024_PopulationByAge5GroupSex_Medium.csv.gz (estimates 1950-2023; Medium variant after).
Terms: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO); see planning/population_weights.md.

Writes (both gitignored, rebuilt by this script):
  data/wpp/WPP2024_PopulationByAge5GroupSex_Medium.csv.gz   the downloaded file
  data/wpp_pop15.csv   S003 (= WPP LocID, ISO 3166 numeric), year, pop15 (thousands, ages 15+), for the 55 countries
"""
import hashlib, sys, urllib.request
from pathlib import Path
import pandas as pd

URL = ("https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
       "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz")
raw = Path("data/wpp") / URL.rsplit("/", 1)[1]
if not raw.exists():
    raw.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(URL, raw)
print("sha256", hashlib.sha256(raw.read_bytes()).hexdigest())
w = pd.read_csv(raw, usecols=["LocID", "Location", "Time", "AgeGrpStart", "PopTotal", "Variant"], low_memory=False)
w = w[(w.Variant == "Medium") & (w.AgeGrpStart >= 15) & w.Time.between(1975, 2025)]
pop = w.groupby(["LocID", "Location", "Time"]).PopTotal.sum().reset_index()
cc = pd.read_csv("planning/coverage_countries.csv")
cc = cc[cc.passes]
out = cc[["S003", "country"]].merge(pop, left_on="S003", right_on="LocID", how="left")
missing = out[out.Location.isna()].country.tolist()
if missing:
    sys.exit(f"no WPP match for {missing}")
out = out.rename(columns={"Time": "year", "PopTotal": "pop15", "Location": "wpp_name"})[["S003", "country", "wpp_name", "year", "pop15"]]
out.to_csv("data/wpp_pop15.csv", index=False)
names = out.drop_duplicates("S003")
print(len(names), "countries;", (names.country != names.wpp_name).sum(), "with different names:")
print(names[names.country != names.wpp_name][["country", "wpp_name"]].to_string(index=False))
