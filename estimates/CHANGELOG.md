# Changelog

Versions follow the policy in the README: patch for fixes that change no published value beyond rounding, minor for new rows, columns or tables or updated fits, major for a change of definition, scale or key.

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
