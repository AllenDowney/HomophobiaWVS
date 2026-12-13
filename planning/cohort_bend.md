# The young-cohort bend in the dated S2 fit

Task 96, for the per-country pages (Allen, 2026-12-13). Written 2026-12-13 by Claude (purple), revised after a cold review (section 6). The evidence is printed by [`scripts/cohort_bend.py`](../scripts/cohort_bend.py), and every number below comes from it or from [`scripts/check_support.py`](../scripts/check_support.py).

**Status:** diagnosed, reviewed, triaged. No Unity jobs submitted. Option B (section 5) needs Allen's approval and his decision on its criteria.

## 1. The question

On the production-setting S2 fit (`APC_S2_s0_t4000_ss0_dated`), the global cohort curvature C bends toward rejection at the youngest cohorts. Its 1995–2005 against 1975–84 contrast is +0.052 [0.005, 0.113] logits. The truth is flat, and the S020 fit of the same truth gives 0.000 [−0.023, 0.032]. Through the drift's new-adult rule, the bend makes S2's drift read low ([estimates_v01.md](estimates_v01.md) §10). The questions are why it bends, and whether fixing that would make per-country who-changed and drift pass.

## 2. Short answer

- **The bend is consistent with chance in the simulated data.** On the dated cells, seed 0 draws young cohorts that read more rejecting than the truth. The generator is unbiased: over 300 seeds the shift averages zero, and seed 0 is a 1.7–4% draw, depending on the cohort window. The fit's bend matches the data's.
  - Chance and a bias in the fit itself are told apart only by replication: the fitted contrast has been seen on just two other fits, which show no bend. Option B records it for every seed.
- **Nothing in the cells, the prior or K_c causes it** (section 3).
- **Per-country who-changed would still fail with C fixed, but only narrowly.**
  - The bend explains S2's cohort-part shortfall at f = 0.25–0.75.
  - It doesn't explain the rest: S2's share coverage (0.78–0.79 on 23–24 countries, against 0.85), S7's period calibration slope (0.795–0.799 at f = 0–0.75, against 0.8), and S2's period slope. That last one is ill-posed, because the truth barely varies across countries.
  - Since the cold review, S9n's step check passes at every f (section 4).
- **Per-country drift is marginal with C debiased.** S2's coverage is 0.84 at f = 0 and 0.87 at f = 0.25, against 0.85, with an SE of about 0.05. S3's overshoot at f ≥ 0.5 is a separate and real failure.
- **For the pages now: regional figures.** Whether per-country splits can be shown depends on a multi-seed check (option B). Its likely result is a narrow pass or a narrow fail.

## 3. Evidence, by candidate

| Candidate | Test | Result | Verdict |
|---|---|---|---|
| How the dated cells place the youngest cohorts | Recorded cohort minus (year − age), n-weighted, by five-year birth period | −0.41 to −0.45 for every period from 1950 to 1990; −0.29 for 1995–99 (15 cells), −0.50 for 2000 (1 cell). Against S2's truth (about −0.25 logits per decade of birth), the 1995 departure is worth about 0.004 logits. The youngest cell's cohort is 2000.0 (S020: 2000.5) | Not the cause |
| The S2 truth generator on dated cells | The simulated data's departure from the truth, young cohorts against 1975–84 (one-step logit shift, score over information; binomial noise only, since the truth includes the survey shocks), seeds 0–299, no fits | Dated cells, cohorts 1990+: seed 0 +0.046; over seeds mean −0.000, SD 0.021; 1.7% as extreme. Cohorts 1995+: +0.086; SD 0.041; 4.0%. S020 cells: −0.005 (81%) and −0.018 (63%). By birth period, seed 0's dated noise is +0.025 (1990), +0.072 (1995) and +0.18 (2000, one cell, n 440, a high-leverage point). The reviewer also found that within surveys the shift is +0.036 for 1995+, which 30% of seeds match | Unbiased. Seed 0's draw is unusual on some windows and not others: consistent with chance |
| The RW2 prior on C at the sparse young end | C's posterior bend against the data's shift; σ_C | The bend (+0.052; posterior SD about 0.033) matches the data's shift (+0.046 for 1990+, +0.086 raw or +0.036 within survey for 1995+). The posterior SD is comparable to the noise on the matching window (0.036–0.041). σ_C posterior median 0.0006 (S020 fit 0.0002) | The prior neither creates the bend nor hides it |
| K_c (the 26 long series' cohort deviations) | K's 1995–2005 against 1975–84 contrast, averaged over the long series | −0.001 (dated), −0.000 (S020); σ_K 0.0003 in both | Not involved |

Further support: on the S020 fit of the same truth, the drift passes at every f (0.91, 0.95, 0.98, 1.00, 1.00), and replacing its C by the truth changes nothing. S7's dated fit has a contrast of 0.012 [−0.012, 0.049], no bend.

## 4. How much of each failure the bend explains

Two counterfactuals, with everything else unchanged:
- **C = truth:** C replaced by zero, which also removes C's posterior spread and so narrows the intervals;
- **C debiased:** the fit's C draws minus their posterior mean, which keeps the spread.

Coverage is of 90% intervals across countries. Its binomial SE is about 0.05 for 55 countries, and about 0.074 for 23 at a nominal 0.85.

**Per-country drift, S2 dated, H = 20, coverage:**

| C used | f = 0 | f = 0.25 | f = 0.5 | f = 0.75 | f = 1 |
|---|---|---|---|---|---|
| The fit's | 0.782 | 0.782 | 0.782 | 0.564 | 0.727 |
| Truth (0) | 0.818 | 0.836 | 0.891 | 0.909 | 0.927 |
| Debiased | 0.836 | 0.873 | 0.945 | 1.000 | 0.982 |
| Truth, with K = 0 and g = truth (reviewer) | 0.909 | 0.927 | 0.945 | 0.945 | 0.909 |

The debiased mean error is within ±0.013 points at every f. At f = 0 the remaining per-country scatter (RMSE 0.70) comes from g_c: with g at the truth it falls to 0.28. So the drift is marginal at f ≤ 0.25 once the bend is removed, not a clear fail.

**The per-country split, S2 and S7 dated:**

| Failure (estimates_v01 §10) | The fit's C | C debiased | Explained by the bend? |
|---|---|---|---|
| S2 cohort-part coverage, f = 0.25 / 0.5 / 0.75 | 0.836 / 0.836 / 0.818 | 0.873 each | Yes |
| S2 shares, coverage | 0.783 (23 shown) | 0.792 (24 shown) | No |
| S2 period slope, f = 0.25 / 0.5 / 0.75 / 1 | 0.05 / 0.16 / 0.30 / 0.44 | the same | No: the period part doesn't involve C. The truth's spread (SD 0.02–0.08) is below the estimation error (RMSE 0.09). At f = 0.5 the slope is about var(t)/(var(t) + RMSE²) ≈ 0.15, which is what unshrunk noise gives. So country differences in S2's period part are noise |
| S7 period slope, f = 0 to 0.75 | 0.795–0.799 (0.804 at f = 1) | the same | No: the period part doesn't involve C. 0.005 under the bar; the old-settings fit gave 0.84 |
| S9n step, cohort part at f ≥ 0.75 | — | — | Not the bend, and not a blind spot. In a country without K_c, the step's within-country linear part can't be told from g_c and the period, so scoring it as cohort was wrong. With that part moved to the gradient, as S3's drift truth already did, the check passes at every f: at f = 0.75, step MAE 0.0068 against the others' 90th percentile of 0.0093; at f = 1, 0.0041 against 0.0077. The raw form is reported beside it (`check_support.py`, from this revision) |
| S2 pooled drift interval | Misses at every f | Covers | Yes |
| S3 drift (old fit) at f ≥ 0.5 | 0.71–0.80 | not recomputed | No. S3's overshoot of the post-1985 cohorts (model_plan.md §10) is a property of the model. The cohort_frozen_1985 variant isn't a remedy: by the reviewer's check, S3's coverage under it falls to 0.00–0.24 |

**What this says about the check.** Every per-country drift shares one C, so a single seed tests C only once, however many countries there are. On a draw like seed 0, all 55 countries err together, so coverage across countries is not 55 independent trials. The same holds, more weakly, for the split. One seed can't tell coverage of 0.85 from 0.78.

## 5. Options and recommendation

| Option | What it takes | What it would show |
|---|---|---|
| A. Regional figures on the pages, now | Nothing new. `who_changed` has region rows; drift stays at the equal-country mean | The status quo of 0.1 |
| B. More seeds, judged together | Unity: S2, S7 and S9n at production settings, seeds 1–9 (27 fits, 20–26 minutes each, all in parallel, so under an hour of wall time if they start together). S1 and S3 at production settings, seeds 0–9 (20 more), would also remove §10's settings mismatch; recommended | Whether S2's shares and S7's slope fall short by chance; and the C contrast per seed, which tests bias against chance directly |
| C. A cohort deviation (K_c) for every country | A change to the production model, a refit and the synthetic battery | No longer needed for S9n (section 4). Out of scope |
| D. New adults at the youngest observed cohort | Code only, in `ivs/drift.py` and in `truth_drift` alongside it | Little. Real C is flat at 1995–2005 (0.094, 0.090, 0.087). It would also change the base profile for ages 18–22, whose birth years 2001–2005 are in the data, and "youngest observed" would need defining. Not recommended now |

**Recommendation.**
1. **Use A for the pages now.**
2. **If Allen wants per-country splits on the pages, run B with ten seeds.** The criteria must be fixed before the fits run, and these are his calls:
   - **Coverage:** at least 85% at every f, with a seed-clustered SE (each seed's coverage, then their SD over √10). Pooling over country-seeds as independent would be wrong, because countries share C.
   - **When the SE is wide:** pass if the point estimate meets the bar, and report the SE.
   - **The calibration slope:** held to the bar only where the truth's SD across countries is at least the fit's RMSE. This rule was adopted after seeing results, and is labelled so. Where it exempts a check (S2's period part), the pages say that between-country differences in the period part aren't resolved.
   - **Scope:** S9n judged on the identified truth. All of S2, S7 and S9n must pass, along with S1, if it is run. If one scenario fails, per-country splits stay off.
   - **Bias:** the per-seed C contrast. A mean across seeds within two SE of zero is read as chance. If it isn't, the dated cells' young end goes back to diagnosis.
3. **What B won't change:** S3's overshoot, which keeps per-country drift at f ≥ 0.5 off. Per-country drift at f ≤ 0.25 could pass, but its time horizon is the decades over which the young-cohort terms matter most, so it should stay pooled in any case.
4. **Not D, and not C.**

## 6. Cold review and triage (2026-12-13)

A cold review (agent, no prior context) read this doc's first version and the code, reran the evidence, and ran its own scratch checks. It made 8 findings, all accepted.

| # | Finding | Decision and change |
|---|---|---|
| 1 | The S9n high-f failure is an artifact: `truth_split` scored the step's within-country linear part as cohort, while `truth_drift` treats S3's linear part as gradient. Treated the same way, S9n passes at every f | Accepted. `check_support.py` now scores S9's step in identified form (`step_slope`; period gains f·s and cohort loses it), with the raw form reported beside it. Reran: the step check passes; the decision is unchanged, because who-changed still fails on S2 and S7. Section 4's S9n row, option C and option B's scope rewritten. estimates_v01 §10 updated |
| 2 | C = truth isn't an upper bound: it removes C's spread. The drift table left out f = 0.25 and 0.75 | Accepted. The debiased-C counterfactual added, and the table covers all five f. The drift is restated as marginal at f ≤ 0.25 |
| 3 | The chance evidence depends on the window: 1995+ gives 4%, within-survey 30%. The posterior SD is comparable to the noise on the matching window, not wider. Bias against chance is untested on the fitted contrast | Accepted. "Consistent with chance", not "the cause". The 1995+ window added to the script. Option B records the per-seed C contrast, with a test |
| 4 | Section 4 understated: the bend does explain S2's cohort-part shortfall; S7's slope fails at f = 0–0.75 | Accepted, rows corrected |
| 5 | Option B's SE assumed independence across countries; five seeds is few | Accepted. Seed-clustered SE, ten seeds, and a fuller rule set before the fits |
| 6 | Exempting the slope is a change made after seeing results, and it exempts exactly the between-country differences pages would show | Accepted. Labelled as such, with the caveat for the pages |
| 7 | Option D has side effects (ages 18–22 at the base year, a definition of "youngest", `truth_drift` must follow) for little gain | Accepted. D is not recommended now |
| 8 | Cite the S020 fit's drift as support; the SE for 23 countries depends on p; the script's docstring said "and survey shocks" | Accepted, all three fixed |
