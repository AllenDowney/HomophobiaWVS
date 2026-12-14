# Period and cohort on the site: a plan

Task 16. Written 2026-12-14 by teal, from the background Allen decided with main on 2026-12-14. Planning only: nothing is fitted or built. Unity is down until about 2026-12-18, so every step below is marked by whether it needs Unity.

**Status:** draft, for a cold review and triage. The judgment calls for Allen are in section 8.

## 1. What is already settled

- **The model.** The production fit, `APC_real_t4000_ss0_dated` ([../ivs/models/binary.py](../ivs/models/binary.py)), is CultureWar's period-cohort structure: model10 pooled across the 55 countries the way model11 pools across sex, with per-country period deviations D_c and, for the 26 long series, cohort deviations K_c ([model_plan.md](model_plan.md), MA).
- **What is published.** The equal-country sweep and its regional rows are in `who_changed.csv` (estimates 0.2.2). The components as curves, and cohort trajectories, are not published anywhere.
- **What depends on f.** The split of change between period and cohort depends on f, the share of the age gap that is aging. At f = 0 the equal-country rates are about 0.27 logits per decade for period and 0.28 for cohort, on the accepting side; at f = 1, 0.55 and 0.005. The fitted surface is the same at every f, so a cohort trajectory read off the surface doesn't depend on f.
- **What the checks allowed.** Per-country components failed the synthetic support checks: S2's share coverage was 0.78, and S7's period calibration slope was 0.795 ([estimates_v01.md](estimates_v01.md), section 10). Regional components passed. The young-cohort bend in the dated S2 fit is consistent with chance ([cohort_bend.md](cohort_bend.md)).

The recommendation this plan was asked to test:
- cohort trajectories on the country pages, if a coverage check on the existing synthetic fits passes for them;
- period and cohort components on regional pages and the methods pages, at f = 0 beside the sweep;
- per-country components off until a per-country check passes.

Section 3 tests the first point with a quick sizing run on the existing fits. Its short answer: the recommendation holds, with four changes:
- trajectories go in their own chart, not on the trend chart;
- they are at the trend's mode convention, as surveyed;
- the five countries surveyed by one program and then the other get the chart without a stated change;
- per-country coverage is judged against what a calibrated fit gives, not country by country.

## 2. What exactly is shown

### 2.1 Cohort trajectories (country pages)

A cohort trajectory is the share accepting among people born in one decade, in one country, followed across the years it was surveyed. It is read off the production fit's surface.

| Choice | Definition | Why |
|---|---|---|
| Quantity | For country c, birth decade d and year t: the mean over the ten birth years b = d, …, d + 9 of 100 × (1 − logistic(η)), with η = α_c + T(t) + D_c(t) + g_c·z(t − b − 0.5) + A_curv + B_curv,c (interpolated between band mean ages, as `ivs/drift.py` does) + C(b) + K_c(b) + the program term + the mode term (below). No survey shock | The surface without single-survey noise, as the trend is. Equal weight per birth year keeps the definition free of population data |
| Cohorts | Birth decades 1920s to 1990s. A decade appears in year t only if all ten of its birth years are aged 18 to 89 that year. So the 1990s appear from 2017, the 1980s from 2007, and the 1920s until 2009 | The group's membership stays fixed along the line. With a partial decade, younger members would join over time and create change that isn't there |
| Which countries and decades | A decade is shown for a country if at least two of the country's survey years qualify and each has at least 30 respondents born in that decade | A trajectory needs two observed points; 30 is the estimates' small-cell rule |
| Years | Every year on the yearly grid from the decade's first qualifying survey year to its last, with markers at the survey years. No extrapolation before the first or after the last | Between surveys the line is the model's interpolation, as the trend is. Extending past the last survey would be a forecast |
| Scale | Percent accepting (answers 5–10 among those who answered) | The pages' scale. Logits stay in the tables |
| Intervals | 90% credible, model-based, without clustering, as everywhere else | |
| Program | The program-neutral level: (h + u_c)·½. For the 23 one-program countries, u_c isn't identified, so each draw adds u* ~ N(0, σ_h), with the fit's own σ_h draw, seeded by the country's ISO numeric code. This is the treatment finding 9 gave the trend | Matches the trend's neutral level. For one-program countries it widens the level and leaves the within-cohort change unchanged |
| Mode | As surveyed, like the trend, where that is well defined: in the 11 countries whose latest survey was self-administered and every survey after the first self-administered one was too, m_selfadm is added in full from that first survey on. It ramps in linearly from the previous survey's year, so the line has no step. Germany (2017 self-administered, 2018 not) and Sweden (2009 self-administered, 2011 and 2017 not) stay at the interviewer level | Allen's mode decision (option c, [mode_note.md](mode_note.md)) keeps curves as surveyed. At the interviewer level the trajectories would end about 3.4 points below the trend in those countries (sizing, section 3.4) |
| The headline number | For each decade shown: the change from its first to its last qualifying year, in points, with its 90% interval, and its direction (rise, fall or unclear, by whether the interval excludes 0) | It answers the section's question, and it is the quantity the support check scores |

What a trajectory is not: it is not the cohort component. Its rise mixes period change and aging, in proportions that depend on f. As a description, "people born in the 1950s were more accepting in 2018 than in 1990", it holds at every f.

### 2.2 Components (regional pages and the methods pages)

| Choice | Definition |
|---|---|
| Quantity | The existing `who_changed.csv` rows for the four groups and `equal_country_mean_55`: period, cohort and total rates over each country's span, averaged with equal weight over the group's countries |
| f | f = 0 leads, as the headline does (Allen, 2026-12-12, [model_plan.md](model_plan.md) §11.8). The sweep from f = 0 to 1 is drawn beside it on the same page, never on another page |
| Plain terms | The cohort share of the change, in a sentence that carries its condition: "If people's views don't change as they age, about 45% of the rise in this group's typical country came from generations replacing each other, and the rest from everyone changing. If the whole age gap is aging, almost none of it did." Shares are rounded to the nearest 5 points, as "about" |
| Intervals | Model-based 90% for the groups, which is what the table has; clustered for the 55-country mean, as in the posts |
| Rates | Logits per decade stay in the tables and on the methods page, not on regional pages |

The f = 0 shares in 0.2.2 are about 45% (Western Europe and Oceania), 70% (post-communist Europe and the Caucasus), 35% (the Americas), 50% (Asia and Africa) and 51% for all 55. The post-communist share is high because the period part there is small (0.13 logits per decade), not because the cohort part is larger.

Components as curves (the period path by year, the cohort curve by birth year) aren't in this plan, except the pooled ones already reported in model_plan.md §11.3, which can go on the methods page as they are. Regional curves would need checks of their own.

### 2.3 Per-country components

Off. Nothing in this plan changes that. They return only if a per-country check passes (section 4.3).

## 3. Sizing on the existing fits

A quick run before writing the criteria, to learn whether the existing synthetic fits can answer the question at all. It used a scratch script under the 6 GB limit, every 8th draw, and points at survey years only, with the decade shown where its middle member was aged 20 to 80. That rule is looser than section 2.1's. These numbers are for sizing; the check in section 4 replaces them.

### 3.1 Can the existing fits test trajectories?

Yes. Every APC synthetic fit stores what the surface needs: α, T, D, g, A_curv, B_curv, C, K, h, u and m. Every truth can be rebuilt from its seed: `truth_full()` and `cohort_extra()` in [../scripts/check_support.py](../scripts/check_support.py) already do it. The truth's surface is known at every year and age, and the same at every f. None of these truths has a program effect, so the program-neutral level is tested only where it is zero. That gap matters for the sequential countries (section 6).

### 3.2 Results

| Scenario (fit) | Points | Level coverage | Level RMSE | Change coverage | Change slope | Change RMSE |
|---|---|---|---|---|---|---|
| S1, f = 1 (old settings) | 1,803 | 0.91 | 2.3 points | 0.89 | 0.88 | 4.3 points |
| S2, cohort only (production) | 1,797 | 0.89 | 2.3 | 0.87 | NA (true change is 0) | 4.3 |
| S3, post-1985 departure (old) | 1,803 | 0.91 | 2.2 | 0.87 | 0.87 | 4.0 |
| S7, f = 0.5 (production) | 1,797 | 0.91 | 2.2 | 0.90 | 0.88 | 4.4 |
| S9n, a step in 5 countries (production) | 1,797 | 0.88 | 2.6 | 0.87 | 0.87 | 4.4 |

"Change" is each trajectory's first-to-last change, 385 or 386 trajectories per scenario. The true change has an SD of about 12 points across trajectories, except in S2, where it is 0 everywhere. So S2's change coverage measures how often the fit shows a change where there was none: 13% of the time, close to the nominal 10%.

By decade, level coverage is 0.83–0.95 in every scenario. Change coverage is lower at some ends and in the middle: 0.78 (S3, 1920s), 0.82 (S1, 1920s; S9n, 1950s) and 0.83 (S9n, 1990s). Each decade has about 50 trajectories per scenario, so the SE is about 0.05.

### 3.3 Per-country coverage is the wrong unit

Country by country, level coverage falls below 0.85 in 11 to 16 of the 55 countries, with minima of 0.30 to 0.50. That is what a calibrated fit gives. A country's points share α_c, D_c and g_c, so they miss together. When a posterior draw stands in for the truth (200 replicates), the count of countries below 0.85 is 15 or 16, with a 5–95% range of 10 to 24, for S2 and S7. So a rule that every country reach 85% would fail a correct model. Section 4 judges coverage pooled over points, with an SE clustered by country, and compares the count of low countries with that null.

Coverage doesn't depend on how many surveys a country has. It is 0.89–0.92 for countries with 5 or fewer surveys, 6–8, and 9 or more (S2 and S7).

### 3.4 The trajectories against the trend, on the real data

The trend on the country pages comes from per-country time fits; trajectories come from the APC fit. The two can disagree. At each of the 308 surveys matched, the APC surface was averaged over the survey's own age mix, at the interviewer level, and compared with `trend.csv`:
- the median absolute difference is 1.5 points, and the 90th percentile 4.3;
- 2% of surveys fall outside the trend's 90% band;
- the largest differences are Chile 2018 (+13.6, a late dip the time fit follows), Hungary 1999 (+9.5, the flagged survey), Slovakia 2008 (−9.3) and Portugal 2020 (−8.9);
- at the 8 matched self-administered surveys, the APC at the interviewer level sits 3.4 points below the trend on average, against −0.1 elsewhere. That is why section 2.1 adds the mode term as surveyed.

### 3.5 Small cells, approximately

These counts are from the band cells, which only approximate birth decades; the build counts respondents by birth year. Of about 1,800 country × survey × birth decade combinations (1920s–1990s), about 24 have fewer than 30 respondents: 12 in the 1920s, 8 in the 1930s, 3 in the 1940s and 1 in the 1990s. About 377 of 432 country × decade pairs have at least two surveys with 30 or more.

## 4. Support checks before publishing

All of these run locally, on existing fits. None needs Unity. They are fixed here, before the check runs. They use the project's standing bars (coverage ≥ 85%, calibration slope in [0.8, 1.2]). Two rules are new, and both were written after the sizing in section 3: the clustered SE and the null comparison (T3). They are labelled as such.

### 4.1 Cohort trajectories: `scripts/check_trajectories.py`

**Fits:** S1 and S3 (old settings), S2, S7 and S9n (production settings), as `check_support.py` uses them. S10 is reported only.

**Unit:** a trajectory point, defined exactly as in section 2.1: decades, the 18–89 rule, the 30-respondent rule on the synthetic cells' real counts, and the yearly grid. **Truth:** the scenario's surface, with the same average over birth years. These truths have no program effect and no mode effect, so neutral equals the truth.

| # | Check | Criterion | If it fails |
|---|---|---|---|
| T1 | Levels, per scenario | Coverage of the 90% intervals ≥ 0.85, with the SE clustered by country. Calibration slope (truth on posterior median) in [0.8, 1.2]. RMSE reported, without a bar | No trajectories on any page |
| T2 | Within-cohort change, first to last year, per scenario | Coverage ≥ 0.85, SE clustered by country. Slope in [0.8, 1.2] where the truth varies; in S2, where every true change is 0, coverage alone is the test. RMSE reported | Trajectories may still be drawn, but no change is stated |
| T3 | Countries | The number of countries whose level coverage is below 0.85 falls inside the 5–95% range of the same count when a posterior draw stands in for the truth (200 replicates, per scenario). New rule, written after the sizing | Report which countries, and whether they share a trait (few surveys, one program, a step country); those countries' trajectories stay off |
| T4 | Decades | Pooled over the five scenarios, change coverage per birth decade ≥ 0.85 − 2 SE (clustered by country) | That decade is dropped from every page |
| T5 | Subgroups | Pooled over the five scenarios: countries with 4 surveys, one-program countries, the 26 long series, and S9n's step countries: change coverage ≥ 0.85 − 2 SE. The five sequential countries are reported only, since five is too few | That subgroup's trajectories stay off |
| T6 | Invariance to f | On the production fit, trajectories rebuilt from the f = 0 and f = 1 reallocations (period path P_f, aging f·g_c, cohort slope −(1 − f)·g_c) equal the direct computation to 1e-9 | A code error: fix before anything else |
| R1 | S10, outside the model class (a bend at 1998 for under-40s only) | Reported: coverage and change error, by decade | No pass mark; it tells the methods page how far an age-by-period interaction would mislead |
| R2 | Real data: trajectories against the trend | Section 3.4's comparison with section 2.1's definition (as surveyed, neutral with u*), per survey. Reported, with every survey where the APC level falls outside the trend's band | Each such country gets a note under its trajectory chart (section 6) |

**A limit, stated with the results.** Each scenario has one seed, and every country shares one global T and C. So, as cohort_bend.md §4 found for the drift, coverage across countries isn't 55 independent trials. The clustered SE handles the within-country part only. One seed can't tell 0.85 from 0.80. If T1 or T2 passes by less than one SE, the result goes to the coordinator before anything is built. More seeds would need Unity (section 7).

### 4.2 Regional components

They passed check 4 ([estimates_v01.md](estimates_v01.md) §10): 120 region × f × part rows over S1, S2 and S7, with coverage 1.00, RMSE 0.012 and slope 0.99. The pages will show them by region, so the check is restated per region and widened. This runs in `check_support.py`.

| # | Check | Criterion |
|---|---|---|
| G1 | Each region separately, over S1, S2, S3, S7 and S9n, at f = 0, 0.5 and 1, period and cohort parts (30 rows per region) | Coverage ≥ 0.85, RMSE < 0.1 logits per decade, slope in [0.8, 1.2] where the truth varies |
| G2 | The cohort share at f = 0 and 0.5, where the publication rule shows it | Coverage ≥ 0.85 over region × scenario rows |
| G3 | Interval width | The median 90% width is reported beside the RMSE. Coverage of 1.00 says the intervals are wide, which is conservative. It is reported, not failed |

f = 1 is included, though the sweep is linear in f, because a region could pass at one end and not the other. If G1 or G2 fails for a region, that region's page shows the 55-country mean and says why.

### 4.3 Per-country components, if Allen wants them later

This is cohort_bend.md's option B, with the criteria it set: S2, S7 and S9n at production settings, seeds 1–9, and S1 and S3 at seeds 0–9. Coverage must be ≥ 0.85 at every f, with a seed-clustered SE; the slope rule and its exemption as stated there; and all scenarios must pass. That is 47 fits, under an hour of wall time on Unity. Not recommended now (section 8, call 3).

## 5. Where it goes on the site

[site_revision.md](site_revision.md) decided the structure: methods once, on country-independent pages with stable anchors; country pages in four parts per section (question, a one-sentence gloss of the method with a link, the result, the interpretation); a reader with basic statistics vocabulary. Its section 5, the plan of changes, isn't written yet. This plan supplies three pieces for it.

### 5.1 Country pages: a new section

It goes after "Are younger people more accepting than older people?", since it follows the same people across time.

1. **Question:** "Have people here changed their views over time, or is the change only younger generations replacing older ones?"
2. **Method:** "We follow people born in the same decade from survey to survey. The lines come from a model fitted to all 55 countries together, with 90% credible intervals." Then a link to the methods section `#generations`
3. **Result:**
   - a chart of the decades shown, by year, one line per decade, labelled at its end, with faint bands and markers at the survey years. It is a separate chart, on the trend chart's year axis;
   - one sentence per decade, from `cohort_change.csv`: "Born in the 1950s: 18% in 1990, 52% in 2018 (up 34 points; 90% interval 27 to 41)";
   - a folded table.
4. **Interpretation,** generated by rule from the directions:

| Directions of the decades shown | Sentence |
|---|---|
| All rise | "Every generation we can follow became more accepting. So the change here isn't only new generations replacing old ones: people who were already adults changed too." |
| None clear | "No generation we can follow clearly changed. If acceptance rose here, that came mostly from younger generations, who are more accepting, replacing older ones." |
| Mixed | Names which decades rose and which are unclear, with no summary claim |
| Any fall | Names the decades that fell, and adds a link to the "Reading this curve" notes |

Then a closing line: "How much of the change came from each? That depends on an assumption the surveys can't check." Then a link to the country's group page

Two rules for the section. It never interprets bends in a line, only first-to-last change. And it never compares the 1990s decade with the 1980s (section 6).

**The group's who-changed figures leave the country page.** They are on it now (country_pages.md, judgment call 6), with a callout that they aren't the country's. With group pages, the closing line above replaces them. This is judgment call 1.

### 5.2 Group pages: new

There are no regional pages now. The index lists the 55 countries under four groups, the scheme in `ivs.drift.REGION_SCHEME`, and those groups have no pages of their own.

A group page is one page per group (four pages), linked from the group's heading on the index and from each of its country pages. It is about the group's countries taken together, with equal weight. It never ranks or compares them: countries are listed alphabetically, with no values.

| Section (four-part form) | Result |
|---|---|
| Which countries, and when were they surveyed? | The list, with years and number of surveys, as the index has it |
| How much of the change came from generations replacing each other, and how much from everyone changing? | The f = 0 sentence (section 2.2) and the group's sweep chart beside it: the cohort share from f = 0 to 1, labelled at 0, 0.5 and 1, with its band. The 55-country line is drawn faintly for reference. The method gloss links to methods#who-changed and names the assumption in the same sentence as the number |
| What this doesn't tell you | The assumption, the DK sensitivity (51% to 44% for all 55), and that the figures aren't any one country's |

A group trend (the equal-country mean of program-neutral trends) and pooled group trajectories would be natural later sections. Each is a new quantity with its own check, so neither is in this plan.

### 5.3 Methods pages

Two sections, each with a stable anchor:
- **#generations, "Following generations".** What a trajectory is; why it doesn't depend on the aging assumption; the definitions in section 2.1; the synthetic-check results from section 4.1, from `calibration.csv`; R2's comparison with the trend, and why two models are used; the caveats in section 6.
- **#who-changed,** which exists, extended:
  - why the split depends on f, with the sweep;
  - why it is shown by group and not by country, with the failed per-country checks in a sentence;
  - the rates in logits per decade;
  - the pooled period bend and cohort curvature from model_plan.md §11.3, worded as "period or survey-wide".

## 6. Risks and how each is handled

| Risk | Handling |
|---|---|
| Readers take the f = 0 components as fact | Never on a country page. On a group page, the condition is in the same sentence as the number, and the sweep is on the same page, beside it. Shares are rounded to 5 points, as "about". The reader test (section 7, step 7) asks: "Does this number depend on an assumption? Which?" A wrong answer from the cold reader sends the wording back |
| The young-cohort bend | The trajectories don't use the drift's new-adult rule, so the bend doesn't carry into the future here. The 1990s decade appears only from 2017, in countries with two qualifying surveys. The page never compares it with the 1980s ("the newest cohorts are less far ahead" stays out, as in the posts: not robust to DK, and S3 overstates such departures by about a quarter). T4 can drop the decade |
| Sparse cohorts at the ends | The 18–89 rule, two qualifying surveys, 30 respondents per survey, and T4's per-decade check. In the sizing, half of the small country × survey × decade combinations were in the 1920s and a third in the 1930s (section 3.5) |
| Countries with few surveys | 13 countries have 4 surveys. Their trajectories rest on two to four points, and their shape between surveys is mostly the pooled trend's, since D_c is shrunk and they have no K_c. The section says how many surveys each line rests on. T5 checks them as a group. Only first-to-last change is stated |
| Sequential-program countries (Albania, Bosnia and Herzegovina, Canada, North Macedonia, the United States) | Their within-cohort change crosses the program switch, so part of it is the program offset, which the APC fit separates from change only by smoothness. No synthetic truth tests this (section 3.1). Until one does, they get the chart with the trend's program-switch caveat, and no stated change or interpretation sentence (`change_stated` = 0). An APC scenario with program offsets, including a sequential pattern, needs Unity (section 7, step 8) |
| Small cells | A trajectory is shown only between survey years where its decade has at least 30 respondents. Respondent counts are published only where they are 30 or more. No raw cohort shares are published or plotted in this version, so no number can be computed from a small cell |
| Two models on one page | The trend (per-country time fits) and the trajectories (APC) can differ: median 1.5 points, up to 13.6 at Chile 2018 (section 3.4). They go in separate charts. The methods page says why there are two. R2 lists every survey outside the trend's band, and that country gets a note: "Near [year], this chart and the trend above disagree by N points; the trend follows that survey more closely." |
| Pooled shape read as the country's own | The section states only first-to-last change. The methods page says that bends in a line mostly come from all 55 countries (the 1998 bend is a pooled finding, model_plan.md §11.3) |
| Self-administered surveys | With the mode term as surveyed, a late change of mode is part of the line, as it is part of the trend. The existing note on a self-administered latest survey covers both charts |
| A rise read as "people changed their minds" rather than aging | The interpretation says people "became more accepting" and "changed", not why. The methods page says a within-cohort rise is period change and aging together, split by the same unknown f |

## 7. Options, recommendations and the order of work

### 7.1 The real choices

| Choice | Options | Recommendation |
|---|---|---|
| Unit of cohort | (a) Birth decades; (b) 20-year groups; (c) the age bands at the first survey | (a). Familiar ("born in the 1950s"), up to eight lines. (b) hides the young end; (c) changes meaning by country |
| Years | (a) Survey years only, as points; (b) the yearly grid inside the observed range; (c) the country's whole span | (b), with markers at the survey years. (c) extrapolates cohorts past their surveys |
| Mode | (a) Interviewer level, as the drift; (b) as surveyed, as the trend | (b). It matches the trend and Allen's mode decision; (a) ends 3.4 points low in those countries |
| One-program countries' neutral level | (a) The fit's 0.5·h; (b) add u* ~ N(0, σ_h), as finding 9 did for the trend | (b). Same treatment as the trend; it doesn't change the within-cohort change |
| Chart | (a) On the trend chart; (b) a separate chart; (c) small multiples, one per decade | (b). (a) overlays two models; (c) takes a screen for little gain |
| Per-country check unit | (a) Every country ≥ 0.85; (b) pooled with a clustered SE, and the low-country count against a calibrated null | (b). (a) fails a correct model (section 3.3) |
| Components on group pages | (a) Cohort share at f = 0 with the sweep; (b) a counterfactual in points ("replacement alone would have taken it from X% to Y%"); (c) rates in logits | (a) now; (c) on the methods page. (b) needs a new computation and its own check, and is a later option |
| Where the group's who-changed goes | (a) Group pages, with a link from country pages; (b) country pages, as now; (c) the methods page only | (a). It is judgment call 1 |
| Sequential countries | (a) Chart without a stated change until an S4-type APC check; (b) off entirely; (c) full treatment now | (a) |
| Raw cohort shares as points | (a) None in this version; (b) plotted, with 30 or more respondents | (a). A decade × survey share is noisy, and plotting it invites reading misfit; revisit with the reader test |

### 7.2 Order of work

| Step | What | Unity |
|---|---|---|
| 1 | Cold review of this plan, triage, Allen's calls (section 8) | No |
| 2 | `ivs/cohorts.py`: trajectories, changes and the f-invariance identity, from the production fit | No |
| 3 | `scripts/check_trajectories.py` (T1–T6, R1, R2) on the existing fits; G1–G3 added to `check_support.py`; results recorded in this doc | No |
| 4 | Decide from the results which levels ship, by the rules in section 4 | No |
| 5 | Estimates 0.3.0 (section 7.3), with `check_estimates.py` extended | No |
| 6 | The site: the country section, four group pages, and the two methods sections, built into site_revision.md's plan of changes, not separately | No |
| 7 | Reader test, as site_revision.md §2 defines it, with two added questions: "Did people here change their views, or only generations?" and "Does the group's number depend on an assumption?" Then republish, and send the citation to the EVS and WVS | No |
| 8 | An APC synthetic scenario with program offsets that include a sequential pattern (an S4 variant), at production settings, one fit of about 25 minutes. If T2 passes on it for the sequential pattern, their change is stated | Yes, after about 2026-12-18 |
| 9 | Only if Allen asks: per-country components (section 4.3, 47 fits) | Yes |

### 7.3 Data products: estimates 0.3.0

New tables are a minor version under the CHANGELOG policy. No existing value changes.

| Table | Rows | Columns |
|---|---|---|
| `cohorts.csv` | country × birth decade × year, within the shown range | `iso3`, `owid_entity`, `country`, `birth_decade`, `year`, `accept_med/_lo90/_hi90`, `survey_year` (1 if the country was surveyed that year), `respondents` (in that decade at a survey year, where 30 or more; else NA) |
| `cohort_change.csv` | country × birth decade | keys, `first_year`, `last_year`, `surveys`, `change_pts_med/_lo90/_hi90` (from the draws of the difference, not the difference of medians), `change_direction`, `change_stated` (0 for sequential countries until step 8) |
| `countries.csv` | new column | `cohorts_level`: `country` or `none`, as the checks decide (like `who_changed_level`) |
| `calibration.csv` | new rows | T1 and T2's coverage and RMSE, so that the methods page cites a table, not a constant |

`who_changed.csv` already has the group rows the group pages need.

**How they are built:** by `build_estimates.py`, calling a new module `ivs/cohorts.py` the way it calls `ivs/drift.py`. Its `support()` reads `data/models/trajectory_checks.json`, written by `check_trajectories.py`. Respondent counts by birth decade come from the analysis frame in `data/`, by single birth year, through `pdt.load`. They are aggregates, and only those of 30 or more are written.

**Codebook:** an entry for every new column, with unit, range, definition and source, and the decade rule and the mode convention stated in the definitions. **README:** a "Following generations" section, the limits from section 6, and that trajectories come from a different model than `trend.csv`. **provenance.json:** the fit is already listed; the check file is added.

**Checks added to `check_estimates.py`:**
- **Keys:** iso3 × decade × year unique; years inside the country's span and the decade's shown range.
- **Values:** in [0, 100], with lo ≤ med ≤ hi.
- **Small cells:** every `survey_year` row that bounds a trajectory has `respondents` ≥ 30, and no `respondents` below 30 is written.
- **Draws:** `cohort_change` recomputed from the draws matches.
- **T6:** f-invariance holds.
- **The rest:** the codebook covers every column; a rebuild is byte-identical; every file is tracked.

## 8. Judgment calls for Allen

1. **Group pages, and moving the group's figures off country pages.** Four new pages, one per group of countries, would carry the "how much was generations replacing each other" figures with the assumption beside them. The country pages would keep a link instead of the group's numbers, which they show now under the country's name. Recommendation: yes to both. It keeps every figure that depends on the aging assumption off pages headed by one country.
2. **Two models on one country page.** The trend comes from a model of each country alone. The generations chart has to come from the model of all 55 together, because only that model has ages and birth years. They usually agree within about 1.5 points, but in a few surveys they differ by up to 14 (Chile 2018). Recommendation: show both, in separate charts, with a note wherever they disagree and the reason on the methods page. The alternative is to leave generations off country pages, which loses the one per-country result that doesn't depend on the aging assumption.
3. **Per-country split on Unity.** The checks for "how much was generations" country by country failed narrowly, and more simulated fits (47, about an hour on Unity) could settle whether that was chance. Recommendation: not now. The generations chart answers most of what a country reader asks, without the assumption.

The other choices in section 7.1 follow from decisions already made (the f = 0 headline, the mode decision, finding 9, the small-cell rule) and don't need Allen.
