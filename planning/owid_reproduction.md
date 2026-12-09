# Reproducing Our World in Data's indicator

Task 2. Written 2026-12-09 by Claude (blue), before pdt-wvs and pdt-evs are built, so nothing here has been run yet. The plan is PublicDataToolkit's `planning/wvs_homosexuality.md`, Step 3.

The target is OWID's "Share of people who think homosexuality is never or rarely justified", short name `never_just_agg_homosexuality`.

## Sources

**OWID's code** comes from https://github.com/owid/etl at commit `59cc3b8607309634194595b1e4869fb1cc4aa27d` (master on 2026-12-09). The snapshot directory last changed in `d9e42c8` (2026-06-03). Local copies are in `data/owid_etl_59cc3b8/`, which is gitignored.

| File | Role |
|---|---|
| `snapshots/ivs/2025-06-27/ivs_create_file.do` | Stata. Collapses the IVS microdata to country × year shares. |
| `snapshots/ivs/2025-06-27/integrated_values_surveys.csv.dvc` | The snapshot's metadata: versions, dates, citation. |
| `etl/steps/data/garden/ivs/2025-06-27/integrated_values_surveys.py` | The garden step: the changes after the collapse. |
| `etl/steps/data/garden/ivs/2025-06-27/integrated_values_surveys.meta.yml` | The indicator's title, description and display settings. |
| `etl/steps/data/garden/ivs/2025-06-27/integrated_values_surveys.countries.json` | Maps country names to OWID's names. |

**OWID's published values** are in `data/owid_never_just_agg_homosexuality.csv`, which is gitignored. They were fetched on 2026-12-09 at 15:45 UTC from https://ourworldindata.org/grapher/share-of-people-who-think-homosexuality-is-never-justified.csv?v=1&csvType=full&useColumnShortNames=true.
- The file has 411 rows covering 116 entities. All have ISO3 codes except Northern Ireland.
- Rows per year: 1984 23, 1993 43, 1998 52, 2004 69, 2010 78, 2014 58, 2022 89.
- The values are percentages to 5 decimals.
- The chart's metadata (`data/owid_never_just_agg_homosexuality.metadata.json`) gives `lastUpdated` 2025-06-27, indicator id 1076555, and the annotation "United Kingdom: England, Scotland, and Wales".

**The merge syntax** is `EVS_WVS_Merge Syntax_stata.do`, from `~/pdt-wvs/data/raw/F00011423-EVS_WVS_Merge_Syntax_stata.zip`. Its header gives the date as Cologne/Madrid 2024/09/23, its changelog goes up to v4.1, and the file in the zip is dated 2026-02-14.

## What OWID computes

All of this comes from `ivs_create_file.do` unless a step says otherwise.

1. **Build the IVS.** OWID runs the publishers' merge syntax and opens `Integrated_values_surveys_1981-2022.dta`.
2. **Keep five variables.** OWID keeps S002VS, S002EVS, S003, S017 and the question variables, F118 among them.
3. **Assign the year.** Each survey gets the last year of its wave:

   | Source | Wave | Year |
   |---|---|---|
   | WVS (S002VS) | 1, 2, 3, 4, 5, 6, 7 | 1984, 1993, 1998, 2004, 2010, 2014, 2022 |
   | EVS (S002EVS, used where S002VS is missing) | 1, 2, 3, 4, 5 | 1984, 1993, 2004, 2010, 2022 |

   S002VS is missing for every EVS respondent, not only some. The merge syntax renames EVS's `s002vs` to `S002vs` with a lowercase "vs", and its final `keep` lists only `S002VS`, so EVS respondents always take the S002EVS mapping. The EVS values of `s002vs` would give the same years: EVS 3 (1999–2001) falls in WVS wave 4, EVS 4 (2008–10) in wave 5, and EVS 5 (2017–21) in wave 7. This needs checking against the data.
4. **Decide who counts.** The do-file runs `keep if F118 >= 1`, then drops `.c`, `.d` and `.e`. The merge syntax had recoded the publishers' -1 to -5 as `.a` to `.e`.
   - The denominator is the answers 1–10, plus `.a` (-1, don't know) and `.b` (-2, no answer).
   - Excluded: `.c` (-3, not applicable), `.d` (-4, not asked in survey) and `.e` (-5, other missing).
   - System missing `.` is also kept, because in Stata `.` is greater than every number. Whether any F118 values are `.` after the merge is to be checked. Codes below -5 aren't recoded by the merge; any such codes would be dropped by `>= 1`.
5. **Code the indicator.** `never_just_agg_F118` is 1 if F118 ≤ 4, else 0. DK, no answer and `.` get 0.
6. **Collapse.** The do-file runs `collapse (mean) never_just_agg_F118 [w=S017], by(year country)`.
   - The weight is S017 only, as an analytic weight (collapse's default). Respondents with S017 = 0 ("Dropped by weighting") or with S017 missing add nothing.
   - **Duplicate surveys are pooled, not averaged.** Where a country has more than one survey in a year, such as a WVS and an EVS survey in the same wave, their respondents go into one weighted mean. Each survey counts by its sum of S017, and since S017 is scaled to each survey's sample size, that is roughly its N. The plan and the review say "averaged"; this is the precise rule.
7. **Export.** Each share is multiplied by 100, and `export delimited` writes S003's value labels (country names), not its codes.
8. **Apply the garden step** (`integrated_values_surveys.py`):
   - `drop_indicators_and_replace_nans` replaces **every 0 with null** in the share columns, except the DK and no-answer columns. A country-year where no one chose 1–4 vanishes rather than showing 0.
   - Country names are mapped through `countries.json`.
   - Rows whose every share is null are dropped.
   - `sanity_checks` asserts that the never, neutral, always, DK and no-answer shares add up to 100 ± 0.5, and changes nothing.
   - No other step changes `never_just_agg_homosexuality`. The 1-decimal display is set in `meta.yml` (`numDecimalPlaces: 1`); the CSV isn't rounded.

## File versions

| | OWID | This project |
|---|---|---|
| WVS Trend File | cited as "Version 4.0.0, doi:10.14281/18241.27", `date_published` 2024-06-30, accessed 2025-06-27 | `Trends_VS_1981_2022_stata_v4_1` (pdt-wvs) |
| EVS Trend File | ZA7503 v3.0.0, doi:10.4232/1.14021 | the same (pdt-evs) |
| Merge syntax | not recorded | v4.1, 2024/09/23 |

**The known gap may not be one.** The merge syntax describes `Trends_VS_1981_2022_stata_v4_1.dta` as "Version: v4.0.0 (2024-06-24)". OWID's `date_published` (2024-06-30) is the plan's date for v4.1. OWID accessed the data in June 2025, when v4.1 was current. So OWID most likely used the same file under the name "v4.0.0".

The reproduction treats this as an open question. Uniform agreement would support "same file". Differences confined to a few surveys would point to a real version difference, to be checked against the WVS release notes.

## The procedure in our terms

Step 1 of the plan records the exact variable names and codes in pdt-wvs and pdt-evs. The steps here follow the merge syntax and OWID, and will be adjusted to what `USING.md` says.

1. **Load each file.** Each load uses `pdt.load` with the toolkit pinned to its tag and the version recorded:
   - `load("~/pdt-wvs", ["S001", "S002VS", "S003", "S017", "F118"], ...)`, adding S002EVS if the WVS file has it;
   - `load("~/pdt-evs", ["S001", "S002EVS", "S003", "S017", "F118"], ...)`.
2. **Build the IVS.** Stack the two frames in the merge syntax's order, EVS first, then WVS. For these variables, the merge syntax changes only two things:
   - it recodes -1 to -5 into `.a` to `.e`;
   - it sets "not asked" (-4) for variables that only one file has. That doesn't apply to F118, which both files have.

   Record the merge syntax's version, and the build's row counts by S001 against each file's.
3. **Assign the year.** Map S002VS to the year where it's present. Elsewhere, which means every EVS respondent, map S002EVS.
4. **Code the indicator.** Count as `y = 1` when F118 is 1–4, and as `y = 0` when F118 is 5–10, don't know or no answer. Drop not applicable, not asked and other missing.
5. **Pool.** Compute the share as Σ S017·y / Σ S017 by (year, S003), across all surveys in the cell. Also keep N, the unweighted count of respondents in the denominator, and the number of surveys in the cell.
6. **Finish as OWID does.** Multiply by 100, drop exact zeros, and match OWID's entities. S003 should be ISO 3166 numeric (Step 1 checks this): match on ISO3 through it, with Northern Ireland by name and OWID's "United Kingdom" = Great Britain.
7. **Compare.** Join with `data/owid_never_just_agg_homosexuality.csv` on (entity, year), then report:
   - the differences;
   - the cells on one side only;
   - N and the survey count for each.

**Stopping rule** (from the plan): within 1 point of OWID wherever the country-year N is over 500. Each larger difference is explained, for example by version, by duplicate pooling, by the zero-to-null step or by a coding difference. A cell present on only one side is also explained.

**After the match,** vary one choice at a time, as the plan's Step 3 says: fieldwork year (S020), DK and no answer dropped, the recorded duplicate rule, and OWID's other thresholds.

## What building the IVS needs from pdt.load

The merge itself is simple: an append, then a recode of the missing codes. What matters is that `pdt.load` gives back everything the do-files read.

| Need | Why | Check when the repos exist |
|---|---|---|
| Don't know, no answer, not applicable, not asked and other missing **stay distinct** in F118 | OWID keeps DK and no answer in the denominator and drops the other three | Does `load` turn missing codes into NA? If so, is there a way to keep the publisher's codes (-1 to -5), or the kind of each missing value? |
| System missing stays distinguishable from the coded missing values | OWID counts `.` in the denominator | Does any F118 come back blank with no code? |
| S002VS, S002EVS and S001 for every respondent | The year mapping and the stacking | Does pdt-evs have its `s002vs`? Does pdt-wvs have S002EVS? |
| S003 with its labels, ideally ISO 3166 numeric | Country identity across the two files, and the match to OWID | Do the two repos use the same codes for the same country, including Germany, Great Britain, Northern Ireland and Serbia? |
| S017 as published, zeros included | The weight | Are zero weights kept? |
| The same name for F118 in both repos, or a documented link | The stacking | Do the names match across the two repos? |
| Each file's version in the load report | Recording the build | Does the report give the version? |

Problems with pdt-wvs or pdt-evs go to `planning/issues.md`.
