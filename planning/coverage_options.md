# Covering more countries

Written 2026-12-23 by Claude (coordinator), for review. Allen asked: the country rule discards more than half of the countries, so can it be relaxed to cover more? Decided 2026-12-23 (last section); nothing fitted or built yet.

## The facts

The rule ([country_rule.md](country_rule.md)) has three parts:
- 4 or more surveys asking F118, in 4 or more distinct 5-year periods, spanning 20 or more years;
- every consecutive pair of surveys sharing 3 ten-year age bands, each with 50 or more valid answers in both;
- surveys with no ages recorded don't count.

The post's sentence ("at least four surveys, spread over at least 20 years") leaves out the periods and the age bands.

Counts from [coverage_countries.csv](coverage_countries.csv) (survey-level aggregates, no records). Each looser rule keeps the age-band condition. The valid answers count every survey, including the odd-scale ones that the post's 443,554 leaves out. The three surveys with no ages are each the first survey of a country that passes, so they don't change any count.

| Rule | Countries | Added | Valid answers |
|---|---|---|---|
| Current: 4+ surveys, 4+ periods, 20+ years | 55 | | 447,699 |
| 4+ surveys, 3+ periods, 15+ years | 57 | 2 | 457,512 |
| 3+ surveys, 3+ periods, 20+ years | 60 | 5 | 470,360 |
| 3+ surveys, 3+ periods, 15+ years | 68 | 13 | 506,363 |
| 3+ surveys, 3+ periods, 10+ years | 73 | 18 | 526,743 |
| 2+ surveys, 2+ periods, 10+ years | 79 | 24 | 540,761 |
| 2+ surveys over 5+ years | 88 | 33 | 564,232 |
| Any survey | 116 | 61 | 605,817 |

The 55 hold three quarters of the valid answers, 448k of 606k. What the rule costs is coverage outside Europe:

| Region (OWID) | Asked | Pass now | Pass with 3+ surveys over 10+ years | Pass with 2+ surveys over 5+ years |
|---|---|---|---|---|
| Europe | 42 | 33 | 37 | 39 |
| Asia | 34 | 9 | 20 | 24 |
| Africa | 17 | 2 | 3 | 10 |
| North America | 10 | 3 | 4 | 5 |
| South America | 9 | 6 | 7 | 8 |
| Oceania | 2 | 2 | 2 | 2 |

The 61 countries that fail, by what they have:
- **3+ surveys over 10+ years (18):** Azerbaijan, Croatia, Cyprus, Greece, Hong Kong, Indonesia, Iran, Jordan, Kyrgyzstan, Malaysia, Moldova, Pakistan, Puerto Rico, Singapore, Thailand, Venezuela, Vietnam, Zimbabwe. Most have their first survey between 1995 and 2007 and their last between 2017 and 2021; Moldova's last is 2008.
- **2 surveys over 5+ years (15):** Algeria, Andorra, Bangladesh, Ecuador, Ethiopia, Ghana, Guatemala, Iraq, Kazakhstan, Lebanon, Libya, Luxembourg, Morocco, Rwanda, Tunisia.
- **The rest (28):** 24 have one survey. Three have more surveys but fail the age-band condition, because their samples are small: Northern Ireland (5 surveys, 1981–2022), Montenegro (4) and Malta (3). Trinidad and Tobago has 2 surveys only 4 years apart.

## What each result needs

| Result | Needs | Countries it could cover |
|---|---|---|
| Latest level and age gap | One survey with ages | 116 |
| Direction of change | Two surveys some years apart | 88 |
| A trend with some shape, its slope and band | Three or more surveys over ten or more years | 73 |
| Generations: same-decade change, the replacement share and its sweep over f | A long span, so each birth decade is seen at several ages and dates | 55, as checked (period_cohort.md, section 10) |

The generation results are the reason for the strict rule. The replacement share and its sweep over f need each birth decade seen at many ages, and the per-country split already narrowly missed its checks on the 55 (period_cohort.md, section 1). The same-decade change is less demanding: the subgroup of countries with only 4 surveys passed with coverage 0.932 (section 10.2, T5). So shorter series are untested for generation results, not known to fail.

The trend comes from a different model: each country is fitted alone with the time model, a smooth curve (RW2), a shock for each survey and the program offset ([estimates/README.md](../estimates/README.md), "Trend"; [model_results.md](model_results.md), "Per-country time fits"). So new countries can get trends from the same model without changing any of the 55's numbers. Each fit takes 6–10 seconds; nothing needs Unity.

Two surveys a few years apart say little. The survey shock's SD is about 0.23 logits, so the difference between two surveys carries about 0.33 logits of noise: roughly 8 points at 50% accepting, against a typical real change of about 10 points a decade. With two surveys the curve is a straight line set by the priors. Nine of the 15 two-survey countries are under 10 years apart, and five series end before 2015.

## Options

| | What | Countries | For | Against |
|---|---|---|---|---|
| A | Keep the 55; fix the post's sentence and add a short list of the countries left out | 55 | No new fits or checks | Leaves Africa at 2 countries and Asia at 9 |
| B | Relax the one rule for everything, e.g. 3+ surveys over 10+ years | 73 | One rule, one set of results | The generation results would cover series the checks didn't test. Adding countries to the pooled production fit moves the 55's estimates a little. Every result needs checking again |
| C | Tiers: the 55 keep every result; more countries get the results their data support | 73 to 116 | Covers most countries without weakening the generation results; the 55's numbers don't change if the new tier is fitted separately | Two kinds of country page, and readers need to see why a page has fewer sections. A new estimates version, its checks, and changes to the post |

Under C the levels would be:
1. **Full (55):** as now.
2. **Trend (18):** 3 or more surveys over 10 or more years. The trend curve with its band from the same per-country time model, the latest level and the age gap, but no generation results.
3. **Two surveys:** the change between them with its interval, in a table rather than a curve. Either the 6 that are 10 or more years apart (Algeria, Andorra, Bangladesh, Ethiopia, Guatemala, Morocco) or all 15.
4. **One survey (24) and the 4 that fail on age bands or span:** left out, or the latest level only.

## Recommendation, revised after review

C as follows:
- Trends for the 18 from the per-country time model, so the 55's numbers don't change. Before publishing, check the time model on short series locally: cut the synthetic truths (including the sharp-turn curve) to 3 surveys over 10 and 15 years, and score the band's coverage and the false-direction rate against bars set before the run.
- The two-survey countries as point-to-point changes on one page, not curves. Allen chooses 6 or 15.
- The new countries on their own pages, marked as having trends only, and kept out of the group statistics: the group pages pair trends with generation results from the 55.
- The post stays on the 55. Fix its selection sentence now, and add a sentence and a link once the new countries are published.
- A new estimates version (0.4.0) with both citations, as CLAUDE.md requires. Wording that says "55" changes in the README, the footer and methods#countries.

At build time: Croatia and probably Moldova were surveyed by one program and then the other, so they need the wide offset prior the five sequential countries use. Some new countries' latest surveys are young or small at 70+, so their age gaps may be withheld under the under-30 rule. Venezuela carries the odd-scale flag (issue 4) and could change level.

## Review

Agent review, 2026-12-23. It confirmed every count, list and regional figure. It found:
- Blocking: the first draft said the trend came from the APC model and offered two models; the published trend is from the per-country time model, which the new countries can use as is.
- Blocking: two surveys a few years apart are mostly noise, and a curve through them suggests more than there is.
- Blocking for the site: new countries in the group statistics would mix 32 countries of trends with 9 of generation results in Asia and Africa.
- Minor: Trinidad and Tobago fails on span, not age bands; the dates of the 18 were loose; the valid answers include the odd-scale surveys; shorter series are untested for generation results, not known to fail; options for 73 countries and for one "more countries" page were missing; Croatia and Moldova need the wide offset prior; some age gaps will be withheld.

All are taken into the text above.

## Decision

Allen, 2026-12-23:
- The recommendation: the 55 keep every result; 18 more countries (3+ surveys over 10+ years) get trend curves from the per-country time model, the latest level and the age gap, on their own pages, outside the group statistics, after the short-series check passes.
- Two-survey countries: the 6 that are 10 or more years apart (Algeria, Andorra, Bangladesh, Ethiopia, Guatemala, Morocco), as point-to-point changes on one page.
- The post stays on the 55. Its selection sentence now gives the whole rule (done 2026-12-23).
- These go out as estimates 0.4.0.
