# Changelog

Versions follow the policy in the README: patch for fixes that change no published value beyond rounding, minor for new rows, columns or tables or updated fits, major for a change of definition, scale or key.

## 0.4.0 (2026-12-23)

23 more countries, in new tables; no 0.3.0 value changes ([../planning/coverage_options.md](../planning/coverage_options.md), "Decision after the check" and "Estimates 0.4.0 (build)"). Every 0.3.0 table is byte-identical except `calibration.csv`, which gains rows.

- New `countries_more.csv`, `trend_more.csv`, `surveys_more.csv` and `age_latest_more.csv`: 17 countries with three or more surveys over 10 or more years get trends from the per-country time model at the 55's settings (`coverage` `trend`). Azerbaijan, Croatia, Greece and Moldova get the wider offset prior, as the five sequential countries of the 55 do. 6 countries with two surveys 10 or more years apart get a point-to-point change with a 90% interval (`coverage` `two_survey`). All 23 get the latest level and the 18–29 minus 70+ gap.
- Of the 17, 8 rise, 1 falls (Kyrgyzstan) and 8 are unclear. Of the 6, 3 rise and 3 are unclear.
- The 23 are in no group or pooled table: who_changed, within_cohort, drift, offsets, period_turn, cohorts and two_models cover the 55, as before.
- New `calibration.csv` rows `short_series_*`: the short-series check of the time model and of the two-survey change.
- README: the sentence on within-cohort directions now counts the 50 countries with a stated change (35 rise, 15 unclear). It used to say 37 and 18, counting the five sequential countries, whose change isn't stated. The title no longer names a count of countries ("Acceptance of homosexuality across countries"), and text that meant the 55 says so.
- `scripts/fit_time.py` takes `--cells`; the 55's fits are unchanged.

## 0.3.0 (2026-12-17)

New tables and columns; no 0.2.2 value changes ([../planning/period_cohort.md](../planning/period_cohort.md), sections 7.3 and 10).

- New `within_cohort.csv`: change within birth cohorts, in points per decade. It has a row for each of the 55 countries, each of the four groups and the mean of all 55, with and without the switch to web or mail. On average across the 55, +5.2 [4.7, 5.8]. Of the 55 countries, 37 rise and 18 are unclear. `change_stated` is 0 for the five countries whose programs came one after the other.
- New `cohorts.csv`: 346 lines, one per country and birth decade from the 1920s to the 1980s, by year, from the production age-period-cohort fit (7,987 rows). Markers are survey years with 30 or more respondents born in the decade, counted by single birth year; `respondents` gives the count at each marker.
- New `two_models.csv`: the 10 surveys where the birth-decade lines and the trend differ enough for the site's note.
- New `period_turn.csv`: the common period curve's slopes over 1990–98, 1998–2007 and 2007–18, its bends, and the largest bend, at 1999.
- New `survey_details.csv`: for each of the 320 surveys used, the share answering 7–10 and the age gradient within the survey (311 of 317 surveys with ages show older respondents less accepting).
- `countries.csv`: new `within_cohort_level` (`country` for all 55).
- `calibration.csv`: 14 new rows, the synthetic checks of within-cohort change: line and country coverage and RMSE, the country statement's slope, wrong-sign rate and false-claim rate, and the group means' coverage and RMSE.
- `surveys.csv`, `owid_years.csv` and `owid_ready.csv` are rebuilt from the survey files and come out identical to 0.2.2.
- README: "Following generations", the turn around 1999, the survey details, and the sensitivity of the replacement share to some aging (about 42% [24, 54] under f ~ Beta(1, 4)).

## 0.2.2 (2026-12-14)

Text only; no values change.

- The first line of `NOTICE` gave the version as 0.1; it now gives the current version.

## 0.2.1 (2026-12-14)

Text only; no values change.

- Albania's note in `countries.csv` no longer says its rise coincides with the switch of program: since 0.2.0 its direction is unclear, because the change across the switch can't be separated from the program offset.
- The codebook's `programs_overlap` and the README's description of the trend fits say that the five sequential countries use the prior N(0.35, 0.34), not N(0.35, 0.15).

## 0.2.0 (2026-12-13)

The five countries whose two programs are sequential (one program's surveys all before the other's: Albania, Bosnia and Herzegovina, Canada, North Macedonia and the United States) now use refits of the per-country time model with the program offset's prior widened from N(0.35, 0.15) to N(0.35, 0.34), the spread single-program countries get (plan finding 9). Their offset can't be told apart from their trend, so the narrower prior made their change look surer than the data allow (Allen, 2026-12-13; [../planning/estimates_v01.md](../planning/estimates_v01.md), section 11).

- Values change for those five in `trend.csv`, `countries.csv`, `offsets.csv`, `owid_years.csv`, `owid_ready.csv`, `gai_comparison.csv` and the `eps_country_*` columns of `survey_flags.csv`. Every other country is unchanged.
- Albania's change becomes `unclear` (+5.0 points per decade [−0.1, +14.6]); 45 countries have a clear rise, against 46 in 0.1.
- New column `countries.trend_fit`: `time` (post 1's fit) or `time_wide` (the refit).
- Post 1's fits are untouched; the refits are separate files (`time_<Country>_wide.nc`), listed in `provenance.json`.

## 0.1.1 (2026-12-13)

Fills the gaps the country-page plan found ([../planning/country_pages.md](../planning/country_pages.md)), so pages can be built from this folder alone. No estimate changes; Hungary's `documented_flags` count rises by one.

- New `surveys.csv`: every survey of the 55 countries, used or not (320 used; 3 odd-scale and 4 with no answers to the item left out), with mode, respondents, the raw percent accepting and the DK share. Shares under 30 respondents, and those of odd-scale surveys, are withheld.
- New `calibration.csv`: the sharp-turn band coverage (71%), factor and threshold.
- `countries.csv`: new `region` (the who-changed regions) and `programs_overlap` (`one_program`, `close`, `interleaved` or `sequential`).
- `who_changed.csv`: new `fit` column; the DK sensitivity (51% to 44% at f = 0, from fits on survey years) is now in rows of its own.
- `survey_flags.csv`: Hungary EVS 1991 added as a documented flag (issue 6).
- README: `accept_surveyed_*` described correctly for countries both programs surveyed; why Bulgaria WVS 1997 and 2006 aren't flagged.
- Open: the five `sequential` countries keep the per-country prior on the program offset (SD 0.15). Giving them the wider treatment of single-program countries needs refits, not a shift, and would make Albania's rise unclear; it is a decision for the project, not made here.

## 0.1.0 (2026-12-13)

First version, built from the existing fits ([../planning/estimates_v01.md](../planning/estimates_v01.md)).

- Tables: trend, countries, age_latest, who_changed, drift, offsets, survey_flags, owid_years, owid_ready and gai_comparison.
- who_changed has the equal-country mean and regional rows; drift has pooled rows only. The synthetic support checks behind that are in the plan's section 10.
