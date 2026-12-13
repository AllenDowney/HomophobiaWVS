# Estimates dataset, version 0.1: plan

Task 96, step 1. Written 2026-12-13 by Claude (blue), from the plan in PublicDataToolkit (`planning/acceptance_report.md`: "Decisions", "Step 0", "Output 1", and the second review's triage).

**Status (2026-12-13): reviewed cold; triaged (section 9); both judgment calls decided (end of section 9); the body below is the reviewed draft, not yet revised. Nothing is built.** The next step is to revise sections 1–7 as section 9 says, then build. Where section 9 and the body disagree, section 9 wins.

**What it is.** A versioned table of estimates for the 55 countries, built from the fits that already exist, for other people to take in. The imagined users are the Williams Institute's Global Acceptance Index and Our World in Data. It is measurement, not a report: no ranks, no tiers, no headline country comparisons.

**Where it goes.** `estimates/` in this repo, laid out like a PDT data repo: CSVs, a codebook, a README with methods, terms and citations, and a version. Version 0.1 is built only from existing fits, plus the support checks in section 5, which reuse existing synthetic fits. Nothing new is fitted unless a check fails and a judgment call says to refit.

## 1. Files

```
estimates/
  README.md           what it is, methods, limits, terms, citations, how to rebuild
  VERSION             0.1.0
  CHANGELOG.md
  LICENSE             CC BY 4.0, with the IVS notice
  codebook.yaml       every column of every table: type, unit, range, definition, source fit
  data/
    trend.csv           country x year: the trend, its band, its local slope
    countries.csv       country: span-wide summaries, the generation gap, flags and caveats
    age_latest.csv      country x age band: the latest survey's shares (cells of 30+ respondents only)
    who_changed.csv     the split of change into replacement and within-cohort, over f
    drift.csv           replacement-only drift: country (or pooled) x f x horizon
    offsets.csv         the program and mode offsets
    survey_flags.csv    one row per flagged survey, model-derived and documented, kept apart by a column
    owid_years.csv      our numbers at OWID's years, beside OWID's published values
    gai_comparison.csv  our level against the Global Acceptance Index, or a stub
scripts/build_estimates.py     builds all of it from data/models and data/ (local; aggregates only)
scripts/check_estimates.py     the checks in section 6
```

Built by one script from gitignored fits. The estimates are aggregates and are committed, as the review figures are.

## 2. Conventions

- **Countries.** ISO 3166 alpha-3 code (`iso3`), from WPP 2024's `ISO3_code` joined on the ISO numeric code (S003 = WPP LocID, which matches all 55), plus OWID's entity name (`owid_entity`, from `planning/owid_entities.csv`) and our display name (`country`). Taiwan is `TWN`, as in WPP and OWID.
- **Years.** The trend is by calendar year of fieldwork: each survey sits at its S020 year, and the curve is on a yearly grid. OWID's convention for this indicator is different: each survey gets the last year of its wave (1984, 1993, 1998, 2004, 2010, 2014, 2022), and a WVS and an EVS survey in the same wave are pooled (`planning/owid_reproduction.md`). Rather than shift our years, `owid_years.csv` gives our numbers at OWID's (entity, year) cells (section 3.8), so a user who wants OWID's grid has it.
- **Span.** Trend rows run from each country's first to last survey year. No extrapolation before or after.
- **Scale.** Percent accepting: the share answering 5–10 on the 1–10 scale, among those who answered (DK and refusals left out). Model quantities on the logit scale are on the logit of the 1–4 share, as in the fits, and say so.
- **Intervals.** 90% posterior intervals, model-based, without clustering (the files have no PSUs). Column suffixes are `_lo` and `_hi`, with `_med` for the median.
- **Small cells.** No published cell rests on fewer than 30 respondents. That affects only `age_latest.csv`: 33 of the 1,896 survey × age-band cells have fewer, and those rows are omitted, with a count in the README.
- **Terms.** CC BY 4.0 for our estimates. The README and LICENSE carry the notice that the underlying survey data are under the IVS Conditions of Use and must be obtained from the publishers, with both trend-file citations as pdt-wvs and pdt-evs record them. A citation of each publication goes to the EVS and WVS repositories (CLAUDE.md). The UN WPP 2024 population data (CC BY 3.0 IGO) are cited where they're used: the drift.

## 3. Tables and where each comes from

### 3.1 `trend.csv`: one row per country × year

| Column | Definition | Source |
|---|---|---|
| `iso3`, `owid_entity`, `country`, `year` | keys | |
| `accept_med`, `accept_lo`, `accept_hi` | percent accepting at the program-neutral level: η = α + T(year) + h·0, that is midway between WVS and EVS | per-country time fits, `time_<Country>.nc` (the fits behind post 1) |
| `slope_med`, `slope_lo`, `slope_hi` | the curve's local change, points per decade: 10 × (A(year+1) − A(year−1)) / 2, one-sided at the ends | the same draws |
| `nearest_survey_years` | years to the nearest survey of the country | cells |
| `surveys_in_year` | number of surveys fielded that year | cells |

**Program-neutral level.** Post 1 draws each curve at the country's own program level (midway where both surveyed it). For a dataset that pools countries, the level should not depend on which program happened to survey a country, so every curve is at the midpoint (`evs = 0.5` in `time.py`'s coding). For countries surveyed by one program only, this moves the curve by about h/2 (h has prior N(0.35, 0.15) and posterior near it), so their level carries the offset's uncertainty. The offsets are in `offsets.csv`, so a user can move a curve to either program's level. The README gives the formula.

**Mode.** No mode adjustment: Allen's decision of 2026-12-13 for post 1 (option c, `mode_note.md`) applies here too. The curves are acceptance as surveyed. The mode offset is published in `offsets.csv` with the evidence, and `countries.csv` marks countries whose latest survey was self-administered.

### 3.2 `countries.csv`: one row per country

| Column | Definition | Source |
|---|---|---|
| keys, `first_year`, `last_year`, `surveys`, `surveys_wvs`, `surveys_evs` | | cells |
| `change_per_decade_med/_lo/_hi` | (A(last) − A(first)) × 10 / span, program-neutral | per-country time fits (as `time_summary.py`, at the neutral level) |
| `change_direction` | `rise` if the 90% interval of the total change is above 0, `fall` if below, else `unclear` | the same |
| `gap_young_old_med/_lo/_hi` | the generation gap in the latest survey: percent accepting at 18–29 minus 70+, Wilson 90% on the Kish n | `cells_binary.parquet` (as post 1's age figure); the latest survey, the larger if two share the year |
| `gap_survey` | the survey id it comes from | |
| `age_gradient_med/_lo/_hi` | the model's age gradient g_c: logits of the 1–4 share per decade of age, over all surveys | production APC fit on interview dates, `APC_real_t4000_ss0_dated` |
| `who_changed_level` | `country` if section 5 supports per-country splits, else `pooled` | section 5 |
| `latest_selfadm` | 1 if the latest survey was self-administered (20%+ web or mail) | cells |
| `sharp_turn` | caveat: 1 where the country's data show a sharp turn, so the band is too narrow there (section 3.9) | per-country time fits |
| `late_dip` | 1 where the curve's end rests on a single survey that dips (Slovakia, Chile, Peru, Bulgaria) | `late_dips.json` |
| `documented_flags`, `model_flags` | counts of rows in `survey_flags.csv` | |
| `notes` | short, fixed text where needed (Albania's program switch, for example) | |

### 3.3 `age_latest.csv`

One row per country × age band (18–29, 30–39, 40–49, 50–59, 60–69, 70+) for the latest survey: percent accepting with the Wilson 90% interval on the Kish n, and the raw count. Bands with fewer than 30 respondents are omitted.

### 3.4 `who_changed.csv`

The split of each country's change over its span into a period part ("everyone changing") and a cohort part ("generations replacing each other"), by the aging fraction f of the age gap (`ivs/models/sweep.py`).

| Column | Definition |
|---|---|
| `scope` | `pooled` (equal-country average over the 55) or an `iso3` |
| `f` | 0, 0.25, 0.5, 0.75, 1 |
| `period_per_decade_*`, `cohort_per_decade_*` | logits of the 1–4 share per decade (negative = toward acceptance) |
| `cohort_share_*` | cohort / (period + cohort); only where the 90% interval of the total change excludes 0 |
| `interval` | `model` or `clustered` (the pooled row also carries the Bayesian bootstrap over countries, as the posts do) |

**Source.** The production APC fit on interview dates. The pooled row reproduces the posts' sweep: 50.8% at f = 0. Per-country rows appear only if the section 5 check supports them. Otherwise the table has the pooled rows and a `who_changed_level` of `pooled` in `countries.csv`.

**Not by region in 0.1.** A regional split needs a regional fit or a regional average of per-country splits. If per-country splits aren't supported, their regional averages aren't either. A regional fit is left for 0.2.

**The headline framing.** f ≈ 0 is the headline, with the sweep as the sensitivity, as in the posts (model_plan.md §11.4). The README also states the descriptive accounting: 56–61% of past change happened within cohorts.

### 3.5 `drift.csv`: replacement-only drift

A counterfactual, not a forecast: how much acceptance would change over the next 10, 20 and 30 years if each cohort's views stayed where they are and the population aged.

**Method,** per posterior draw of the production APC fit:
1. **Base year.** t0 = the country's latest survey year. The age profile at t0 by single year of age, 18–89:
   η(a, t0) = α_c + P_c(t0) + g_c z(a) + A_curv(a) + C(t0 − a) + K_c(t0 − a), at the program-neutral level, with no mode term and no shock.
2. **Split the gradient by f.** The fraction f of g_c is aging, so it moves with age. The rest is cohort, so it moves with the cohort. A_curv, the identified age curvature, is treated as aging; C and K, the identified cohort curvature, as cohort.
3. **The future.** In year t0 + H, a person aged a belongs to cohort b = t0 + H − a. Their logit is
   α_c + P_c(t0) + f g_c z(a) + A_curv(a) + (1 − f) g_c z(t0 − b) + C(b) + K_c(b).
   The period level is held at P_c(t0).
4. **New adults.** Cohorts not yet adult at t0 (b > t0 − 18) take the youngest observed cohort's cohort terms: no further generational change. This is the most conservative choice, and the main judgment in the counterfactual.
5. **Weights.** The share accepting in each year is the average over ages, weighted by the WPP 2024 population by age (medium variant after 2023). The 5-year groups are split evenly by year of age, 18–19 is two-fifths of 15–19, and 85+ is pooled.
6. **Drift.** D(H) = A(t0 + H) − A(t0), in points, for H = 10, 20 and 30, and f = 0, 0.25, 0.5, 0.75 and 1.

Columns: `scope` (`pooled` or `iso3`), `base_year`, `f`, `horizon`, `drift_med/_lo/_hi` in points, and `level` (`country` or `pooled`).

**The headline is f = 0.** At f = 1 the drift is only the effect of the changing age mix at fixed age profiles, which is slightly toward rejection as populations age. The curve over f is published for every row.

**What it leaves out, stated in the README beside every use:**
- change within cohorts, which was 56–61% of past change in the descriptive accounting;
- any period change, and any new generational change after t0;
- migration and differential mortality by attitude.

So it is a lower-bound-style counterfactual for continued change, not a prediction.

**Per country only where supported** (section 5). Otherwise the drift is given as the pooled equal-country average.

### 3.6 `offsets.csv`

One row per estimate. All are in logits of the 1–4 share, positive meaning reads less accepting:

| `offset` | `scope` | `method` | Source |
|---|---|---|---|
| program, EVS − WVS | pooled | production APC fit: 0.21 [0.06, 0.34] | model_results.md |
| program | pooled | close overlaps, random effects: 0.50 [0.35, 0.65], τ 0.40 | model_results.md |
| program | pooled | hierarchical time fit: h 0.20, σ_h 0.30 | `time_hier.nc` |
| program | per country | per-country time fit posterior (prior N(0.35, 0.15)), and the hierarchical h + u_c where both programs surveyed the country | `time_<Country>.nc`, `time_hier.nc` |
| mode, self-administered | pooled | EVS 2017 parallel samples: −0.10 (SE 0.07) fixed effect, −0.07 (SE 0.10) random effects, raw −0.13 | `mode_within.json` |
| mode | pooled | hierarchical time fit: −0.37 [−0.59, −0.15], with the caveat that it mostly reflects the curve lagging recent change | `time_hier.nc`, `mode_f2f.json` |

A `note` column carries each estimate's caveat.

### 3.7 `survey_flags.csv`

One row per flag. `flag_kind` is `documented` or `model`, never mixed.

- **Documented,** each with `source` (an issue number in `planning/issues.md`, a pdt-wvs or pdt-evs commit or note, or the publisher's documentation):
  - Sweden WVS 1996, reversed coding, corrected here (issue 1; reported to the WVS on 2026-12-09);
  - Hungary EVS 1999, the whole battery reads less accepting (issue 6, pdt-evs 6e57dc1);
  - the date conflicts noted in pdt-wvs and pdt-evs (Chile 2012, Czechia 1991, France 1990, Great Britain 1990, and others recorded for the 55);
  - the excluded odd-scale surveys (issue 4): India 2001 and 2006 (a different wording and a five-point scale; pdt-wvs ca40234) and the others in `ODD_SCALE`.
  
  Each row also says whether the survey is used.
- **Model:** surveys whose median shock |ε| exceeds 2 × σ_surv (0.46) in the per-country fit or the hierarchical fit. Columns: `eps_country_med/_lo/_hi`, `eps_hier_med/_lo/_hi` and the threshold. A model flag says the survey reads off its country's curve, not that it is wrong.

### 3.8 `owid_years.csv`

One row per (OWID entity, OWID year) where OWID publishes this indicator for one of the 55 countries (`data/owid_never_just_agg_homosexuality.csv`). It has:
- OWID's value (the share answering 1–4, as OWID publishes it), and its complement;
- the surveys OWID pools into the cell, with their fieldwork years;
- our raw weighted share from the same surveys (from `data/owid_comparison.csv`);
- our trend at the fieldwork year, program-neutral (the Kish-weighted mean over the pooled surveys' years).

The value of this table to OWID is seeing where we differ, and why: Sweden 1996's reversal, the program offset, and the smoothing.

### 3.9 The sharp-turn caveat

The synthetic check behind post 1 (a sharp turn, 10 surveys) found 71% coverage near the turn. A country's flag is set from its own curve:
- the largest change of slope, as the median over draws of the slope over the next 8 years minus the slope over the previous 8, at any year with 8 years on each side;
- the flag is set where that exceeds half the same statistic for the synthetic truth's turn.

The threshold is set from the synthetic check, not by looking at the countries. The late dips are a separate flag, `late_dip`. Countries with a span too short for 8-year windows get `NA`.

### 3.10 `gai_comparison.csv`

Our level against the Global Acceptance Index's score for each country and year where both exist, with the index's year and edition. The index's scores are latent and aren't on our scale, so the table gives both values and their rank correlation, not a difference. **If the scores can't be obtained under recorded terms,** the table is a header-only stub, and the README says what was tried and why it stopped. A first search found the 2021 report's eScholarship record listing its data as "not available: licensing restrictions". The build step reads the reports' appendices and their terms before deciding. No scores are copied unless the terms allow it.

## 4. What it does not include

- No ranks or tiers, and no single-number country scores beyond the trend itself.
- No extrapolation beyond each country's span.
- No per-country cohort claims beyond what section 5 supports: S9 showed that a cohort feature confined to a few countries doesn't show in the global cohort curve.
- No mode correction (3.1).
- Nothing on the 61 countries outside the 55.

## 5. Support for per-country splits and drift

The "S9-type checks". These reuse the existing synthetic fits. The truths are regenerated from their seeds by `ivs/models/synthetic.py`, which is deterministic.

1. **Per-country split recovery.** In S1 (f = 1), S2 (f = 0) and S7 (f = 0.5), compute each country's period and cohort rates at the true f, and compare them with the truth country by country (the per-country part of `truth_sweep`).
   - Criteria: coverage of the 90% intervals at least 80% across countries, and an RMSE below 0.1 logits per decade.
   - S9 (a cohort step in 5 countries): report the error in the 5 step countries against the other 50. The criterion is that the step countries' errors are within the range of the others'. A step the per-country split can't see would show up as larger errors there.
2. **Per-country age gradient.** In S1, S2 and S7, the identified gradient g_c against the truth: coverage at least 80%, RMSE below 0.05. This is what the per-country drift mostly rests on.
3. **Drift recovery.** On S2, where the truth is pure cohort with known g_c, compute the drift at f = 0 from the truth and from the fit, per country, against the same criteria in points: coverage at least 80%, RMSE below 1 point at H = 20.

**What happens next:**
- If 1 passes, `who_changed.csv` gets per-country rows (shares only where the total change is clear).
- If 2 and 3 pass, `drift.csv` gets per-country rows.
- If one fails, that table is pooled-only in 0.1. The failure is reported, and it's a judgment call for Allen whether to fit something new for 0.2.

**Caveat.** These checks are for a correct model. They can't test f, which no check can, and they don't cover misspecification beyond S9's step.

## 6. Checks before release (`scripts/check_estimates.py`)

1. **Fits.** Every fit used passes the bar (R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5%), read from its diag file.
2. **Agreement with what's published.** At the program level post 1 uses, the trend reproduces post 1's numbers: 46 of 55, median 10.1 per decade, the US 26% to 68%, Japan 20% to 79%. The pooled `who_changed` row reproduces 50.8% at f = 0. The program-neutral numbers are then reported beside them.
3. **Keys.** 55 countries; `iso3` unique and valid; every `owid_entity` in OWID's entity list; years within each span; no duplicate keys.
4. **Values.** Percentages in [0, 100]; `lo ≤ med ≤ hi`; no missing values except documented `NA`s.
5. **Small cells.** No row of `age_latest.csv` with fewer than 30 respondents.
6. **Drift sanity.** D(0) = 0. At f = 1, the drift equals the pure age-composition effect, computed independently. At f = 0, the drift is nonnegative wherever the age gradient is positive.
7. **Flags.** Each documented flag has a source. No survey is both `documented` and `model` in the same row. Sweden 1996 (corrected) has no model flag, and Hungary 1999 has one.
8. **Codebook.** Every column of every CSV has an entry, and every entry a column. Types and ranges match.
9. **Rebuild.** Running the build twice gives identical files.

## 7. Judgment calls I expect to need

- **The new-adult rule for drift** (3.5, step 4). Holding new cohorts at the youngest observed cohort is conservative. The alternative continues the cohort trend, which would be a forecast of generational change. I propose the conservative rule, and to decide it myself unless the review objects.
- **A failed support check** (section 5): whether 0.1 ships pooled-only, or waits for a fit. I propose shipping pooled-only and asking only if a check fails.
- **The GAI** (3.10): if the scores' terms are unclear rather than prohibitive, the terms rule says proceed with a dated basis. But copying another institute's index is outward-facing, so I'd ask main before including any scores.

## 8. Order

1. Cold review of this plan, then triage.
2. Section 5 checks, then section 3's tables, then section 6's checks.
3. The README, codebook and LICENSE.
4. Report to main with the check results and anything that failed.

## 9. Cold review and triage (2026-12-13)

A cold review (agent, Opus) read this plan against the requirements and the code. It ran read-only checks: it regenerated S9's truth, ran `git check-ignore`, and computed the synthetic turn statistic. It made 16 findings. All are accepted, except as noted. The body above still needs revising to match.

| # | Finding | Decision and revision |
|---|---|---|
| 1 | The small-cell rule leaks: `gap_young_old` = 18–29 minus 70+ reveals the suppressed 70+ cells (China, Nigeria, Turkey WVS 2018: 27, 15, 12). The count of 33 is for all surveys, not the latest (3 of 348 cells) | Accepted. Gap set to NA where either band has fewer than 30, with a note. Recount. A §6 check that nothing is computed from a suppressed cell. Gap interval by Newcombe's hybrid score method |
| 2 | `estimates/data/` matches the unanchored `data/` pattern in .gitignore, so it would never be committed | Accepted. Name the folder `estimates/tables/`, and add a check that every built file is tracked |
| 3 | The drift's η omits B_curv,c (per-country age curvature). A_curv and B_curv are step functions by band. P_c means T + D_c. The APC codes evs 0/1, so neutral is (h + u_c)·0.5. Ages 18–89 extrapolate g past the 70+ band | Accepted. Include B_curv as aging. Interpolate the curvatures between band mean ages. State the rest |
| 4 | Check 6.6 is wrong. At f = 1 the drift isn't pure age composition, because C, K and the new-adult rule still move. The f = 0 sign holds only for the linear part | Accepted. Check the f = 1 drift against an independent computation that keeps C, K and the rule. Assert signs only for a linear-only version (curvatures zeroed). Report the full drift's sign, without asserting it |
| 5 | The drift leans on the young-cohort terms that S3 overstates and that flip sign under the DK bound. The §5.3 check uses only S2, which has no curvature | Accepted. Add sensitivities: cohort terms after 1985 frozen at 1985, and a DK-bound version. Run §5.3 on S2, S3 and S7. Wording: "no further generational change", not "most conservative" |
| 6 | "Lower-bound-style" is wrong; WPP is itself a forecast; publishing levels invites plotting a projection; some base years are old (Ireland 2008); the base level differs from the trend's last value; WPP has single-year files; one f for all | Accepted. Publish only the change (`replacement_only_change_pts`), with `base_year`, `end_year` and `base_level`. The pooled row only for base years 2017 and later. Use the WPP single-year file (a new download, recorded with its hash). State that f is common to all countries |
| 7 | "By region" is missing, though the requirement names it | Accepted. Check regional averages of per-country splits on the same synthetic fits, and publish regional rows if they pass, with the region scheme recorded |
| 8 | The §5 checks are weak: one seed; 80% too lenient; old τ_dev prior and S020 cells; truths with no curvature; S9's step countries are 4 of 5 long series (with K_c); S9's truth leaves out the step; shares untested where totals are small; RMSE can hide shrinkage | Accepted. Require 85% coverage with the binomial SE reported. Add a calibration slope in [0.8, 1.2]. Test at all five f, plus shares. Compute S9's truth with the step. Step countries' MAE ≤ the others' 90th percentile. Publish a share only where the total's interval excludes 0 and its CV ≤ 0.25. State the settings mismatch. Refits at production settings, and an S9 variant in non-long-series countries, need new Unity jobs: a judgment call for the new coordinator |
| 9 | For the 23 single-program countries the neutral level uses h's prior (SD 0.15), which understates between-country spread (σ_h 0.30). It shifts WVS-only countries toward rejection and EVS-only ones toward acceptance, so Japan reads about 76% against post 1's 79% | Accepted. Neutral stays primary. For single-program countries, draw h from N(0.35, √(0.15² + 0.30²)). Also publish `accept_surveyed_*` and `program_level`. In offsets, label their h "prior, not estimated" |
| 10 | owid_years mixes several differences: DK (OWID counts DK in the denominator), the Sweden correction, smoothing and the offset. OWID's year convention is met only by a side table | Accepted. Add columns that separate the four. State the DK convention and its sensitivity. Add an OWID-ready file (entity, wave-end year, value). Using calendar years for the main table is a change to a stated requirement, so it needs sign-off |
| 11 | The sharp-turn rule is ill-posed. It compares a shrunk fitted median with a truth statistic. It can't see the ends. "Half" is arbitrary. It works better per year | Accepted. Calibrate on the fitted `time_Synthetic10.nc`, and require that it flags the synthetic series. Use absolute values in logits. Use one-sided windows near the ends. Fix the factor now and report counts at 0.25 and 0.75. Flag per country-year (`near_turn`) |
| 12 | The model-flag rule isn't well-defined: per-country σ_surv differ, "either fit" is arbitrary, and the 0.46 list was already seen | Accepted. Flags come only from the hierarchical fit, per draw: P(|ε| > 2σ_surv) ≥ 0.9. Per-country ε is published as columns, without a flag. Self-administered mode becomes a documented flag. The Hungary and Sweden assertions are sanity checks, not targets |
| 13 | Units and signs mix logits of the 1–4 share with percent accepting. The two totals differ. "Pooled" could be read as a world figure | Accepted. Logit quantities go on the accepting side (positive = more accepting), with `unit` in the codebook. State that the totals differ. Rename the scope `equal_country_mean_55`, and note the population-weighted value |
| 14 | GAI: better not to copy its scores | Accepted, and it settles the terms question. The 2021 report's Table A.2 gives 2017–2020 averages for 175 countries (0–10). The report has no licence, and the site says "All content copyright © The Williams Institute". We publish our trend averaged over 2017–2020 at GAI's country keys, with the source table cited, and copy no GAI values. The rank correlation is computed locally and stated in the README. Annual GAI values are only in plots |
| 15 | Not in PDT layout; no provenance; no version policy; LICENSE should be plain | Accepted. Use dataset.yaml and sources.yaml (IVS, WPP with its SHA, OWID, GAI) with per-column records, as far as STANDARD.md applies, and say which parts don't. Add a provenance manifest (fit files and hashes, pdt commits, DOIs, git commit). Version policy: patch, minor, major. Plain CC BY 4.0 LICENSE, with the IVS and WPP notices in NOTICE. Suffixes `_lo90`/`_hi90` |
| 16 | The README omits the plan's risk statements | Accepted. Add them: one item, not a safety assessment; fear and refusal in repressive countries; the 55 aren't a global sample; "justifiable" isn't support for rights. Sort every file by iso3. No "fastest" lists |

**For the new coordinator: judgment calls.**
1. Calendar years in the main table, with OWID's wave-end years in a side file (finding 10).
2. Whether to run new synthetic fits at production settings (finding 8): S2, S7 and an S9 variant in non-long-series countries, three Unity jobs of about 20 minutes each. Without them, per-country who-changed and drift rest on fits with the old prior.

The rest of the triage can be implemented without asking.

**Decided (Allen, 2026-12-13):**
1. Calendar years of fieldwork in the main table, with an OWID-ready side file on OWID's wave-end years (entity, wave-end year, value). This changes acceptance_report.md's "years follow OWID's convention".
2. Run the new synthetic fits at production settings: S2, S7, and an S9 variant with its step in countries that aren't long series. The section 5 checks use these fits.
