# Changelog

Versions follow the policy in the README: patch for fixes that change no published value beyond rounding, minor for new rows, columns or tables or updated fits, major for a change of definition, scale or key.

## 0.1.0 (2026-12-13)

First version, built from the existing fits ([../planning/estimates_v01.md](../planning/estimates_v01.md)).

- Tables: trend, countries, age_latest, who_changed, drift, offsets, survey_flags, owid_years, owid_ready and gai_comparison.
- who_changed has the equal-country mean and regional rows; drift has pooled rows only. The synthetic support checks behind that are in the plan's section 10.
