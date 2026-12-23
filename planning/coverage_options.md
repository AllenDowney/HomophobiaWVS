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

These counts include Venezuela. Its 2021 survey is odd-scale (issue 4) and the analysis leaves it out, as it does for the 55, so Venezuela has two surveys 4 years apart (1996, 2000). Without it, each row from "3+ surveys, 3+ periods, 20+ years" to "2+ surveys over 5+ years" has one country fewer: 72 instead of 73 at 3+ surveys over 10+ years.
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
- **3+ surveys over 10+ years (18):** Azerbaijan, Croatia, Cyprus, Greece, Hong Kong, Indonesia, Iran, Jordan, Kyrgyzstan, Malaysia, Moldova, Pakistan, Puerto Rico, Singapore, Thailand, Venezuela, Vietnam, Zimbabwe. Most have their first survey between 1995 and 2007 and their last between 2017 and 2021; Moldova's last is 2008. Venezuela drops out once its odd-scale 2021 survey is left out (above), so 17 get trends.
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

Two surveys a few years apart say little. The survey shock is a Student-t with ν = 4 and scale σ_surv about 0.23 logits, so its SD is about 0.325, and the difference between two surveys carries about 0.46 logits of noise: roughly 11 points at 50% accepting, against a typical real change of about 10 points a decade. With two surveys the curve is a straight line set by the priors. Nine of the 15 two-survey countries are under 10 years apart, and five series end before 2015.

## Options

| | What | Countries | For | Against |
|---|---|---|---|---|
| A | Keep the 55; fix the post's sentence and add a short list of the countries left out | 55 | No new fits or checks | Leaves Africa at 2 countries and Asia at 9 |
| B | Relax the one rule for everything, e.g. 3+ surveys over 10+ years | 73 | One rule, one set of results | The generation results would cover series the checks didn't test. Adding countries to the pooled production fit moves the 55's estimates a little. Every result needs checking again |
| C | Tiers: the 55 keep every result; more countries get the results their data support | 73 to 116 | Covers most countries without weakening the generation results; the 55's numbers don't change if the new tier is fitted separately | Two kinds of country page, and readers need to see why a page has fewer sections. A new estimates version, its checks, and changes to the post |

Under C the levels would be:
1. **Full (55):** as now.
2. **Trend (17):** 3 or more surveys over 10 or more years (18 before Venezuela's odd-scale survey is left out). The trend curve with its band from the same per-country time model, the latest level and the age gap, but no generation results.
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
- The recommendation: the 55 keep every result; 18 more countries (3+ surveys over 10+ years; 17 once Venezuela's odd-scale survey is left out, found 2026-12-23 while planning the check) get trend curves from the per-country time model, the latest level and the age gap, on their own pages, outside the group statistics, after the short-series check passes.
- Two-survey countries: the 6 that are 10 or more years apart (Algeria, Andorra, Bangladesh, Ethiopia, Guatemala, Morocco), as point-to-point changes on one page.
- The post stays on the 55. Its selection sentence now gives the whole rule (done 2026-12-23).
- These go out as estimates 0.4.0.
- Settled before the short-series check (2026-12-23): Venezuela meets neither rule without its odd-scale 2021 survey, so 17 countries get trends, 72 in all.

## Short-series check (plan)

Written 2026-12-23 by Claude (teal) for Task 19, step 1. This version takes in a review of the first draft (878881f). Nothing has been run. The bars below are fixed before any run and won't change after it.

### What the 17 look like

The survey-level aggregates come from `data/coverage_surveys.csv` and [coverage_countries.csv](coverage_countries.csv). Venezuela is out (Decision, above).

| Country | Surveys | Span | Where the middle surveys fall (fraction of the span) | Kish n | `programs_overlap` |
|---|---|---|---|---|---|
| Thailand | W2007 W2013 W2018 | 11 | 0.55 | 1,181–1,529 | one_program |
| Malaysia | W2006 W2012 W2018 | 12 | 0.50 | 1,201–1,313 | one_program |
| Moldova | W1996 W2002 W2006 E2008 | 12 | 0.50, 0.83 | 845–1,395 | sequential |
| Hong Kong | W2005 W2014 W2018 | 13 | 0.69 | 996–1,740 | one_program |
| Cyprus | W2006 E2008 W2011 W2019 | 13 | 0.15, 0.38 | 707–872 | interleaved |
| Indonesia | W2001 W2006 W2018 | 17 | 0.29 | 999–1,975 | one_program |
| Jordan | W2001 W2007 W2014 W2018 | 17 | 0.35, 0.76 | 878–1,195 | one_program |
| Kyrgyzstan | W2003 W2011 W2020 | 17 | 0.47 | 902–1,494 | one_program |
| Pakistan | W2001 W2012 W2018 | 17 | 0.65 | 1,131–2,000 | one_program |
| Greece | E1999 E2008 W2017 | 18 | 0.50 | 977–1,387 | sequential |
| Singapore | W2002 W2012 W2020 | 18 | 0.56 | 963–1,915 | one_program |
| Vietnam | W2001 W2006 W2020 | 19 | 0.26 | 907–1,332 | one_program |
| Zimbabwe | W2001 W2012 W2020 | 19 | 0.58 | 775–1,212 | one_program |
| Iran | W2000 W2007 W2020 | 20 | 0.35 | 1,490–2,633 | one_program |
| Azerbaijan | W1997 W2011 E2018 | 21 | 0.67 | 769–1,884 | sequential |
| Croatia | W1996 E1999 E2008 E2017 | 21 | 0.14, 0.57 | 507–1,388 | sequential |
| Puerto Rico | W1995 W2001 W2018 | 23 | 0.26 | 700–1,141 | one_program |

Notes on the table:
- **Programs:** `programs_overlap` comes from the build's rule (`overlap()` in `build_estimates.py`, CLOSE_YEARS = 1), applied by hand to the years above. The build recomputes it. Four countries are sequential, in both orders: WVS first in Azerbaijan, Croatia and Moldova, EVS first in Greece.
- **Gaps between surveys:** in Puerto Rico, Vietnam and Indonesia the middle survey comes at 0.26–0.29 of the span, so 12–17 years pass without a survey before the last one. The timings are spread from 0.26 to 0.69, not clustered in the middle.
- **Mode:** by the 55's rule, 20% or more by web or mail, two latest surveys were self-administered: Hong Kong 2018 (web for 1,044 of 2,075) and Malaysia 2018 (web for 913 of 1,313). Every other survey was interviewer-administered. The time model has no mode term, as for the 55, so these two curves end as surveyed, and the build sets `latest_selfadm` = 1 for them.
- **Levels:** the reviewer expects 8 of the 17 (Pakistan, Jordan, Iran, Indonesia, Azerbaijan, Kyrgyzstan, Malaysia, Zimbabwe) to sit at 2–8% accepting. Only 5 of the 55 stay under 12% (Armenia, Bosnia and Herzegovina, Georgia, Nigeria and Turkey). The run reports the 17's survey shares as aggregates, first thing.

### Synthetic truths

The time model has one synthetic scenario, the sharp-turn curve in `scripts/fit_time.py` ([model_results.md](model_results.md), "Per-country time fits"). On its own it can't score direction or calibration, so the check uses the sets below. Every truth is a program-neutral curve on the log-odds scale. Surveys observe it plus the program offset, a shock and sampling error.

| Set | Truth | Windows | Replicates |
|---|---|---|---|
| A | Each of the 55 countries' fitted program-neutral curves (posterior median of `accept`, from `time_<Country>.nc`) | One window of span S per country, at a random position inside its span (55 countries span 20 or more years; 43 span 25 or more) | S = 10, 15, 20: 55 each; S = 25: 43. In all, 208 |
| A-low | Set A curves picked at random, shifted on the log-odds scale so the window's mean is drawn from U(2%, 10%) accepting. Shapes are kept, and changes in points shrink as they do near the floor | As set A | 20 per S, 80 in all |
| B | The sharp-turn curve: 15% to 70% accepting, steepest in 1998 (logistic, scale 5 years) | The turn at 0.2, 0.5 and 0.8 of the window: start = 1998 − 0.2S, 1998 − 0.5S or 1998 − 0.8S | 3 positions × 10 seeds per S, 120 in all |
| C | Flat curves at 3%, 10%, 40% and 75% accepting | Each S | 4 levels × 10 seeds per S, 160 in all |
| D | Sequential programs, fitted with the wide prior N(0.35, 0.34): set A curves (4 per pattern) and flat curves at 10% and 40% (1 each), in four program orders: E W W, E E W, W W E, W E E. The true offset is drawn from the evidence, N(0.20, 0.30) (h and σ_h, model_results.md, "Hierarchical time fit"). Two fixed cases sit well off the prior: h = −0.25 and h = +0.85 | Each S | (4 orders × 6) + (4 orders × 2 fixed) = 32 per S, 128 in all |
| 4-survey | Set A curves with the real 4-survey timings and spans (Croatia, Cyprus, Jordan, Moldova), each country's own program order | Its own span | 4 × 10 = 40, reported only |

How each synthetic series is made:
- **Timing:** each 3-survey replicate takes one of the 13 real 3-survey timings in the table above (middle at 0.26–0.69), in rotation so each is used equally often, scaled to the window's span. The first and last surveys sit at the window's ends.
- **Sizes:** each survey's Kish n is drawn from the 17's 55 surveys (507–2,633).
- **Shocks:** Student-t with ν = 4. The scale is drawn per replicate from the 55 per-country fits' posterior medians of σ_surv (10th, 50th and 90th percentiles 0.09, 0.18 and 0.39). A 3-survey fit can hardly learn σ_surv, so it rests on its prior. Drawing the truth's shocks from the real spread tests that, including shocks twice the prior mean.
- **Programs:** sets A–C are one program (WVS), as 12 of the 17 are, so the offset adds a constant the fit can't separate. That costs nothing for the change, but it shifts the program-neutral level.

One limitation: set A's curves are smoothed fits, so they are smoother than the real trends. Sets B and D supply the hard cases.

### A cut-down check on real data

The synthetic shocks, timings and offsets are assumptions. A second check uses the real ones:
- **Thinning:** for each of the 55 and each S, keep 3 of the country's real surveys from `data/cells_time.parquet` (survey-level aggregates). The first and last are real surveys whose years differ by the span closest to S (within ±2 years); the middle one is the real survey nearest the middle. Then refit.
- **Comparison:** the reference is the full fit's program-neutral change between the same two years, which isn't the truth. The check reports:
  - how often the cut-down 90% interval covers the full fit's median;
  - how often the two agree on direction;
  - how often they disagree in sign, both stating a direction;
  - the ratio of interval widths.
- **Size:** up to 208 fits.
- **Status:** reported, not barred. If the two disagree in sign in more than 5% of cases, the result goes to Allen before anything is published.

### Measures

Each series is fitted with `build_time` at the 55's settings: N(0.35, 0.15) on h, or N(0.35, 0.34) for set D and sequential 4-survey series. Each is scored as `build_estimates.py` publishes the 55: `change_pts` and `change_direction` come from the program-neutral curve An (`neutral_eta`, `trend_tables`), with the one-program shift by h/2 drawn as there, against the truth's program-neutral change.

| Measure | Definition |
|---|---|
| Change coverage | Share of replicates whose 90% interval for `change_pts` covers the true change |
| Calibration slope | True change regressed on the estimated change (posterior median), across sets A and A-low; below 1 means differences are overstated |
| False claims | In the flat truths, the share of replicates stated to rise or fall |
| Wrong sign | Among the non-flat truths, the share of replicates stated to rise or fall where the truth went the other way |
| Curve coverage | Share of years on the yearly grid where the 90% band of the program-neutral curve covers the truth |
| Priors against posteriors | For σ_T and σ_surv in every fit: the posterior median and the posterior SD as a fraction of the prior's. Reported, so the result says how much of each band is prior |
| Sampling | Each fit meets the production bar (R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5%), with the 55's escalation: 2,000 draws, then 4,000 at target_accept 0.99, then 8,000 |

### Pass bars, fixed before the run

The bars follow the relaxed T2c bars Allen accepted in [period_cohort.md](period_cohort.md), section 4. They are judged separately in each span cell: 10 years (for spans 10–12), 15 (13–17), 20 (18–22) and 25 (23–25). The Monte Carlo SE is the binomial SE at the bar, and the result states it beside each rate.

| # | Check | Sets, per span cell | Bar | Replicates per cell, and SE |
|---|---|---|---|---|
| S1 | Change coverage | A, A-low, B, C | ≥ 0.80 | 145 (133 at 25); about 0.03 |
| S2 | Calibration slope | A, A-low | In [0.75, 1.2] | 75 (63 at 25) |
| S3 | False claims | C | ≤ 0.20 | 40; about 0.06 at the bar, 0.05 at a true 0.10 |
| S4 | Wrong sign | A, A-low, B | ≤ 0.05 | 105 (93 at 25); about 0.02 |
| S5 | Curve coverage | A, A-low | ≥ 0.80 | 75, clustered by replicate |
| S6 | Curve coverage, sharp turn | B | ≥ 0.70 | 30, clustered by replicate |
| S7 | Sampling | All | Every fit passes after the escalation | |
| SD | Sequential programs | D, pooled over spans (128 replicates, 32 of them flat) | S1, S3 and S4's bars | S1 about 0.035; S3 about 0.07 |

S6's 0.70 is post 1's published 71% for 10 surveys, rounded down.

**If a check fails:**
- A failing span cell means the countries whose spans fall in it get the two-survey treatment (below) between their first and last surveys, not a curve. For example, if the 10-year cell fails, Thailand, Malaysia and Moldova get changes instead of curves.
- If SD fails, the four sequential countries (Azerbaijan, Croatia, Greece, Moldova) get the two-survey treatment, with its offset term.
- No bar is relaxed after the run.

### The two-survey changes

The 6 two-survey countries are WVS only, with spans of 10–16 years. The same method is the fallback for any of the 17 whose cell fails. Their change gets no time-model fit, because with two surveys the curve is a straight line set by the priors.

| Option | Interval | For | Against |
|---|---|---|---|
| a | Wilson intervals on each survey's share, combined (Newcombe) | Simple; the age-gap columns already use it | Leaves out the survey shock, which is larger than sampling error at n ≈ 1,000, so the intervals would be far too narrow |
| b | Monte Carlo, per draw: each survey's true program-neutral log-odds is logit(p̂) minus a sampling error (Normal, from the Kish n), minus a shock (Student-t, ν = 4, with σ_surv from the hierarchical fit's posterior draws), minus h·(evs − ½), with h from N(0.35, 0.34) as the sequential trends use. The change in points is the difference of the two levels | Carries the shock and, where the two surveys come from different programs, the offset, with their uncertainty. Gives an interval and a direction the same way as the trends | The hierarchical fit's σ_surv is pooled and tight (about 0.23), so countries whose shocks are larger may be undercovered |
| c | A two-point Bayesian model with the time model's priors | Same model family | The priors decide the answer; no gain over b |

**Recommendation:** b. It needs its own check, for two reasons: the shock dominates, and option b's σ_surv is tighter than the 55's spread. The check is Monte Carlo with no MCMC, 10,000 pairs per cell, and takes seconds.
- **Truths:** sets A, A-low and C, at every span cell where option b could be used: 10, 15, 20 and 25 years. This covers the 6 at 10–16 years and the fallback for any of the 17.
- **Offsets:** pairs from different programs, with the true offset drawn as in set D, including the two fixed cases.
- **Shocks:** drawn from the 55's spread, as in the synthetic sets, so a larger true shock than option b assumes is part of the test.
- **Bars:** S1, S3 and S4 in each cell.

### Build-time items (from the review)

| Item | How the build handles it |
|---|---|
| The wide offset prior | The build applies `overlap()` to all 17 and fits every `sequential` country with N(0.35, 0.34), as for the five among the 55. By the years above, those are Azerbaijan, Croatia, Greece and Moldova; Cyprus is interleaved. Set D and SD check the case |
| Age gaps under 30 | The existing rule: the gap is NA where the latest survey's 18–29 or 70+ band has fewer than 30 respondents, with `gap_note`, and check 5 covers it. Pakistan, Iran and Malaysia have young samples (`young` in coverage_countries.csv), so expect some NA gaps. The build reports the count |
| Venezuela | Settled before the run: out. Its 2021 survey is odd-scale (issue 4: only the codes 1, 3, 5, 8 and 10), which leaves 1996 and 2000, 4 years apart. That fails the trend rule and the two-survey rule |
| Mode | `latest_selfadm` = 1 for Hong Kong and Malaysia (2018), from the 55's rule; the country pages say so, as for the 55 |
| The 55 unchanged | A check like 0.3.0's check 12: every value of the 55's rows in 0.3.0's tables is unchanged in 0.4.0 |
| New calibration rows | S1–S6, SD and the two-survey check's results go into `calibration.csv`, as T2c's did |

### Runtime

All of it runs locally, under the 6 GB cap, with no Unity:
- **Fits:** 208 (A) + 80 (A-low) + 120 (B) + 160 (C) + 128 (D) + 40 (4-survey) + up to 208 (real cut-down), about 940 in all. At 6–10 seconds each, allowing for escalations, that is about 3 hours serially, or about 1 hour in three processes.
- **Two-survey check:** seconds.

The synthetic truths read only existing fits and survey cells. The 17's survey shares and the two-survey countries' shares are read through `pdt.load`, and only aggregates are printed.

Proposed script: `scripts/check_short_series.py`, writing `data/models/short_series_checks.json`. It isn't written yet.
