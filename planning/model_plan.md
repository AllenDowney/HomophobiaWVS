# Phase 2: the modeling plan

Written 2026-12-09 by Claude (blue), for Allen's approval before any model is fitted. It builds on:
- the plan's Phase 2 section (PublicDataToolkit `planning/wvs_homosexuality.md`);
- phase 1's findings ([exploratory_findings.md](exploratory_findings.md), [ordinal_view.md](ordinal_view.md), [duplicate_rule.md](duplicate_rule.md), [outcome_choice.md](outcome_choice.md), [country_rule.md](country_rule.md));
- CultureWar's model plans (read only, CultureWar 408bb44): `time_model_plan.md`, `cohort_model_plan.md`, `model10_plan.md`, `model11_plan.md` and `ordinal_model_plan.md`.

## 1. What the models are for

Phase 1 established, descriptively:
- **Decline.** The share saying homosexuality is never or rarely justified fell in 48 of 55 countries.
- **Age.** Within countries the age gradient is roughly stable over time, and at a fixed age the old change about as fast as the young.
- **Within cohorts.** Somewhat over half of the change between consecutive surveys happens within cohorts: 56% overall, and 61% in pairs without a design change.
- **House effect.** EVS reads a median 4 points less accepting than WVS in the same country.
- **Reversals.** Cohorts becoming less accepting cluster in post-communist countries and often coincide with design changes.

**What the accounting can't say** is how much of the within-cohort change is aging and how much is period. Nor can it say how much of the age gradient is life course and how much is cohort.

**The models' job:**
1. **Smooth the noise,** with honest intervals, and give every published quantity one posterior.
2. **Put the alternative readings side by side.** Each makes its identifying assumption explicit, and the posts report what all of them agree on.

**The central constraint.** Age, period and cohort are linearly dependent: cohort = year − age. Smoothness priors (RW2) penalize curvature, not straight lines. So the linear parts of age, period and cohort trends are identified only by assumption, never by the data. CultureWar's experience shows both sides of this:
- **Retired:** its period-cohort ordinal model had no age term, so a life-cycle effect was split arbitrarily between period and cohort. It also recovered only about a quarter of a change confined to the newest cohorts (`ordinal_model_plan.md` §3.3).
- **Kept:** the age-band model, because it fit better and its synthetic check passed.

So this plan puts identification first. Phase 1's stable within-country age gradient is exactly the pattern a cross-section can't attribute. It fits equally well as a fixed life-course profile, or as steady cohort spacing plus period change.

## 2. Data for every model

**Cells.**
- **Binary models:** country c × survey s × ten-year age band a (18–29, 30–39, …, 70–79; 80+ merged into 70–79).
- **Ordinal models:** the same cells × category k (1–10).
- **Cohort-indexed models:** the same cells, also indexed by birth year.

Counts are allocated from S017 with Kish's effective n per cell (CultureWar's `weighted_mean` / `_allocate_proportional_counts`). About 320 surveys × 7 bands gives about 2,200 binary cells.

**Surveys:**
- **Fieldwork year:** S020, on a complete yearly grid from 1981 to 2023. Years with no survey get no likelihood term, so the RW2 interpolates (`time_model_plan.md`, "Grid").
- **Program and mode:** each survey's program (WVS or EVS), and a self-administered indicator (20% or more by web or mail).

**Exclusions and flags.**

| Survey | Treatment |
|---|---|
| Korea 1990, India 2001 and 2006, Venezuela 2021 (scale not 1–10; [issue 4](issues.md)) | Excluded from every fit. A sensitivity fit includes them in the binary model only |
| Sweden 1996 (reverse-coded) | Corrected (`ivs/build.py`) and used |
| Hungary EVS 1999 (battery less accepting, cause unknown; [issue 6](issues.md)) | Kept; its survey shock (below) should absorb it. A sensitivity fit drops it. Its posterior shock is reported |
| India, all surveys (wording: "physical relations between people of the same sex") | Kept in a country-specific level; a sensitivity fit drops India |
| EVS cases flagged as duplicates (S036) | Dropped (duplicate rule) |

**Outcome.**
- **Binary:** 1–4 among those who answered ([outcome_choice.md](outcome_choice.md)). A sensitivity fit counts DK as 5–10.
- **Ordinal:** the ten categories, with DK excluded.

**Weights and design.**
- **S017** enters only through the Kish counts, within a cell. The files have no strata or PSU, so clustering can't be modeled.
- **Survey shock.** Every model carries a survey-level overdispersion shock ε_s (below), which absorbs survey-wide departures.
- **Deflated n.** A sensitivity fit divides every n_eff by 2, an assumed design effect, to show how much the intervals depend on it.

**Pooling weights for cross-country summaries.**
- **Primary:** the equal-country average over the 55 countries, "the typical country".
- **Secondary:** population-weighted, using each country's adult population by year (UN WPP, recorded with its version). It is dominated by China, India and the United States, so it is reported by region as well as overall.
- **Not used:** S017 is a within-survey weight and isn't used across countries.

## 3. Shared building blocks

**RW2.**
- **Construction:** a double cumulative sum on the yearly grid, centered, with free initial values: f0 ~ N(0, 0.5), with the first step ~ N(0, 0.2). These are model10's defaults (`model10_plan.md`, "Free init").
- **Innovation scales:** σ ~ Exponential with mean 0.05 logits per year². That is CultureWar's 0.125 per two-year node, rescaled for a yearly grid, and it is checked by prior predictive simulation (step 0).
- **Gaps.** A 5–10-year gap is interpolated by the RW2 as nearly linear, with variance that grows with the gap. Step 0 checks the implied prior spread of a ten-year change. Step 5's leave-one-survey-out check tests the interpolation against held-out surveys.

**Shared trend plus deviations.** The ordinal plan's lesson (§3.1) is to parameterize as shared + deviations, not as independent curves. So a country's curve is a global RW2 plus a country deviation RW2, with the deviation scales partially pooled across countries on the log scale (model11's "log-scale pooling"):

```
log σ_dev,c ~ N(μ_dev, τ_dev)
```

**Survey shock.** ε_s ~ N(0, σ_surv), one per survey, shared by all of a survey's age bands and categories. σ_surv ~ Exponential(mean 0.2). This is the term that absorbs a whole survey reading high or low: the Hungary EVS 1999 pattern, a questionnaire or fieldwork difference. Phase 1's DK and mode irregularities are survey-level too.

**Program (house) effect.**

```
h_c = h + u_c,    u_c ~ N(0, σ_h),    h ~ N(0, 0.5),    σ_h ~ Exponential(mean 0.3)
```

It enters η for EVS surveys only. It is identified within countries both programs survey (32 countries), above all by the 5 same-year overlaps. Countries surveyed by only one program get h_c from the hierarchy, which doesn't touch their own data.

A variant lets the mean vary by region: post-communist Europe against the rest, where phase 1 saw the largest gaps.

**Mode.** A coefficient for self-administered surveys (15, all since 2009, in low-level countries). The change in the mode code from "face to face" to CAPI or PAPI goes with the wave and its questionnaire. It can't be separated from period, so it is not modeled as mode. Instead, step 5 compares fits with and without the pairs where it happens, as the accounting did.

## 4. The model sequence

Every model is fitted twice:
1. on synthetic data with known truth, on the real grid (step 1);
2. on the real data.

All use PyMC with NUTS: 4 chains, 2,000 + 2,000 draws, target_accept 0.95. A model is used only if R-hat ≤ 1.01, the bulk ESS is at least 400 per reported quantity, and divergences are under 0.5% of draws.

### M1. Binary, age × period, pooled across countries (the baseline)

```
η_{c,a,s} = α_c + T(t_s) + D_c(t_s) + A_{c,a} + h_c·EVS_s + m·SelfAdmin_s + ε_s
y_{c,a,s} ~ Binomial(n_eff, logit⁻¹(η))
```

**Terms:**
- **α_c:** the country level, ~ N(α, σ_α).
- **T, D_c:** the global trend and the country deviations (RW2, as above).
- **A_{c,a}:** a constant age profile per country, sum-to-zero over bands: A_{c,a} = A_a + B_{c,a}, partially pooled.

**Estimand.** P(1–4 | country, year, age band). From it come:
- each country-year's share, standardized to an age mix (the survey's own, or a fixed standard);
- fixed-age trajectories;
- the age gradient.

**Identifying assumption.** No cohort term. The cross-sectional age gradient is read as a life-course profile that every cohort follows. So a person is predicted to become less accepting with age, and all change at a fixed age is period. This is one extreme of the identification problem; M2 is the other.

**Interpretation.** It gives country trends, fixed-age change, the age gradient and the house effect. It does not decide whether change is cohort or period. Fixed-age change and within-survey gradients are the same under M1 and M2 (§5), so they are what M1 reports with confidence.

**What would expose its failures (posterior predictive checks):**
- **Coverage:** per survey and age band, the share of observed 1–4 shares inside the 90% interval, aiming for at least 85%.
- **Residuals by age × year within countries:** a fanning pattern means the age profile drifts, which leads to M1b.
- **Residuals at the overlaps:** observed EVS − WVS against fitted h_c, at the 5 same-year cells and the 31 other overlaps. A misfit concentrated in post-communist countries leads to the regional variant.
- **Residuals at self-administered surveys,** and at flagged surveys (the posterior ε_s for Hungary EVS 1999).
- **Leave-one-survey-out prediction** of interior surveys (step 5), which tests interpolation over gaps.

**M1b** adds a slow drift in each country's age gradient: an RW2 on the slope of age, with a small scale. Phase 1 says the gradient is roughly stable within countries, so M1b should shrink to M1. If it doesn't, an age × period interaction exists, and that matters for M2.

### M2. Binary, cohort × period, pooled (the other extreme)

```
η_{c,b,s} = α_c + T(t_s) + D_c(t_s) + C(b) + K_c(b) + h_c·EVS_s + m·SelfAdmin_s + ε_s
```

**Terms.** C is a global RW2 over birth year (1900–2005) and K_c a country deviation, pooled like D_c. Cells are survey × five-year birth cohort. This is model10's additive structure, pooled across countries as model11 pools across sex.

**Identifying assumption.** No age effect. The cross-sectional gradient is read entirely as cohort differences, so a cohort's attitude changes only with period.

**Interpretation.** The other extreme. Under M2, replacement is as large as the data allow, and within-cohort change is pure period.

**Posterior predictive checks:** the same as M1, aggregated to survey × age band so the two fits compare cell for cell. A worse fit than M1 is informative only for curvature; linear parts can't decide between them.

### M3. Binary, age × period × cohort with a stated prior on aging (the middle)

```
η = M1's terms + C(b) + K_c(b)
```

The cohort curves are constrained to have zero mean slope: C has no linear component, so the linear trend goes to age and period. The age profile's linear part gets an informative prior: the life-course change in the 1–4 share across adulthood, β_age per decade of age, ~ N(β₀, s).

Choosing β₀ and s is a decision for Allen, made before fitting:
- **Option A (recommended).** β₀ = 0 with s matching a modest life-course effect. This comes from the panel literature on attitude stability in adulthood: attitudes toward homosexuality change little with age itself, net of period. Sources are to be cited in the decision. The tight end of s is the "cohort" reading; the loose end approaches M1.
- **Option B.** Report only M1 and M2 as bounds and skip M3. This is honest, but it gives no single number.

**Identifying assumption:** exactly the β_age prior. M3's decomposition moves with it, and the plan reports that dependence (step 6).

**Interpretation.** A best guess conditional on a stated, external assumption, never a finding from these data.

### M4. Ordinal, age × period, shared cutpoints

M1's linear predictor with a cumulative logit over the ten categories:

```
P(Y ≤ k) = logit⁻¹(c_k − η),    c_1 < … < c_9 shared by every country and survey
counts_{c,a,s,·} ~ Multinomial(n_eff, p)
```

There is no intercept, since the cutpoints absorb the level. The cutpoints get an induced-Dirichlet prior on category shares (Betancourt). It samples well when categories are rare, as 2–4 and 6–9 are in many surveys (`ordinal_model_plan.md` §3.1).

**Estimand.** The latent position of each country-year-age band on one logit scale. Every threshold's share follows from it: 1–4, exactly 1, 7–10, 10, and 5–6. So the posts can report any of OWID's indicators from one model, with intervals.

**Identifying assumption.** The age-period assumption of M1, plus one response scale everywhere: a respondent in Japan and one in Nigeria with the same latent position answer 1–10 with the same probabilities. Phase 1 supports this within countries: changes move all nine cumulative logits together in 84% of larger shifts. Across countries it hasn't been tested.

**Posterior predictive checks:**
- **Category shares** per survey, especially 1, 5 and 10, the heaps.
- **The middle.** A location-only model can't produce a shrinking middle with both tails growing.
- **The 26 surveys that heap at 6.**
- **The upper cutpoints moving faster** (phase 1: shift ratio 0.72 between k = 1 and k = 9).

If the middle or the ends misfit, the next variant adds a spread term (heteroskedastic: divide c_k − η by σ), as CultureWar needed for `partyid`.

### M5. Ordinal with country-specific cutpoints: the test of a shared scale

```
c_{c,k} = c_k + d_{c,k},    d_{c,k} ~ N(0, σ_d), ordered within country
```

A cheaper variant gives each country a cutpoint location and spread (two parameters) instead of nine.

**The test** decides whether countries use the scale alike:
- **PSIS-LOO** comparison of M5 against M4, on survey × age-band cells.
- **The posterior of σ_d.**
- **Whether the quantities in §5 change.** Do country rankings and trends move beyond their intervals?

If M5 is decisively better and the quantities move, cross-country comparisons of latent position are reported only within M5's countries, and posts compare countries by shares, not latent positions. If M5 isn't better, M4 is the main ordinal model.

**Program cutpoints.** A variant gives EVS its own cutpoints instead of a location shift h_c, since its show card or the item's place in the battery could change how the scale is used. LOO compares the two.

**The age-period-cohort question in ordinal form.** M2 and M3 are repeated with the ordinal likelihood only if M4 or M5 fits, and only if the binary bounds (M1 against M2) leave a question the ordinal version could answer. The binary model is the simpler baseline, and identification doesn't improve with more categories.

## 5. What the posts would report, and from which model

Every interval is 90%, from the posterior, and labeled with the model and its assumption.

| Quantity | Models | Notes |
|---|---|---|
| Share 1–4 by country and year (age-standardized to a fixed European/world age mix, and to each survey's own) | M1, M4 | Also exactly 1, 7–10 and 10 from M4 |
| Typical-country trend, change per decade, overall and by region | M1, M4 | Equal-country weights; population-weighted as a secondary |
| Fixed-age change: share at 25–34 and at 55–64 by year, and their difference | M1, M2, M4 | The same under M1 and M2 up to fit, so robust to the identification problem; the posts' main descriptive result |
| Age gradient within surveys, and its drift | M1, M1b | |
| House effect, EVS − WVS, overall and by region | M1, M4 | |
| Within-cohort change and replacement between surveys (the Step 5 accounting, computed from fitted cells) | M1, M2, M3 | Reported as a range, M1 to M2, with M3 as a conditional middle. Never as a single number without its assumption |
| Cohort curves | M2, M3 | Only for cohorts that pass the synthetic check (step 1). The newest cohorts get no claim unless recovery passes |
| Latent position and shared-scale test | M4, M5 | |

## 6. Steps

0. **Prior predictive checks** for M1, M2 and M4 on the real grid. Do the priors put the ten-year change in a country's share mostly within ±30 points, the age gradient within ±15 points per decade, and the house effect within ±15 points? Adjust the scales, and record what changed.
1. **Synthetic checks on the real WVS/EVS grid,** before any claim about cohorts. The countries, surveys, ages, Kish n, programs and gaps are real; the truth is known. Scenarios:

   | Scenario | Truth | M1, M2, M3 must… |
   |---|---|---|
   | S1 | Period change and a fixed life-course age profile, no cohort | M1 recovers the trend and fixed-age change (RMSE < 0.1 logits, 90% coverage at least 85%). M2 fits as well and misattributes: this documents the non-identification |
   | S2 | Cohort replacement (a smooth cohort curve), no period, no age | M2 recovers it. M1 misattributes. The M1–M2 range contains the true within-cohort share |
   | S3 | S1 plus a departure confined to the newest cohorts (born after 1985: 0.4 logits more accepting) | Recover at least half the departure with the right sign, and cover the truth in at least 50% of post-1985 cohorts. Otherwise no claim about the newest cohorts is made (CultureWar recovered a quarter) |
   | S4 | S1 plus a house effect (0.3 logits, larger in post-communist countries) plus a mode step | h within its 90% interval; regional difference recovered; the trend not distorted by the overlaps |
   | S5 | S1 plus one survey shifted 1 logit (a Hungary 1999 analog) | The shift goes into ε_s, not the trend: country trend error < 0.1 logits at the neighbouring surveys |
   | S6 | M4's scenario with country-specific cutpoints | M5 recovers the cutpoints. LOO prefers M5. M4's quantities show the expected bias |

2. **M1 and M1b** on the real data; posterior predictive checks; decide M1 against M1b.
3. **M2, then M3** under the decided β_age prior. Report the M1–M2 range for the accounting quantities.
4. **M4, then M5.** Run the shared-scale test, and the program-cutpoint variant.
5. **Sensitivities, each against the main fit, reporting how much the §5 quantities move.** Variations:
   - **Data:** DK counted as 5–10; odd-scale surveys included (binary); Hungary EVS 1999 dropped; India dropped.
   - **Design:** n_eff halved; pairs with a mode-code change compared; regional house effect.
   - **Priors:** RW2 scales ×0.5 and ×2.
   - **Interpolation:** leave-one-survey-out for 30 interior surveys, against held-out shares.
6. **Write-up for Allen:** what holds across M1–M5 and the sensitivities, what depends on the identifying assumption (with the range), and what the posts can say.

**Compute.** 2,200 binary cells, or 22,000 ordinal cell-categories. That's small enough to run locally under `systemd-run MemoryMax=6G`, as phase 1 did. The synthetic batteries (six scenarios × three models) may go to a cluster if it takes longer than an afternoon.

**Code.** CultureWar's RW2 construction, Kish allocation and ordinal module are copied into `ivs/models/` with the source commit recorded, as CLAUDE.md requires. CultureWar isn't changed.

## 7. Decisions for Allen before fitting

1. **The β_age prior for M3,** or no M3 (§4, M3). Recommended: Option A, with sources cited.
2. **The primary pooling weight:** equal-country (recommended), with population-weighted as secondary.
3. **The posts' main quantities** (§5). Recommended: fixed-age change and threshold shares as the robust core; the cohort/period split always as a range.
4. **Ordinal or binary as the main model.** Recommended: decide after step 4. Ordinal if M4 or M5 passes its checks, with binary as the simpler baseline.
