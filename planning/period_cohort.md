# Period and cohort on the site: a plan

Task 16. Written 2026-12-14 by teal, from the background Allen decided with main on 2026-12-14. Revised the same day after a cold review (section 9). Planning only: nothing is fitted or built. Unity is down until about 2026-12-18, so every step is marked by whether it needs Unity.

**Status:** checks run (section 10, 2026-12-16): every check passed under the bars set beforehand, so the per-country chart and statement are published under Allen's decisions of 2026-12-15 (section 8). Next is estimates 0.3.0 (section 7.2, step 5). U1–U3 wait for Unity.

## 1. What is settled, and one equivalence

- **The model.** The production fit, `APC_real_t4000_ss0_dated` ([../ivs/models/binary.py](../ivs/models/binary.py)), is CultureWar's period-cohort structure: model10 pooled across the 55 countries the way model11 pools across sex. It has per-country period deviations D_c and, for the 26 long series, cohort deviations K_c ([model_plan.md](model_plan.md), MA).
- **What is published.** The equal-country sweep and its rows for the four groups are in `who_changed.csv` (estimates 0.2.2). Within-cohort change and cohort trajectories aren't published anywhere.
- **What depends on f.** f is the share of the age gap that is aging. The split of change between period and cohort depends on it. At f = 0 the equal-country rates are about 0.27 logits per decade for period and 0.28 for cohort, on the accepting side. At f = 1 they are 0.55 and 0.005. The sweep reallocates g_c after the fit, so the fitted surface is the same at every f. A cohort trajectory read off the surface doesn't depend on f.
- **What the checks allowed.** The per-country components missed the synthetic support checks, which are scored across the 55 countries, narrowly: S2's share coverage was 0.78, and S7's period calibration slope was 0.795 against a bar of 0.8 ([estimates_v01.md](estimates_v01.md), section 10). Group components passed. The young-cohort bend in the dated S2 fit is consistent with chance ([cohort_bend.md](cohort_bend.md)).

**The equivalence (review finding 1).** Follow people born in one decade in country c from year t0 to t1. On the logit scale their change is:

```
ΔP_c + g_c·(t1 − t0)/10 + Δ(age curvature A_curv + B_curv,c) + Δ(mode term)
```

The cohort terms C and K_c don't change, because the birth years are fixed. The per-country period part at f = 0 is ΔP_c + g_c·Δt/10 over the country's span (`ivs/models/sweep.py`). So within-cohort change is, apart from age curvature, mode and the interval it covers, the per-country f = 0 period component. That component narrowly missed the check of the per-country estimates (across the 55 countries): S7's slope was 0.795 against a bar of 0.8.

A within-cohort change is f-free as a description: "people born in the 1950s were more accepting in 2018 than in 1990" holds at every f. But estimating it per country is the same problem that failed before, so this plan treats it that way. The methods page states the equivalence (section 5.3).

## 2. What exactly would be shown

### 2.1 A cohort trajectory

| Choice | Definition | Why |
|---|---|---|
| Quantity | For country c, birth decade d and year t: the mean over the ten birth years b = d, …, d + 9 of 100 × (1 − logistic(η)). Here η = α_c + T(t) + D_c(t) + g_c·z(t − b − 0.5) + A_curv + B_curv,c (interpolated between band mean ages, as `ivs/drift.py` does) + C(b) + K_c(b) + the program term + the mode term, both below. No survey shock | The surface without single-survey noise, as the trend is. Equal weight per birth year keeps population data out of the definition |
| Ages | A decade appears in year t only if all ten of its birth years are aged 18 to 85 that year. The cap at 85 limits mortality selection, since survivors past 85 are a selected group. Migration can't be capped: a decade's members in a country aren't the same people across surveys, and the methods page says so (finding 12) | The group's membership stays fixed apart from death and migration |
| Decades | 1920s to 1980s. The 1990s are dropped. They enter only from 2017, so no country can meet the 8-year span rule before the data end in 2023. Only 2 or 3 country trajectories would qualify even without the span rule | Finding 5 |
| Which decades, per country | Two or more of the country's survey years qualify, each with at least 30 respondents born in that decade, and the first and last of them are at least 8 years apart | 30 is the estimates' small-cell rule. 8 years is finding 5's minimum span for a stated change |
| Years and markers | The yearly grid from the decade's first qualifying survey year to its last, with no extrapolation. A marker sits at each survey year with 30 or more respondents from the decade. A survey year inside the range with fewer than 30 gets no marker; the line continues through it, and the table row says "fewer than 30 respondents" (finding 15) | Between surveys the line is the model's interpolation, as the trend is |
| Scale and intervals | Percent accepting; 90% credible, model-based, without clustering | |
| Program | The program-neutral level, (h + u_c)·½. In the 23 one-program countries the fit sets u_c, the country's own deviation from the common program offset, to 0, because the data can't estimate it. So each draw takes u_c from N(0, σ_h) instead, using that draw's σ_h and seeded by the country's ISO numeric code. This is how finding 9 treated the trend, and it widens the level without changing the within-cohort change (finding 15) | Matches the trend's neutral level |
| Mode | As surveyed, like the trend, where that is well defined. In the 11 countries whose latest survey was self-administered, and whose surveys after the first self-administered one all were, m_selfadm ramps in linearly from the previous survey's year and is in full from the first self-administered survey on. Germany (2017 self-administered, 2018 not) and Sweden (2009 self-administered, 2011 and 2017 not) stay at the interviewer level. In those 11 countries the change includes the switch to web or mail. The page and the codebook say so, and the tables carry the change without the mode term beside it (finding 11) | Allen's mode decision (option c, [mode_note.md](mode_note.md)) keeps curves as surveyed. At the interviewer level, trajectories end about 3.4 points below the trend in those countries (section 3.3) |

### 2.2 The country-level statement

Decades in a country share one period path: their changes differ only through age curvature and the interval each covers. So differences between decades are mostly built into the model (finding 3). The country gets one statement, not one per decade:
- **The quantity:** the within-cohort change per decade, in points, averaged with equal weight over the decades shown, with its 90% interval from the draws of that average.
- **The direction:** rise or fall where the interval excludes 0, else unclear.
- **The note:** the chart says that the lines share one period path, so their similar shapes come from the model, not from separate evidence for each generation.

### 2.3 Components and within-cohort change by group

| Choice | Definition |
|---|---|
| Components | The `who_changed.csv` rows for the four groups and `equal_country_mean_55`, at f = 0, with the sweep from f = 0 to 1 beside it. Plain terms, with the condition in the sentence: "On average across these 18 countries, if people's views don't change as they age, about 45% of the rise came from generations replacing each other and the rest from everyone changing. If the whole age gap is aging, almost none of it did." Shares are rounded to 5 points |
| Within-cohort change | New. The group's mean, over its countries, of the country-level statement in section 2.2: "On average across these 18 countries, people born in the same decade became about X points per decade more accepting between surveys." It doesn't depend on f. By the equivalence in section 1 it is the group's f = 0 period part, in points, which passed the group check |
| Intervals | Model-based 90%, for a fixed set of countries. See below |
| Rates in logits | In the tables and on the methods page only |

**Why model intervals (finding 9).** A group statement is about the named countries in the group ("on average across these N countries"), not about countries that might have been surveyed. Clustered intervals, a Bayesian bootstrap over countries, answer the second question. They suit the 55-country headline, which the posts read as typical of countries. So group rows keep model intervals, the wording names the set, and no clustered group rows are added.

The f = 0 cohort shares in 0.2.2 are about 45% (Western Europe and Oceania, 18 countries), 70% (post-communist Europe and the Caucasus, 19), 35% (the Americas, 9), 50% (Asia and Africa, 9) and 51% for all 55. The post-communist share is high because the period part there is small (0.13 logits per decade), not because the cohort part is larger.

### 2.4 Per-country components

Off, unchanged. They return only if the check of the per-country split passes (section 4.4). Allen's relaxed bars (section 4) apply to the country statement, not to the split.

## 3. Sizing on the existing fits

These are quick scratch runs, done before the criteria were written (6 GB limit, every 8th draw, endpoints at survey years). They aren't the check, which section 4 defines and which replaces them. Respondent counts come from the band cells, which only approximate birth decades. The build counts by birth year.

### 3.1 Can the existing fits test this?

Yes. Every APC synthetic fit stores what the surface needs: α, T, D, g, A_curv, B_curv, C, K, h, u and m. Every truth can be rebuilt from its seed: `truth_full()` and `cohort_extra()` in [../scripts/check_support.py](../scripts/check_support.py) already do it. The synthetic cells have the real respondent counts, so the decade rules give the same trajectories as on the real data.

**What the truths lack (finding 4).** The truths of S1, S2, S3, S7 and S9n have:
- no sharp turns (the period is a mild quadratic);
- no late dips;
- no age curvature (aging is linear);
- no program or mode effect;
- one seed each.

So the checks don't test the program-neutral level, the mode term, or behaviour near turns. The first three matter most for the sequential countries, the 11 mode-switch countries and the 4 late-dip countries.

### 3.2 Results under the final rule (section 2.1)

**Counts.** About 345 country × decade trajectories qualify, in all 55 countries: 35 in the 1920s, 53 in the 1930s, 54–55 in each decade from the 1940s to the 1970s, and 38 in the 1980s. The 1990s have 2 or 3 before the span rule and none after it.

**Within-cohort change, scored as a rate in points per decade (finding 1):**

| Scenario (fit) | Coverage per line | Slope | RMSE | Country statement: coverage | Slope | Rise or fall claimed | Wrong sign |
|---|---|---|---|---|---|---|---|
| S1, f = 1 (old settings) | 0.90 | 0.87 | 2.1 | 0.91 | 0.85 | 87% (truth positive in 85%) | 2% |
| S2, cohort only (production) | 0.87 | NA (truth 0) | 2.0 | 0.84 | NA | 16% (truth 0 everywhere) | — |
| S3, post-1985 departure (old) | 0.86 | 0.85 | 2.0 | 0.93 | 0.83 | 87% | 4% |
| S7, f = 0.5 (production) | 0.89 | 0.85 | 2.0 | 0.85 | 0.81 | 87% | 2% |
| S9n, a step in 5 countries (production) | 0.87 | 0.85 | 2.1 | 0.84 | 0.84 | 87% | 2% |

Per-line coverage by decade ranges from 0.77 (S3, 1920s) to 0.97, and is lowest in the 1920s–1950s.

**Reconciled with estimates_v01 §10.** That check scored the per-country f = 0 period part in logits over each country's whole span. Its slope was 0.795 on S7 and its coverage 0.855 on S2. The country statement here is the same quantity in points, over each decade's span. It lands in the same place: slope 0.81 on S7, coverage 0.84 on S2 and S9n, and a false "rise" or "fall" in 16% of countries where nothing changed. Scored per line, with spans pooled, it looks better (slope 0.85–0.87). Lines within a country aren't independent, though, so the country statement is the honest unit.

**Groups.** The group means of the country statement, 4 groups × 5 scenarios = 20 rows, have coverage 1.00, an RMSE of 0.34 points per decade and a slope of 0.97.

**The first sizing (before review)** used survey-year points with a looser decade rule and found:
- level coverage of 0.88–0.91;
- 11–16 countries below 0.85 coverage, which matches a calibrated null in which a posterior draw stands in for the truth (10–24 of 55).

That null comparison is now a reported diagnostic (R4).

### 3.3 The trajectories against the trend, on the real data

The trend on the country pages comes from per-country time fits; trajectories come from the APC fit. At 308 surveys, the APC surface was averaged over each survey's own age mix, at the interviewer level, and compared with the trend's program-neutral `accept_med`:
- the median absolute difference is 1.5 points, and the 90th percentile 4.3;
- 2% of surveys fall outside the trend's 90% band;
- the largest differences are Chile 2018 (+13.6, a late dip the time fit follows), Hungary 1999 (+9.5, the flagged survey), Slovakia 2008 (−9.3) and Portugal 2020 (−8.9);
- at the 8 matched self-administered surveys, the APC at the interviewer level sits 3.4 points below the trend, against −0.1 elsewhere.

## 4. Support checks before publishing

All of these run locally on existing fits; none needs Unity. They are fixed here, before the check runs. They use the standing bars (coverage ≥ 0.85, calibration slope in [0.8, 1.2]). Some rules were written after the sizing in section 3, and each is marked "new":
- the 8-year span;
- the false-claim and wrong-sign bars;
- the age cap at 85.

**Fits:** S1 and S3 (old settings), S2, S7 and S9n (production settings), as `check_support.py` uses them. S10 is reported only.

**A limit, stated with the results.** Each scenario has one seed, and all 55 countries share one T and C. So coverage across countries isn't 55 independent trials, and one seed can't tell 0.85 from 0.80 (cohort_bend.md §4).

**Bars for the country statement (Allen, 2026-12-15).** T2c uses relaxed bars: coverage ≥ 0.80, slope in [0.75, 1.2] where the truth varies, and in S2 a rise or fall claimed in at most 20% of countries. The reason is the limit above: with one seed, the sizing's misses (coverage 0.84, slope 0.81, 16% false claims) are within the noise, and the results say the model gets the direction right in about 98% of countries that changed. The bars are set before the check runs, so a result well below them still stops publication. The other checks keep the standing bars. The methods page states the calibration plainly: the intervals may be slightly narrow, and differences between countries may be overstated by about a fifth.

### 4.1 Trajectories and the country statement: `scripts/check_trajectories.py`

| # | Check | Criterion | If it fails |
|---|---|---|---|
| T1 | Levels at survey-year markers, per scenario | Coverage ≥ 0.85, with the SE clustered by country. The slope is reported, not held to the bar: levels vary across countries by α_c, so it is near 1 by construction (finding 13) | No trajectories on any page |
| T2 | Within-cohort change as a rate (points per decade), per line, per scenario | Coverage ≥ 0.85; slope in [0.8, 1.2] where the truth varies (in S2, where it is 0, coverage alone); RMSE reported | No trajectories on country pages |
| T2c | The country statement (section 2.2), per scenario | Coverage ≥ 0.80, and slope in [0.75, 1.2] where the truth varies. In S2, rise or fall claimed in at most 20% of countries. In S1, S3, S7 and S9n, wrong sign in at most 5% (new). Relaxed by Allen, 2026-12-15 (above) | No per-country chart or statement; within-generation change by group only |
| T4 | Decades, pooled over scenarios | Per-line coverage per decade ≥ 0.85 as a point estimate, with the clustered SE reported (cohort_bend.md §5's rule, chosen here for consistency; finding 6) | That decade is dropped |
| T5 | Subgroups, pooled over scenarios: countries with 4 surveys, one-program countries, the 26 long series, S9n's step countries | The same rule as T4. The 5 sequential countries are reported only | That subgroup's trajectories stay off |
| T6 | Code check: invariance to f | On the production fit, trajectories rebuilt from the f = 0 and f = 1 reallocations equal the direct computation to 1e-9. This tests the code, not the model (finding 13) | Fix the code |
| R1 | S10, outside the model class (a 1998 bend for under-40s only) | Reported: coverage and rate error by decade | |
| R2 | Real data, trajectories against the trend | Section 3.3 at the final definition: the APC's program-neutral level (with u_c drawn for one-program countries), at each survey's age mix, against `trend.csv`'s `accept_*` (program-neutral); `accept_surveyed_*` is also reported for one-program countries (finding 14). Every survey outside the trend's band is listed | Those countries get the two-models note |
| R3 | Real data, direction | The country statement's direction against `trend.csv`'s change over the same years (finding 4). Every country where they disagree is listed | Each such country gets a sentence saying so, if per-country publication goes ahead |
| R4 | Countries, diagnostic | The count of countries with level coverage below 0.85, against a calibrated null where a posterior draw stands in for the truth (200 replicates). Reported, with any shared trait (finding 7) | |

On the sizing, T2 would pass. T2c would fail the standing bars narrowly (coverage 0.84 in S2 and S9n, 16% false claims in S2) and pass the relaxed ones.

### 4.2 Group components

These passed check 4 ([estimates_v01.md](estimates_v01.md) §10): 120 region × f × part rows, coverage 1.00, RMSE 0.012, slope 0.99. Restated per group and widened, in `check_support.py`:

| # | Check | Criterion |
|---|---|---|
| G1 | Each group, over S1, S2, S3, S7 and S9n, at f = 0, 0.5 and 1, period and cohort parts: 30 rows per group | Coverage ≥ 0.85, RMSE < 0.1 logits per decade, slope in [0.8, 1.2] where the truth varies. The rows carry about 10 independent pieces per group (five scenarios, two parts; the sweep is linear in f), and the result says so (finding 13) |
| G2 | The cohort share at f = 0 and 0.5, where the publication rule shows it | Coverage ≥ 0.85 over group × scenario rows |
| G3 | Interval width | Median 90% width reported beside the RMSE; coverage of 1.00 means the intervals are conservative. Reported, not failed |

If G1 or G2 fails for a group, its section shows only the 55-country mean and says why.

### 4.3 Group within-cohort change

**GW:** the group mean of the country statement, against the truth's, over 4 groups × 5 scenarios. Coverage ≥ 0.85, slope in [0.8, 1.2], RMSE reported, with about 20 effective rows stated. The sizing gave 1.00, 0.97 and 0.34 points per decade.

### 4.4 Optional, on Unity

| Batch | What | Decides |
|---|---|---|
| U1 | An APC scenario with program offsets, including a sequential pattern (an S4 variant), at production settings: one fit, about 25 minutes | Whether the sequential countries' within-cohort change can be stated |
| U2 | An APC scenario with a sharp period turn and a late dip (new, finding 4): one fit | How trajectories behave near turns, for the `near_turn` and late-dip countries |
| U3 | cohort_bend.md's option B: S2, S7 and S9n at seeds 1–9, and S1 and S3 at seeds 0–9 (47 fits, under an hour) | Per-country components and, with T2c rescored per seed, the per-country country statement. Not run: Allen's call (c) |

## 5. Where it goes on the site

Structure, from the triage (finding 8):
- There are no group pages.
- Each group's material goes in its own section of `pooled.html`, at `pooled.html#{group}`, in the slot [site_revision.md](site_revision.md) reserves.
- The methods sections are `#who-changed` and `#generations`, which red's revision of site_revision.md reserves for this task. That file isn't edited here.
- The site revision and this task ship together as one release, estimates 0.3.0 (Allen, 2026-12-16). The build plan for both is section 5 of [site_revision.md](site_revision.md).

### 5.1 `pooled.html#{group}`: for each of the four groups and all 55

In the four-part form (question, a one-sentence method gloss with a link, result, interpretation):

1. **"Did people born in the same decade become more accepting over the years?"** The group's within-cohort change (section 2.3), "on average across these N countries", with its interval. The gloss links to `methods.html#generations`. It doesn't depend on the aging assumption, and the page says so.
2. **"How much of the change came from generations replacing each other, and how much from everyone changing?"** The f = 0 sentence and the group's sweep chart beside it: the cohort share from f = 0 to 1, labelled at 0, 0.5 and 1, with its band, and the 55-country line drawn faintly. The gloss names the assumption in the same sentence as the number and links to `methods.html#who-changed`.
3. **What this doesn't tell you:** the assumption, the DK sensitivity (51% to 44% for all 55), and that the figures aren't any one country's.

The countries are listed alphabetically, with no values.

### 5.2 Country pages

Allen chose per-country publication (section 8, call (a)), and the group's who-changed figures stay on country pages with their callout (call (b)). If T2 and T2c pass, the new section is the following; if they don't, country pages get only a link to their group's section. It is anchored `#same-decade`, distinct from the methods anchor `#generations` (finding 8).
1. **Question:** "Did people born in the same decade become more accepting over the years?" (finding 2)
2. **Method:** "We follow people born in the same decade from survey to survey, using a model fitted to all 55 countries together. The lines share one path over time, so their similar shapes come from the model. 90% credible intervals." Then a link to `methods.html#generations`.
3. **Result:**
   - the chart (separate from the trend chart, on its year axis);
   - the country statement (section 2.2);
   - a folded table;
   - in the 11 mode-switch countries, "This includes the switch to web or mail surveys in [year]" (finding 11).
4. **Interpretation,** by direction only:
   - **Rise:** "People who were already adults became more accepting as the years passed."
   - **Fall:** the same, with "less accepting".
   - **Unclear:** "No clear change within generations here. With N surveys over Y years, there may be too little data to tell."
   - No replacement conclusion, and no sentence per decade (findings 2 and 3).

**The two-models note** goes on the 4 late-dip countries always (finding 14), and on every country R2 lists: "Near [year], this chart and the trend above differ by N points. The trend follows that survey more closely; this chart comes from a model of all 55 countries."

### 5.3 Methods sections

- **`#generations`, "Following generations".** What a trajectory is and the definitions in section 2.1. That it doesn't depend on f. The equivalence in section 1: per country, a within-cohort change is the f = 0 period part. The calibration, stated plainly: intervals may be slightly narrow and differences between countries may be overstated by about a fifth; group means are well calibrated. The age cap, migration and mortality. The check results, from `calibration.csv`. The two models, with R2. What the synthetic truths lack.
- **`#who-changed`, extended.** Why the split depends on f, with the sweep; why it is shown by group; the rates in logits; and the pooled period bend and cohort curvature from model_plan.md §11.3, worded as "period or survey-wide".

## 6. Risks and how each is handled

| Risk | Handling |
|---|---|
| Readers take the f = 0 components as fact | Never on a country page. On `pooled.html`, the condition is in the same sentence as the number, with the sweep beside it, and shares are rounded to 5 points. The reader test asks: "Does this number depend on an assumption? Which?" |
| Within-cohort change read as an answer to "replacement or change" | Descriptive questions only. No replacement conclusion anywhere a within-cohort number appears. The methods page says a within-cohort rise is period change and aging together, split by the same unknown f |
| The young-cohort bend | The 1990s are dropped (section 2.1). Trajectories don't use the drift's new-adult rule, so the bend isn't carried forward. No comparison of the youngest decade with the one before it |
| Sparse cohorts at the ends | The 18–85 cap, two qualifying surveys of 30 or more, the 8-year span, and T4's per-decade rule. The 1920s keep 35 of 55 countries |
| Countries with few surveys | 13 countries have 4 surveys. Their lines' shape between surveys is mostly pooled, since D_c is shrunk and they have no K_c. T5 checks them as a group, and the unclear sentence names the number of surveys |
| Sequential-program countries | Their within-cohort change crosses the program switch, which the APC fit separates from change only by smoothness, and no synthetic truth tests it. If per-country publication goes ahead, they get the chart with the program-switch caveat and no stated change until U1 passes (`change_stated` = 0) |
| Small cells | Endpoints and markers only at survey years with 30 or more of the decade. Respondent counts are published only where 30 or more. No raw cohort shares are published or plotted |
| Two models on one page | Separate charts; the two-models note (section 5.2); R2 and R3 |
| Lines that look alike read as separate evidence | One country statement; the method sentence says the lines share one path |
| Mode switches | The change includes the switch to web or mail in 11 countries, and the page and the codebook say so. The change without the mode term is in the table |
| Mortality and migration | Age capped at 85; migration stated on the methods page |

## 7. Options, recommendations and the order of work

### 7.1 The real choices

| Choice | Options | Recommendation |
|---|---|---|
| Unit of cohort | (a) Birth decades; (b) 20-year groups | (a) |
| Years | (a) Survey years only; (b) the yearly grid inside the observed range; (c) the whole span | (b), with markers at survey years with 30 or more |
| Old ages | (a) Cap at 85; (b) keep to 89 and state mortality selection and migration | (a), with migration stated |
| The 1990s | (a) Drop; (b) show without a stated change | (a): none meet the span rule |
| Per-country statement | (a) One per country; (b) one per decade | (a) (finding 3) |
| Mode | (a) Interviewer level; (b) as surveyed | (b), with the change without mode in the table |
| One-program countries' level | (a) The fit's 0.5·h; (b) u_c drawn from N(0, σ_h) | (b) |
| Group intervals | (a) Model, about a fixed set, worded "these N countries"; (b) add clustered group rows | (a) |
| Group components in plain terms | (a) Cohort share at f = 0 with the sweep; (b) a counterfactual in points; (c) logit rates | (a), with (c) on the methods page |
| Per-country trajectories | Allen's call (a) | Section 8 |

### 7.2 Order of work

| Step | What | Unity |
|---|---|---|
| 0 | Superseded: the site revision and this task ship together as 0.3.0 (Allen, 2026-12-16; site_revision.md 5.10) | No |
| 1 | Allen's calls (section 8) | No |
| 2 | `ivs/cohorts.py`: trajectories, country statements, group means and the T6 identity | No |
| 3 | `scripts/check_trajectories.py` (T1–T6, R1–R4, GW) and G1–G3 in `check_support.py`; results recorded here | No |
| 4 | Decide by the rules in section 4 what ships | No |
| 5 | Estimates 0.3.0 (section 7.3), with `check_estimates.py` extended | No |
| 6 | `pooled.html#{group}`, the methods sections and, if chosen, the country section; the site's "numbers unchanged" baseline moves to 0.3.0 | No |
| 7 | Reader test, with the questions "Did people born in the same decade become more accepting here?" and "Does the group's share depend on an assumption?"; republish; citation to the EVS and WVS | No |
| 8 | U1 and U2 | Yes, after about 2026-12-18 |
| 9 | U3, only if Allen asks | Yes |

### 7.3 Data products: estimates 0.3.0

New tables are a minor version under the CHANGELOG policy, and no existing value changes.

| Table | Rows | Columns |
|---|---|---|
| `within_cohort.csv` | One per scope: `equal_country_mean_55`, the four groups, and an `iso3` only if call (a) and T2c allow | `scope`, `level`, `n_countries`, `n_trajectories`, `change_per_decade_pts_med/_lo90/_hi90`, the same `_excl_mode_*`, `change_direction` (country rows), `change_stated` (0 for sequential countries until U1) |
| `cohorts.csv` | Only if call (a) allows: country × birth decade × year | `iso3`, `owid_entity`, `country`, `birth_decade`, `year`, `accept_med/_lo90/_hi90`, `marker` (1 at a survey year with 30 or more of the decade; finding 15), `respondents` (where 30 or more, else NA) |
| `countries.csv` | New column | `within_cohort_level`: `country` or `region`, like `who_changed_level` |
| `calibration.csv` | New rows | T2 and GW coverage and RMSE; for T2c, coverage, RMSE, slope, the wrong-sign rate and S2's false-claim rate (added 2026-12-16 with the coordinator's approval, for the summary post and the methods page). Cited by the methods page |
| `two_models.csv` | One per survey that gets the two-models note (R2) | `iso3`, `year`, `apc_accept_med`, `trend_accept_med`, `diff_pts`; the note gives each listed year's difference, so the United States names both 1990 and 1999 |

`who_changed.csv` already has the group rows the components need.

**Build:** `build_estimates.py` calls `ivs/cohorts.py`, as it calls `ivs/drift.py`. Its `support()` reads `data/models/trajectory_checks.json`. Respondent counts come by single birth year from the analysis frame in `data/` (through `pdt.load`); only counts of 30 or more are written.

**Codebook:** every new column, with the decade rule, the age cap, the mode convention ("in 11 countries the change includes the switch to web or mail") and the program-neutral definition. **README:** a "Following generations" section with the limits in section 6. **provenance.json:** the check file is added.

**Checks added to `check_estimates.py`:**
- keys unique, and years inside the spans;
- values in range, with lo ≤ med ≤ hi;
- every marker and endpoint has 30 or more respondents, and no count under 30 is written;
- changes recomputed from the draws match;
- T6 holds;
- the group means equal the mean of their country statements' draws;
- codebook coverage, a byte-identical rebuild, and every file tracked.

## 8. Judgment calls for Allen

(a) Each country's within-generation change (how much people born in the same decade changed between surveys) is, on the model's scale, the same number as that country's "everyone changing" part at f = 0, which narrowly missed the check of the per-country estimates (scored across the 55 countries). In the sizing, the individual lines pass when scored as rates: coverage 0.86–0.90, slope 0.85–0.87. But the one-per-country statement falls just short: coverage 0.84 in two of five scenarios, and a false "rise" or "fall" in 16% of countries where nothing changed. Options:
1. Publish the per-country chart and statement if the full check passes.
2. Show the chart with no stated change.
3. Keep both off country pages, and publish within-generation change by group on `pooled.html`, where it passes easily.

Recommendation: 3 now; 1 if the full local check passes, or later through the Unity batch in (c). Not 2: a chart shows the same unsupported number without saying so.

**Decision (Allen, 2026-12-15):** option 1, under the relaxed T2c bars in section 4. The misses are within one seed's noise, the direction is right in about 98% of countries that changed, and the binary bars shouldn't decide this alone. The methods page gives the calibration numbers.

(b) The group's who-changed figures. You decided on 2026-12-13 to keep them on country pages, with a callout that they aren't the country's. Moving them to `pooled.html#{group}`, with a one-line link from each country page, would reverse that decision. Recommendation: move them. It keeps every figure that depends on the aging assumption off pages headed by one country. Keeping them as they are is also workable.

**Decision (Allen, 2026-12-15):** they stay on country pages, with the callout, as decided on 2026-12-13.

(c) Unity for the per-country split: 47 synthetic fits, about an hour, to learn whether the narrow per-country failures were chance. Recommendation: not now. If you want per-country generation lines (call a, option 1) and the local check fails narrowly, this batch is the way to settle it.

**Decision (Allen, 2026-12-15):** not run.

## 9. Review and triage (2026-12-14)

A cold review of the first version (59619e9) confirmed its core claim: trajectories don't depend on f, because the sweep reallocates g_c after the fit. It made 15 findings, and the coordinator accepted all of them. The sizing in section 3.2 was rerun under the revised rule for this triage.

| # | Finding | Decision and change |
|---|---|---|
| 1 | Within-cohort change per country is algebraically the per-country f = 0 period part, which failed (S7 slope 0.795) | Accepted. Equivalence in section 1 and the methods page. T2 scored on rates; T2c for the country statement; reconciled with estimates_v01 §10 (section 3.2: slope 0.81 on S7, coverage 0.84 on S2 and S9n). Call (a) |
| 2 | The question and the "None clear" sentence imported replacement conclusions | Accepted. Descriptive question; the unclear sentence names the survey count and span; no replacement conclusion on country pages |
| 3 | Decades share one period path, so their differences are built in | Accepted. One country statement; a note that the lines share one path; per-decade sentences dropped; T2c scores the statement (false-claim rate in S2, wrong-sign rate elsewhere) |
| 4 | The synthetic truths lack sharp turns, late dips, age curvature, program and mode effects, and seeds | Accepted. Listed in section 3.1; R3 added; U2 (sharp turn and late dip) added to the optional Unity batch |
| 5 | A minimum span; decide on the 1990s; recount | Accepted. 8 years; the 1990s dropped (none qualify); counts recomputed (section 3.2) |
| 6 | T4 and T5 should use the point-estimate rule with the SE reported | Accepted, labelled as cohort_bend.md §5's rule |
| 7 | T3 should be a diagnostic | Accepted. Now R4 |
| 8 | No group pages; `pooled.html#{group}`; the site revision ships first; distinct anchors | Accepted. Section 5 rewritten; country anchor `#same-decade`; site_revision.md not edited |
| 9 | "On average across these N countries"; clustered group rows or a justification | Accepted. The wording, and model intervals justified as being about a fixed set (section 2.3) |
| 10 | The calls for Allen, rewritten | Accepted. Section 8 |
| 11 | The mode switch is inside the change | Accepted. Stated on the page and in the codebook; `_excl_mode_*` columns |
| 12 | Mortality selection and migration | Accepted. Age cap at 85; migration stated |
| 13 | T6 is a code check; T1's slope is near 1 by construction; G1 has about 10 effective rows; consistent subgroup rules | Accepted, all four |
| 14 | The two-models note for the 4 late-dip countries; R2's program level | Accepted. The note always for Slovakia, Chile, Peru and Bulgaria; R2 compares program-neutral with program-neutral, and also reports `accept_surveyed_*` |
| 15 | `survey_year`'s name; markers under 30; the u* sentence | Accepted. Renamed `marker`; the rule in section 2.1; the sentence reworded |

## 10. Check results (2026-12-16)

The checks in section 4 ran locally on 2026-12-16, under a 6 GB memory cap, with the bars as written before the run. No bar was changed after the results. Code: [`ivs/cohorts.py`](../ivs/cohorts.py), [`scripts/check_trajectories.py`](../scripts/check_trajectories.py), the `--groups` mode of [`scripts/check_support.py`](../scripts/check_support.py), and the tests in [`tests/test_cohorts.py`](../tests/test_cohorts.py). Results: `data/models/trajectory_checks.json` and `data/models/group_checks.json`.

### 10.1 Limits

- **One seed per scenario.** All 55 countries share one T and C, so coverage across countries isn't 55 independent trials (section 4). A coverage of 0.84 can't be told from 0.85 or 0.80.
- **1,000 draws per fit.** The stored posteriors keep 4 chains × 250 draws, and every stored draw was used. The 2026-12-14 sizing used about 125.
- **Respondent counts are approximate.** The 30-respondent rule counts a band cell's respondents at the cell's mean birth year, because no microdata is read here. The build (section 7.3) counts by single birth year from the analysis frame.
- **Inputs.** The checks read the existing IVS cell files and the APC_real posterior. Nothing was rebuilt from microdata, and nothing was fitted. Every check in section 4 ran; U1–U3 need Unity and new fits, and didn't.

### 10.2 Trajectories and the country statement

T1, levels at markers (1,541–1,570 points per scenario):

| Scenario | Coverage | Clustered SE | RMSE (points) | Slope (reported) | Verdict |
|---|---|---|---|---|---|
| S1 | 0.908 | 0.022 | 2.24 | 0.99 | Pass |
| S2 | 0.909 | 0.022 | 2.24 | 0.98 | Pass |
| S3 | 0.923 | 0.018 | 2.20 | 0.99 | Pass |
| S7 | 0.923 | 0.021 | 2.19 | 0.98 | Pass |
| S9n | 0.892 | 0.024 | 2.57 | 0.98 | Pass |

T2, per-line rates (345–347 lines per scenario):

| Scenario | Coverage | Slope | RMSE (points per decade) | Verdict |
|---|---|---|---|---|
| S1 | 0.899 | 0.868 | 2.06 | Pass |
| S2 | 0.878 | none (truth 0) | 1.96 | Pass |
| S3 | 0.885 | 0.848 | 1.99 | Pass |
| S7 | 0.893 | 0.849 | 2.03 | Pass |
| S9n | 0.878 | 0.847 | 2.16 | Pass |

T2c, the country statement, under Allen's relaxed bars (55 countries per scenario):

| Scenario | Coverage | Slope | Rise or fall claimed | Wrong sign | Verdict |
|---|---|---|---|---|---|
| S1 | 0.927 | 0.856 | 82% | 1.8% | Pass |
| S2 | 0.855 | none (truth 0) | 14.5% (bar 20%) | none | Pass |
| S3 | 0.909 | 0.828 | 82% | 3.6% | Pass |
| S7 | 0.855 | 0.812 | 84% | 1.8% | Pass |
| S9n | 0.836 | 0.839 | 82% | 1.8% | Pass |

Coverage would also meet the standing 0.85 bar in four of five scenarios; S9n's 0.836 meets only the relaxed one. Slopes of 0.81–0.86 say again that differences between countries are overstated by about a sixth to a fifth.

T4 and T5, pooled over the five scenarios:

| Group | Lines | Coverage | Clustered SE | Verdict |
|---|---|---|---|---|
| 1920s | 175 | 0.863 | 0.026 | Pass |
| 1930s | 265 | 0.868 | 0.021 | Pass |
| 1940s | 275 | 0.869 | 0.020 | Pass |
| 1950s | 275 | 0.865 | 0.021 | Pass |
| 1960s | 272 | 0.875 | 0.020 | Pass |
| 1970s | 275 | 0.924 | 0.016 | Pass |
| 1980s | 192 | 0.953 | 0.015 | Pass |
| Countries with 4 surveys | 380 | 0.932 | 0.029 | Pass |
| One-program countries | 674 | 0.918 | 0.021 | Pass |
| The 26 long series | 872 | 0.858 | 0.023 | Pass |
| S9n's step countries | 28 | 1.00 | | Pass |
| Sequential countries (reported only) | 145 | 1.00 | | Reported |

No decade is dropped and no subgroup is held back. The sequential countries' 1.00 says nothing about a program switch, since no synthetic truth has one (section 6).

The other checks:

| # | Result | Verdict |
|---|---|---|
| T6 | Trajectories from the f = 0 and f = 1 reallocations equal the direct computation; largest difference 1.8e-15 | Pass |
| R1 | S10, outside the model class: coverage 0.784, mean rate error −0.46, RMSE 2.73 points per decade, over 347 lines | Reported |
| R2 | 314 surveys: median absolute difference from the trend 1.4 points, 90th percentile 4.3, largest 13.4. Six (1.9%) fall outside the trend's band: Slovakia 2008 (−9.5), United States 1999 (+5.9), United Kingdom 1999 (+4.9), United Kingdom 2018 (−4.3), United States 1990 (−4.3), Spain 2008 (−2.0). Against `accept_surveyed_*` in one-program countries, the median is 1.7 | Those countries get the two-models note |
| R3 | On the real data, 37 countries rise and 18 are unclear; none falls, and none disagrees with the trend's direction. Unclear: Albania, Armenia, Belarus, Bosnia and Herzegovina, Georgia, Hungary, Latvia, Nigeria, North Macedonia, Peru, Philippines, Romania, Russia, Serbia, South Korea, Turkey, Ukraine, Uruguay. 345 lines: 35, 53, 55, 55, 54, 55 and 38 countries from the 1920s to the 1980s | No disagreement sentences needed |
| R4 | Countries with level coverage below 0.85, against the null's median (5–95%): S1 11 against 14 (8–20), S2 11 against 14 (9–20), S3 10 against 14 (9–20), S7 9 against 14 (8–20), S9n 17 against 13 (9–21) | Reported; all inside the null range |

In R4, Finland, Georgia, Slovenia and Uruguay are low in all five scenarios; Iceland, Poland and Turkey in four; Latvia, the United Kingdom and the United States in three. S9n's 17 include four of its step countries (Canada, Colombia, Ireland and the Philippines), the trait the scenario adds. No other shared trait stands out.

### 10.3 Group components and group within-cohort change

| # | Group or rows | Coverage | RMSE | Slope | Median 90% width (G3) | Verdict |
|---|---|---|---|---|---|---|
| G1 | Western Europe and Oceania, 30 rows | 0.933 ± 0.045 | 0.010 | 0.98 | 0.038 | Pass |
| G1 | Post-communist Europe and the Caucasus, 30 rows | 0.933 ± 0.045 | 0.014 | 0.94 | 0.042 | Pass |
| G1 | The Americas, 30 rows | 0.900 ± 0.055 | 0.016 | 1.02 | 0.050 | Pass |
| G1 | Asia and Africa, 30 rows | 0.933 ± 0.045 | 0.007 | 1.00 | 0.051 | Pass |
| G2 | Cohort share at f = 0 and 0.5, 40 rows | 0.95 | 0.033 | 0.92 | | Pass |
| GW | Group mean of the country statement, 4 groups × 5 scenarios | 1.00 | 0.33 points per decade | 0.97 | | Pass |

G1's RMSE and width are in logits per decade. Each group's 30 rows carry about 10 independent pieces, and GW's 20 rows about 20. For S3 and S9n, G1 scores against the identified truth; against the raw truth, coverage is 0.90–0.93 and the slope 0.93–1.00, so the verdicts don't change. G3: the median 90% width is 2.9 to 7 times the RMSE, so the group intervals are conservative.

### 10.4 What gets published

Every check passed under the bars set before the run, so by section 4's rules and Allen's decisions in section 8:

| Where | What |
|---|---|
| Country pages, `#same-decade` | The chart and the country statement for all 55 countries, all seven decades from the 1920s to the 1980s. On the real data, 37 say "rise" and 18 "unclear" |
| Sequential countries (Albania, Bosnia and Herzegovina, Canada, North Macedonia, United States) | The chart with the program-switch caveat and no stated change (`change_stated` = 0) until U1 passes |
| The two-models note | Always on the 4 late-dip countries (Slovakia, Chile, Peru, Bulgaria), and on the R2 list: United States, United Kingdom and Spain (Slovakia is already on it) |
| Mode-switch countries | The sentence on the switch to web or mail in the 11 countries of section 2.1 |
| `pooled.html#{group}` | Within-cohort change and the who-changed components for all four groups; G1, G2 and GW pass, so no group falls back to the 55-country mean |
| Country pages, who-changed | The group's figures stay, with their callout (call (b)) |
| Methods, `#generations` | The calibration in plain words: the country intervals may be slightly narrow (coverage 0.84–0.93), differences between countries are overstated by about a sixth to a fifth (slope 0.81–0.86), the direction is wrong in at most 3.6% of countries, and group means are well calibrated. The one-seed limit and R1 |
| `calibration.csv` | T2, T2c and GW rows from `trajectory_checks.json` |

Next in section 7.2: step 5, estimates 0.3.0.

### 10.5 Estimates 0.3.0 (2026-12-17)

Built locally on 2026-12-17 as section 7.3 plans it (Allen, 2026-12-17), with the 30-respondent rule counted by single birth year from the respondent data. Differences from the rest of this plan:

| Point | Section 7.3 or 10 | 0.3.0 |
|---|---|---|
| Lines on the real data | 345, from band-cell counts (section 10.2, R3) | 346: the single-birth-year counts add one 1960s line and change some markers. Directions are unchanged (37 rise, 18 unclear); 14 country statements move by at most 0.9 points per decade; the 55-country mean is +5.2 [4.7, 5.8] |
| Post 1's numbers for the summary post | Not in the estimates (summary_post_brief.md, call 3) | New `survey_details.csv` (the 7–10 share and the age gradient per survey) and `period_turn.csv` (the 1999 turn) |
| `two_models.csv` | R2's list | R2's six surveys plus the latest survey of each late-dip country, with a `reason` column |

The synthetic checks of section 10 are unaffected: synthetic cells have no respondents, so they use the band-cell counts. `check_estimates.py` checks 11 and 12 test the new tables against the fit, the counts and the check files, and confirm that no 0.2.2 value moved.
