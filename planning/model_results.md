# Phase 2 results: M1, M2 and the APC sweep on the real data

First results, 2026-12-09. The fits ran on Unity at production settings (eigenbasis global trend, tune 4,000, 4 × 4,000 draws) on the 55 countries' 1,896 survey × age-band cells. Report: `scripts/report_real.py` → `data/models/real_report.json` (gitignored); figure [`figures/model_sweep.png`](../figures/model_sweep.png).

All intervals are 90%, model-based, without clustering. Rates are logits per decade, as equal-country averages over each country's own span.

## Sampling

| Fit | Divergences (of 16,000) | Max R-hat (scalars / curves) | Min bulk ESS | Coverage of observed cell shares (90% predictive) | Status |
|---|---|---|---|---|---|
| APC (headline) | 30 (0.19%) | 1.010 / 1.007 | 432 | 94% | **Passes** |
| M1 | 200 (1.25%) | 1.022 / 1.024 | 282 | 89% | Over the bar; refitting at tune 16,000 |
| M2 | 118 (0.74%) | 1.007 / 1.008 | 503 | 92% | Over the bar; refitting at tune 16,000 |
| APC without Hungary EVS 1999 | 681 | 1.034 | 105 | 94% | Over the bar; refitting at tune 16,000 |

The headline comes from the APC fit, which passes. The quantities below from the failing fits are provisional until their refits are in.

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

**Robustness to Hungary EVS 1999.** Without that survey, the curve is unchanged: 51.3% at f = 0 and 26.2% at f = 0.5 (provisional, pending the refit). In the full fit, that survey's shock absorbs +2.06 logits [1.62, 2.48], so the Student-t shock does its job on the real data. Sweden 1996, corrected, has a shock of −0.01 [−0.31, 0.28].

**Beside it, the descriptive accounting** puts 39–44% of the change in replacement, which is comparable at f = 0 only, where the model gives 51%. They differ in three ways:
- **Scale:** logits against percentage points. Near the floors in accepting countries, the same change is larger in logits.
- **Span:** each country's whole span against consecutive survey pairs.
- **Ages:** all ages in the model against the ages a pair shares, in the accounting.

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

## Still to do

1. Refits at tune 16,000 of M1, M2 and APC without Hungary EVS 1999, running now.
2. M4, the ordinal model with shared cutpoints, and its synthetic check S6.
3. Sensitivities (§6, step 5): DK counted as 5–10, n_eff halved, India dropped, the RW2 scale priors, and leave-one-survey-out.
4. Population-weighted pooling needs UN WPP population by country and year, not yet fetched.
