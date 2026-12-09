# How much each choice changes OWID's picture

Plan, Step 3. Results of 2026-12-09 from [`notebooks/outcome_variants.ipynb`](../notebooks/outcome_variants.ipynb), with pdt 0.6.1, pdt-wvs 9b1d150 and pdt-evs cefd588. Sweden 1996 is corrected ([issue 1](issues.md)); it matters only for Sweden.

The baseline is OWID's indicator: F118 in 1–4, DK and no answer in the denominator, wave-end years, and surveys pooled within a cell (412 country-wave cells). Each variant changes one choice.

| Variant | Median \|diff\| | Max \|diff\| | Rank ρ, 2022 | Same direction | Corr. of changes |
|---|---|---|---|---|---|
| DK and no answer dropped | 2.0 | 32.2 | 0.99 | 0.98 | 0.98 |
| Fieldwork year (S020) | — | — | — | 0.99 | 0.96 (per decade) |
| Each survey on its own (37 pooled cells) | 3.6 | 22.4 | — | — | — |
| Threshold exactly 1 | 12.4 | 53.1 | 0.97 | 0.91 | 0.88 |
| Threshold 7–10 (sign flipped) | 57.4 | 100 | 0.97 | 0.91 | 0.88 |
| Threshold exactly 10 (sign flipped) | 62.0 | 100 | 0.92 | 0.89 | 0.75 |
| Threshold 5–6 | 50.5 | 100 | −0.59 | 0.24 | −0.35 |

The columns:
- **Same direction:** the share of the 92 countries with two or more cells whose first-to-last change has the same sign as the baseline's.
- **Corr. of changes:** the correlation of those changes.
- **Rank ρ:** Spearman's correlation of the countries in the 2022 wave.

## What each choice does

**DK and no answer dropped.** This leaves the picture intact: rankings 0.99, directions 98% the same. It moves levels a lot where DK is common, mostly in WVS surveys outside Europe; Bulgaria 1997 (+14) and Ukraine 1996 (+12) are also in the top ten:
- Yemen 2014: +32 points;
- Iraq 2018: +26;
- India 2001: +23;
- India 2006, China 2013 and China 2007: +16 to +19.

Comparisons of levels between those countries and Europe depend on this choice. OWID's choice, keeping DK, counts DK as not intolerant.

**Fieldwork year.** Surveys move a median of 3 years earlier, up to 6, and 276 of 466 move 3 or more. Directions agree for 99% of countries, and rates of change per decade correlate at 0.96, with a median difference of 0.5 points per decade.

The choice matters for countries with two surveys close together. Iraq 2013–2018 is −38 points per decade by wave year and −61 by fieldwork year; Ecuador and Lebanon change by similar amounts. Any rate of change, and any cohort or period analysis, needs fieldwork years.

**Each survey on its own** (the recorded duplicate rule, [duplicate_rule.md](duplicate_rule.md)). In OWID's 37 pooled cells, the individual surveys sit a median 3.6 points from the pooled value, and 24 of the 74 sit more than 5 away. EVS surveys are above the pooled value, by 3.3 on average, and WVS surveys below it, by 4.1.

The biggest gap is WVS Serbia 2006, 22.4 points below its pooled cell. OWID's series for a country covered by both programs mixes them.

**Other thresholds.** "Exactly 1" and "7–10" tell the same story as 1–4: rankings about 0.97, directions 91%, changes correlated about 0.88. "Exactly 10" agrees less (0.92, 89%, 0.75). The middle, 5–6, doesn't track the others: it rises and falls as answers move from the low end through the middle to the high end.

The thresholds don't move in lockstep for about one country in ten. The ordinal view (next) looks at where they disagree.

## For the published picture

OWID's choices on DK and pooling change levels for particular countries, by up to 32 and 22 points. They barely change rankings or the direction of change. Wave years distort rates of change for closely spaced surveys. The lower thresholds are interchangeable for describing direction; the midpoint is not.
