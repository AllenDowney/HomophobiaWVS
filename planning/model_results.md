# Phase 2 results: M1, M2 and the APC sweep on the real data

First results, 2026-12-09. The fits ran on Unity at production settings (eigenbasis global trend, tune 4,000, 4 × 4,000 draws) on the 55 countries' 1,896 survey × age-band cells. Report: `scripts/report_real.py` → `data/models/real_report.json` (gitignored); figure [`figures/model_sweep.png`](../figures/model_sweep.png).

All intervals are 90%. They are model-based, without clustering, except the sweep's intervals in the posts, which are clustered by country (a Bayesian bootstrap over countries, below). The survey files don't identify sampling clusters, so nothing finer is possible. Rates are logits per decade, as equal-country averages over each country's own span.

## Sampling

The bar: R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5% of draws.

**First fits,** with the planned prior τ_dev ~ Exponential(mean 0.5), 4 × 4,000 draws:

| Fit | Divergences | Max R-hat (scalars / curves) | Min bulk ESS | Coverage (90% predictive) | Status |
|---|---|---|---|---|---|
| APC (headline) | 30 (0.19%) | 1.010 / 1.007 | 432 | 94% | Passes |
| M1 | 200 (1.25%) | 1.022 / 1.024 | 282 | 89% | Fails |
| M2 | 118 (0.74%) | 1.007 / 1.008 | 503 | 92% | Fails |
| APC without Hungary EVS 1999 | 681 (4.3%) | 1.034 | 105 | 94% | Fails |

**Longer adaptation didn't fix it.** At tune 16,000, the failing fits still had 0.51% (M1, with R-hat 1.016), 0.53% (M2) and 0.76% (APC without Hungary).

**Where the divergences are.** In all seven fits, the divergent draws sit in the upper tail of τ_dev, the spread of the countries' log deviation scales. Their median τ_dev is 0.9 to 1.1, against 0.17 to 0.19 for the other draws: past the 97th percentile. No other parameter separates them. The country scales are already non-centered, so this is the funnel of a weakly informed hierarchical scale, which the data don't pin down at the top: with τ_dev = 1, one country's period deviations could be 7 times as variable as another's at ±1 SD.

**The fix is a prior change, so it changes the model:** τ_dev ~ HalfNormal(0.25) in place of Exponential(mean 0.5). Under the old prior, the posterior is 0.19 [0.02, 0.65] (APC); under the new one, 0.14 [0.01, 0.40]. It trims the tail the data don't support and keeps the range the data use. Fits with it (`--tau-dev-hn 0.25`, tag `tdhn25`), at tune 4,000 and 4 × 8,000 draws:

| Fit | Divergences (of 32,000) | Max R-hat (scalars / curves) | Min bulk ESS | Coverage | Status |
|---|---|---|---|---|---|
| APC (headline) | 16 (0.05%) | 1.006 / 1.004 | 776 | 94% | Passes |
| M1 | 6 (0.02%) | 1.003 / 1.002 | 937 | 89% | Passes |
| M2 | 50 (0.16%) | 1.007 / 1.004 | 996 | 92% | Passes |
| APC without Hungary EVS 1999 | 6 (0.02%) | 1.005 / 1.007 | 937 | 94% | Passes |

At 4 × 4,000 draws the new prior had already removed the divergences (1 to 18), but the house-effect scale σ_h mixed slowly (R-hat up to 1.02, ESS 283). Doubling the draws fixed that; a new seed wasn't needed.

**The reported quantities don't depend on the prior.** The sweep is 50.9% / 26.0% / 1.0% at f = 0 / 0.5 / 1 under the new prior, against 50.7% / 26.0% / 1.1% under the old one. The house effect, the age gradient, the self-administered effect and the cohort curvature agree to the second decimal. The numbers below are from the first APC fit. Adopting the new prior for production needs approval, since it changes the model.

## The headline: how much of the decline is generational replacement

The cohort share of the long-run decline in the 1–4 share, by the assumed share f of the age gap that is aging, from the APC fit:

| f (aging share of the age gap) | Cohort (replacement) share of the decline | Period, logits/decade | Cohort, logits/decade |
|---|---|---|---|
| 0, attitudes don't change with age | 50.7% [47.0, 54.6] | −0.28 | −0.28 |
| 0.25 | about 38% | | |
| 0.5 | 26.0% [23.9, 28.1] | −0.41 | −0.15 |
| 0.75 | about 13% | | |
| 1, the whole age gap is aging | 1.1% [−0.4, 2.7] | −0.55 | −0.01 |

**In plain words:**
- If people's views don't change as they age, about half of the decline is generations replacing each other, and the other half is everyone changing.
- If half of the age gap is aging, about a quarter is replacement.
- If the whole age gap is aging, almost none of it is: everyone changing explains all of it.

The total decline is 0.56 logits per decade in the typical country.

**Robustness to Hungary EVS 1999.** Without that survey, the curve is unchanged: 51.0% at f = 0 and 26.0% at f = 0.5 (the passing fit with the new τ_dev prior; the first fit, which failed, gave 51.3% and 26.2%). In the full fit, that survey's shock absorbs +2.06 logits [1.62, 2.48], so the Student-t shock does its job on the real data. Sweden 1996, corrected, has a shock of −0.01 [−0.31, 0.28].

**Beside it, the descriptive accounting** puts 39–44% of the change in replacement, which is comparable at f = 0 only, where the model gives 51%. They differ in three ways:
- **Scale:** logits against percentage points. Near the floors in accepting countries, the same change is larger in logits.
- **Span:** each country's whole span against consecutive survey pairs.
- **Ages:** all ages in the model against the ages a pair shares, in the accounting.

**The post version of the figure** is [`figures/post_sweep.png`](../figures/post_sweep.png) (`scripts/make_post_figures.py`), from the production fit. [`figures/model_sweep.png`](../figures/model_sweep.png) stays as the diagnostic. Following Allen's revisions (2026-12-11):
- a plain line, since the sweep is linear in f by construction, labelled at f = 0, 0.5 and 1;
- the area below the line labelled "generations replacing each other (cohort)" and the area above it "everyone changing (period)";
- the interval drawn as dashed lines, with the note that it holds for a given f and that f isn't identified by the data. Since 2026-12-11 it is clustered by country (below).

**Clustered intervals** (`scripts/sweep_clustered.py`). For each posterior draw, the 55 countries get Dirichlet(1, …, 1) weights in place of equal weights: a Bayesian bootstrap over countries. That adds the uncertainty about which countries were surveyed to the model's own uncertainty. The medians don't change, and the intervals roughly double:

| f | Model-based | Clustered by country |
|---|---|---|
| 0 | 50.9% [47.2, 55.2] | 50.9% [44.6, 58.9] |
| 0.5 | 26.0% [24.0, 28.2] | 26.0% [22.7, 30.1] |
| 1 | 1.0% [−0.4, 2.5] | 1.1% [−0.5, 2.7] |

The posts use the clustered intervals.

The descriptive point is moved to a footnote in the post, since a point 10 points below the line needs more explanation than a figure can carry. Footnote text:

> A simpler accounting, which compares consecutive surveys of each country directly, puts 39–44% of the change in generational replacement. The model at f = 0 gives 51%. They differ for three reasons: the accounting measures the decline in percentage points, while the model measures it on the log-odds scale; it uses pairs of surveys, not each country's whole series; and it uses only the ages each pair shares.

## Supporting results

- **The age gradient:** 0.28 logits per decade of age [0.25, 0.30] (APC; M1 0.29). Older people are less accepting in nearly every country.
- **Age gradient over time.** M1, with no cohort term, leaves a residual pattern: its age gradient weakens over time (residual slope on age × time −0.056, SE 0.007; synthetic S8 is the same check). M2 and APC show none (+0.001 and −0.003). The APC fit carries it as cohort curvature: cohorts born from 1990 sit +0.19 logits [0.11, 0.26] above the linear cohort trend, relative to the 1950–79 cohorts. So the newest cohorts are less far ahead than steady replacement would put them.
  - By S3, only the direction can be claimed. The size may be overstated, and the interval is too narrow.
  - An age × period interaction would produce a similar pattern in M1, and these fits don't separate the two.
- **The house effect, EVS − WVS:**
  - the model gives 0.21 logits [0.06, 0.34] (M1, M2 and APC agree);
  - the overlap-only estimate (20 same-year or one-year-apart pairs, random effects) is 0.50 [0.35, 0.65], with a between-country spread τ = 0.40.

  The model's smooth country trends take up part of the gap that the close overlaps attribute to program. The truth is likely between the two. The overlap estimate is the less model-dependent of the two. A regional variant (post-communist countries) is next if the posts need the house effect.
- **Self-administered surveys** read less often 1–4: −0.31 logits [−0.52, −0.10]. That is confounded with country and with the end of the trend (§3), so it isn't read as a mode effect.
- **The three models don't fit the same surface on the real data.** The cell-level η differs between M1 and M2 by 0.13 logits RMSE, and between M1 and APC by 0.12; in the synthetic checks they agreed. So the real data have curvature that M1 (no cohort term) and M2 (no age term) each place differently. APC, which has both, fits best (94% coverage), and the headline uses it.

## Sensitivities (2026-12-11)

Each is an APC fit at production settings: τ_dev HalfNormal(0.25), tune 4,000, 4 × 8,000 draws, one change at a time. Script: `scripts/report_sensitivity.py` → `data/models/sensitivity_report.json`.

| Fit | Passes | Cohort share, f = 0 | f = 0.5 | f = 1 | Total, logits/decade | h | Cohort curvature, post-1990 |
|---|---|---|---|---|---|---|---|
| **Production** | yes | **50.9%** [47.2, 55.2] | **26.0%** [24.0, 28.2] | **1.0%** [−0.4, 2.5] | −0.56 | 0.21 | +0.19 |
| τ_dev Exponential(0.5), the first prior | yes | 50.7% | 26.0% | 1.1% | −0.56 | 0.21 | +0.19 |
| σ_T prior mean 0.05 | yes | 51.0% | 26.1% | 1.0% | −0.56 | 0.20 | +0.18 |
| Normal survey shocks | yes | 50.9% | 26.0% | 1.1% | −0.56 | 0.22 | +0.19 |
| RW2 scales × 0.5 | yes | 51.2% | 26.1% | 1.1% | −0.56 | 0.21 | +0.19 |
| RW2 scales × 2 | yes | 51.2% | 26.1% | 1.0% | −0.56 | 0.20 | +0.18 |
| n_eff ÷ 2 | yes | 51.8% | 26.2% | 0.7% | −0.56 | 0.21 | +0.21 |
| n_eff ÷ 3 | yes | 51.8% | 26.1% | 0.4% | −0.56 | 0.20 | +0.22 |
| Mode-code covariate | yes | 48.7% | 24.9% | 1.0% | −0.58 | 0.18 | +0.19 |
| Hungary EVS 1999 dropped | yes | 51.0% | 26.0% | 1.0% | −0.56 | 0.20 | +0.17 |
| India dropped | yes | 51.8% | 26.6% | 1.4% | −0.55 | 0.21 | +0.22 |
| Odd-scale surveys included | R-hat 1.012 | 50.9% | 26.1% | 1.4% | −0.55 | 0.22 | +0.21 |
| **DK counted as 5–10** | yes | **43.8%** [40.1, 47.6] | **24.5%** [22.3, 26.8] | **5.3%** [3.7, 7.0] | **−0.46** | 0.20 | **−0.07** |
| **Population-weighted** (production fit) | | **37.9%** [32.6, 44.6] | **19.4%** [16.5, 22.9] | 0.8% | −0.65 | | |
| Population-weighted, India dropped | | 42.7% [36.5, 49.9] | 22.0% [18.9, 26.2] | 1.5% | −0.64 | | |

The σ_T 0.05 and normal-shock rows are the sensitivities Allen asked for (model_plan.md §7a). The odd-scale fit misses the R-hat bar by 0.002 with no divergence problem, and its sweep matches production, so it isn't refit.

**What doesn't matter.** Priors, shock distribution, design effect, mode coding, Hungary and India each move the sweep by about a point or less, inside the interval. Halving or thirding n_eff hardly widens the intervals either. So the interval reflects the model's country-level structure more than sampling noise. That is another reason it shouldn't be read as precision, and the reason the posts use the clustered intervals.

**What does.**
- **DK.** Counting DK and no answer as 5–10 lowers the cohort share at f = 0 from 51% to 44%. It lowers the total decline from 0.56 to 0.46 logits per decade, and it removes the post-1990 cohort curvature (+0.19 → −0.07). The reason is that DK rises with age: the median DK share of a cell is 3.5% at 18–29 and 7.4% at 70+. DK was also higher in the 1980s, and in the 2020s it rose among the young (5.7–7.6% under 40). Counting DK as accepting flattens the age gap, which shrinks the cohort part. It also moves the newest cohorts toward acceptance, which is the curvature finding.
  - **For the posts:** the 51% depends on leaving DK out. Under the opposite bound it's 44%.
  - **The finding that "the newest cohorts are less far ahead" isn't robust to DK.** Together with S3's caveat, it shouldn't be in the posts as a finding; at most it's a hedged observation.
- **Population weighting.** With weights proportional to adult population, the cohort share at f = 0 is 38% and the total decline is steeper (−0.65). China (30%) and India (24%) carry over half the weight ([`population_weights.md`](population_weights.md)). Without India, it's 43%. Equal-country pooling stays primary, as decided.

## The ordinal models: M4, M5 and S6 (2026-12-11)

**M4** is M1's predictor with a cumulative logit over all ten answers. It has shared cutpoints with an induced-Dirichlet prior, anchored at η = 0, with concentration 1. It has no intercept: α_c sums to zero, and the cutpoints carry the level. **M5** adds a spread per country on the latent scale, log-pooled (σ ~ HalfNormal(0.25)), which is the plan's first variant. The likelihood is the multinomial kernel on Kish-effective counts, and η is on the 1–4 side, as in the binary models. Code: `ivs/models/binary.py` (`likelihood="ordinal"`, `country_scale`); report: `scripts/report_ordinal.py` → `data/models/ordinal_report.json`.

**Synthetic checks.** O1 is M1's truth on one shared response scale. S6 is the same truth with a spread per country, log SD 0.3 (realized 0.25):

| | M4 on O1 | M5 on O1 | M4 on S6 | M5 on S6 |
|---|---|---|---|---|
| Sampler | passes | passes | passes | passes |
| Cutpoint spacing, max error | 0.003 | 0.003 | 0.011 | 0.006 |
| Country scales | | σ 0.005 (truth 0) | | σ 0.25 [0.22, 0.30] (truth 0.25); correlation 0.996; 89% coverage |
| 1–4 change per decade, est / true | −0.49 / −0.51 | −0.49 / −0.51 | −0.51 / −0.53 | −0.52 / −0.53 |
| Country-level RMSE of that change | 0.082 | 0.083 | 0.106 | 0.083 |

The cutpoints are identified only up to the countries' mean level (they sit 0.6 above the truth, the mean of α in the truth), so their spacings are compared. **S6 passes:** M5 recovers the scales, and M4's bias shows as a 28% larger country-level error.

**Grouped 10-fold CV by survey** gives the held-out log score, M5 minus M4, summed over 317 surveys:

| Data | M5 − M4 | SE | Surveys favoring M5 |
|---|---|---|---|
| O1 (shared scale) | +1 | 2.4 | 49% |
| S6 (country scales) | +5,864 | 512 | 88% |
| **Real** | **+1,997** | **357** | **65%** |

The CV does what it should on the synthetic data, and on the real data it prefers country scales decisively.

**Real data.** At 4 × 4,000 draws both fits were over the bar (R-hat 1.023 and 1.016). At 4 × 8,000, M5 passes (R-hat 1.003, ESS 1,018, 2 divergences). M4 is at R-hat 1.011 (ESS 409), just over the bar. It isn't refit again: the ordinal models only corroborate (Allen, 2026-12-11), CV prefers M5, and the quantities below are the same in both fits. The numbers below are from the 8,000-draw fits:
- **Country scales:** σ = 0.19 [0.16, 0.22]. They are widest in Slovenia, Denmark, Sweden and Norway (+0.27 to +0.36) and narrowest in Nigeria, Georgia and South Korea (−0.43 to −0.51).
- **The trend agrees with the binary fits.** The equal-country change in the 1–4 logit is −0.53 per decade (M4) and −0.54 (M5), against −0.55 for the binary M1. The age gradient is 0.27–0.28 against 0.29. The house effect is a little larger, 0.27 [0.15, 0.37] against 0.20.
- **The shape doesn't fit.** Survey-level category shares fall inside the 90% predictive interval for only 53% (M4) and 59% (M5). Coverage is worst at 2, 5, 6 and 10 (40–58%) and best at 1 (63–78%). Three of the plan's checks fail:
  - **The middle:** coverage at 5 and 6 is 42–47%.
  - **The heap at 6:** 14 of these 317 surveys have more answers at 6 than at 5, and the replications have none.
  - **The upper cutpoints moving faster:** the median ratio of the shift at k = 1 to the shift at k = 9 is 0.74 in the data, as in phase 1, and 0.95–0.97 in replications.

**Recommendation: binary for the headline; ordinal as corroboration.** The plan's rule is that if M5 is decisively better and the quantities move, cross-country comparisons go through shares. M5 is decisively better, and the §5 quantities don't move: the 1–4 trend, the age gradient and the house effect agree. But neither ordinal model reproduces the distribution's shape (the middle, the heaps, the upper end), and a model that misfits the shape can't support threshold shares other than 1–4. The posts use the binary models. They can say that a model of all ten answers gives the same trend in the 1–4 share. The next ordinal step, a spread that moves over time (the plan's middle variant), is only worth running if a post needs thresholds other than 1–4.

## Per-country time fits, for post 1 (2026-12-12)

Each of the 55 countries fitted alone with a time-only model ([`ivs/models/time.py`](../ivs/models/time.py), `scripts/fit_time.py`), as [post1_brief.md](post1_brief.md) specifies: a smooth curve (RW2, prior mean 0.02 for its scale), a survey shock and the program offset with prior N(0.35, 0.15). The data are survey-level (`scripts/make_time_cells.py`): 320 surveys, including the 3 with no ages, at their fieldwork years. Unity jobs 3095097 (57 tasks), 3095198 and 3095229.

**Sampling.** All 55 pass the bar. 49 passed at 2,000 draws; Chile, Georgia, Japan, Mexico, South Korea and Uruguay needed 4,000 draws at target_accept 0.99, and Sweden 8,000. Each fit takes 6–10 seconds.

**Synthetic check** (a known curve with a sharp turn in 1998, the accepting share from 15% to 70%):

| Surveys | 90% bands cover the true curve | Largest error | At prior scale 0.05 |
|---|---|---|---|
| 4 | 100% of years | 7.0 points | 100%, 5.9 points |
| 10 | 71% of years | 5.4 points | 74%, 5.1 points |

The curve smooths a sharp turn, so its bands are too narrow near one. A looser prior barely changes that. The post says so in its notes.

**Results** (`scripts/time_summary.py`, `data/models/time_summary.csv`). The accepting share is the 5–10 share, drawn at the country's own program level, or midway where both programs surveyed it.
- The change from first to last survey has a 90% interval above zero in 46 of 55 countries. No country's is below zero. In 9 the direction is unclear: Armenia, Belarus, Bosnia and Herzegovina, Georgia, Nigeria, Peru, Serbia, Turkey and Ukraine.
- The median change is 10.1 points per decade. Phase 1's straight lines gave 10.7.
- The fastest are Taiwan, Iceland, Chile, Argentina, Japan and Spain, at 15–17 points per decade.
- **Albania differs from phase 1.** Phase 1 had it falling, with a free per-country program offset of −11.7 points. Here it rises from 6% to 18%. Its two WVS surveys (1998, 2002) read 4–7% and its two EVS surveys (2008, 2018) 14–15%, so the rise coincides with the switch of program, and the programs never overlap. The prior on the offset can't absorb a gap that large. Elsewhere EVS surveys read less accepting than WVS ones (pooled offset 0.21 logits on the 1–4 share; Albania's own posterior 0.30), so the switch probably understates the rise rather than causing it. The post says so in its note on the two programs, and Albania stays in the figures (Allen, 2026-12-12).
- **Late dips** (`scripts/late_dips.py`, `data/models/late_dips.json`). Four curves end in a dip: Slovakia, Chile, Peru and Bulgaria. Each rests on the latest survey. The curve's end moves 80–92% of the way to the latest point, but its band widens; the probability of a decline over the last five years is 0.57–0.84, so none is clear. With a made-up second survey matching the latest, Slovakia's decline becomes clear (0.96, 90% interval −16 to −1 points) and the others reach 0.78–0.86. Details in [post1_brief.md](post1_brief.md).

## Hierarchical time fit and review figures (2026-12-12)

For researcher review, not the posts: [`review/countries/`](../review/countries/), one page per country, and [`review/index.csv`](../review/index.csv) (`scripts/make_review_figures.py`).

**Model** ([`ivs/models/time_hier.py`](../ivs/models/time_hier.py)). It's the production model's period, program, mode and shock parts without its age and cohort parts, fitted on the 320 survey-level cells:
- α_c + T + D_c;
- the program offset, h + u_c;
- the self-administered shift, m;
- Student-t shocks.

**Sampling.** On Unity at tune 6,000, draws 6,000, target_accept 0.97, which took 35 minutes. Max R-hat is 1.003, min bulk ESS 1,129, and there was 1 divergence in 24,000 draws. At 4,000/2,000/0.95, σ_h missed the bar (R-hat 1.011, ESS 342).

**Estimates** (posterior means):
- h is 0.20, the same as production's 0.21: EVS surveys read less accepting.
- σ_h is 0.30, so countries' program offsets vary.
- m_selfadm is −0.36 (90% interval [−0.59, −0.15]): self-administered surveys read more accepting.
- σ_surv is 0.23.
- σ_dev is small: μ_dev is −5.4. The countries' curves differ from the global one mostly by level and slope.

**What the review turned up.**
- Self-administration. 11 of the 15 self-administered surveys are a country's latest, among them the United States 2017 and Japan 2019. The per-country fits have no mode term, so their curves end on these surveys. The two models' curves differ most at these ends: Finland 2017 by 9.1 points and Japan 2019 by 5.8. m is estimated mostly from series that switch mode at the end, so part of it may be real late change rather than mode.
- Chile and Slovakia. The hierarchical fit doesn't follow the late dips. Its curve is 11.0 points above the per-country curve in Chile 2018 and 8.2 in Slovakia 2022.
- Large shocks. These have |median ε| > 0.46, that is, 2 × σ_surv:
  - Hungary EVS 1999: +1.8 (flagged);
  - Georgia EVS 2018: −1.6;
  - China WVS 2001: +1.5;
  - Serbia WVS 2006: −1.1, 49% against a curve near 23%;
  - Armenia WVS 2011: +0.9;
  - Italy WVS 2005: +0.7, its only WVS survey;
  - Ukraine EVS 2008: +0.65;
  - Chile WVS 2018: +0.65.

## Still to do

Nothing in this list. Done since: the framing revision, its review and Allen's decisions ([model_plan.md §11](model_plan.md), 2026-12-12); interview dates and recorded birth years, adopted as production (§11.6); per-country fits of the 15 longest series (§11.3).

Done since the first results: τ_dev HalfNormal(0.25) adopted (Allen, 2026-12-11); the sensitivities above; clustered intervals; UN WPP 2024 fetched ([`population_weights.md`](population_weights.md)).

## Self-administered mode (2026-12-13)

See [mode_note.md](mode_note.md). The EVS 2017 parallel samples (six countries) give a per-respondent mode effect of −0.07 to −0.13 logits, not clearly different from zero. In the same surveys, the face-to-face respondents alone sit about 0.34 logits more accepting than the hierarchical curve, so the hierarchical m (−0.37) is mostly that curve lagging recent change. Within one country, m isn't identified: the refits with a mode term return the prior. Decision (Allen, 2026-12-13): option (c). Post 1 keeps its curves and adds a note on self-administered surveys.

## Synthetic fits at production settings, for estimates v0.1 (purple, 2026-12-13)

Allen approved these on 2026-12-13 ([estimates_v01.md](estimates_v01.md) §9). They use the settings of `APC_real_t4000_ss0_dated`: τ_dev ~ HalfNormal(0.25), the dated cells, tune 4,000 and 4 × 8,000 draws. List: `slurm/support.txt`.

| Fit | Truth | R-hat (max) | Bulk ESS (min) | Divergences | Minutes |
|---|---|---|---|---|---|
| `APC_S2_s0_t4000_ss0_dated` | S2: cohort only | 1.001 | 1,789 | 3 (0.009%) | 24 |
| `APC_S7_s0_t4000_ss0_dated` | S7: f = 0.5 | 1.004 | 1,222 | 2 (0.006%) | 19 |
| `APC_S9n_s0_t4000_ss0_dated` | S9n: a 0.5 cohort step (1960s births) in Canada, Colombia, Georgia, Ireland and the Philippines, none of them a long series | 1.005 | 1,144 | 3 (0.009%) | 21 |

All three pass the bar. Next to the old-settings fits of the same truths:
- **The sweep** at the true f still recovers the truth.
- **Per-country recovery** is about the same. S2's per-country cohort coverage over the five f is 0.82–0.96 (old fit 0.82–1.00), and its share coverage 0.78 (old 0.81). S7's period slope is 0.80 (old 0.84).
- **S2's global cohort curve** bends by about +0.07 logits from the 1980 to the 2005 cohorts, where the truth is flat; the old fit's curve was flat. Through the new-adult rule, this makes the replacement-only drift read low: the S2 pooled drift at f = 0, H = 20 is 6.5 points against a truth of 6.84, and its interval misses.

The support checks and what they mean for the estimates are in [estimates_v01.md](estimates_v01.md) §10.
