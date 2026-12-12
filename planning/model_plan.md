# Phase 2: the modeling plan

Written 2026-12-09 by Claude (blue), for Allen's approval before any model is fitted. Revised after a cold review (triage in §8). It builds on:
- the plan's Phase 2 section (PublicDataToolkit `planning/wvs_homosexuality.md`);
- phase 1's findings ([exploratory_findings.md](exploratory_findings.md), [ordinal_view.md](ordinal_view.md), [duplicate_rule.md](duplicate_rule.md), [outcome_choice.md](outcome_choice.md), [country_rule.md](country_rule.md));
- CultureWar's model plans (read only, CultureWar 408bb44): `time_model_plan.md`, `cohort_model_plan.md`, `model10_plan.md`, `model11_plan.md` and `ordinal_model_plan.md`.

## 1. What the models are for, and what they can't do

Phase 1 established, descriptively:
- **Decline.** The share saying homosexuality is never or rarely justified fell in 48 of 55 countries.
- **Age.** Within countries the age gradient is roughly stable over time. At a fixed age, the old change about as fast as the young.
- **Within cohorts.** Somewhat over half of the change between consecutive surveys happens within cohorts: 56% overall, and 61% in pairs without a design change.
- **House effect.** EVS reads a median 4 points less accepting than WVS in the same country.
- **Reversals.** Cohorts becoming less accepting cluster in post-communist countries and often coincide with design changes.

**The identification problem.** Age, period and cohort are linearly dependent: cohort = year − age. Smoothness priors (RW2) penalize curvature, not straight lines. So the *linear* parts of age, period and cohort are fixed only by assumption. Any APC model with an unconstrained linear term gives assumption-driven answers for them (Bell & Jones). The *curvatures* (bends, accelerations, departures of particular cohorts or periods) are identified, if the data are rich enough.

CultureWar's experience shows both sides:
- **Retired:** its period-cohort ordinal model had no age term, so a life-cycle effect was split arbitrarily between period and cohort. It also recovered only about a quarter of a change confined to the newest cohorts (`ordinal_model_plan.md` §3.3).
- **Kept:** the age-band model, because it fit better and its synthetic check passed.

**So the models have three jobs:**
1. **Smooth the noise,** and give every descriptive quantity one posterior with an honest interval.
2. **Map the unidentified direction.** Report the cohort/period split as a function of one stated assumption, the linear life-course slope, over a bounded range, instead of as one number. That is a Bayesian version of the bounding approach (Fosse & Winship).
3. **Test what can be tested:** curvatures, the newest cohorts (only if the synthetic check passes), the house effect, and whether countries use the scale alike.

**The model-invariant core.** Every model in §4 fits the same cell means: survey × age band. So the fitted surface, and descriptive contrasts of it, are the same across models up to fit. These contrasts are the share at a fixed age across years, the age gradient within a survey, and country trends. What changes between models is only what that surface is *called*. "Change at a fixed age" is a description, not a period effect, except under M1's assumption.

## 2. Data for every model

**Cells.**
- **Binary models:** country c × survey s × ten-year age band a (18–29, 30–39, …, 70–79; 80+ merged into 70–79).
- **Ordinal models:** the same cells × category k (1–10).
- **Cohort-indexed terms:** the cohort of a respondent is S020 − age. In each cell, the cohort term is evaluated at its weighted mean birth year. Respondents aged 15–17 (a few surveys) join 18–29.
- **Cohorts seen in one survey only:** they inform C only through smoothness, and step 1 shows how much.

Counts are allocated from S017 with Kish's effective n per cell (CultureWar's `weighted_mean` / `_allocate_proportional_counts`). About 320 surveys × 7 bands gives about 2,200 binary cells.

**Surveys:**
- **Fieldwork year:** S020, on a complete yearly grid from 1981 to 2023. Years with no survey get no likelihood term, so the RW2 interpolates (`time_model_plan.md`, "Grid").
- **Program and mode:** each survey's program (WVS or EVS); a self-administered indicator (20% or more by web or mail); and a mode-code-change flag (the recorded mode differs from the country's previous survey in that program).

**Exclusions and flags.**

| Survey | Treatment |
|---|---|
| Korea 1990, India 2001 and 2006, Venezuela 2021 (scale not 1–10; [issue 4](issues.md)) | Excluded from every fit; a binary sensitivity fit includes them |
| Sweden 1996 (reverse-coded) | Corrected (`ivs/build.py`) and used |
| Hungary EVS 1999 (battery less accepting, cause unknown; [issue 6](issues.md)) | Kept; its survey shock is reported; a sensitivity fit drops it |
| India, all surveys (different wording) | Kept; a sensitivity fit drops India |
| EVS cases flagged as duplicates (S036) | Dropped (duplicate rule) |

**Outcome.**
- **Binary:** 1–4 among those who answered. A sensitivity fit counts DK as 5–10.
- **Ordinal:** the ten categories, with DK excluded.

**Weights and design.**
- **S017** enters only through the Kish counts, within a cell. The files have no strata or PSU, so clustering can't be modeled.
- **Survey shock.** ε_s absorbs survey-wide departures (§3). It is also a diagnostic: a large posterior σ_surv says the binomial n is too large for the data's real noise.
- **Sensitivity.** n_eff is divided by 2 and by 3, and coverage in the leave-one-survey-out check (step 5) is reported.
- **Labeling.** Every interval is labeled "model-based, without clustering".

**Pooling weights for cross-country summaries.**
- **Primary:** the equal-country average over the countries *observed in the period*. A summary for a year or decade averages only countries with a survey within ±5 years, so countries whose curve is mostly prior there don't pull it toward the global mean. The same summary over all 55 countries is reported alongside.
- **Secondary:** population-weighted, using each country's adult population by year (UN WPP, recorded with its version), and by region.

## 3. Shared building blocks

**RW2.**
- **Construction:** a double cumulative sum on the yearly grid, centered, with free initial values: f0 ~ N(0, 0.5), with the first step ~ N(0, 0.2) (model10's defaults).
- **Innovation scales:** σ ~ Exponential with mean 0.05 logits per year². That is CultureWar's 0.125 per two-year node, rescaled, and step 0 checks it.
- **Gaps.** A 5–10-year gap is interpolated as nearly linear, with variance growing with the gap. For gap years, the prior and posterior are reported side by side, since with weak data the prior dominates.

**Country trends: a shared trend plus deviations.**

```
trend_c(t) = T(t) + D_c(t)
T:      global RW2
D_c:    country RW2 with scale σ_dev,c,   log σ_dev,c ~ N(μ_dev, τ_dev)   (model11's log-scale pooling)
```

With 4–10 surveys per country, D_c is weakly identified and σ_dev,c will mostly reflect the hyperprior. So the sensitivity runs vary μ_dev and τ_dev themselves. For the 15 longest series, the pooled D_c is compared with a per-country linear-plus-RW2 fit.

**Country age profiles.** B_{c,a} ~ N(0, σ_B) around the global profile A_a, sum-to-zero over bands, with σ_B ~ Exponential(mean 0.2).

The **linear life-course slope** β_age is defined as the slope of the weighted regression of the age profile on band midpoints, per decade of age, with weights from each band's share of respondents. The remainder of the age profile is its curvature.

**Cohort terms.**
- **Global:** C(b), an RW2 over birth year (1900–2005), with its linear component removed (a convention, see §1).
- **Country deviations K_c(b):** only for countries with at least 6 surveys spanning at least 25 years, about the 20 longest series. Other countries use C alone.

**Survey shock.** ε_s ~ N(0, σ_surv), one per survey, shared by its age bands and categories. σ_surv ~ Exponential(mean 0.2). It handles a survey-wide level shift, not within-survey dependence across age bands, which remains unmodeled.

**Program (house) effect.**

```
EVS surveys: + h + u_c,    u_c ~ N(0, σ_h),    h ~ N(0, 0.5),    σ_h ~ Exponential(mean 0.5)
```

The scale is widened, because phase 1's per-country estimates ranged from −12 to +27 points. Step 0 checks it.

With flexible country trends, h_c is separated from period mainly by the trends' smoothness. A genuine change between a WVS survey and an EVS survey three years apart can land in h_c, and the reverse. So:
- **A second estimate from the overlaps alone.** The house effect is also estimated from the close overlaps only: the 5 same-year pairs, plus those a year apart, as a simple meta-analysis of differences. It is reported beside the model's h.
- **What to expect:** h itself is broadly identified; individual h_c are not, and aren't interpreted.
- **A regional variant:** post-communist Europe against the rest.

**Mode.**
- **Self-administered coefficient m.** 15 surveys, all since 2009, in low-level countries, so m is confounded with country and with the trend's end. It is expected to be wide and is not read as a mode effect.
- **The mode-code change** from "face to face" to CAPI or PAPI goes with the wave. It is not in the main models, since it can't be separated from period. A sensitivity fit includes it as a survey-level covariate. The ε_s posteriors of the mode-change surveys are reported.

## 4. The models, in order of priority

Each model is fitted first on synthetic data on the real grid (step 1), then on the real data. All use PyMC with NUTS: 4 chains, 2,000 + 2,000 draws, target_accept 0.95. A model is used only if R-hat ≤ 1.01, the bulk ESS is at least 400 per reported quantity, and divergences are under 0.5% of draws.

**Priority:**
1. M1, M2, and the APC fit with its sweep over f (MA), first.
2. M4 next.
3. M5, M1b and the regional and mode variants only if M4 passes its checks.

### M1. Binary, age × period (the baseline)

```
η_{c,a,s} = α_c + T(t_s) + D_c(t_s) + A_a + B_{c,a} + (h + u_c)·EVS_s + m·SelfAdmin_s + ε_s
y_{c,a,s} ~ Binomial(n_eff, logit⁻¹(η))
```

**Estimand.** The surface P(1–4 | country, year, age band), and its contrasts:
- each country-year's share, standardized to a fixed age mix or to the survey's own;
- the share at a fixed age across years;
- the age gradient;
- the house effect.

**Identifying assumption.** No cohort term. The age profile is a life course every cohort follows, so β_age equals the cross-sectional gradient, and all change at a fixed age is period. This is one end of the unidentified direction.

**Posterior predictive checks** (they also apply to every later model, aggregated to survey × age band):
- **Coverage:** observed shares inside the 90% interval per survey and band, aiming for at least 85%.
- **Residuals by age × year within countries:** a fan means the age profile drifts, which leads to M1b.
- **Residuals at the overlaps,** against the overlap-only house estimate.
- **The ε_s posteriors** of flagged, self-administered and mode-change surveys.
- **σ_surv,** as the overdispersion diagnostic.
- **Leave-one-survey-out prediction** of interior surveys.

**M1b** adds a slow drift in each country's age slope (RW2, small scale). It runs only if M1's residuals fan, or S8 (step 1) says M1 would be misled.

### M2. Binary, cohort × period (the other end)

```
η_{c,b,s} = α_c + T(t_s) + D_c(t_s) + C_lin·b + C(b) + K_c(b) + (h + u_c)·EVS_s + m·SelfAdmin_s + ε_s
```

There is no age term, so β_age = 0. The cohort term keeps its linear slope C_lin, and the cross-sectional gradient is read entirely as cohort differences. This is model10's additive structure, pooled across countries as model11 pools across sex. The checks are M1's, on the same cells.

### MA. One age-period-cohort fit, and the sweep over the aging fraction f

*Revised 2026-12-09, accepted by Allen. This replaces the first wording, which said the sweep gives "the within-cohort share of change as a function of β_age". It doesn't. Within-cohort change is change along the cohort diagonals of the fitted surface. That is the same in every model, which is why the descriptive accounting could measure it (56–61%). What the assumption controls is how the long-run change divides between period and cohort.*

**The fit:**

```
η = α_c + T(t) + D_c(t) + g_c·zage + A_curv(band) + B_curv,c(band) + C(b) + K_c(b) + house + mode + ε_s
```

- **g_c:** each country's linear age slope, the cross-sectional gradient.
- **Curvatures:** A_curv and B_curv,c are age curvature (no constant or linear part over band ages). C and K_c are cohort curvature, with the linear part removed.
- **The convention:** the cohort term has no linear part. It fixes the unidentified direction. It is not an assumption about the world.

**The identified pieces:**
- the cross-sectional gradient g_c;
- the period path T + D_c, which includes the linear trend the data assign to period plus cohort;
- the curvatures of age, period and cohort.

**The sweep.** Let f be the fraction of the cross-sectional gradient that is aging, the life-course slope a_c = f·g_c. Since cohort = year − age, the same fitted surface reads, for each f, as:

```
aging slope a_c = f·g_c      cohort slope k_c = −(1 − f)·g_c      period path P_f(t) = T + D_c + (1 − f)·g_c·(t − t̄)/10
```

For each country, the change in the age-standardized level over its own span (first to last survey; ages 20–75, equal weights) splits exactly into a period part and a cohort part (linear plus curvature). At a fixed age mix, aging contributes nothing to population change. The split is computed for f from 0 to 1, at every posterior draw of the one fit, so the intervals come from that posterior.
- **f = 0 (no aging):** the cohort part is the replacement in the accounting.
- **f = 1 (the whole gradient is aging):** the cohort part is only the cohort curvature, near zero.

**Pooling.** Across countries: the equal-country average of per-decade rates, each over the country's own span. Secondary: population-weighted (§2).

**In plain words, the headline:** "If people's views don't change with age, about X% of the decline is generations replacing each other. If the whole age gap is aging, almost none of it is. The rest is everyone changing." The descriptive split, 56–61% of change within cohorts, sits beside it.

**M1 and M2** are restricted fits: M1 has no cohort curvature, and M2 has no age term (a cohort slope plus curvature). They check where the curvature goes, and that the fitted surface is the same.

**External evidence.** Panel studies of how attitudes toward homosexuality change with age are cited before reporting. Their range of f is marked on the curve as a reading aid, not as a prior.

### M4. Ordinal, age × period, shared cutpoints

M1's linear predictor, with a cumulative logit over the ten categories:

```
P(Y ≤ k) = logit⁻¹(c_k − η),    c_1 < … < c_9 shared,    counts ~ Multinomial(n_eff, p)
```

There is no intercept: α_c are country offsets, centered. Cutpoints get the induced-Dirichlet prior (`ordinal_model_plan.md` §3.1).

**Estimand.** The latent position on one scale, and every threshold's share (1–4, 1, 7–10, 10, 5–6) from one posterior.

**Identifying assumption.** M1's, plus one response scale everywhere. Phase 1 supports a shared scale within countries; across countries it is untested.

**Posterior predictive checks:**
- **Category shares** per survey, especially 1, 5 and 10.
- **The 26 surveys that heap at 6.**
- **Faster movement at the upper cutpoints** (phase 1's ratio 0.72).
- **The middle.** If it misfits, the next variant is a spread term (divide c_k − η by σ), as CultureWar needed.

The ordinal model is repeated for MA only if M4 or M5 passes and the binary sweep leaves a question an ordinal version could answer.

### M5. Ordinal with country scales: the test of a shared scale

- **First variant, spread only.** Each country gets a scale σ_c on (c_k − η), log-pooled. Location stays in α_c, so the two don't compete.
- **Second variant, only if the first misfits.** Country cutpoint deviations d_{c,k}, constrained to sum to zero across k (no location shift), ~ N(0, σ_d), ordered within country.
- **The program-cutpoint variant:** EVS gets its own spread or cutpoints instead of the location h.

**The test, with K-fold cross-validation grouped by survey (10 folds).** Cell-level PSIS-LOO isn't used: the survey shock makes cells within a survey dependent, and country-specific parameters give high Pareto k. Three things are judged:
- the held-out log score;
- the posterior of the spread or cutpoint scales;
- whether the §5 quantities move beyond their intervals.

**Outcome.** If M5 is decisively better and the quantities move, cross-country comparisons go through shares, not latent positions. Otherwise M4 is the main ordinal model.

## 5. What the posts would report

**Decided by Allen, 2026-12-09.** The posts lead with the cohort/period split, presented as the MA sweep:
- **The split:** how much of the decline is a period shift and how much is generational replacement, as a curve over the assumed aging fraction f (revised 2026-12-09; see MA).
- **Beside it:** the descriptive accounting, about 56–61% within cohorts.
- **The assumption, stated plainly:** "If people's views don't change with age, X; if the whole age gap is aging, Y."

The surface contrasts are supporting results. All intervals are 90%, labeled "model-based, without clustering", with the model named.

| Quantity | Source | Notes |
|---|---|---|
| Share 1–4 by country and year (and 1, 7–10 and 10 from M4) | M1, M4 | Age-standardized to a fixed mix, and as observed |
| Typical-country trend, change per decade, overall and by region | M1, M4 | Equal-country over countries observed in the period; all-55 and population-weighted alongside |
| Share at a fixed age (25–34, 55–64) by year, and the difference | M1, M4 | A description of the fitted surface, the same in every model. Not a period effect except under M1's assumption |
| Age gradient within surveys | M1 (M1b if needed) | The same in every model |
| House effect, EVS − WVS | Overlap-only estimate and M1/M4's h | Both shown |
| **Headline:** the period and cohort shares of the long-run decline | MA sweep | A curve over the aging fraction f (0 = no aging, 1 = the whole age gap is aging), from one fit. The descriptive within/replacement split (56–61% within cohorts) sits beside it. Never one number without its assumption |
| Cohort curvature (departures of particular cohorts) | MA | Only for cohorts the synthetic check supports; no claim about cohorts born after 1985 unless S3 passes |
| Latent position and the shared-scale test | M4, M5 | |

## 6. Steps

0. **Prior predictive checks** (M1, M2, M4) on the real grid:
   - Do the priors put a country's ten-year change mostly within ±30 points, the age gradient within ±15 points per decade, and the house effect within ±15 points (allowing per-country values like phase 1's −12 to +27)?
   - The prior spread of gap-year values.

   Adjust the scales, and record each change.
1. **Synthetic checks on the real grid,** before any cohort claim. The countries, surveys, ages, Kish n, programs and gaps are real; the truth is known. Every criterion is stated in advance, along with what failing means.

   | | Truth | Must show |
   |---|---|---|
   | S1 | Period change and a fixed life-course profile | M1 recovers the trend and the fixed-age contrasts (RMSE < 0.1 logits, 90% coverage at least 85%). The MA sweep at the true f (1) gives the true period/cohort split within ±10 points. M2 fits as well |
   | S2 | Cohort replacement only | The same, with M2 at the true end. The M1–M2 range contains the truth; its width is reported |
   | S3 | S1 plus a departure in cohorts born after 1985 (0.4 logits more accepting) | At least half recovered with the right sign, and the truth covered in at least 50% of post-1985 cohorts. **If it fails:** cohort curves are shown only to 1985, and no claim is made about later cohorts |
   | S4 | S1 plus a house effect of 0.3 logits, larger in post-communist countries, plus a mode step | The overlap estimate and the model's h both within their intervals; the regional difference recovered; trends not distorted |
   | S5 | S1 plus one survey shifted 1 logit (a Hungary 1999 analog) | The shift goes into ε_s; trend error < 0.1 logits at the neighbouring surveys |
   | S6 | Country-specific scales | M5 recovers them; the grouped CV prefers M5; M4's bias is shown |
   | S7 | Period change plus a linear cohort trend, offset by a matching age slope (half the gradient aging): the unidentified direction | The APC fit recovers the identified pieces (g_c, the period path including the cohort's linear part). The reallocation at the true f = 0.5 reproduces the true period/cohort split |
   | S8 | An age profile that changes over time (an age × period interaction) | M1's residual check detects it, and M1b recovers it. Otherwise M1's fixed-age contrasts are reported as possibly distorted |
   | S9 | Truth outside the model class: a step change in one cohort range in a few countries only | Reported honestly, as how much of the step each model recovers and where it goes. There is no pass mark; it shows the models' blind spots |

2. **M1** on the real data; checks; **M2**; **the MA sweep.** These answer the main question.
3. **M4,** then **M5** if M4 passes. The shared-scale test and the program-cutpoint variant.
4. **M1b and the regional house variant,** if the checks call for them.
5. **Sensitivities.** Each reports how much the §5 quantities move:
   - **Data:** DK counted as 5–10; odd-scale surveys included (binary); Hungary EVS 1999 dropped; India dropped.
   - **Design:** n_eff halved and divided by 3; the mode-code covariate.
   - **Priors:** RW2 scales ×0.5 and ×2; μ_dev and τ_dev varied; per-country fits for the 15 longest series.
   - **Interpolation:** leave-one-survey-out for 30 interior surveys, with coverage.
6. **Write-up for Allen:**
   - **Holds everywhere:** the model-invariant surface and its contrasts.
   - **Depends on the aging fraction f:** shown as the sweep.
   - **What the synthetic checks allow** about cohorts.
   - **What the posts can say.**

**Compute.** 2,200 binary cells, or 22,000 ordinal cell-categories, small enough to run locally under `systemd-run MemoryMax=6G`. The sweep (5 fits) and the synthetic battery (9 scenarios) are the bulk of the runs, and may go to a cluster.

**Code.** CultureWar's RW2 construction, Kish allocation and ordinal module are copied into `ivs/models/` with the source commit recorded, as CLAUDE.md requires; CultureWar isn't changed.

## 7. Allen's decisions (2026-12-09)

Allen approved the plan with these decisions:

1. **The sweep is the product.** There is no single prior on the aging slope. As revised 2026-12-09 and accepted by Allen, the sweep is over the aging fraction f, as a reallocation of one APC fit's linear terms (see MA).
2. **Equal-country pooling is primary,** over the countries observed in the period. Population-weighted is secondary.
3. **The posts lead with the cohort/period split,** as the sweep, with the descriptive accounting beside it and the assumption stated plainly (§5). The surface contrasts are supporting results: threshold shares, fixed-age change, the age gradient and the house effect.
4. **Ordinal or binary is decided after M4 and M5's checks.**
   - **Decided 2026-12-11 (Allen):** the binary 1–4 model is the headline. The ordinal models (M4, M5) only corroborate the 1–4 trend. There are no modeled claims at other thresholds. The grounds: the grouped CV rejects a shared response scale, and neither ordinal model reproduces the distribution's shape ([`model_results.md`](model_results.md), the ordinal section).
   - **Also decided:** the "newest cohorts less far ahead" observation (the post-1990 cohort curvature) stays out of the posts. It isn't robust to DK, and S3 limits it to direction only.

Run order, as approved:
1. The synthetic checks S1–S9, with their pass and fail meanings as stated.
2. M1, M2 and the sweep.
3. M4, then M5 and the variants only if needed.

Every fit runs under `systemd-run MemoryMax=6G`. Diagnostics are recorded per fit, and idata stays out of git.

## 7a. Allen's decisions (2026-12-11)

On the synthetic checks and the first real fits ([`model_results.md`](model_results.md)), all four as recommended:

1. **σ_T ~ Exponential(mean 0.01)** is accepted, from the prior predictive check. A fit at mean 0.05 is a prior sensitivity.
2. **Student-t (ν = 4) survey shocks** are accepted. A fit with normal shocks is reported as a sensitivity.
3. **The S1–S9 battery on Unity** is approved (it had already run, §10).
4. **τ_dev ~ HalfNormal(0.25)** is the production prior (§9 and model_results.md). The fits with Exponential(mean 0.5) stay in the prior-sensitivity section.

Also decided:
- **Population weighting:** fetch UN World Population Prospects; record its terms and version. Equal-country pooling stays primary and population-weighted secondary.
- **The posts carry the S3 and S5 caveats:**
  - for cohorts born after 1985, only the direction can be claimed; the size may be overstated by about a quarter, and the intervals are too narrow (S3);
  - a whole-survey error leaks about a third into the nearby trend (S5).

## 8. Review

A cold review by a Sonnet agent, 2026-12-09, given the plan, phase 1's results and CultureWar's plans. It agreed with the framing: smoothness can't identify linear APC terms; report a range with its assumption; the synthetic check comes before any cohort claim; the survey shock, the sensitivities, equal-country weights and a binary baseline.

| # | Finding | Decision |
|---|---|---|
| 1a | "Fixed-age change is the same under M1 and M2" is only half right: the fitted surface agrees, but calling it period is M1's reading. | **Accepted.** §1 now names the model-invariant core: the surface and its descriptive contrasts. §5 labels fixed-age change a description. |
| 1b | M3's zero-cohort-slope plus β_age prior isn't a middle; the posterior along the unidentified direction equals the prior. | **Accepted.** M3 is replaced by the MA sweep over β_age, from 0 to the M1 slope, reported as a curve. |
| 1c | Add bounding (Fosse & Winship) and Bell & Jones's caution. | **Accepted.** The sweep is the bounding; both are cited in §1, and the posts carry the caution. |
| 1d | The panel-literature claim is unsourced; aging effects may be real. | **Accepted.** Sources are cited before fitting and marked on the sweep as a reading aid, not used as a prior. |
| 1e | Define the linear age component. | **Accepted.** §3: the slope of the weighted regression of the profile on band midpoints. |
| 2a | D_c is weakly identified; σ_dev,c mostly reflects its prior. | **Accepted.** μ_dev and τ_dev are varied, and per-country fits run for the 15 longest series. |
| 2b | Gap-year intervals are prior-dominated. | **Accepted.** Prior and posterior are reported side by side for gap years. |
| 2c | The typical-country trend at the ends is extrapolation for unsurveyed countries. | **Accepted.** Summaries average countries observed within ±5 years; the all-55 version runs alongside. |
| 2d | The pooling scales of B and K, and K for short series. | **Accepted.** σ_B is stated; K_c only for countries with at least 6 surveys spanning 25 years or more. |
| 3a | h_c is confounded with period through the trends' smoothness; σ_h may be too tight. | **Accepted.** An overlap-only estimate runs beside the model's h. σ_h is widened to mean 0.5 and checked in step 0. h_c isn't interpreted. |
| 3b | The mode-code change isn't neutral if left in period. | **Accepted.** A sensitivity covariate; the ε_s of mode-change surveys is reported. |
| 3c | m is confounded with country and the trend's end. | **Accepted.** It is stated and not read as a mode effect. |
| 4a | n_eff/2 is arbitrary; σ_surv mixes sampling and design. | **Accepted.** σ_surv is a diagnostic; n_eff/3 is added; leave-one-survey-out coverage is reported. |
| 4b | Within-survey dependence across bands is unmodeled. | **Noted** in §3. |
| 4c | Prior-dominated countries pull the pooled trend. | **Accepted;** see 2c. |
| 5a | Country cutpoints in M5 compete with α_c and h. | **Accepted.** Spread-only first; cutpoint deviations sum to zero across k. |
| 5b | Cell-level PSIS-LOO is unreliable here. | **Accepted.** Ten-fold cross-validation grouped by survey. |
| 5c | Phase 1's shared-scale evidence is within-country only. | **Agreed;** already stated. |
| 6a | The synthetic checks miss the central question. | **Accepted.** S7 (the unidentified direction), S8 (an age × period interaction) and S9 (truth outside the model class) are added. S1 and S2 check the within-cohort share. What failing S3 means is stated in advance. |
| 6b | The range containing the truth isn't enough. | **Accepted.** Its width is reported. |
| 7a | Show the observed accounting beside the model-based range. | **Accepted** (§5). |
| 7b, 7c | Define the pooled weights over a partly observed grid; label intervals as excluding clustering. | **Accepted** (§2, §5). |
| 8a | Too many components and runs. | **Accepted.** Priority order in §4: M1, M2 and the sweep, then M4, then the rest. |
| 8b | K_c for short series. | **Accepted;** see 2d. |
| 8c | The cohort grid, ages 15–17 and cohorts seen once. | **Accepted** (§2). |
| 8d | Take the sweep to Allen as the product. | **Accepted** (§7, decision 1). |

## 9. Sampler diagnosis on S2 (2026-12-09)

The first synthetic fits all diverged, with 8–230 divergences per 4,000 draws. Their recovery results are **provisional** and are rerun. The diagnosis used S2 (synthetic: cohort replacement only), the worst case, changing one thing at a time. It ran locally first, then on Unity (`slurm/s2_arms*.txt`).

| Step | Change | Kind | Divergences | Max R-hat (key) | Min bulk ESS |
|---|---|---|---|---|---|
| a | Baseline (tune 1,500, 4,000 draws) | — | 216 of 4,000 | 1.07 | 69 |
| b | Country deviations D_c: mean across countries removed at each year, and each country's mean over its own observed span | Reparameterization: the fitted surfaces are the same | 42 of 4,000 | 1.03 | 207 |
| c | b + centered age slopes g_c | Reparameterization | 42 of 4,000 | 1.05 | 107 |
| d | c + tune 4,000 | Sampler | 40 of 4,000 | 1.03 | 116 |
| A | Non-centered global trend T, tune 16,000 | Sampler | 513 of 16,000 | 1.01 | 376 |
| C | Centered T, tune 16,000 | Reparameterization | 1 of 16,000 | 1.14 | 21 |
| F | σ_T prior Exponential(mean 0.01), non-centered T, tune 4,000 | Prior (from the prior predictive) | 225 of 16,000 | 1.01 | 340 |
| **K** | **σ_T prior as F, T in CultureWar's RW2 eigenbasis, tune 4,000** | **Reparameterization** | **3 of 16,000** | **1.006** | **800** |
| L | K with tune 16,000 | Sampler | 4 of 16,000 | 1.005 | 813 |
| M | K for the APC model | — | 3 of 16,000 | 1.006 | 757 |

**What it was.** Two things:
- **A redundancy:** adding any curve to the global trend T and subtracting it from every country deviation left the fit unchanged (fixed by b).
- **A funnel in the global trend's scale σ_T:** its truth is near zero in S2, and the data inform T strongly. The non-centered trend diverged in σ_T's upper tail, and the centered one mixed slowly near zero. The eigenbasis, which splits the linear trend out, samples it cleanly.

Longer tuning didn't help here, unlike CultureWar's period models.

**Where S2 stands on the reported quantities (arms K, L, M).** It passes:
- the sweep at the true f = 0 gives a cohort share of 1.00 [0.93, 1.09] (truth 1.00);
- country trends, anchored on each country's mean, have an RMSE of 0.08 logits and 91–92% coverage of the 90% intervals;
- cells have 89–90% coverage.

**Changes to the model, not only its parameterization**, both for Allen to see:
- **σ_T's prior,** from Exponential(mean 0.05) to Exponential(mean 0.01). With mean 0.05, 90% of prior draws let the global trend depart from a straight line by up to 3.2 logits over 1981–2023; with mean 0.01, by 0.65. This is the plan's step 0, the prior predictive check, applied.
- **Student-t (ν = 4) survey shocks** instead of normal ones. The first S5 run showed a survey shifted as a whole (a Hungary 1999 analog) bending the country's trend instead of landing in its shock.

**Production settings:** eigenbasis T, tune 4,000, 4 × 4,000 draws. Fits run on Unity, one per array task (`slurm/fit_array.sh`), with 12 GB memory; APC at tune 16,000 needs more. Only named variables are stored, and η is rebuilt afterwards.

## 10. Synthetic checks S1–S9 (2026-12-09, Unity)

**Settings and sampling.** Production settings: eigenbasis global trend, tune 4,000, 4 × 4,000 draws. Twelve fits (S6 waits for the ordinal model), with these diagnostics:
- divergences: at most 12 of 16,000 (0.08%);
- R-hat: at most 1.012 over scalars and 1.006 over the reported curves;
- bulk ESS: at least 440.

Per-fit diagnostics are in `data/models/*_diag.json`; recovery in `data/models/synthetic_checks.json`.

| Scenario | Criterion (§6) | Result | Verdict |
|---|---|---|---|
| S1 (period + aging, f = 1) | Trend RMSE < 0.1 logits and coverage ≥ 85% (mean-anchored); sweep at the true f within ±10 points; M2 fits as well | Trend RMSE 0.096, coverage 88%. Cohort share across the sweep 49.8 / 24.9 / 0.0% at f = 0 / 0.5 / 1 (truth 49.9 / 24.9 / 0.0). M1, M2 and APC fit the cells identically (RMSE 0.079–0.080) | Pass |
| S2 (cohort only, f = 0) | The same | Cohort share at f = 0: 1.00 [0.93, 1.08] (truth 1.00); trend RMSE 0.076, coverage 92%; M1, M2 and APC agree | Pass |
| S3 (cohorts born after 1985, 0.4 logits more accepting) | At least half recovered with the right sign, and at least 50% of post-1985 cohorts covered | Contrast −0.34 [−0.40, −0.28] against a truth of −0.27 (what a linear-free curve can show): 126% recovered, 55% covered | **Pass as stated, but it overshoots, and the interval misses the truth.** Post-1985 departures can be detected in direction, but their size is overstated and the intervals are too narrow |
| S4 (house 0.3, +0.3 post-communist, self-administered −0.2) | Estimates within their intervals; the regional difference recovered | h 0.26 [0.17, 0.36]; post-communist 0.39 [0.27, 0.52]; self-administered −0.22 [−0.36, −0.09] | Pass |
| S5 (one survey shifted +1 logit) | The shift lands in ε_s; trend error at the neighbouring surveys < 0.1 | ε 0.66 [0.23, 1.07] (truth 1.12); neighbour trend error 0.17 logits. The normal-shock version had 0.30 | **Fail.** About a third of a whole-survey error leaks into the country's trend near that survey |
| S7 (the unidentified direction, f = 0.5) | Reallocation at the true f reproduces the split | Cohort share 0.200 [0.192, 0.208] (truth 0.200); the whole curve matches (40.4 / 20.0 / −0.2% against 39.9 / 20.0 / 0) | Pass |
| S8 (an age slope that weakens over time) | M1's residual check detects it | Residual slope on age × time −0.114 (SE 0.005; truth −0.15); cell coverage falls to 62% | Pass: the check flags it. M1b is built only if the real data show it |
| S9 (a cohort step in 5 countries) | Report | The global cohort curve shows 0.009 [−0.002, 0.029] there. A step confined to a few countries is mostly invisible to it | Reported: a blind spot |

**What this allows:**
1. **The headline sweep works as designed.** It is exact along the unidentified direction (S7), and correct at both ends (S1, S2).
2. **Claims about the newest cohorts (born after 1985):** direction only. The size is stated as overstated by up to about a quarter, with intervals too narrow (S3).
3. **Single surveys that read off as a whole** (Hungary EVS 1999 and the like) bend their country's trend nearby by about a third of the error (S5). So every flagged survey gets its sensitivity run (drop it and refit), and country trends next to a flagged survey are reported with that caveat. A heavier-tailed shock (ν = 2) is a possible fix, to test only if the real data show such surveys moving trends.
4. **Cohort features confined to a few countries** don't show in the global cohort curve (S9). Cohort claims are about the pooled curve, not individual countries.

## 11. Revised headline framing (2026-12-11)

*Allen's revision, 2026-12-11, revised after a cold review (§11.7). It replaces "the data can't tell us f" (§7, point 1; §5) as the framing of the headline. The models and the sweep are unchanged. What changes is the claim the posts make, and which number leads. Allen decided on it 2026-12-12 (§11.8): the headline is f ≈ 0, "about half", and the prior on f is the sensitivity.*

### 11.1 The argument

Allen's argument: if we group people by birth year and follow the groups across surveys, we might see all groups changing at the same time, or all groups changing at the same age. A straight-line trend can't tell these apart, but turning points can. And there is a strong prior that period and cohort effects dominate.

**What the data can and can't settle.** The turning points distinguish aging from period and cohort change only in the nonlinear part of the trends. Allen's own wording ("repeated surveys absolutely can tell the difference between an age effect and a cohort effect") is true for that part. It isn't true for the steady part, which is where the headline's uncertainty lives:

1. **What is identified.** Because cohort = year − age, one linear direction can't be split among age, period and cohort. Every bend can be: a change of slope in any of the three curves is the same however the linear terms are divided.
2. **What the bends show.** Change that came with age would bend at the same ages. Change that came in particular years would bend in the same calendar years for every cohort. In these data the large bends are in calendar years, shared across age groups (§11.3). That is period change, or something survey-wide that looks like it (§11.3, "What a shared bend can't rule out").
3. **What the bends can't show.** A steady aging effect produces no bend at any f. So small age curvature is what we'd see whether f is 0 or 1, and the bends say nothing directly about f. They bear on f only through an assumption: that an aging effect large enough to matter would not be perfectly linear over ages 18–85. That is weak support, and the posts say so.

So the headline is an estimate under a stated prior on f, the aging fraction of the age gradient. Most of its uncertainty comes from that prior, not from the data (§11.4). The sweep over f stays, as the sensitivity of the estimate to the one unidentified direction.

### 11.2 The evidence figure

[`figures/evidence_cohorts.png`](../figures/evidence_cohorts.png) (`scripts/make_evidence_figure.py`) shows birth-decade cohorts followed across survey years, in two views:
- **By survey year:** do the cohorts change at the same time?
- **By age:** do they change at the same age?

The pooled panel uses the 35 countries surveyed in each of 1989–93, 1995–2001, 2005–09 and 2017–23. They are long series, mostly European and high-income, and don't represent the 55 countries. Each cohort's line has a fixed set of countries: a country counts for a cohort only if it has the cohort in every window where the cohort is 18–85. So the 1920s line has no 2017–23 point, and the 1980s line has only two points. Below the pooled panel are six long series: Spain, Germany, the Netherlands, Sweden, the United States and Japan.

What it shows, descriptively:
- **Pooled.** Every cohort born 1920–69 drops between 1989–93 and 1995–2001, by 11–17 points. From 1995–2001 to 2005–09 the 1920s and 1930s cohorts barely move (+0.2 and +0.5 points), the 1940s–60s cohorts drop 4–5 points, and the 1970s cohort 2. Every cohort observed in 2017–23 then drops 8–11 points, over a longer interval: per year that is about 1.9, 0.5 and 0.8 points, so the last step is a modest speed-up. The model finds no second bend there (§11.3). In the age view the same lines are staggered: the cohorts don't line up at any age.
- **Countries.** Sweden and Japan show it most plainly. Every cohort drops in the same few years (Sweden 1990–96, Japan after 1990), which in the age view is a staircase at different ages.

The figure averages equal-country logits, with WVS and EVS pooled within each window. So a country's window value moves if its mix of programs changes. The fits by program (§11.3) address that.

### 11.3 The turning points, measured

`scripts/turning_points.py` → `data/models/turning_points_<fit>.json`. From the production APC fit, it reports slopes per decade over consecutive segments of each curve, and the bends (slope differences) with 90% intervals.
- **Period segments:** 1990–98, 1998–2007 and 2007–18. These were chosen after seeing the evidence figure, so the knot grid below checks them.
- **Cohort segments:** 1930–50, 1950–70 and 1970–90.
- **Age:** curvature at the bands' mean ages.

| Curve | Slopes per decade | Bends |
|---|---|---|
| Period, 22 countries spanning 1990–2018 | −1.01, −0.44, −0.49 | **+0.57 [0.36, 0.77] at 1998**; −0.05 [−0.23, 0.12] at 2007 |
| Cohort (shared C) | curvature only | **+0.14 [0.10, 0.17] at 1950**; +0.04 [0.01, 0.07] at 1970 |
| Age (shared A_curv) | within ±0.04 | largest 0.08 [0.03, 0.14] at 54; the others include 0 |

- **Period.** Change in the 1990s was about twice as fast as after 1998.
- **Cohort.** Cohorts born 1930–50 differ from each other more steeply than those born 1950–70: generational replacement slowed for the postwar cohorts.
- **Age.** No turning point of comparable size at any age.

**Comparing the curves.** The sizes aren't strictly comparable. Segments differ in width (period 8–11 years, cohort 20 years, age bands 10–15 years), and RMS departures from a line grow with the range, so they aren't reported here. The comparison leans against the period finding, not for it: σ_T has the tightest prior of the three curves, so period curvature is the most shrunk.

**Knots chosen after looking.** A grid of candidate knots checks the choice: at every year, the global trend's slope over the next 8 years minus its slope over the previous 8.
- The largest period bend anywhere is at 1999: +0.59 [0.37, 0.79].
- The only other bend of comparable size is around 1990, and it is negative, −0.54 [−0.83, −0.26]: change sped up then, which the evidence figure starts too late to show.
- On the cohort grid (10 years either side), the peak is at 1950, +0.14 [0.09, 0.20].
So the 1998 knot sits on the largest bend the data have, not one picked from several of similar size.

**Countries.** In all 22 countries spanning 1990–2018, the country's own 1998 bend has a 90% interval above zero (none below). This partly reflects pooling: each country's period curve is the global trend plus a deviation shrunk toward zero, so a country inherits the global bend unless its data say otherwise. Per-country fits test this.

**Per-country fits** (`scripts/per_country.py`, `slurm/per_country.txt`, 2026-12-12). The 15 longest series (34–41 years) are each fitted alone on the dated cells. The period curve is the country's own smooth trend, with prior means 0.02 and 0.05 for its curvature scale. All 30 fits pass, at target_accept 0.99; at 0.95, 12 had 0.5–2% divergences in the cohort curve.
- **No country resolves the bend on its own.** No interval excludes zero, above or below. The medians are positive in 12 of 15, from −0.22 to +0.68. The closest to clear is Spain, +0.34 [−0.02, 0.76], the country with the most surveys.
- **The reason is thin data:** each country has only 2–6 surveys in 1990–2007. A smooth curve through that few points stays close to a straight line.
- **The unpooled average** of the 15 countries' own bends is +0.11 [−0.02, 0.26] at scale 0.02 and +0.19 [0.04, 0.38] at 0.05. That is positive with probability 0.91 and 0.97, and smaller than the pooled +0.57.
- **So the shared turn is a pooled finding.** The countries' own data agree in direction, but none could show it alone. The 22-of-22 count above comes from pooling and isn't reported. The posts don't say that each country turned around 1999.

**Calibration on the synthetic fits.** Where the truth has no bends (S1, S2, S7, S9), the largest bends found are 0.06 (period), 0.025 (cohort) and 0.044 (age), and the intervals cover the truth. The planted cohort bend in S3 is found: −0.12 [−0.14, −0.09]. So the real period bend is about ten times what the method finds where there is none, when the model is correct. This is four replicates, not a false-positive rate.

**Robustness.** The 1998 period bend is +0.45 to +0.61 in every sensitivity fit (DK, RW2 scales ×0.5 and ×2, normal shocks, India dropped). The 1950 cohort bend is +0.13 to +0.14 in all of them except DK counted as 5–10, where it shrinks to +0.05 [0.02, 0.08]. The age curvature stays at most 0.08 throughout.

**The shared-bends test.** This is a variant of the APC fit with period curvature that differs by age group (18–39, 40–59, 60+): sum-to-zero deviations from the shared period curve, linear part and level removed, with the same prior scale as σ_T (`--period-by-age`, tag `pba`). Age groups at a given year are different cohorts. If change came at the same time for every cohort, the deviations should vanish.
- **Real data** (4 × 8,000 draws; R-hat 1.011, ESS ≥ 664, 32 divergences):
  - the deviations' scale is σ_AP = 0.002 [0.0003, 0.005], against a prior with mean 0.01;
  - the 1998 bend is +0.61 [0.39, 0.84] at ages 18–39, +0.59 [0.37, 0.81] at 40–59 and +0.56 [0.33, 0.79] at 60+;
  - young minus old is +0.05 [−0.01, 0.15].
- **Grouped 10-fold CV by survey** (`scripts/report_turning_cv.py`): the held-out log score, variant minus production, is −56 (SE 50) on the real data, which is inconclusive. On S1, where the bends are shared by construction, it is +0.2 (SE 2.2).
- **Power check (S10):** synthetic data like S1, but from 1998 on people under 40 decline an extra 0.5 logits per decade and older people don't. That is a bend at 1998 for the young only, about the size of the real shared bend.
  - σ_AP = 0.062 [0.044, 0.087], 30 times the real value;
  - the young group's 1998 bend deviation is −0.30 [−0.40, −0.19]; the older groups' are +0.12 and +0.17 (sum to zero);
  - CV: +147 (SE 19) for the variant, with 67% of surveys favoring it.
  - Both fits pass (R-hat 1.001; 124 and 0 divergences).

So the test detects a young-only bend of this size easily, and finds none in the real data. The claim is "no evidence that the period bends differ by age". The limits:
- It has three coarse age groups and one global deviation per group, not per country.
- Level and linear parts are removed, so it can't see "the young declined faster all along", which is the cohort signature. It checks only that the bends are additive.
- A difference much smaller than 0.5 logits per decade could go undetected.

**What a shared bend can't rule out.** A shift that hits every respondent in a survey at once looks like period change by construction: a change of program mix, wording, mode or fieldwork practice at a wave boundary. The 1998 bend sits between the 1990 wave and the 1995–2001 wave, where such shifts are most likely. A simulation can't settle this, since the model can't tell the two apart. Two checks narrow it:
- **Each program alone** (APC fits on WVS surveys only and on EVS surveys only; 4 × 8,000 draws):

  | Fit | 1998 bend, global | Knot-grid peak | 2007 bend | Countries spanning 1990–2018 (1998 bend > 0) | Cohort bend at 1950 |
  |---|---|---|---|---|---|
  | Both programs | +0.58 [0.37, 0.78] | 1999 | −0.04 [−0.21, 0.13] | 22 (22) | +0.14 [0.10, 0.17] |
  | WVS only | +0.35 [0.08, 0.69] | 1999 | +0.28 [0.05, 0.50] | 9 (4) | +0.14 [0.10, 0.18] |
  | EVS only | +0.64 [0.40, 0.91] | 1999 | −0.28 [−0.50, −0.05] | 9 (9) | +0.15 [0.11, 0.19] |

  Both programs show a positive bend peaking at 1999, so it isn't a WVS–EVS house effect. They differ after 2007: the WVS slows again, while the EVS speeds up. The WVS-only fit passes (R-hat 1.005, ESS ≥ 1,354, 8 divergences). The EVS-only fit fails the bar on a key parameter (R-hat 1.032, ESS 89), but its 1998 bend, the reported quantity, mixes well (R-hat 1.002, ESS 1,048).
- **Not ruled out:** a shift common to both programs at the same time, such as a shared change of fieldwork practice. The posts call the bends "period or survey-wide".

### 11.4 The prior on f: the sensitivity

*Allen's decision (§11.8): the headline is f ≈ 0, his strong prior. Beta(1, 4), below, is the weaker prior that allows some aging, reported as the sensitivity with the sweep and the priors that allow f < 0. Numbers are from the production fit on interview dates (§11.6).*

**The headline is mostly the prior.** At f = 1 the cohort share is about 1%, so the share is close to 51% × (1 − f). The data supply the 51%. The prior supplies the factor (1 − f) and nearly all of the interval's width. Under any prior on f, the interval is no narrower than the prior's own.

**The sensitivity prior:** f ~ Beta(1, 4): mode 0, median 0.16, 90% of the mass below 0.44. This is a judgment, made on the grounds below.

**Grounds:**
- **Allen's prior:** period and cohort effects dominate.
- **Panel and cohort studies.** Neither finds people becoming more rejecting with age:
  - In the GSS 1972–2004, Danigelis, Hardy and Cutler (2007, *American Sociological Review* 72(5): 812–830) find within-cohort change in attitudes toward historically subordinate groups and civil liberties mostly toward tolerance, and often larger in cohorts over 60. That is an APC analysis, so it rests on an identifying assumption of its own.
  - A GSS panel study (2006–2014; "Change and Continuity in Attitudes Toward Homosexuality Across the Lifespan," *Journal of Homosexuality*, doi:10.1080/00918369.2021.2004795) finds individual attitudes toward homosexuality stable, and more stable with age. Its authors read this as support for generational replacement, which favors small f.
  - Both are US-only. Applying them to 55 countries is an extrapolation.
- **The bends (§11.3):** weak support only, since they assume aging wouldn't be linear (§11.1, item 3).
- **Why not f = 0 exactly:** life-course mechanisms (parenthood, rising religiosity in later life) could add some aging toward rejection. That is a possibility, not evidence.
- **Why not below 0:** the studies above allow f < 0 (people becoming more accepting as they age), which would put the cohort share above 51%. Beta(1, 4) rules that out, so it leans toward a lower headline. The table includes priors that allow f < 0.

**The headline under each prior** (`scripts/headline_prior.py`; 20 f draws per posterior draw, so seeds agree within 0.3 points):

| Prior on f | f, 5% / 50% / 95% | Cohort share, equal-country | Clustered by country |
|---|---|---|---|
| **f = 0 (headline)** | | **50.8% [47.0, 55.0]** | **50.8% [44.3, 59.4]** |
| Beta(1, 9) | 0.01 / 0.07 / 0.28 | 46.7% [36.2, 52.7] | 46.4% [35.7, 55.9] |
| Beta(1, 4) (sensitivity) | 0.01 / 0.16 / 0.53 | 42.7% [24.4, 51.4] | 42.4% [24.4, 53.8] |
| Beta(1, 2) | 0.03 / 0.29 / 0.77 | 36.2% [12.3, 50.1] | 35.9% [12.1, 51.8] |
| Uniform on [0, 1] | 0.05 / 0.50 / 0.95 | 26.1% [3.4, 48.6] | 26.3% [3.5, 49.8] |
| Normal(0.1, 0.2) on [−0.3, 0.7] | −0.19 / 0.11 / 0.43 | 45.4% [29.2, 61.0] | 45.5% [29.0, 62.5] |
| Uniform on [−0.3, 0.7] | −0.25 / 0.20 / 0.65 | 40.7% [18.4, 63.7] | 40.6% [18.2, 65.4] |

**The headline (Allen, 2026-12-12):** "If attitudes change little with age itself, as the evidence suggests, about half the decline is generations replacing each other" (50.8%, clustered interval [44, 59]). **The sensitivity:** under a weaker prior that allows some aging, Beta(1, 4), about 42% [24, 54]; priors that allow f < 0 give 41–46%, with wider intervals; the sweep shows every f.

### 11.5 What the posts say

1. **Lead with the evidence, then the estimate.** Show the cohorts-by-year and cohorts-by-age figure. Then explain that the large bends come in the same years for every age group: period change, or something survey-wide. Then give "about half", the estimate assuming little aging (f ≈ 0), with the sweep figure and the Beta(1, 4) result as what happens if there's more aging.
2. **The sweep figure's note** (done 2026-12-12, `figures/post_sweep.png`, from the fit on interview dates): "The surveys show where change bends (in the same years at every age), but not how a steady age gap splits between aging and generations. The headline assumes little aging (f near 0); the line shows what happens if there's more."
3. **The headline is conditional:** the split depends on how much aging there is, which the bends can't measure.
4. **Caveats:**
   - **S3:** for cohorts born after 1985, only the direction can be claimed; the size may be overstated by about a quarter, with intervals too narrow.
   - **S5:** a whole-survey error leaks about a third into the nearby trend.
   - **DK:** the f = 0 share is 51% leaving DK out and 44% counting it as 5–10, and the 1950 cohort bend shrinks under DK.
   - **House effect:** WVS and EVS differ by country, and the model separates that from period change only by smoothness.
   - **Survey-wide shifts** at a wave boundary would look like period change.
   - **The prior:** the headline assumes little aging; the studies behind that are US-only, and Beta(1, 4) excludes f < 0.
   - **The averages:** the cohort share is a ratio of averages over countries with different spans.
   - **The "newest cohorts less far ahead" observation** stays out of the posts.
5. **Not claimed:** that the bends identify f, or that they show the bends are the same for every cohort beyond the three-age-group test.

### 11.6 Interview dates and birth years

As asked by Allen, 2026-12-11. These change the data, not the framing. They are shown as a comparison before being adopted.

- **Period:**
  - each respondent's interview year comes from S012 where it is valid;
  - respondents without a date in a dated survey get the survey's median date;
  - an S012 date outside the survey's own fieldwork window (S022 to S023, padded by three months) is treated as missing and gets the survey's median date. Only where a survey has no consistent window is a date more than a year from the median treated the same way;
  - exceptions, from the dataset repos' notes: France and Great Britain EVS 1990 use S022 = 199006, not the file's 199906 (pdt-evs 0a1cc7f), and Serbia EVS 2018 keeps its S012, which agrees with the Method Overview where S022/S023 don't;
  - undated surveys get the middle of their fieldwork months (S022/S023) where those are consistent, else S020.
- **Cells:** survey × interview year × age band. The survey shock stays per survey.
- **Cohort:** X002 where it is recorded, else interview year − age − 0.5 (the same convention, since half the respondents haven't had their birthday). A recorded birth year splits interview year − age − X002 between 0 and 1 by birthday. A single offset for everyone (0, or 1 as in Chile 2012 and ten other surveys) means X002 is derived from age or shifted, and those surveys use the fallback.
- **Data:** pdt-wvs 66b0bdd and pdt-evs 0a1cc7f (S012 in both). Of the 317 analysis surveys, S012 is valid in 133 (from 1999 on) and X002 is recorded in 121 (84 WVS, 37 EVS).
- **What the window rule drops** (`scripts/make_cells.py` prints it), checked against the repo notes:
  - **All 1,000 of Chile WVS 2012:** issue 7.
  - **Hungary EVS 2008, 37%:** the swapped days and months in pdt-evs's note.
  - **GB 2009 (17%), Turkey 2009 (12%) and Germany 2008 (12%):** in pdt-evs's note.
  - **Iceland 2009, 15%:** not in the note.
  - **Brazil WVS 2014:** 41 dates.
  - **Iceland 1999 and Finland 2000:** under 1.1%.
  Finland 2009 and Montenegro 2018 lose none, and Serbia 2018 is exempt.
- **Findings:**
  - **Chile WVS 2012** (S012 all December 2011; S022/S023 December 2012) is issue 7.
  - **France and the UK EVS 1990:** S022 has a 1999 typo.
  - **Czechia WVS 1991:** fieldwork was in September 1990.
- **The dated cells** (`data/cells_binary_dated.parquet`) have 2,014 cells, against 1,896. Using recorded birth years and the −0.5 convention moves the cells' mean cohort by −0.42 years.
- **The effect on the results** (production APC on the dated cells, `--cells dated`; 4 × 8,000 draws, passes: R-hat 1.004, ESS ≥ 703, 139 divergences, 0.43%):

  | | S020 years (production) | Interview dates and recorded birth years |
  |---|---|---|
  | Headline, f ~ Beta(1, 4), clustered | 42.4% [23.9, 53.6] | 42.4% [24.4, 53.8] |
  | Cohort share at f = 0, clustered | 50.6% [44.5, 58.9] | 50.8% [44.3, 59.4] |
  | Period bend at 1998, global | +0.58 [0.37, 0.78] | +0.57 [0.36, 0.79] |
  | Period bend at 1998, countries spanning 1990–2018 | +0.57 [0.36, 0.77] (22 countries) | +0.56 [0.36, 0.79] (30 countries) |
  | Cohort bend at 1950 | +0.14 [0.10, 0.17] | +0.14 [0.10, 0.17] |
  | Largest age bend | 0.08 | 0.08 |

  Nothing moves. The country count rises from 22 to 30 because several EVS 2017 surveys now sit in 2018, so their countries reach the segment's end. The global bend, which doesn't depend on that selection, agrees.
- **Adopted** for production (Allen, 2026-12-12; §11.8). They are more accurate, and nothing reported moves. The scripts' default fit is now `APC_real_t4000_ss0_dated`. The sensitivity fits (§7a) stay on the S020 cells, compared with the S020 production fit.
- **Not used as evidence:** within-survey timing. Fieldwork order isn't random (hard-to-reach respondents come late), and the RW2 can't bend within months anyway.

### 11.7 Cold review and triage (2026-12-11)

A cold review (Sonnet, no prior context) of §11 as first written, and of the scripts behind it, made 16 findings. The triage:

| # | Finding | Decision | What changed |
|---|---|---|---|
| 1 | The headline is about 51% × (1 − f); the prior supplies the interval | Accepted | §11.4 opens with it; the headline is stated conditionally; "about 40%" became "about 42%" |
| 2 | The bends say almost nothing about f; Allen's quote leads uncorrected | Accepted | §11.1 puts the caveat with the quote; the bends are "weak support" in §11.4 |
| 3 | A shared bend is also the signature of a survey-wide artifact | Accepted, partly tested | "Period or survey-wide"; WVS-only and EVS-only fits both bend at 1999 (§11.3). A shift common to both programs isn't testable. The figure isn't redrawn by program: the fits cover it |
| 4 | The shared-bends test has no power check | Accepted | S10 power check: detected decisively (§11.3); claim softened; limits stated |
| 5 | "Less rejecting as it ages" is the unidentified direction; 1920s point | Accepted | Sentence deleted; the lines' points stated; "drops again" now a modest speed-up |
| 6 | The f prior is one-sided; the citations cut both ways | Accepted | Priors allowing f < 0 added (41–46%); Beta(1, 4) called a judgment; the studies' limits stated |
| 7 | The bend sizes across curves aren't like for like | Accepted in part | RMS column dropped; the comparison is conservative for period since σ_T is the tightest prior. No independent-scale refits: the knot grid and the shared-bends test carry the period claim instead |
| 8 | The period knots were chosen after looking | Accepted | Knot grid: the 1998 bend is the largest anywhere (peak 1999) |
| 9 | The calibration holds only for a correct model | Accepted | Worded as "when the model is correct; four replicates". No misspecified-null simulation: a survey-wide shift is indistinguishable from period by construction, so the simulation would only confirm that (stated in §11.3) |
| 10 | "Every country, same sign" is mostly pooling | Accepted, and confirmed | Per-country fits of the 15 longest series: no country resolves the bend alone; the unpooled average is positive but smaller (+0.11 to +0.19). The 22-of-22 count is dropped; the turn is a pooled finding |
| 11 | The headline code is correct; "about 40%" rounds down | Accepted | "About 42%" |
| 12 | Stale docstring; post_sweep note; "drops again"; the 35 aren't the 55 | Accepted | Docstring fixed; §11.2 descriptive wording and representativeness note. The post_sweep note waits for Allen's approval of this framing |
| 13 | The interview-date median filter applied to every survey | Accepted | Now only where a survey has no consistent window. Dropped dates still get the median, not a share of the window: at year resolution this matters only for surveys spanning New Year, and they are few |
| 14 | The X002 test used S020; the fallback was half a year late | Accepted | The test uses the interview year; the fallback is interview year − age − 0.5; X002 is recorded in 121 surveys |
| 15 | Denominators 317 and 323 | Accepted | Both counts are now out of the 317 analysis surveys |
| 16 | §11.5 overclaims; missing caveats | Accepted | Conditional headline; caveats added (house effect, survey-wide shifts, the prior, the averages) |

Fits for this review: `slurm/review.txt` (WVS-only, EVS-only, dated, S10 base and pba) and `slurm/review_cv.txt` (S10 CV, 20 folds).

### 11.8 Allen's decisions (2026-12-12)

1. **The headline is f ≈ 0,** Allen's strong prior that attitudes change little with age: about half of the decline is generations replacing each other (50.8% [44.3, 59.4], clustered, on interview dates). Beta(1, 4), about 42% [24, 54], is the sensitivity, with the full sweep and the priors that allow f < 0 (41–46%). The review's points stay in the posts:
   - the split depends on how much aging there is, which the bends can't measure;
   - the 1999 bend is shared across ages and both programs: "period or survey-wide change";
   - "no evidence that the period bends differ by age", with its limits.
2. **The post_sweep note** says the data identify the bends but not the steady aging slope, that the headline assumes little aging, and that the curve shows what happens if there's more. Done (§11.5, item 2).
3. **The dated cells are production data** (§11.6).
