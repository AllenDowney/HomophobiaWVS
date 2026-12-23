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

## Short-series check (results)

Run 2026-12-23 with `scripts/check_short_series.py` (committed in 994a84b before the run), on the plan frozen at f801338. The run used three local processes under the memory cap, with no Unity. It completed 956 jobs: 736 synthetic fits and 220 real cut-down jobs, of which 47 were skipped for lack of a survey pair at that span. Results are in `data/models/short_series_checks.json` and [short_series_results.csv](short_series_results.csv). No bar or set was changed after the run. Two changes were made to the script after it was committed, neither affecting a fit or a bar:
- The processes were killed at the memory cap after about 115 fits each, because memory grows from fit to fit. They resumed where they stopped.
- The summary needed a fix: boolean columns read back as objects.

### Result: S2 fails in three of four span cells

The calibration slope misses its bar at spans of 10, 15 and 20 years. Every other bar passes in every cell.

| Check | 10 years | 15 years | 20 years | 25 years | Bar |
|---|---|---|---|---|---|
| S1 change coverage | 0.924 (145; SE 0.033) PASS | 0.910 (145) PASS | 0.938 (145) PASS | 0.895 (133; SE 0.035) PASS | ≥ 0.80 |
| S2 calibration slope | 0.62 (75; SE 0.06) FAIL | 0.54 (75; SE 0.06) FAIL | 0.68 (75; SE 0.06) FAIL | 0.76 (63; SE 0.04) PASS | 0.75–1.2 |
| S3 false claims | 0.000 (40; SE 0.063) PASS | 0.125 (40) PASS | 0.025 (40) PASS | 0.125 (40) PASS | ≤ 0.20 |
| S4 wrong sign | 0.000 (105; SE 0.021) PASS | 0.019 (105) PASS | 0.010 (105) PASS | 0.000 (93; SE 0.023) PASS | ≤ 0.05 |
| S5 curve coverage | 0.94 (75; SE 0.017) PASS | 0.87 (75; SE 0.032) PASS | 0.85 (75; SE 0.032) PASS | 0.94 (63; SE 0.021) PASS | ≥ 0.80 |
| S6 sharp turn | 0.96 (30; SE 0.021) PASS | 0.88 (30; SE 0.052) PASS | 0.85 (30; SE 0.058) PASS | 0.93 (30; SE 0.033) PASS | ≥ 0.70 |
| S7 sampling | 145 of 145 PASS | 145 of 145 PASS | 145 of 145 PASS | 133 of 133 PASS | every fit |

Each cell gives the value, then the replicate count and Monte Carlo SE in brackets. The SE is binomial at the bar for S1, S3 and S4, the regression SE for S2, and clustered by replicate for S5 and S6.

A slope below 1 means the estimated changes spread more than the true ones: differences between countries are overstated. With only three surveys, the intervals cover (S1) and the direction is rarely wrong (S4), but the point estimates of change are noisy. At 15 years they overstate differences by almost half.

**Where the failure comes from.** This diagnostic is reported only; it doesn't change a bar.

| Span | Set A slope (n) | Set A-low slope (n) | Slope with true shock scale ≤ 0.2 (n) |
|---|---|---|---|
| 10 | 0.60 (55) | 0.27 (20) | 0.75 (42) |
| 15 | 0.50 (55) | 0.29 (20) | 0.79 (43) |
| 20 | 0.59 (55) | 0.75 (20) | 0.89 (50) |
| 25 | 0.71 (43) | 0.28 (20) | 0.95 (35) |

The failure comes mostly from series whose true shocks exceed the prior's mean scale of 0.2. About a quarter of the 55 per-country fits have such shocks. Near the floor (A-low), the slope is also poor, because true changes there are small and the estimates' noise is not.

### Sequential programs (set D) and the 4-survey series

SD pooled over spans: coverage 0.859 (128; SE 0.035), false claims 0.063 (32; SE 0.071), wrong sign 0.010 (96; SE 0.022), and every fit passes. **PASS.**

| Program order | Coverage | False claims | Wrong sign | Coverage at fixed h |
|---|---|---|---|---|
| E W W | 0.84 | 0.125 | 0.042 | 0.875 |
| E E W | 0.81 | 0.125 | 0 | 0.75 |
| W W E | 0.88 | 0 | 0 | 0.75 |
| W E E | 0.91 | 0 | 0 | 0.75 |

Each order has 32 replicates. At the fixed offsets, coverage is 0.81 at h = −0.25 and 0.75 at h = +0.85 (16 replicates each). By span, coverage runs from 0.81 to 0.94.

The 4-survey series (reported only) have change coverage of 0.80 (Moldova's timing) to 1.00, curve coverage of 0.78–0.95, and no wrong signs. Each has 10 replicates.

### The two-survey changes (option b)

**PASS at every span.** Each cell has 10,000 pairs, so the SE is 0.004.

| Span | Coverage | False claims | Wrong sign | Coverage, same program / different programs | Coverage with true shock scale > 0.3 |
|---|---|---|---|---|---|
| 10 | 0.907 | 0.088 | 0.014 | 0.909 / 0.906 | 0.74 |
| 15 | 0.902 | 0.095 | 0.010 | 0.909 / 0.894 | 0.72 |
| 20 | 0.903 | 0.095 | 0.007 | 0.916 / 0.891 | 0.74 |
| 25 | 0.908 | 0.092 | 0.004 | 0.912 / 0.903 | 0.74 |

As the plan warned, option b's pooled σ_surv undercovers series with large shocks, at 0.72–0.74. The pooled coverage still passes.

### Priors against posteriors

| | Prior mean | Posterior median, all synthetic fits | Posterior SD / prior SD (median) |
|---|---|---|---|
| σ_T | 0.02 | 0.013 | 0.81 |
| σ_surv | 0.2 | 0.117 | 0.73 |

The bands rest mostly on the priors: the data narrow them by only about a fifth to a quarter. The posterior σ_surv correlates only 0.37 with the true shock scale. The fits pull large true shocks toward the prior and read the difference as change, which is the source of S2's failure. Coverage of the change stays at 0.81 even where the true shock scale exceeds 0.3 (93 replicates).

### The cut-down check on real data

There were 173 cut-down fits (47 skipped: no real survey pair within 2 years of the span with a survey between them). The reference is the full fit's change between the same years.

| Span | Fits | Cut-down interval covers the full fit's median | Same direction | Opposite signs, both stated | Width, cut / full |
|---|---|---|---|---|---|
| 10 | 40 | 0.95 | 0.70 | 0 | 1.49 |
| 15 | 44 | 0.95 | 0.70 | 0 | 1.59 |
| 20 | 52 | 1.00 | 0.71 | 0 | 1.63 |
| 25 | 37 | 1.00 | 0.86 | 0 | 1.32 |

With real shocks, timing and programs, three surveys never contradicted the full series. The direction disagreements are all "unclear" against a stated direction: the cut-down intervals are 1.3–1.6 times as wide. No sign disagreements, so nothing goes to Allen under the plan's 5% rule.

### The 17's levels

These are survey shares, percent accepting (5–10, weighted), as aggregates. The reviewer was right that many sit near the floor.

| Country | Surveys |
|---|---|
| Azerbaijan | 5.8 (1997), 2.0 (2011), 2.9 (2018, EVS) |
| Croatia | 42.4 (1996), 21.2 (1999, EVS), 20.4 (2008, EVS), 33.2 (2017, EVS) |
| Cyprus | 37.5 (2006), 20.4 (2008, EVS), 44.8 (2011), 44.2 (2019) |
| Greece | 56.9 (1999, EVS), 43.4 (2008, EVS), 51.7 (2017) |
| Hong Kong | 38.1 (2005), 54.1 (2014), 63.6 (2018) |
| Indonesia | 1.7 (2001), 4.2 (2006), 6.4 (2018) |
| Iran | 3.3 (2000), 5.4 (2007), 7.7 (2020) |
| Jordan | 0.6 (2001), 0.3 (2007), 2.5 (2014), 3.1 (2018) |
| Kyrgyzstan | 11.6 (2003), 9.9 (2011), 6.8 (2020) |
| Malaysia | 28.6 (2006), 20.8 (2012), 36.9 (2018) |
| Moldova | 13.9 (1996), 16.3 (2002), 18.5 (2006), 9.7 (2008, EVS) |
| Pakistan | 0.0 (2001), 4.3 (2012), 5.1 (2018) |
| Puerto Rico | 29.4 (1995), 40.9 (2001), 63.3 (2018) |
| Singapore | 23.4 (2002), 36.4 (2012), 37.3 (2020) |
| Thailand | 24.0 (2007), 25.2 (2013), 43.2 (2018) |
| Vietnam | 10.3 (2001), 13.2 (2006), 67.8 (2020) |
| Zimbabwe | 0.8 (2001), 9.9 (2012), 9.2 (2020) |

Surveys are WVS unless marked. The two-survey countries: Algeria 3.2 and 14.6, Andorra 89.3 and 89.2, Bangladesh 0.8 and 4.2, Ethiopia 4.1 and 6.9, Guatemala 29.3 and 39.4, Morocco 2.8 and 26.2.

Notes:
- Pakistan 2001 reads 0.0%. A share of 0 needs care in option b's logit; the check clipped it at 0.5/n.
- Vietnam's 10% to 68% and Morocco's 3% to 26% are large changes with no survey between the last two.

### What follows under the fixed rules

| Country | Span (cell) | `programs_overlap` | Result |
|---|---|---|---|
| Puerto Rico | 23 (25) | one_program | Curve |
| Thailand, Malaysia | 11, 12 (10) | one_program | Point-to-point change |
| Moldova | 12 (10) | sequential | Point-to-point change, with the offset term |
| Hong Kong, Indonesia, Jordan, Kyrgyzstan, Pakistan | 13–17 (15) | one_program | Point-to-point change |
| Cyprus | 13 (15) | interleaved | Point-to-point change, with the offset term |
| Singapore, Vietnam, Zimbabwe, Iran | 18–20 (20) | one_program | Point-to-point change |
| Greece, Azerbaijan, Croatia | 18–21 (20) | sequential | Point-to-point change, with the offset term |
| Algeria, Andorra, Bangladesh, Ethiopia, Guatemala, Morocco | 10–16 | one_program | Point-to-point change, as decided |

So, by the rules fixed before the run, 1 of the 17 gets a curve and 16 get point-to-point changes between their first and last surveys. For those 16, option b uses only the first and last surveys, so their middle surveys go unused.

This differs a lot from the decision's expectation of 17 curves, and it rests on one bar, S2, that fails because differences in change are overstated. The intervals and directions pass. Whether to accept that, and how to show the middle surveys, is for Allen.

## Decision after the check

Allen, 2026-12-23, after the short-series check:
- All 17 countries get trend curves with their bands. The check failed one bar, the calibration slope at spans of 10, 15 and 20 years: with three surveys the size of a country's estimated change spreads up to about twice the true spread. Coverage, false claims, wrong sign, the curve bands, sampling and the real-data cut-down all passed. The rule fixed before the run sent 16 of the 17 to point-to-point changes, but that fallback was never scored on the slope, and a raw two-survey difference is noisier than the curve, so it would likely do worse on the bar that failed. So the rule's outcome isn't followed, and this is recorded as a departure from it.
- No special note on the 17 pages (Allen, 2026-12-23): a note about uncertainty should come from the results, not from the inputs such as the number of surveys, and the results already report it in each country's intervals and bands, which passed their coverage checks. The 17 stay out of group statistics and comparisons, as already decided.
- Wherever a point-to-point change is shown (the 6 two-survey countries), every survey still appears as a point with its interval.
- Open for the build: a convention for a survey at 0% (Pakistan 2001).

## Estimates 0.4.0 (build)

Written before the build, 2026-12-23. It applies Allen's decisions above: curves for the 17, point-to-point changes for the 6, the latest level and the age gap for all 23, no note keyed to the number of surveys, and the 23 outside every group or pooled statistic.

### Table design: new tables, the 0.3.0 tables untouched

The 23 go into four new tables. No 0.3.0 table gains a row or a column, except `calibration.csv`, which gains the short-series rows below.

| Table | Rows | Columns |
|---|---|---|
| `countries_more.csv` | 23, one per country | Mostly `countries.csv`'s columns, plus `coverage` (`trend` for the 17, `two_survey` for the 6), `latest_year`, `latest_accept_med/lo90/hi90` and `latest_basis`. It leaves out the columns that come from pooled fits or group statistics: `age_gradient_*`, `who_changed_level`, `drift_level`, `within_cohort_level`, `late_dip` and the flag counts |
| `trend_more.csv` | The 17's yearly curves | Exactly `trend.csv`'s columns |
| `surveys_more.csv` | Every IVS survey of the 23, used or not | Exactly `surveys.csv`'s columns |
| `age_latest_more.csv` | The latest survey's age bands, for the 23 | Exactly `age_latest.csv`'s columns |

Why new tables rather than new rows with a column for the level of results:
- The site builder, the post's scripts, the checks and the README's counts read `countries.csv` and `trend.csv` whole and treat every row as one of the 55. New rows would enter them silently.
- A new column would change every line of the 55's rows, so they couldn't be byte-identical to 0.3.0.
- With separate tables, a consumer gets the 23 only by asking for them. The columns they share have the same names and meanings, so the site can reuse its code.

The rows of `countries_more.csv`:
- **The 17:** the per-country time fit at the 55's settings: 2000 draws, 4000 tuning steps, target acceptance 0.95 and seed 7. Azerbaijan, Croatia, Greece and Moldova, sequential by `overlap()`, are fitted only with h ~ N(0.35, 0.34) and target acceptance 0.99, as the five sequential countries among the 55 were (`trend_fit` = `time_wide`). A fit that misses the sampling bar is rerun at target acceptance 0.99, then with 4000 draws. The curve, change and direction are scored exactly as for the 55: `neutral_eta`, `change_pts` from the first year to the last, and the direction from the 90% interval. `latest_accept` is the program-neutral curve in the last year (`latest_basis` = `curve`), as in the 55's `trend.csv`.
- **The 6:** option b, as checked. Each survey's level in log-odds draws is logit p̂ minus a Normal sampling error on Kish n, minus a t4 shock with scale from `time_hier.nc`'s σ_surv draws, minus h·(evs − ½) with h ~ N(0.35, 0.34). The change is the accepting share at the last survey minus the first, in points. All 6 were surveyed only by the WVS, so the offset term cancels, but the code keeps it. There are 4000 draws, seeded by the country code. `latest_accept` is the latest survey's share with its raw-point interval (`latest_basis` = `survey`). `trend_fit` is empty and `sharp_turn` is NA.
- **The age gap for all 23:** the existing under-30 rule: NA, with `gap_note`, where the latest survey's 18–29 or 70+ band has fewer than 30 respondents. Bands under 30 aren't published in `age_latest_more.csv`.

New `calibration.csv` rows, named `short_series_*`, from `data/models/short_series_checks.json`. For each of S1 to S5 and option b, the lowest and highest over the four span cells. Their notes say what each measures and that S2 missed its bar at 10, 15 and 20 years. These are results of the method's check, not notes on any country. Nothing on a country row refers to its number of surveys.

### Inputs

`scripts/make_more_cells.py` writes `data/cells_time_more.parquet` (survey level) and `data/cells_binary_more.parquet` (survey by age band) for the 23. It reads them through `pdt.load` (`analysis_frame(selected_only=False)`) with the same rules as `make_time_cells.py` and `make_cells.py`: valid answers, no odd-scale surveys, Kish n. It leaves the 55's cell files alone. `scripts/fit_time.py` gains `--cells`, defaulting to `data/cells_time.parquet`, so the 55's fits are reproduced unchanged. The build reads the 23's fits as `data/models/time_<Country>[_wide].nc`.

### A survey at 0%

Pakistan 2001 reads 0.0% accepting. That needs no new convention:
- **Raw point** (`surveys_more.csv`): the existing raw-point interval, Wilson 90% on Kish n, as in `surveys.csv`. It handles p = 0: the point is 0.0 and the upper limit is z²/(n + z²), about 0.1% at Pakistan's n.
- **Curve:** the time model's likelihood is binomial on the Kish counts (y = 0 is allowed), so nothing is clipped.
- **Option b:** it takes logit p̂, so p̂ is clipped to [0.5/n, 1 − 0.5/n], as in the check. None of the 6 is at 0 or 100%, so the clip doesn't bind.

The build reports Pakistan 2001's answer distribution as aggregates (the share at each code), so a coding problem would show. If one does, it goes to `planning/issues.md`.

### How the checks prove the 55 unchanged

`check_estimates.py` gains:
- **Check 13, the 55 byte-identical:** every 0.3.0 table file, read from git at 8db61c8, is byte-identical to the 0.4.0 file. The one exception is `calibration.csv`, where every 0.3.0 line must appear unchanged and every added line must be a `short_series_*` row. The 55's fits and cells keep their SHA-256 in `provenance.json`.
- **Check 14, the 23 outside pooled tables:** no iso3 or country of the 23 appears in any 0.3.0 table, including `who_changed`, `within_cohort`, `drift`, `offsets`, `period_turn`, `calibration`, `cohorts` and `two_models`.
- **Check 15, the new rows:**
  - `countries_more` has the 17 with `coverage` = `trend` and the 6 with `two_survey`, disjoint from the 55;
  - `trend_more` covers each of the 17's spans with no missing year, and its last year equals `latest_accept`;
  - every used survey of the 23 is in `surveys_more`, and its counts per program match `surveys_wvs` and `surveys_evs`;
  - `programs_overlap` is recomputed from the surveys;
  - the 17's fits pass the sampling bar (check 1, from `provenance.json`'s diagnostics).
- **Check 5, extended to the `_more` tables:** no published share or band has fewer than 30 respondents, and a gap is NA exactly where a band is suppressed.

Checks 3, 4 and 8 (keys, values, codebook) cover the new tables, with the 23's iso3 as their key set. Check 9 rebuilds into a temporary directory and requires byte-identical files.
