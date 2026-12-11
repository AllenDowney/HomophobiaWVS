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
