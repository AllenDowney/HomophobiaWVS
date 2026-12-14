# Issues for pdt-wvs and pdt-evs

Each entry: date, repo, what was asked, what came back, what was expected, evidence, workaround, status.

## 1. pdt-wvs: Sweden 1996's F118 looks reverse-coded (2026-12-09; closed 2026-12-09)

- **Asked:** F118 for every WVS survey, `load("~/pdt-wvs", ["S003", "S025", "S017", "F118", "X003"], missing=...)` (pdt-wvs 7c2f0a7, file `Trends_VS_1981_2022_stata_v4_1.dta`, "4-0-0 (2026-02-14)").
- **Came back:** for Sweden's 1996 survey (S025 7521996, WVS wave 3), 34.6% answer 1 ("never justifiable") and 11.4% answer 10. OWID's share for F118 in 1–4 in this cell (Sweden, 1998) is 20.61447. Ours is 54.60852. With the scale reversed (11 − F118), ours is 20.61447, OWID's value to the last digit.
- **Expected:** the scale running the same way as in Sweden's other surveys. In every other Swedish survey (WVS 2006 and 2011; EVS 1982, 1990, 1999, 2009, 2017), F118 falls with age (r from −0.08 to −0.28). In this one it rises (r = +0.22; mean 3.5 under 30, 5.5 at 60 and over). Across the 446 WVS and EVS surveys with over 100 answers, this is the largest positive correlation; the next is Indonesia 2018 (+0.07). Sweden's 1-4 share is 50% in 1990 (EVS) and 16% in 1999 (EVS): 20.6% fits between them, 54.6% doesn't.
- **Reading:** OWID used v4.0.0 as offered in June 2025. The file re-issued on 2026-02-14 seems to have this survey's F118 reversed, and the 2025 copy didn't. No release notes say what changed in the re-issue. This is the only one of OWID's 412 cells that differs.
- **Evidence to look for:** WVS wave 3's own file for Sweden (WV3), or the 2025 copy of the trend file. Other 10-point items of this survey (F114–F123) would show whether the whole battery is reversed; only F118 is in the slice.
- **Confirmed:** pdt-wvs 9b1d150 found the whole justifiability battery of this survey reversed (the repo_note on F118; `load` prints it). The toolkit can't yet correct some rows only, so pdt-wvs returns the published values.
- **Workaround:** `ivs/build.py` reverses F118's valid codes (11 − x) for S001 2 and S025 7521996 (`corrected=True`, the default). The OWID reproduction runs with `corrected=False` and, corrected, matches all 412 cells. Remove it when pdt-wvs applies the correction.
- **Closed:** pdt-wvs documents the reversal in its note on F118 (9b1d150). A scan of all 306 WVS surveys found no other reversal (pdt-wvs 65396fe). The workaround stays until the toolkit can correct some rows only.
- **Further evidence (2026-12-14, Task 11):** in the measurement record's known-answer reads, both the extractor and the checker found that the Swedish national questionnaire (WVS document 8211, battery V192-202, item 197) prints the end label for "can always be justified" over code 1 and the label for "can never be justified" over code 10, the reverse of the wave 3 master. Both recorded scale_direction reversed_from_master, and the two reads agree. These are agent-checked reads, not a person's check. If they hold, the reversed codes in the 2026-02-14 file follow the national questionnaire's own coding, and the 2025 copy had harmonized them to the master's direction. The workaround is unaffected: either way, 11 − x puts the survey on the master's scale.

## 2. Toolkit: no documented way to get a variable's code labels (2026-12-09, open; next toolkit batch)

- **Asked:** S003's codes and their labels (country names), to map countries to OWID's names.
- **Came back:** `load` returns codes; its report gives each variable's label, not its codes' labels. `pdt search --filter '{"name": "S003"}'` returns the variable's label only. USING.md, agent/index.md and agent/SKILL.md name no way to get value labels in code.
- **Expected:** a documented way to get each code's label in code, for example a `labels=` option on `load` or a records accessor.
- **Workaround:** `scripts/make_owid_entities.py` parses the first table of `docs/variables/S003.html` in each repo.

## 3. pdt-wvs and pdt-evs: S025 is unique within one file, not across the two (2026-12-09, open; next toolkit batch)

- **Asked:** the number of surveys pooled in each country-year of the IVS, counted as distinct S025.
- **Came back:** a WVS survey and an EVS survey of the same country and year share S025 (its code is country and year, e.g. 7521999), so counting S025 undercounted them (32 cells against 36 that combine both files).
- **Expected:** each USING.md (or a caution) to say that S025 identifies a survey only within its file; across the two, a survey is (S001, S025).
- **Workaround:** `ivs/owid.py` counts surveys as (S001, S025).

## 4. pdt-wvs: four surveys use only some of F118's ten codes (2026-12-09; closed 2026-12-09)

- **Asked:** F118's distribution per survey (`notebooks/ordinal_view.ipynb`, pdt-wvs 9b1d150).
- **Came back:** four WVS surveys use only some of the codes 1–10, with whole categories empty between used ones:

  | Survey | Codes used (share of valid answers) |
  |---|---|
  | Korea 1990 (S025 4101990) | 1 (89.9%), 6 (8.8%), 10 (1.3%) only |
  | India 2006 (3562006) | 1, 4, 6, 8, 10 |
  | Venezuela 2021 (8622021) | 1, 3, 5, 8, 10 |
  | India 2001 (3562001) | mostly 1, 3, 5, 7, 10; 2, 6 and 9 under 1% |

- **Expected:** answers spread over the 1–10 card, or a note that these surveys asked a shorter scale and how it was mapped to 1–10.
- **Why it matters:** every threshold depends on the mapping. In Korea 1990, "1–4" is only "1", and "5–6" is only "6".
- **Evidence to look for:** the national questionnaires of these surveys in the WVS documentation.
- **Closed:** pdt-wvs 65396fe documents them in its notes on F118:
  - India 2001 and 2006 asked a five-point spoken scale, and India's item reads "physical relations between people of the same sex", not "homosexuality";
  - Korea 1990 has three values in the original wave file;
  - Venezuela 2021 is undocumented.
- **Handling here:**
  - The four surveys stay in the OWID reproduction and its variations, because OWID uses them.
  - They are left out of threshold comparisons and the Step 5 accounting.
  - They are drawn hollow in Step 4's figures.

## 5. pdt-wvs: three early surveys have no age or year of birth (2026-12-09; closed 2026-12-09)

- **Asked:** X003 (age) and X002 (year of birth), every WVS survey (pdt-wvs 9b1d150).
- **Came back:** WVS Finland 1981 (S025 2461981), Hungary 1982 (3481982) and South Korea 1982 (4101982) have no valid age or year of birth for any respondent.
- **Expected:** ages, or a note in pdt-wvs that the trend file has none for these surveys and why.
- **Why it matters:** these surveys can't enter age or cohort analyses, so the country rule doesn't count them ([country_rule.md](country_rule.md)).
- **Workaround:** none needed; they count for trends at the country level only.
- **Closed:** confirmed in pdt-wvs 65396fe (notes on X001, X002 and X003). These surveys asked no age, and Finland 1981 asked no sex either.

## 6. pdt-evs and pdt-wvs: Hungary 1998–99, two surveys a year apart disagree by 31 points (2026-12-09; closed 2026-12-09)

- **Asked:** F118 for Hungary's surveys (pdt-evs cefd588, pdt-wvs 65396fe).
- **Came back:** the share answering 1–4, among those who answered:
  - EVS 1999 (S025 3481999, n 941): 94.6%; 89% answer 1, 2% answer 5 and 1% answer 10.
  - WVS 1998 (3481998, n 586): 63%; 46% answer 1, 16% answer 5 and 9% answer 10.

  Hungary's other surveys run EVS 1991 at 78%, EVS 2008 at 67%, WVS 2009 at 55% and EVS 2018 at 60%. EVS 1991 is also unusual: 73% at 1 and 13% at 10, few in between, and almost no age gradient (r −0.03, against −0.15 to −0.27 in the later surveys). Neither survey looks reversed: in both, the 1–4 share falls with age, as elsewhere.
- **Expected:** a gap of about the size of the house effect (median EVS − WVS within countries, 4.1 points), not 31 points.
- **Why it matters:** this pair gives Hungary's largest change within cohorts (EVS 1991–1999: +15.4 points), and it sets Hungary's trajectory.
- **Evidence to look for:** the two surveys' questionnaires and show cards, mode and fieldwork notes in EVS's and WVS's documentation.
- **Workaround:** none; the surveys are used as published and the pair is named in the findings.
- **Closed:** pdt-evs 6e57dc1 explains it in its note on F118. EVS 1999 Hungary isn't reversed: its age gradient is negative, and reversing it would make it an outlier the other way. But its whole justifiability battery reads less accepting: all 14 items it shares with EVS 1991 are lower, and all 7 it shares with WVS 1998. The documentation gives no cause. Its questionnaire departed from the master in the neighbours battery, which is a hint, not evidence.
- **Handling here:**
  - The survey is kept and flagged in the figures.
  - Hungary's accounting is reported with and without its pairs.
  - The findings say that this one survey drives Hungary's within-cohort reversal.

## 7. pdt-wvs: Chile 2012's interview dates and fieldwork months disagree by a year (2026-12-11; noted in pdt-wvs c3a13c6)

- **Asked:** S012 (interview date), S020 (year of survey), S022 and S023 (fieldwork start and end), WVS Chile 2012 (S025 1522012), through pdt-wvs.
- **Came back:** S012 holds real interview days for each respondent, 1–19 December 2011, mostly 3–8 December. S020 is 2012, and S022 and S023 are both 201212.
- **Expected:** S012 within the fieldwork months, and both consistent with S020, or a note saying which is right.
- **Corrected reading** (orange, pdt-wvs c3a13c6): this file first said S012 was a single survey-level month, and that the age offset (S020 − X003 − X002 = 1 for 999 of 1,000) pointed to 2011. Both were wrong. The days are real. And an offset of exactly 1 for everyone also occurs in ten other surveys, four of them with S012 in S020's own year (South Korea 2018, Nigeria 2018, Thailand 2018, Taiwan 2019). So the offset marks a derived or shifted X002, not the interview year, and the file can't settle the date.
- **Why it matters:** it's a one-year difference in one survey, immaterial to the results.
- **Workaround:** the fieldwork-window rule (model_plan.md §11.6) drops all of Chile 2012's S012 dates as outside S022–S023, so the survey falls back to its fieldwork months: 2012.
- **Also noted by orange in pdt-wvs:** Brazil 2014 (a few S012 dates from 20111231, against fieldwork 201405) and Guatemala 2020 (S012 runs past S023). The window rule handles both. Guatemala isn't among the 55 countries.

**Related, smaller:**
- **WVS Czechia 1991:** S022 = S023 = 199009, so the fieldwork was in 1990, not S020's 1991. The model places it in 1990.

## 8. pdt-evs: S012 (interview date) isn't in the view; France and UK 1990 fieldwork start dates read 1999 (2026-12-11; closed 2026-12-11, pdt-evs 0a1cc7f)

- **Asked:** S012, S022 and S023 for every EVS survey, through pdt-evs.
- **Came back:**
  - **S012:** `pdt.load` reports "no variable S012" for pdt-evs. The raw EVS trend file has it, valid for about 65% of EVS respondents in 99 surveys (main's count on the raw file).
  - **S022 typos:** for France 1990 and the United Kingdom 1990, S022 (fieldwork start) is 199906, after S023 (199007 and 199009). This is almost certainly a typo for 199006.
- **Expected:**
  - S012 in the pdt-evs slice, as in pdt-wvs (where it matches the raw file: 106 of 306 WVS surveys, 33.8% of respondents);
  - a pdt-evs note on the two S022 values.
- **Why it matters:** the model places respondents at their interview year (model_plan.md §11.6). Without S012, EVS surveys get the middle of their fieldwork months, so respondents in surveys that span two years share one year. The S022 typos don't affect the model, which uses fieldwork months only where they are consistent.
- **Workaround:** S022/S023 for EVS until S012 is in the view.
- **Closed:** pdt-evs 0a1cc7f (release v3.0.0, PDT v0.6.1) has S012, valid for 65.3% of rows in 99 surveys. Its repo_note lists 15 surveys (4,749 rows) whose S012 falls outside S022–S023:
  - **Serbia 2018:** S012 agrees with the Method Overview, so S022/S023 are the wrong ones.
  - **Hungary 2008:** dates spread over all of 2008, possibly with days and months swapped.
  - **Others:** Finland 2009, Montenegro 2018, Turkey 2009, GB 2009 and Germany 2008.
  S022's repo_note gives June 1990 for France and Great Britain 1990, per the Method Overview. The data aren't corrected, so this repo applies both (model_plan.md §11.6).

## 9. pdt-wvs: no interview-language variable (S016) in the view (2026-12-14, open)

- **Asked:** the language in which each interview was conducted, per WVS survey, as a data-side input to the measurement record's right-document gate (measurement_record.md, section 3.2; Task 11). `load("~/pdt-wvs", ["S016"])`.
- **Came back:** `LoadError: no variable S016`. None of the 30 variables in pdt-wvs's records is an interview language.
- **Expected:** S016, or the trend file's equivalent, in the view. The Common EVS/WVS Dictionary that pdt-wvs ships (F00011424-Common_EVS_WVS_Dictionary_IVS.xlsx) lists S016, "Language in which interview was conducted", and also names wave-level sources for it ("language of interview (WVS/EVS numeric 3-digit) (Q110)" and an ISO 639-1 version).
- **Why it matters:** the gate checks that a national questionnaire is in a documented fieldwork language. Without the data's language, only the method reports and the listing titles say which languages were used, and those are documents the reads themselves choose from.
- **Workaround:** `scripts/data_checks.py inputs` leaves `interview_languages` empty, with its source marked "not in pdt-wvs (issue 9)". The gate then rests on the method report's statement of languages. Remove the workaround when S016 is in the view.
