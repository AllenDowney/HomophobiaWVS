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

## Short-series check (plan)

Written 2026-12-23 by Claude (teal) for Task 19, step 1, for review. Nothing has been run. The bars below are fixed before any run and won't change after it.

### What the 18 look like

From [coverage_countries.csv](coverage_countries.csv), which has country-level aggregates only:
- 14 of the 18 have 3 surveys, and 4 have 4 (Croatia, Cyprus, Jordan, Moldova).
- Spans run from 11 to 25 years, median 17.5. Only Thailand, Malaysia, Moldova, Hong Kong and Cyprus are under 15, and 9 are 18 or more.
- Surveys average 970–2,200 valid answers.
- 13 were surveyed by the WVS alone. Greece, Azerbaijan, Croatia, Moldova and Cyprus had both programs.

So the check covers spans of 10, 15, 20 and 25 years, not only 10 and 15.

### Synthetic truths

The time model has one synthetic scenario, the sharp-turn curve in `scripts/fit_time.py` ([model_results.md](model_results.md), "Per-country time fits"). On its own it can't score direction or calibration, so the check uses four sets of truths. Each truth is cut to a window of span S, observed by 3 surveys.

| Set | Truth | Windows | Replicates | Scores |
|---|---|---|---|---|
| A | Each of the 55 countries' fitted curves: the posterior median of the as-surveyed curve from `time_<Country>.nc` | S = 10, 15, 20, 25, at a random position inside the country's span (start 1995–2008 where the span allows) | 55 × 4 = 220 | Coverage, calibration slope, wrong sign |
| B | The sharp-turn curve: 15% to 70% accepting, steepest in 1998 | Before, across and after the turn, for each S | 3 × 4 × 10 seeds = 120 | Coverage, wrong sign |
| C | Flat curves at 10%, 40% and 75% accepting | Each S | 3 × 4 × 10 seeds = 120 | False claims |
| D | Set A's curves with mixed programs: the first survey EVS and the rest WVS (sequential), fitted with the wide prior N(0.35, 0.34) | Each S | 4 × 15 = 60 | The same bars, reported separately |

How each synthetic series is made:
- **Surveys:** the first at the window's start, the last at its end, and the middle one at a random fraction of the span drawn from U(0.3, 0.7). This matches the 18, whose middle surveys mostly fall in 2005–2012.
- **Sizes:** each survey's Kish effective n is drawn from the 55's survey cells (`cells_time.parquet`: median 1,113, quartiles 935–1,396).
- **Shocks:** Student-t, ν = 4. The scale is drawn per replicate from the 55 per-country fits' posterior medians of σ_surv (10th, 50th and 90th percentiles 0.09, 0.18 and 0.39). A 3-survey fit can hardly learn σ_surv, so it rests on its prior. Drawing the truth's shocks from the real spread tests that, including the countries with shocks twice the prior mean.
- **Program offset:** in sets A–C, a single program, as in 13 of the 18. In set D, the true offset is drawn from N(0.35, 0.30), the spread between countries in the hierarchical fit.
- **4-survey series** over 12 and 21 years (the 4-survey countries' spans), 30 replicates from set A. Reported only; 3 surveys is the harder case.

One limitation: set A's curves are smoothed fits, so they are smoother than the real trends. Set B supplies the sharp case.

### Measures

Each synthetic series is fitted with `build_time` at the 55's settings. It is scored as `build_estimates.py` scores the 55: the as-surveyed curve, and the change in points between the first and last survey, with its 90% interval and direction (rise, fall or unclear).

| Measure | Definition |
|---|---|
| Change coverage | Share of replicates whose 90% interval for the change covers the true change |
| Calibration slope | True change regressed on the estimated change (posterior median) across set A's replicates; below 1 means differences are overstated |
| False claims | In set C, the share of replicates stated to rise or fall |
| Wrong sign | In sets A and B, the share of replicates stated to rise or fall where the truth went the other way |
| Curve coverage | Share of years on the yearly grid where the 90% band covers the true curve |
| Sampling | Each fit meets the production bar (R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5%), with the 55's escalation: 2,000 draws, then 4,000 at target_accept 0.99, then 8,000 |

The program-neutral level is reported, not barred. It shifts a one-program country by h/2, which the data can't check.

### Pass bars, fixed before the run

The bars follow the relaxed T2c bars Allen accepted in [period_cohort.md](period_cohort.md), section 4. They are judged in each span cell separately: 10 years (for spans 10–12), 15 (13–17), 20 (18–22) and 25 (23–25).

| # | Check | Bar |
|---|---|---|
| S1 | Change coverage, sets A, B and C together | ≥ 0.80 |
| S2 | Calibration slope, set A | In [0.75, 1.2] |
| S3 | False claims, set C | ≤ 0.20 |
| S4 | Wrong sign, sets A and B | ≤ 0.05 |
| S5 | Curve coverage, set A | ≥ 0.80 |
| S6 | Curve coverage, set B (sharp turn) | ≥ 0.70, no worse than the 71% post 1 published for 10 surveys |
| S7 | Sampling | Every fit passes after the escalation; a fit that can't is a failure of its cell |

Set D is held to S1, S3 and S4. If it fails, Croatia and Moldova, or whichever countries the build finds sequential, get point-to-point changes instead of curves.

With about 105 replicates per cell for S1, coverage carries a Monte Carlo SE of about 0.04, and the result will say so. Unlike period_cohort.md, the seeds here are independent replicates, not one seed shared by all countries.

**If a cell fails:** the countries whose spans fall in that cell get the two-survey treatment below, between their first and last surveys, not a curve. For example, if the 10-year cell fails and the others pass, Thailand, Malaysia and Moldova get changes instead of curves. No bar is relaxed after the run.

### The two-survey changes

The 6 two-survey countries are all WVS only, with spans of 10–16 years. Their change gets no time-model fit, because with two surveys the curve is a straight line set by the priors. The options:

| Option | Interval | For | Against |
|---|---|---|---|
| a | Wilson intervals on each survey's share, combined (Newcombe) | Simple, and the age-gap columns already use it | Leaves out the survey shock, which is larger than sampling error at n ≈ 1,000, so the intervals would be far too narrow |
| b | Monte Carlo: each survey's true log-odds is logit(p̂) minus a draw of sampling error (Normal, from the Kish n) minus a shock drawn from Student-t (ν = 4) with σ_surv from the hierarchical fit's posterior draws (`time_hier.nc`). The change in points is the difference of the two levels per draw | Carries the shock the 55's fits estimate, with its uncertainty, and gives an interval and direction the same way | Assumes the new countries' shocks are like the 55's |
| c | A two-point Bayesian model with the time model's priors | Same model family | The priors decide the answer; no gain over b |

**Recommendation:** b. It needs its own check, because the shock dominates and its tails matter. That check is cheap: Monte Carlo, no MCMC, 10,000 pairs, which takes seconds. The truths are set A's and set C's curves at spans of 10–16 years, with shocks drawn as above. It uses bars S1, S3 and S4.

A note on the 0.23 in "What each result needs" above: that figure is σ_surv, the t distribution's scale. A Student-t with ν = 4 and scale 0.23 has SD 0.33, so the difference of two surveys has SD about 0.46 logits (roughly 11 points at 50%), not 0.33. That makes the case against curves through two surveys stronger, not weaker.

### Build-time items (from the review)

| Item | How the build handles it |
|---|---|
| The wide offset prior | Croatia (1 WVS, 3 EVS) and Moldova (3 WVS, 1 EVS) are likely sequential. The build applies the existing `programs_overlap` rule to all 18 and fits every `sequential` country with N(0.35, 0.34), as for the five among the 55. Greece, Azerbaijan and Cyprus are classified by the same rule, not by name. Set D checks the case |
| Age gaps under 30 | The existing rule: the gap is NA where the latest survey's 18–29 or 70+ band has fewer than 30 respondents, with `gap_note`, and check 5 covers it. Pakistan, Iran and Malaysia have young samples (`young` in coverage_countries.csv), so expect some NA gaps. The build reports the count |
| Venezuela's odd scale | Its 2021 survey is in `ODD_SCALE` (issue 4: only the codes 1, 3, 5, 8 and 10) and is left out, as the 55's odd-scale surveys are. That leaves two surveys, probably 1996 and 2000 (WVS waves 3 and 4), under 10 years apart. If so, Venezuela meets neither the trend rule nor the two-survey rule, and drops out. The build reports it, and Allen decides |
| The 55 unchanged | A check like 0.3.0's check 12: every value of the 55's rows in 0.3.0's tables is unchanged in 0.4.0 |
| New calibration rows | S1–S6 and the two-survey check's results go into `calibration.csv` as rows, as T2c's did |

### Runtime

All of it runs locally, under the 6 GB cap, with no Unity:
- **Fits:** about 530 (sets A–D plus the 4-survey series), at 6–10 seconds each. Allowing for escalations, that is about 1.5 hours serially, or about 30–40 minutes in three processes.
- **Two-survey check:** seconds.

The truths read only existing fits and survey cells. The two-survey intervals read the 6 countries' survey shares through `pdt.load` at build time, printing aggregates only.

Proposed script: `scripts/check_short_series.py`, writing `data/models/short_series_checks.json`. It isn't written yet.
