# Population weights: UN World Population Prospects 2024

Population-weighted pooling is the secondary analysis; equal-country pooling is primary (Allen, 2026-12-09 and 2026-12-11; [`model_plan.md`](model_plan.md) §7 and §7a).

## Source

| | |
|---|---|
| Publisher | United Nations, Department of Economic and Social Affairs, Population Division |
| Edition | World Population Prospects 2024 (the current edition on 2026-12-11; the 2026 file paths return 404) |
| File | `WPP2024_PopulationByAge5GroupSex_Medium.csv.gz`, from [https://population.un.org/wpp/](https://population.un.org/wpp/) |
| Server date | Last-Modified Fri, 13 Dec 2024 19:11:50 GMT |
| SHA-256 | `a04d7d1486a5eb2832cc812d599448f0a71e8ac9e1e7e6fa4066673d6a2487cd` |
| Fetched | 2026-12-11, by [`scripts/fetch_wpp.py`](../scripts/fetch_wpp.py) |
| Terms | Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO). Redistribution and adaptation are allowed with attribution. |

**Attribution, for the posts and any figure that uses the weights:** United Nations, Department of Economic and Social Affairs, Population Division (2024). *World Population Prospects 2024*, Online Edition.

The downloaded file and the derived table stay in `data/` (gitignored), rebuilt by the script. The terms would allow committing the derived table. It isn't committed because it's small and reproducible.

## What is derived

`data/wpp_pop15.csv` gives the population aged 15 and over (thousands) by country and year, 1975–2025, for the 55 countries. That is the surveys' age range. Years through 2023 are WPP estimates; 2024–2025 are the Medium variant.

The join is on the ISO 3166 numeric code: the IVS's S003 equals WPP's LocID. All 55 countries match. Five have different names, all spelling only: Russia (Russian Federation), United States (United States of America), South Korea (Republic of Korea), Turkey (Türkiye) and Taiwan (China, Taiwan Province of China).

## How the weights are used

In the population-weighted sweep, each country's per-decade period and cohort rates are weighted by its mean adult population over its own survey span, in place of equal weights.

**China and India dominate.** In 2010 they were 54% of the 55 countries' adult population (China 31%, India 24%). So the population-weighted result is largely a statement about those two countries. China has six surveys (1990–2018). India has four (1990, 1995, 2012, 2023), with a 17-year gap. India is also among the slowest-changing countries, and its item wording differs ("physical relations between people of the same sex"; [`exploratory_findings.md`](exploratory_findings.md)). The posts should say this wherever the weighted figure appears. The India-dropped sensitivity shows how much it matters.

## Single year of age, for the drift (Task 96)

The replacement-only drift in estimates v0.1 weights ages 18–89 by single year of age ([`estimates_v01.md`](estimates_v01.md) §3.5 and §9, finding 6). That needs WPP's single-year file, in place of splitting the 5-year groups.

| | |
|---|---|
| Publisher, edition, terms | As above: UN DESA Population Division, World Population Prospects 2024, CC BY 3.0 IGO |
| Files | `WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz` (estimates) and `WPP2024_PopulationBySingleAgeSex_Medium_2024-2100.csv.gz` (Medium variant) |
| URL | `https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/` followed by the file name |
| Server date | Last-Modified Fri, 13 Dec 2024 19:12:07 GMT (1950–2023); Fri, 13 Dec 2024 19:11:26 GMT (2024–2100) |
| SHA-256 | `f84c75789ccbd385122ad19bac70026d6306878442afbaa24e8e50a23b4bee2f` (1950–2023); `31804a296b663716236cd26c46415271cc9386fb3b2be56aff6467ad32283dc8` (2024–2100) |
| Fetched | 2026-12-13, by [`scripts/fetch_wpp_single.py`](../scripts/fetch_wpp_single.py) |

The script writes `data/wpp_pop_single.csv` (gitignored), with WPP's ISO3 code: population in thousands, both sexes, by S003, year (1981–2060) and single year of age (0–100, where 100 means 100+), for the 55 countries. All 55 match on LocID. Years through 2023 are estimates and later years the Medium variant, so a drift that runs past 2023 rests on WPP's projection.
