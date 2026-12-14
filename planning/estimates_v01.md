# Estimates dataset, version 0.1: plan

Task 96, step 1. Written 2026-12-13 by Claude (blue), from the plan in PublicDataToolkit (`planning/acceptance_report.md`: "Decisions", "Step 0", "Output 1", and the second review's triage).

**Status (2026-12-13): revised to match section 9 and Allen's decisions (green, 2026-12-13); being built.** Section 9 stays as the record of the review and the decisions. Section 10 (purple) will hold the support-check results. The build is `scripts/build_estimates.py`, the checks `scripts/check_estimates.py`.

**What it is.** A versioned table of estimates for the 55 countries, built from the fits that already exist, for other people to take in. The imagined users are the Williams Institute's Global Acceptance Index and Our World in Data. It is measurement, not a report: no ranks, no tiers, no headline country comparisons, and no "fastest" lists.

**Where it goes.** `estimates/` in this repo, laid out as far as PDT's STANDARD.md applies to a derived dataset (section 1). Version 0.1 is built from existing fits, plus the section 5 support checks, which use new synthetic fits at production settings (Allen, 2026-12-13). The who-changed and drift tables come from purple's module, `ivs/drift.py`.

## 1. Files

```
estimates/
  README.md           what it is, methods, limits and risks, terms, citations, how to rebuild
  VERSION             0.1.0
  CHANGELOG.md
  LICENSE             plain CC BY 4.0
  NOTICE              the IVS and WPP notices, and the citations
  codebook.yaml       every column of every table: type, unit, range, definition, source
  dataset.yaml        the dataset, its terms and its release (STANDARD.md §2.1, as far as it applies)
  sources.yaml        every input: the IVS files, WPP, OWID, the GAI report, the fits (§2.2)
  provenance.json     fit files and their SHA-256, input hashes, pdt commits, DOIs, the git commit
  tables/
    trend.csv           country x year: the trend (program-neutral and as surveyed), its band, its local slope
    countries.csv       country: span-wide summaries, the generation gap, flags and caveats
    age_latest.csv      country x age band: the latest survey's shares (cells of 30+ respondents only)
    who_changed.csv     the split of change into replacement and within-cohort, over f (purple)
    drift.csv           replacement-only change: scope x variant x f x horizon (purple)
    offsets.csv         the program and mode offsets
    survey_flags.csv    one row per flag, documented and model-derived kept apart by a column
    owid_years.csv      our numbers at OWID's (entity, wave-end year) cells, beside OWID's, with the differences separated
    owid_ready.csv      the same cells in OWID's shape: entity, year, value
    gai_comparison.csv  our trend averaged over 2017–2020, at the GAI's period; no GAI values
scripts/build_estimates.py     builds all of it from data/models and data/ (local; aggregates only)
scripts/check_estimates.py     the checks in section 6
ivs/drift.py                   who-changed and drift, and the support checks (purple)
```

The tables go in `estimates/tables/`, not `estimates/data/`: the unanchored `data/` pattern in .gitignore would swallow it (finding 2). The estimates are aggregates and are committed, as the review figures are.

**STANDARD.md, as far as it applies** (finding 15). STANDARD.md describes repos of a publisher's metadata. This is a derived dataset, so `dataset.yaml` (name, description, terms, the release and its tables with their keys) and `sources.yaml` (each input, with its hash where it is a file) apply, and the README follows §2.3's order where the sections exist. These parts don't apply, and the README says so: `metadata/` and variable records (the codebook takes their place), `download.py`, the common-format parquet, `pdt check`, and the data release, since the tables are small and committed.

**Versions.** Patch: a fix that changes no published value beyond rounding, or documentation. Minor: new rows, columns or tables, or values that move because a fit or input was updated. Major: a change of definition, scale or key. Each version has a CHANGELOG entry.

## 2. Conventions

- **Countries.** ISO 3166 alpha-3 code (`iso3`), from WPP 2024's `ISO3_code` joined on the ISO numeric code (S003 = WPP LocID, which matches all 55), plus OWID's entity name (`owid_entity`, from `planning/owid_entities.csv`) and our display name (`country`). Taiwan is `TWN`, as in WPP and OWID. Every file is sorted by `iso3`, then its other keys.
- **Years** (Allen, 2026-12-13). The main tables are by calendar year of fieldwork: each survey sits at its S020 year, and the curve is on a yearly grid. OWID's convention for this indicator is different: each survey gets the last year of its wave (1984, 1993, 1998, 2004, 2010, 2014, 2022), and a WVS and an EVS survey in the same wave are pooled (`planning/owid_reproduction.md`). `owid_years.csv` and `owid_ready.csv` give our numbers on OWID's grid (section 3.8). This changes acceptance_report.md's "years follow OWID's convention".
- **Span.** Trend rows run from each country's first to last survey year. No extrapolation before or after.
- **Scale.** Percent accepting: the share answering 5–10 on the 1–10 scale, among those who answered (DK and refusals left out). OWID keeps DK and no answer in the denominator; section 3.8 separates that difference.
- **Logits** (finding 13). Every quantity in logits is on the accepting side: the log-odds of answering 5–10, positive meaning more accepting. The fits are on the 1–4 side, so their signs are flipped here. The codebook gives each column's `unit`. Logit totals and percentage-point totals differ, and the README says so where both appear.
- **Pooled means** (finding 13). An average over countries is named for what it is: `equal_country_mean_55`, each country weighted equally, not a world figure. The population-weighted value is stated beside it where it's given.
- **Intervals.** 90% posterior intervals, model-based, without clustering (the files have no PSUs). Column suffixes are `_med`, `_lo90` and `_hi90` (finding 15).
- **Small cells** (finding 1). No published number rests on, or can be computed from, a cell of fewer than 30 respondents. In `age_latest.csv` such bands are omitted; `gap_young_old` is NA where either band is under 30, with a note. The build reports how many latest-survey cells that removes (3 of 348 in the review's count), and a check confirms that nothing published uses a suppressed cell.
- **Terms.** CC BY 4.0 for our estimates, in a plain LICENSE. NOTICE carries the notice that the underlying survey data are under the IVS Conditions of Use and must be obtained from the publishers, with both trend-file citations as pdt-wvs and pdt-evs record them, and the WPP 2024 notice (CC BY 3.0 IGO), used for the drift. A citation of each publication goes to the EVS and WVS repositories (CLAUDE.md).

## 3. Tables and where each comes from

### 3.1 `trend.csv`: one row per country × year

| Column | Definition | Source |
|---|---|---|
| `iso3`, `owid_entity`, `country`, `year` | keys | |
| `accept_med`, `accept_lo90`, `accept_hi90` | percent accepting at the program-neutral level, midway between WVS and EVS | per-country time fits, `time_<Country>.nc` (the fits behind post 1) |
| `accept_surveyed_med/_lo90/_hi90` | percent accepting at the country's own program level, as post 1 draws it | the same |
| `program_level` | `WVS`, `EVS` or `both`: the level `accept_surveyed` is drawn at | cells |
| `slope_med/_lo90/_hi90` | the neutral curve's local change, points per decade: 10 × (A(year+1) − A(year−1)) / 2, one-sided at the ends | the same draws |
| `nearest_survey_years` | years to the nearest survey of the country | cells |
| `surveys_in_year` | number of surveys fielded that year | cells |
| `near_turn` | 1 where the curve turns sharply near this year, so the band is too narrow there (section 3.9) | the same fits, calibrated on `time_Synthetic10.nc` |

**Program-neutral level** (finding 9). The time model's curve is α + T + h·(evs − ½). The neutral curve is α + T. For a country both programs surveyed, that is identified from its own overlaps. For the 23 countries one program surveyed, the curve at their own program's level is what the data pin down, and the neutral curve is that level shifted by h/2. Their posterior h is close to its prior N(0.35, 0.15), which understates how much the offset varies between countries (σ_h 0.30 in the hierarchical fit). So for them the shift uses h drawn from N(0.35, √(0.15² + 0.30²)), seeded by the country's ISO numeric code. Neutral stays the primary column; `accept_surveyed` is post 1's curve. `offsets.csv` labels these countries' h "prior, not estimated". The README gives the formula.

**Mode.** No mode adjustment: Allen's decision of 2026-12-13 for post 1 (option c, `mode_note.md`) applies here too. The curves are acceptance as surveyed. The mode offset is published in `offsets.csv` with the evidence, self-administered surveys are documented flags in `survey_flags.csv`, and `countries.csv` marks countries whose latest survey was self-administered.

### 3.2 `countries.csv`: one row per country

| Column | Definition | Source |
|---|---|---|
| keys, `first_year`, `last_year`, `surveys`, `surveys_wvs`, `surveys_evs`, `program_level` | | cells |
| `change_pts_med/_lo90/_hi90` | A(last) − A(first), program-neutral, points | per-country time fits |
| `change_per_decade_med/_lo90/_hi90` | the same × 10 / span | the same |
| `change_per_decade_surveyed_med/_lo90/_hi90` | the same at the country's own program level, as post 1 reports it | the same (`time_summary.py`) |
| `change_direction` | `rise` if the 90% interval of the neutral change is above 0, `fall` if below, else `unclear` | the same |
| `gap_young_old_med/_lo90/_hi90` | the generation gap in the latest survey: percent accepting at 18–29 minus 70+, with Newcombe's hybrid score 90% interval on the Kish n; NA where either band has fewer than 30 respondents | `cells_binary.parquet` (as post 1's age figure); the latest survey, the larger if two share the year |
| `gap_survey`, `gap_note` | the survey it comes from; why it is NA | |
| `age_gradient_med/_lo90/_hi90` | −g_c: logits of accepting per decade of age, over all surveys (negative: older people less accepting) | production APC fit on interview dates, `APC_real_t4000_ss0_dated` |
| `who_changed_level`, `drift_level` | `country`, `region` or `equal_country_mean`: the finest level section 5 supports | `ivs/drift.py` |
| `latest_selfadm` | 1 if the latest survey was self-administered (20%+ web or mail) | cells |
| `sharp_turn` | 1 if any year of the country's trend has `near_turn` | section 3.9 |
| `late_dip` | 1 where the curve's end rests on a single survey that dips (Slovakia, Chile, Peru, Bulgaria) | `late_dips.json` |
| `documented_flags`, `model_flags` | counts of rows in `survey_flags.csv` | |
| `notes` | short, fixed text where needed (Albania's program switch, for example) | |

### 3.3 `age_latest.csv`

One row per country × age band (18–29, 30–39, 40–49, 50–59, 60–69, 70+) for the latest survey: percent accepting with the Wilson 90% interval on the Kish n, the respondent count and the Kish n. Bands with fewer than 30 respondents are omitted.

### 3.4 `who_changed.csv` (purple)

The split of change over the span into a period part ("everyone changing") and a cohort part ("generations replacing each other"), by the aging fraction f of the age gap (`ivs/models/sweep.py`), from the production APC fit on interview dates. f is common to all countries (finding 6).

| Column | Definition |
|---|---|
| `scope`, `level` | `equal_country_mean_55` (level the same), an `iso3` (level `country`) or a region (level `region`) |
| `n_countries` | countries averaged in the row |
| `f` | 0, 0.25, 0.5, 0.75, 1 |
| `interval` | `model`, or `clustered` (the Bayesian bootstrap over countries, as the posts do) |
| `period_per_decade_*`, `cohort_per_decade_*`, `total_per_decade_*` | logits of accepting per decade, positive = toward acceptance |
| `cohort_share_*`, `share_published` | cohort / total; shown only where the total's 90% interval excludes 0 and its CV (sd / \|median\| over draws) is at most 0.25 (finding 8) |

The `equal_country_mean_55` rows reproduce the posts' sweep: 50.8% at f = 0. Country rows appear only if section 5's check 1 passes. Region rows (finding 7) appear if the regional averages pass the same check. The scheme is post 1's four groups: Western Europe and Oceania; Post-communist Europe and the Caucasus; the Americas; Asia and Africa.

**The headline framing.** f ≈ 0 is the headline, with the sweep as the sensitivity, as in the posts (model_plan.md §11.4). The README also states the descriptive accounting (56–61% of past change happened within cohorts) and the DK caveat: counting DK as accepting moves the headline from 51% to 44% and removes the post-1990 cohort curvature.

### 3.5 `drift.csv`: replacement-only change (purple)

A counterfactual, not a forecast and not a bound: how much acceptance would change over the next 10, 20 and 30 years if no cohort changed its views, no new generational change arrived, and the population aged as WPP projects. WPP's projection is itself a forecast (finding 6).

**Method,** per posterior draw of the production APC fit (finding 3):
1. **Base year.** t0 = the country's latest survey year. The age profile at t0, by single year of age 18–89:
   η(a, t0) = α_c + T(t0) + D_c(t0) + g_c z(a) + A_curv(a) + B_curv,c(a) + C(t0 − a) + K_c(t0 − a) + (h + u_c)·½, with no mode term and no shock. A_curv and B_curv are step functions by band in the fit; here they are interpolated between the bands' mean ages. Ages past the 70+ band's mean extend g_c linearly, and the README says so.
2. **Split the gradient by f.** The fraction f of g_c is aging, so it moves with age. The rest is cohort, so it moves with the cohort. A_curv and B_curv are treated as aging; C and K as cohort.
3. **The future.** In year t0 + H, a person aged a belongs to cohort b = t0 + H − a. The period level is held at T(t0) + D_c(t0).
4. **New adults.** Cohorts not yet adult at t0 take the youngest observed cohort's cohort terms: no further generational change.
5. **Weights.** WPP 2024's single-year population by age (a new download, recorded with its hash; medium variant after 2023).
6. **Change.** `replacement_only_change_pts` = A(t0 + H) − A(t0), in points of percent accepting, for H = 10, 20 and 30 and f = 0, 0.25, 0.5, 0.75 and 1. Only the change is published, with `base_year`, `end_year` and `base_level` (finding 6), so it isn't read as a projected level.

**Variants** (finding 5): `main`; `cohort_frozen_1985`, with cohort terms after 1985 held at 1985 (S3 overstates the youngest cohorts' terms); `dk_bound`, from the DK fit, where those terms change sign.

**Pooled rows.** `equal_country_mean_base2017on`: the equal-country mean over the countries whose latest survey is 2017 or later (52 of 55; not Belgium 2009, Ireland 2008 or South Africa 2013), each at its own base year, so `base_year` is NA and `base_year_min`/`base_year_max` give the range. `linear_only_change_pts_med` is the same counterfactual with the curvatures zeroed, a diagnostic for check 6.

**The headline is f = 0.** At f = 1 the change comes from the changing age mix and the cohort curvature. The curve over f is published for every row.

**What it leaves out, stated in the README beside every use:** change within cohorts (56–61% of past change in the descriptive accounting); any period change, and any new generational change after t0; migration and differential mortality by attitude. And f is one value for all countries.

### 3.6 `offsets.csv`

One row per estimate, all in logits of accepting (positive = reads more accepting), with `estimate`, `lo90`, `hi90`, `se` where the source gives one, `unit` and a `note`:

| `offset` | `scope` | `method` | Source |
|---|---|---|---|
| program, EVS − WVS | all 55 | production APC fit on interview dates | `APC_real_t4000_ss0_dated` |
| program | all 55 | close overlaps, random effects (20 pairs), with τ | `real_report.json` |
| program | all 55 | hierarchical time fit: h, and σ_h | `time_hier.nc` |
| program | per country | the per-country time fit's posterior where both programs surveyed it; for the rest, "prior, not estimated", with the distribution the neutral level uses | `time_<Country>.nc` |
| program | per country | hierarchical h + u_c where both programs surveyed it | `time_hier.nc` |
| mode, self-administered | all 55 | EVS 2017 parallel samples: fixed effect (adjusted), random effects, raw | `mode_within.json` |
| mode | all 55 | hierarchical time fit and production APC fit, with the caveat that they mostly reflect the curve lagging recent change | `time_hier.nc`, `APC_real_t4000_ss0_dated` |

### 3.7 `survey_flags.csv`

One row per flag. `flag_kind` is `documented` or `model`, never mixed in one row. Each row has the survey, whether it is used, and a short description.

- **Documented,** each with `source` (an issue in `planning/issues.md`, a pdt-wvs or pdt-evs commit, or the publisher's documentation):
  - Sweden WVS 1996, reversed coding, corrected here (issue 1);
  - Hungary EVS 1999, the whole battery reads less accepting (issue 6, pdt-evs 6e57dc1);
  - the date conflicts among the 55 (issues 7 and 8: Chile 2012, Czechia 1991, France 1990, Great Britain 1990, Brazil 2014, Serbia 2018 and the others pdt-evs 0a1cc7f lists);
  - the excluded odd-scale surveys (issue 4) among the 55;
  - self-administered surveys (20%+ web or mail; finding 12, `mode_note.md`).
- **Model** (finding 12): from the hierarchical time fit only, per draw: flagged where P(|ε_s| > 2σ_surv) ≥ 0.9. Columns `eps_hier_*` and `p_exceed`. The per-country fit's ε is published as `eps_country_*` columns on every row, without a flag. ε is on the accepting side. A model flag says the survey reads off its country's curve, not that it is wrong. That Hungary 1999 is flagged and Sweden 1996 (corrected) isn't are sanity checks, not targets.

### 3.8 `owid_years.csv` and `owid_ready.csv`

`owid_years.csv` has one row per (OWID entity, OWID year) where OWID publishes this indicator for one of the 55 countries (`data/owid_never_just_agg_homosexuality.csv`). It separates the four differences (finding 10), one step at a time:

| Column | What it is | The difference from the previous column |
|---|---|---|
| `owid_reject_pct` | OWID's published value: the share answering 1–4, with DK and no answer in the denominator | |
| `owid_complement_pct` | 100 − that | |
| `raw_published_pct` | our raw weighted share accepting, among valid answers, from the same pooled surveys, as published | the DK convention |
| `raw_corrected_pct` | the same with Sweden 1996 corrected | the Sweden correction |
| `trend_surveyed_pct` | our trend at each pooled survey's fieldwork year and program level, weighted as OWID pools them (by summed S017) | the smoothing |
| `trend_pct` | the same at the program-neutral level | the program offset |

with the surveys pooled and their fieldwork years. The DK convention and its size are stated in the README.

`owid_ready.csv` is the same cells in OWID's shape (Allen, 2026-12-13): `entity`, `year` (wave-end) and `accept_pct_trend` (= `trend_pct`).

### 3.9 The sharp-turn caveat (finding 11)

The synthetic check behind post 1 (a sharp turn, 10 surveys) found 71% coverage near the turn. The flag is per country-year (`near_turn`), from the median curve T in logits:
- The statistic at year t is |median over draws of (slope over the next w years − slope over the previous w years)|, with w = min(8, ⌊span/2⌋). Near the ends the windows are one-sided: the pivot is held at the nearest year with w years on each side, so an end year carries the statistic of the last full pair of windows. Spans under 6 years get NA.
- The threshold is 0.5 × the statistic's maximum on the fitted `time_Synthetic10.nc` (calibrated on a fit, not the truth), and the rule must flag the synthetic series near its 1998 turn.
- The factor is fixed at 0.5 now. The build reports the counts at 0.25 and 0.75.

The late dips are a separate flag, `late_dip`.

### 3.10 `gai_comparison.csv` (finding 14)

No GAI values are copied: the 2021 report has no licence, and the site says "All content copyright © The Williams Institute". Its Table A.2 gives 2017–2020 averages (0–10) for 175 countries. We publish, for each of the 55, our program-neutral trend averaged over the years of 2017–2020 inside the country's span (NA if none), with the number of those years, the GAI edition, period and table cited. A user who has the report can join on `iso3` or the country name. The rank correlation with Table A.2, computed locally, is stated in the README if the report can be read; otherwise the README says it is pending.

## 4. What it does not include

- No ranks or tiers, no single-number country scores beyond the trend itself, and no "fastest" lists.
- No extrapolation beyond each country's span; drift is a change, not a level.
- No per-country or regional cohort claims beyond what section 5 supports: S9 showed that a cohort feature confined to a few countries doesn't show in the global cohort curve.
- No mode correction (3.1).
- No GAI values (3.10).
- Nothing on the 61 countries outside the 55.

**Risks, stated in the README** (finding 16): it is one survey item, not a safety assessment; fear and refusal may bias answers in repressive countries; the 55 aren't a global sample; and "justifiable" isn't support for rights.

## 5. Support for per-country and regional splits and drift (purple)

The S9-type checks, run on new synthetic fits at production settings (Allen, 2026-12-13): S2, S7, and an S9 variant with its step in countries that aren't long series, alongside the existing S1 and S3 fits. The truths are regenerated from their seeds by `ivs/models/synthetic.py`, and S9's truth includes its step. Results go in section 10.

Criteria (finding 8), each with the binomial SE of the coverage reported:
1. **Per-country split recovery,** at all five f, for the period and cohort rates and the cohort share: 90% coverage at least 85% across countries, a calibration slope (fitted on true) in [0.8, 1.2], and an RMSE below 0.1 logits per decade. Shares are scored only where they'd be published (3.4). S9: the step countries' MAE at most the 90th percentile of the others'.
2. **Per-country age gradient** g_c against the truth: coverage at least 85%, calibration slope in [0.8, 1.2], RMSE below 0.05.
3. **Drift recovery** on S2, S3 and S7 (finding 5): the f = 0 drift per country from the truth and from the fit, coverage at least 85%, calibration slope in [0.8, 1.2], RMSE below 1 point at H = 20.
4. **Regions** (finding 7): the same criteria for the regional averages of the per-country quantities.

**What happens next:**
- If 1 passes, `who_changed.csv` gets country rows; if 4 passes for it, region rows.
- If 2 and 3 pass, `drift.csv` gets country rows; with 4, region rows.
- If one fails, that table is published at the coarser level in 0.1. The failure is reported, and whether to fit something new for 0.2 is Allen's call.

**Caveat.** These checks are for a correct model. They can't test f, which no check can, and they don't cover misspecification beyond S9's step. The old S1 and S3 fits used the earlier τ_dev prior and S020 cells, a settings mismatch the section 10 results state.

## 6. Checks before release (`scripts/check_estimates.py`)

1. **Fits.** Every fit used passes the bar (R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5%), read from its diag file.
2. **Agreement with what's published.** At the program level post 1 uses, the trend reproduces post 1's numbers: 46 of 55 rising, median 10.1 points per decade, the US 26% to 68%, Japan 20% to 79%. The `equal_country_mean_55` who-changed row at f = 0 reproduces 50.8%. The program-neutral numbers are reported beside them.
3. **Keys.** 55 countries; `iso3` unique and valid; every `owid_entity` in OWID's entity list; years within each span; no duplicate keys.
4. **Values.** Percentages in [0, 100]; `lo90 ≤ med ≤ hi90`; no missing values except documented NAs.
5. **Small cells.** No row of `age_latest.csv` under 30 respondents, and no gap computed from a band under 30.
6. **Drift** (finding 4, purple's `drift.check_drift()`). D(0) = 0. At f = 1, the drift matches an independent computation that keeps C, K and the new-adult rule. At f = 0, the linear-only version is nonnegative wherever the age gradient says older people are less accepting. The full drift's sign is reported, not asserted.
7. **Flags.** Each documented flag has a source; no row mixes kinds. Sanity, reported without failing: Sweden 1996 (corrected) has no model flag, and Hungary 1999 has one.
8. **Codebook.** Every column of every CSV has an entry, and every entry a column. Types and ranges match.
9. **Files.** Running the build twice gives identical files, and every built file is tracked by git (none ignored).

## 7. Judgment calls

Settled: calendar years in the main table, and the production-setting synthetic refits (Allen, 2026-12-13); the new-adult rule (no further generational change) and the GAI (no values copied), by the triage. Still to come only if they arise:
- **A failed support check** (section 5): 0.1 ships at the coarser level, and whether to fit something new for 0.2 is Allen's.
- **Anything the build finds** that the plan and triage don't settle goes to the coordinator before it's decided.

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

## 10. Support check results (purple, 2026-12-13)

Run by [`scripts/check_support.py`](../scripts/check_support.py), which writes `data/models/support_checks.json`; `ivs.drift.support()` reads it. The tables come from [`ivs/drift.py`](../ivs/drift.py).

### The fits

| Scenario | Fit | Settings | Sampling (bar: R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5%) |
|---|---|---|---|
| S2 (cohort only, f = 0) | `APC_S2_s0_t4000_ss0_dated` | production: τ_dev ~ HalfNormal(0.25), dated cells, 4 × 8,000 draws | R-hat 1.001, ESS 1,789, 3 divergences. Passes |
| S7 (f = 0.5) | `APC_S7_s0_t4000_ss0_dated` | production | R-hat 1.004, ESS 1,222, 2 divergences. Passes |
| S9n (step in 5 countries that aren't long series) | `APC_S9n_s0_t4000_ss0_dated` | production | R-hat 1.005, ESS 1,144, 3 divergences. Passes |
| S1 (f = 1) | `APC_S1_s0_t4000_ss0` | old: τ_dev ~ Exponential(mean 0.5), S020 cells, 4 × 4,000 | Passes |
| S3 (post-1985 cohorts) | `APC_S3_s0_t4000_ss0` | old | Passes |
| S9 (step mostly in long series), reported only | `APC_S9_s0_t4000_ss0` | old | R-hat 1.0102, just over the bar |

S9n is a new scenario in `ivs/models/synthetic.py`. Its step countries are Canada, Colombia, Georgia, Ireland and the Philippines, none of them a long series. The three new fits ran on Unity, about 20–26 minutes each.

**Settings mismatches that remain:**
- S1 and S3 are on the old prior and the S020 cells.
- The DK bound uses `APC_real_t4000_ss0_dk`, which is on the S020 cells.
- Every scenario has one seed.

### Results

Coverage is of 90% intervals across the 55 countries, with its binomial SE. The slope is the truth regressed on the posterior median. All logit rates are on the accepting side.

| Check | Result | Verdict |
|---|---|---|
| 1. Split, S1 | Period: coverage 0.89–0.91 (± 0.04), RMSE 0.09, slope 0.83–0.86. Cohort: coverage 0.87–1.00, RMSE ≤ 0.02, slope 1.02–1.04. Shares (43 shown): coverage 0.93–1.00 | Pass |
| 1. Split, S2 | Period: coverage 0.855 (± 0.048), RMSE 0.09. Slope 0.05–0.44 where the truth varies (f > 0), because the truth's spread across countries (SD 0.02–0.08) is below the estimation error. Cohort: coverage 0.82–0.96, below 0.85 at f = 0.25–0.75. Shares (23 shown): coverage 0.78 (± 0.09) | Fail |
| 1. Split, S7 | Period slope 0.795–0.799 at f = 0–0.75, just under 0.8. Coverage 0.87–0.89, RMSE 0.09. Cohort and shares pass | Fail, narrowly |
| 1. S9n step | Scored on the identified truth (the step's within-country linear part joins the gradient; [cohort_bend.md](cohort_bend.md), review finding 1). Period: step MAE 0.04–0.05 against the others' 90th percentile of 0.14–0.16. Cohort: 0.023 against 0.032 at f = 0, falling to 0.004 against 0.008 at f = 1. A pass at every f. On the raw truth (the whole step as cohort), it fails at f = 0.75 and 1 | Pass |
| 2. g_c | S1: coverage 0.855, RMSE 0.020, slope 1.05. S2: 0.873, 0.023, 1.04. S7: 0.927, 0.017, 1.05 | Pass |
| 3. Drift, S2 | f = 0, H = 20: coverage 0.78 (± 0.06), RMSE 0.78 points, slope 1.02. At f = 0.75 and 1, coverage is 0.56–0.73 | Fail |
| 3. Drift, S3 | Against the identified truth: a pass at f = 0 (coverage 0.855, RMSE 0.77) and f = 0.25; coverage 0.71–0.80 at f ≥ 0.5. Against the raw truth at f = 1: coverage 0.55 | Fail |
| 3. Drift, S7 | Coverage 0.93–1.00, RMSE ≤ 0.56, slope 1.00–1.03, at every f | Pass |
| 4. Regions, split | 120 region × f × part rows over S1, S2 and S7: coverage 1.00, RMSE 0.012, slope 0.99 | Pass |
| 4. Regions, drift | 60 region × scenario × f rows at H = 20: coverage 0.58 (± 0.06), RMSE 0.36. The misses are S2's (16) and S3's (9) | Fail |

**What the S2 drift failure is** (diagnosed in [cohort_bend.md](cohort_bend.md): consistent with a chance draw in seed 0's simulated data). The fit's linear terms recover the truth: the linear-only drift differs from the truth by −0.002 points on average. The error is all in the global cohort curvature C. On the dated cells, C bends by about +0.07 logits (toward rejection) from the 1980 to the 2005 cohorts, where the truth is flat. The old S020 fit's C was flat. The new-adult rule carries that bend into every future cohort, so the drift reads low. Freezing the cohort terms after 1985 covers the truth (S2, f = 0: pooled 6.77 [6.61, 6.94] against a truth of 6.84).

**This reaches the pooled row too.** On this fit, the equal-country mean drift misses the truth at every f. For example, at f = 0 and H = 20 it reads 6.5 against 6.84, an error of about 5%. The pooled row isn't one of the section 5 criteria, so this doesn't change the publication level. It does mean the pooled drift's interval is too narrow wherever the young-cohort curvature is spurious, which is how S3's overshoot showed up too. The `cohort_frozen_1985` variant is the check on it. In the real data the two differ little (f = 0, H = 20: 5.3 [4.9, 5.9] main against 5.6 [5.4, 5.8] frozen).

### What it means for the tables

| Table | Country rows | Region rows | Shipped in 0.1 |
|---|---|---|---|
| `who_changed.csv` | Not supported: check 1 fails on S2 and S7 | Supported: check 4 passes | Equal-country mean and the four regions |
| `drift.csv` | Not supported: check 2 passes, but check 3 fails on S2 and S3 | Not supported: check 4 fails | Equal-country mean only (the 52 countries with base years 2017 and later) |

The region scheme is post 1's four groups (`ivs.drift.REGION_SCHEME`). Whether to fit something new for 0.2 is Allen's call (section 7).

### Choices made in implementing the checks

1. **The share's CV** is the CV of the total change, as agreed with green. Shares are shown only where the total's 90% interval excludes 0 and its SD/|median| ≤ 0.25. The rule depends only on the total, so it gives the same 33 real countries at every f.
2. **The calibration slope** is set to NA only where the truth is constant across countries. S2's period-part failure comes from a truth with almost no spread. Its coverage is 0.855. A looser rule, such as skipping the slope when the truth's SD is below the RMSE, would let S2's period part pass, but S2 would still fail on its shares.
3. **Drift at all five f.** Section 5's body states f = 0, but finding 8 ("all five f") governs. At f = 0 alone, S3 passes and S2 still fails, so the verdict is the same.
4. **S3's drift truth** is the identified one. The linear part of the post-1985 departure, over the 1900–2005 grid as C's linear trend is removed, joins the gradient, as in §10 of [model_plan.md](model_plan.md) ("what a linear-free curve can show"). The raw truth is also reported, and it fails worse.
5. **S9's truth** includes the step (finding 8), in identified form. Its within-country linear part can't be told from g_c and the period in a country without K_c, so it joins the gradient, as S3's drift truth does (revised 2026-12-13 after the cold review of [cohort_bend.md](cohort_bend.md)). The raw form is reported beside it.
6. **Regional drift** averages the countries with base years 2017 and later, as the published rows do.

**Decided (Allen, 2026-12-13):** the drift is published with both variants side by side, `main` and `cohort_frozen_1985`, and neither is the headline. The reason: on the production-setting S2 fit the main variant's interval misses the truth at every f, while the frozen variant covers it; on the real data they differ little (+5.3 [4.9, 5.9] against +5.6 [5.4, 5.8] points at f = 0, H = 20). The README already reads this way (green, 3765dfb).

## 11. Sequential-program countries refitted (estimates 0.2; green, 2026-12-13)

**The problem.** Five countries were surveyed by both programs, but every survey of one program came before every survey of the other: Albania, Bosnia and Herzegovina, Canada, North Macedonia and the United States (`countries.programs_overlap` = `sequential`). For them the program offset h can't be told apart from the trend, so its posterior is its prior N(0.35, 0.15), which finding 9 judged too narrow for single-program countries. Unlike those countries, a post-hoc shift can't fix it: h trades against the change across the switch, so a wider prior changes the trend's shape. The country-page plan found the gap ([country_pages.md](country_pages.md), "Gaps").

**Decided (Allen, 2026-12-13):** option (b), refit the five with h ~ N(0.35, 0.34), the spread finding 9 gives single-program countries, and release the estimates as 0.2. Post 1's fits stay as they are.

**The fits.** `scripts/fit_time.py --country <C> --h-sd 0.34 --draws 2000 --tune 4000 --target-accept 0.99` (seed 7), run locally, saved as `data/models/time_<Country>_wide.nc`. All pass the bar with no divergences:

| Country | max R-hat | min bulk ESS | h, posterior mean (SD) |
|---|---|---|---|
| Albania | 1.005 | 1,139 | 0.10 (0.34) |
| Bosnia and Herzegovina | 1.003 | 1,406 | 0.33 (0.25) |
| Canada | 1.005 | 753 | 0.16 (0.24) |
| North Macedonia | 1.002 | 1,471 | 0.20 (0.29) |
| United States | 1.008 | 1,281 | 0.29 (0.22) |

**Results.** Change in percent accepting per decade, program-neutral, median [90% interval]:

| Country | Post 1's fit | Wide refit | Direction in 0.2 |
|---|---|---|---|
| Albania | +5.9 [+1.0, +14.9] | +5.0 [−0.1, +14.6] | unclear (was rise) |
| Bosnia and Herzegovina | +0.5 [−1.7, +3.2] | +0.4 [−2.5, +4.3] | unclear |
| Canada | +13.2 [+10.3, +14.8] | +13.7 [+10.8, +15.8] | rise |
| North Macedonia | +4.7 [+1.6, +9.5] | +4.0 [+0.1, +9.0] | rise, barely |
| United States | +12.2 [+9.5, +14.3] | +12.3 [+8.5, +14.8] | rise |

So 45 of 55 countries have a clear rise in 0.2, against 46 in post 1; the median change is unchanged (10.05 points per decade at the surveyed level). Check 2 still reproduces post 1's numbers from post 1's own fits, and reports the 0.2 numbers beside them. The build uses the wide fits where `programs_overlap` is `sequential` (`countries.trend_fit` = `time_wide`), and `provenance.json` lists them. Post 1's scripts (`time_summary.py`, `make_post_figures.py`, `late_dips.py`) skip the `_wide` files.
