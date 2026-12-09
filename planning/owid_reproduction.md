# Reproducing Our World in Data's indicator

Task 2. Written 2026-12-09 by Claude (blue), before pdt-wvs and pdt-evs are built, so nothing here has been run yet. The plan is PublicDataToolkit's `planning/wvs_homosexuality.md`, Step 3. The spec was revised after a cold review; the triage is in [Review](#review).

The target is OWID's "Share of people who think homosexuality is never or rarely justified", short name `never_just_agg_homosexuality`.

## Sources

**OWID's code** comes from https://github.com/owid/etl at commit `59cc3b8607309634194595b1e4869fb1cc4aa27d` (master on 2026-12-09). The snapshot directory last changed in `d9e42c8` (2026-06-03). Local copies are in `data/owid_etl_59cc3b8/`, which is gitignored.

| File | Role |
|---|---|
| `snapshots/ivs/2025-06-27/ivs_create_file.do` | Stata. Collapses the IVS microdata to country × year shares. |
| `snapshots/ivs/2025-06-27/integrated_values_surveys.csv.dvc` | The snapshot's metadata: versions, dates, citation. |
| `etl/steps/data/meadow/ivs/2025-06-27/integrated_values_surveys.py` | Renames columns and strips trailing spaces from country names. Changes no values. |
| `etl/steps/data/garden/ivs/2025-06-27/integrated_values_surveys.py` | The garden step: the only value changes after the collapse. |
| `etl/steps/data/garden/ivs/2025-06-27/integrated_values_surveys.meta.yml` | The indicator's title, description and display settings. |
| `etl/steps/data/garden/ivs/2025-06-27/integrated_values_surveys.countries.json` | Maps country names to OWID's names. |
| `etl/steps/data/grapher/ivs/2025-06-27/integrated_values_surveys.py` | Passes the garden tables through unchanged. |

**OWID's published values** are in `data/owid_never_just_agg_homosexuality.csv`, which is gitignored. They were fetched on 2026-12-09 at 15:45 UTC from https://ourworldindata.org/grapher/share-of-people-who-think-homosexuality-is-never-justified.csv?v=1&csvType=full&useColumnShortNames=true.
- The file has 412 rows covering 116 entities.
- Rows per year: 1984 23, 1993 43, 1998 52, 2004 69, 2010 78, 2014 58, 2022 89.
- Codes: Kosovo (OWID_KOS) and Northern Cyprus (OWID_CYN) have OWID's own codes, Northern Ireland has none, and every other entity has an ISO3 code.
- Values run from 3.99 to 100. They are written to about 5 significant digits, with float32 artifacts such as 91.39999. The reason is that Stata's `export delimited, datafmt` writes each value in its display format (`%9.0g`).
- The chart's metadata (`data/owid_never_just_agg_homosexuality.metadata.json`) gives `lastUpdated` 2025-06-27, indicator id 1076555, and the annotation "United Kingdom: England, Scotland, and Wales".

**The merge syntax** is `EVS_WVS_Merge Syntax_stata.do`, from `~/pdt-wvs/data/raw/F00011423-EVS_WVS_Merge_Syntax_stata.zip`. Its header gives the date as Cologne/Madrid 2024/09/23, its changelog goes up to v4.1, and the file in the zip is dated 2026-02-14.

## What OWID computes

All of this comes from `ivs_create_file.do` unless a step says otherwise. Line numbers refer to the local copies.

1. **Build the IVS.** OWID runs the publishers' merge syntax and opens `Integrated_values_surveys_1981-2022.dta`. The merge syntax does three things that matter here:
   - it appends WVS to EVS;
   - it fills -4 ("not asked") for variables that only one file has, which doesn't touch F118;
   - in section (3.4), it recodes -1, -2, -3, -4 and -5 to `.a` to `.e` in every numeric variable, including F118, S017, S003, S002VS and S002EVS.
2. **Keep the variables needed.** OWID keeps S002VS, S002EVS, S003 and S017, plus the question variables, F118 among them.
3. **Assign the year.** Each survey gets the last year of its wave (do:155–169):

   | Source | Wave | Year |
   |---|---|---|
   | WVS (S002VS) | 1, 2, 3, 4, 5, 6, 7 | 1984, 1993, 1998, 2004, 2010, 2014, 2022 |
   | EVS (S002EVS, used where `S002VS == .`) | 1, 2, 3, 4, 5 | 1984, 1993, 2004, 2010, 2022 |

   S002VS is missing for every EVS respondent, not only some. The merge syntax renames EVS's `s002vs` to `S002vs` with a lowercase "vs" (m.do:121), and its final `keep` lists only `S002VS` (m.do:7855); its own changelog says the opposite (m.do:44). The EVS values of `s002vs` would give the same years: EVS 3 (1999–2001) falls in WVS wave 4, EVS 4 (2008–10) in wave 5, and EVS 5 (2017–21) in wave 7. This needs checking against the data.

   Stata's `== .` is false for `.a`–`.e`. A respondent whose S002VS is coded missing (-1 to -5) would get no year and form a group of its own. The reproduction asserts that none exist.
4. **Decide who counts** (do:818–822). The do-file runs `keep if F118 >= 1`, then drops `.c`, `.d` and `.e`. In Stata, every missing value sorts above every number.
   - Counted: the answers 1–10, `.a` (-1, don't know) and `.b` (-2, no answer).
   - Excluded: `.c` (-3, not applicable), `.d` (-4, not asked in survey) and `.e` (-5, other missing), and any numeric code below 1, such as a code under -5.
   - System missing `.` is counted. Whether any F118 values are `.` after the merge is to be checked.
5. **Code the indicator** (do:823–824). `never_just_agg_F118` is 1 if F118 ≤ 4, else 0. DK, no answer and `.` get 0.
6. **Collapse** (do:846). The do-file runs `collapse (mean) ... [w=S017], by(year country)`.
   - The weight is S017 only, as an analytic weight (collapse's default). Respondents with S017 = 0 ("Dropped by weighting", m.do:7829) add nothing, and respondents with S017 missing are excluded.
   - A (year, country) cell whose weights are all zero or missing gives no row, or a missing value that the garden step drops.
   - **Duplicate surveys are pooled, not averaged.** Where a country has more than one survey in a year, such as a WVS and an EVS survey in the same wave, their respondents go into one weighted mean, and the do-file removes no duplicates. Each survey counts by its sum of S017.

     If S017 is scaled so each survey's weights sum to its sample size, pooling is close to weighting by N. That scaling is an assumption, not yet checked: the reproduction computes the sum of S017 by survey. The plan says "averaged"; this is the precise rule.
7. **Export** (do:2455–2466). Each share is multiplied by 100. `export delimited, datafmt` writes S003's value labels (country names) rather than its codes, and each value in its display format.
8. **Meadow step.** It renames the columns (F118 becomes `homosexuality`) and strips trailing spaces from country names.
9. **Garden step** (`integrated_values_surveys.py`):
   - `drop_indicators_and_replace_nans` replaces **every 0 with null** in the share columns, except the DK and no-answer columns. A country-year where no one chose 1–4 would vanish rather than show 0. This doesn't matter for this indicator unless the reproduction finds a 0: the published minimum is 3.99.
   - Country names are mapped through `countries.json`. Great Britain and United Kingdom both become United Kingdom; the file also maps Taiwan ROC, Hong Kong SAR, Macau SAR and the Dominican Republic's label.
   - Rows whose every share is null are dropped.
   - `sanity_checks` asserts that the never, neutral, always, DK and no-answer shares add up to 100 ± 0.5, and changes nothing.
10. **Grapher step.** It passes the data through. The 1-decimal display is set in `meta.yml` (`numDecimalPlaces: 1`); the CSV isn't rounded to it.

## File versions

| | OWID | This project |
|---|---|---|
| WVS Trend File | cited as "Version 4.0.0, doi:10.14281/18241.27", `date_published` 2024-06-30, accessed 2025-06-27 (csv.dvc) | `Trends_VS_1981_2022_stata_v4_1.dta`, whose own `version` column says "4-0-0 (2026-02-14)" with the same DOI (pdt-wvs 6c61c14) |
| EVS Trend File | ZA7503 v3.0.0, doi:10.4232/1.14021 | the same (pdt-evs) |
| Merge syntax | not recorded | v4.1, 2024/09/23 |

**The known gap is smaller than the plan says.** The file named v4_1 is v4.0.0 as re-issued on 2026-02-14: its own `version` column says "4-0-0 (2026-02-14)" and its DOI is v4.0.0's (pdt-wvs USING.md). The merge syntax calls it "Version: v4.0.0 (2024-06-24)" (m.do:16). OWID used v4.0.0 as offered in June 2025. No release notes say what, if anything, changed in the re-issue.

The reproduction treats this as an open question. Uniform agreement would support "same file". Differences confined to a few surveys would point to a real version difference, to be checked against the WVS release notes.

## The procedure in our terms

Step 1 of the plan records the exact variable names and codes in pdt-wvs and pdt-evs. The steps here follow the merge syntax and OWID, and will be adjusted to what `USING.md` says.

1. **Load each file.** Each load uses `pdt.load` with the toolkit pinned to its tag and the version recorded. Every missing type is mapped back to the publisher's code, so the -1 to -5 codes stay distinct and a null left over is a true blank (Stata's `.`). `load` recodes a code only when all of its types are mapped. pdt-wvs types -2 as both no_answer and refused, and -5 as both not_available and other (main, from orange, 2026-12-09), so all of them are listed:

   ```python
   MISSING = {"dk": -1, "no_answer": -2, "refused": -2, "inap": -3,
              "not_asked": -4, "not_available": -5, "other": -5}
   wvs = load("~/pdt-wvs", ["S001", "S003", "S017", "S025", "F118"], missing=MISSING)   # S002VS comes with every frame
   evs = load("~/pdt-evs", ["S001", "S002EVS", "S003", "S017", "S025", "F118"], missing=MISSING)
   ```

   pdt-evs's types are checked against this map when it's built; any type missing from the map becomes null and is caught by the next assertion. Assert that every missing type in each record is in `MISSING`.

   The WVS file has no S002EVS, which OWID's mapping doesn't need for WVS respondents.
2. **Build the IVS.** Stack the two frames as the merge syntax does, EVS first, then WVS. Apply section (3.4)'s recode to every variable used: -1 → DK, -2 → no answer, -3 → not applicable, -4 → not asked, -5 → other missing.

   Record the merge syntax's version, and the build's row counts by S001 against each file's. Assert three things:
   - S002VS holds only 1–7, or is blank for EVS;
   - S017 is never negative;
   - every S003 is a valid code.
3. **Assign the year.** Map S002VS to the year where it's present. Elsewhere, which means every EVS respondent, map S002EVS. Assert that every respondent gets one of the seven years.
4. **Filter and code**, in this order:

   ```
   keep = F118 in 1..10  or  F118 is DK  or  F118 is no answer  or  F118 is system-missing
   y    = 1 if F118 in 1..4 else 0          (over the kept rows)
   ```

   Not applicable, not asked, other missing and numeric codes below 1 are dropped.
5. **Pool.** Compute the share as Σ S017·y / Σ S017 by (year, S003), over kept rows with S017 present, and multiply by 100. For each cell, also keep:
   - **N**: the unweighted number of kept respondents, across all surveys pooled in the cell;
   - the number of surveys (S025) in the cell;
   - the sum of S017 by survey, to check the weight-scaling assumption in step 6 above.
6. **Finish as OWID does.** Drop cells whose share is exactly 0 or undefined (0/0). Then map S003 to OWID's entity names with an explicit table, `planning/owid_entities.csv`, in a code → label → OWID entity form, built from S003's labels and `countries.json`.
   - Match by code, not by ISO3: S003 codes such as 909 (Northern Ireland), 915 (Kosovo) and 197 (Northern Cyprus) aren't ISO 3166, and OWID gives Kosovo and Northern Cyprus its own codes.
   - OWID's "United Kingdom" is Great Britain (826), without Northern Ireland.
7. **Compare.** Join with `data/owid_never_just_agg_homosexuality.csv` on (entity, year). For each cell, record ours, OWID's, the difference, N and the number of surveys. Values that agree to 0.001 points count as equal, since OWID's values carry float32 and display-format rounding.

**Stopping rule** (from the plan, made exact):
- A cell **passes** if |ours − OWID's| ≤ 1.0 point, or if its N is 500 or less.
- The reproduction is **done** when every cell with N > 500 passes, and every other discrepancy has a one-line explanation in the results table. That covers each failing cell, each cell with N ≤ 500 that differs by more than 1 point, and each cell present on only one side.
- An explanation names a cause found in the data or the code, such as the file version, duplicate pooling, the zero-to-null step, a coding difference or the entity mapping. "Unknown" is allowed only for cells with N ≤ 500.

**After the match,** vary one choice at a time, as the plan's Step 3 says: fieldwork year (S020), DK and no answer dropped, the recorded duplicate rule, and OWID's other thresholds.

## What building the IVS needs from pdt.load

The merge itself is simple: an append, then a recode of the missing codes. What matters is that `pdt.load` gives back everything the do-files read.

| Need | Why | Check when the repos exist |
|---|---|---|
| Don't know, no answer, not applicable, not asked and other missing **stay distinct** in F118 | OWID keeps DK and no answer in the denominator and drops the other three | **pdt-wvs: yes**, with `missing=` mapping every type (step 1). pdt-evs: to check. |
| System missing stays distinguishable from the coded missing values | OWID counts `.` in the denominator | With every type mapped, a null is a true blank. Count them in each file. |
| S002VS, S002EVS and S001 for every respondent | The year mapping and the stacking | **pdt-wvs:** S002VS in every frame; no S002EVS (not needed). pdt-evs: does it have S002EVS, and its `s002vs`? |
| S003 with its labels | Country identity across the two files, and the entity table | **Same codes in both** (main, 2026-12-09): Germany 276, Northern Ireland 909, Serbia 688, Great Britain 826, though labeled "United Kingdom" in WVS and "Great Britain" in EVS. Kosovo (915) is EVS-only. The entity table keys on the code. |
| S017 as published, zeros included | The weight | **pdt-wvs:** S017 has no zeros. (S019 has zeros in GB and NI 2022; not used.) pdt-evs: to check. |
| S025, the survey id | Counting the surveys pooled in a cell | Is S025 in both repos? |
| The same name for F118 in both repos, or a documented link | The stacking | Do the names match across the two repos? |
| Each file's version in the load report | Recording the build | Does the report give the version? |

Problems with pdt-wvs or pdt-evs go to `planning/issues.md`.

**Known in pdt-wvs:**
- F118 is "not asked" (all -4) in 15 of its 306 surveys, which give no cell, as in OWID.
- Colombia has two wave-3 surveys (1997 and 1998). OWID pools them as the 1998 cell.

## Results

Run on 2026-12-09 with pdt 0.6.1, pdt-wvs 7c2f0a7 and pdt-evs cefd588, in [`notebooks/owid_reproduction.ipynb`](../notebooks/owid_reproduction.ipynb). The per-cell table is `data/owid_comparison.csv`, which is gitignored.

**The reproduction meets the stopping rule. Every cell is matched, and the one discrepancy is explained.**

| | Cells |
|---|---|
| OWID's cells | 412 |
| Ours | 412 |
| On one side only | 0 |
| Equal to 0.001 points | 411 |
| Within 1 point | 411 |
| N over 500 | 404 |
| Fail the rule | 1 (Sweden 1998, explained below) |
| Pooled from more than one survey | 37: 36 WVS + EVS, and Colombia's two WVS wave-3 surveys |

**Sweden 1998** (WVS 1996, N 1,009) is 54.61 here and 20.61 in OWID. Reversing the 1–10 scale gives 20.61447, OWID's value to the last digit. So the file OWID used in 2025 had this survey's F118 the other way round from the file re-issued on 2026-02-14.

The re-issue looks wrong. In this survey F118 rises with age (r = +0.22), while in all seven other Swedish surveys it falls (r from −0.08 to −0.28). This is logged as [issue 1](issues.md).

**With Sweden 1996 corrected,** all 412 cells match. pdt-wvs confirmed that the survey's whole justifiability battery is reversed (pdt-wvs 9b1d150), and the project reverses F118 for it (`ivs/build.py`, `corrected=True`, the default). The comparison against OWID uses `corrected=False`, and the notebook shows both.

**What the match confirms:**
- **Missing codes.** DK and no answer are in the denominator; not applicable, not asked and other missing are out. F118 has no true blanks in either file.
- **Weights.** S017 is the weight, and EVS 2008's 296 zero weights count for nothing.
- **Duplicates.** Duplicate surveys are pooled by respondent, and EVS's duplicate flag (S036, 578 respondents) is ignored. Our cells keep those respondents and match.
- **Years.** The wave-year mapping is confirmed, with EVS through S002EVS.
- **Countries.** The S003 → entity table ([`owid_entities.csv`](owid_entities.csv), 118 codes, built by `scripts/make_owid_entities.py`) is confirmed.
- **File versions.** Apart from Sweden 1996, the file re-issued on 2026-02-14 gives OWID's values for every survey with F118.

## Review

A cold review by a Sonnet agent, 2026-12-09, checked this spec against OWID's code, the merge syntax and the published CSV. It confirmed these:
- the year mapping and the S002VS rename;
- the filter and its Stata missing-value ordering;
- the indicator's coding;
- pooling, with no dedup;
- the export;
- the garden step's changes;
- the published row counts by year.

I checked its factual claims before triage.

| # | Finding | Decision |
|---|---|---|
| 1 | The CSV has 412 rows, not 411. | **Accepted.** Recounted: 412. Fixed. |
| 2 | Kosovo (OWID_KOS) and Northern Cyprus (OWID_CYN) have OWID's codes, not ISO3. Several S003 codes aren't ISO, and names differ (Taiwan ROC, Macau SAR, ...). | **Accepted.** Verified in the CSV. Matching now goes through an explicit S003 → OWID entity table, not ISO3. |
| 3 | OWID's values carry float32 and display-format rounding (`datafmt`). | **Accepted.** Equality means agreement to 0.001 points. |
| 4 | "S017 sums to each survey's N" was unsupported. | **Accepted.** Marked as an assumption, to be checked by summing S017 by survey. |
| 5 | The stopping rule left N, one-sided cells and "explained" undefined. | **Accepted.** N is the unweighted count of kept respondents across pooled surveys; the rule now covers one-sided cells and says what an explanation is. |
| 6 | Edge cases: all-zero weights, cells never asked, respondents with no year. | **Accepted.** Stated, with an assertion that every respondent gets a year. |
| 7 | The zero-to-null step only matters for a true 0. | **Accepted.** Noted; the published minimum is 3.99. |
| 8 | The meadow and grapher steps weren't checked. | **Accepted.** Fetched at the same commit: meadow renames and strips country names, grapher passes through. Neither changes values. |
| 9 | A coded-missing S002VS (`.a`–`.e`) fails `== .` and would get no year. | **Accepted.** The build asserts S002VS holds only 1–7 or blank. |
| 10 | Section (3.4)'s recode also touches S017 and S003. | **Accepted.** Applied to every variable used, with assertions. |
| 11 | v4.1's date of 2024-06-30 comes from the plan, not the files. | **Accepted.** Marked as inference; pdt-wvs's records will give the date. |
| 12 | The plan says duplicates are "averaged". | **Accepted.** This spec says pooled. The plan is main's document, so main is told rather than the plan edited here. |
