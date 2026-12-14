# Changelog

Versions follow the policy in the README: patch for fixes that change no published value beyond rounding, minor for new rows, columns or tables or updated fits, major for a change of definition, scale or key.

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
