# Acceptance of homosexuality across countries, 1981–2023: estimates, version 0.4

Estimates of how acceptance of homosexuality changed in 78 countries, from the World Values Survey (WVS) and the European Values Study (EVS). The main set is 55 countries with long series, and every group or pooled result covers those 55 only. Since version 0.4, 17 more countries with three or more surveys get trends, and 6 with two surveys get changes between them; these 23 have tables of their own and are in no group or pooled result (below, "The 23 more countries"). For the 55: each country's trend by calendar year, with its uncertainty, the generation gap in its latest survey, the program and mode offsets, flags on individual surveys, a split of the change into generational replacement and change within generations, a replacement-only counterfactual, and lines that follow people born in the same decade from survey to survey. Tables on Our World in Data's grid are included.

It is measurement for others to use, not a report. It has no ranks, no tiers and no lists of the fastest or slowest countries.

The item is F118, "Please tell me whether you think it can always be justified, never be justified, or something in between: homosexuality", on a scale from 1 (never justifiable) to 10 (always justifiable). Accepting means answering 5–10, among those who answered; DK and refusals are left out.

The plan and its review are in [../planning/estimates_v01.md](../planning/estimates_v01.md); the tables new in 0.3 follow [../planning/period_cohort.md](../planning/period_cohort.md), section 7.3, and those new in 0.4 follow [../planning/coverage_options.md](../planning/coverage_options.md). The tables are built by [../scripts/build_estimates.py](../scripts/build_estimates.py) and checked by [../scripts/check_estimates.py](../scripts/check_estimates.py).

## Terms of use

Our estimates are under CC BY 4.0 ([LICENSE](LICENSE)). Credit "Allen Downey, Acceptance of homosexuality across countries: estimates v0.4.0, from the WVS and EVS trend files", with the two citations below.

The survey data behind them are not here, and may not be redistributed. They are under the IVS Conditions of Use: non-profit use, no redistribution of the data files, a citation wherever results are published, and a citation of each publication sent to the EVS and WVS. Get them from the publishers. [NOTICE](NOTICE) gives the notices for the survey data and for the UN population data used in the drift table.

## Tables

All are CSV files in [tables/](tables/), sorted by `iso3`. Every column is in [codebook.yaml](codebook.yaml), with its type, unit, range and source.

| File | One row per | What it holds |
|---|---|---|
| `trend.csv` | country × year | percent accepting, program-neutral and as surveyed, with 90% intervals; the local slope; years to the nearest survey; `near_turn` |
| `countries.csv` | country | region, span, surveys, how the two programs overlap, total change and change per decade, the 18–29 minus 70+ gap in the latest survey, the age gradient, flags and notes |
| `surveys.csv` | survey | every survey of the 55 countries: program, year, whether it is used and why not, mode, respondents, the raw percent accepting with a Wilson 90% interval, and the DK share |
| `age_latest.csv` | country × age band | the latest survey's percent accepting by band, with Wilson 90% intervals |
| `who_changed.csv` | scope × fit × f × interval | the split of change into within-cohort and replacement, by the aging fraction f; the DK sensitivity in its own rows |
| `drift.csv` | scope × variant × f × horizon | replacement-only change over the next 10, 20 and 30 years (a counterfactual) |
| `offsets.csv` | estimate | the EVS − WVS program offset and the self-administered mode offset, by method |
| `survey_flags.csv` | flag | documented problems with surveys, and surveys the model finds off their country's curve |
| `owid_years.csv` | OWID entity × wave-end year | our numbers on OWID's grid, beside OWID's, with the four differences separated |
| `owid_ready.csv` | OWID entity × wave-end year | the same in OWID's shape: entity, year, value |
| `gai_comparison.csv` | country | our trend averaged over 2017–2020, the period of the Global Acceptance Index's Table A.2 |
| `calibration.csv` | constant | the method's constants the text quotes: the sharp-turn band coverage, factor and threshold, the synthetic checks of within-cohort change, and the short-series check of the time model and the two-survey change |
| `within_cohort.csv` | scope | change within birth cohorts, in points per decade: for each country, each of the four groups and the mean of all 55, with and without the switch to web or mail |
| `cohorts.csv` | country × birth decade × year | percent accepting among people born in each decade from the 1920s to the 1980s, followed over the years the country was surveyed, with markers at survey years |
| `two_models.csv` | survey | the surveys where the birth-decade lines and the trend differ enough to say so: the four late dips, and where the lines fall outside the trend's band |
| `period_turn.csv` | slope or bend | the slopes of the period curve common to all countries, and the turn around 1999 |
| `survey_details.csv` | survey | for every survey used, the share answering 7–10 and the change in acceptance per 10 years of age |
| `countries_more.csv` | country | the 23 more countries (0.4): coverage (trend or two surveys), span, surveys, how the programs overlap, change with its 90% interval, the latest level, the 18–29 minus 70+ gap |
| `trend_more.csv` | country × year | the trends of the 17, with the columns of `trend.csv` |
| `surveys_more.csv` | survey | every survey of the 23, with the columns of `surveys.csv` |
| `age_latest_more.csv` | country × age band | the latest survey of each of the 23 by band, with the columns of `age_latest.csv` |

The tables without `_more` in their names hold the 55 only.

## Methods

**Data.** The WVS Trend File 1981–2022 (v4.1, which calls itself 4.0.0) and the EVS Trend File 1981–2017 (ZA7503 v3.0.0), combined as the publishers' merge syntax does, read through the PublicDataToolkit repos pdt-wvs and pdt-evs. The 55 countries are those with enough surveys over a long enough span ([../planning/country_rule.md](../planning/country_rule.md)). The 23 more countries of version 0.4 miss that rule but have two or more usable surveys over 10 or more years, with samples large enough for the age bands ([../planning/coverage_options.md](../planning/coverage_options.md)); Northern Ireland, Montenegro and Malta have too few respondents per band, and Venezuela's usable surveys are 4 years apart. Where a WVS and an EVS survey duplicate each other, the duplicate rule picks one ([../planning/duplicate_rule.md](../planning/duplicate_rule.md)). Shares use the S017 weights. Intervals ignore clustering, because the files have no PSUs.

**Years.** The tables are by calendar year of fieldwork (S020). OWID puts each survey at the last year of its wave and pools a WVS and an EVS survey in the same wave; `owid_years.csv` and `owid_ready.csv` follow that convention.

**Trend.** Each country is fitted alone with a smooth curve (a second-order random walk), a shock for each survey and an EVS − WVS offset with prior N(0.35, 0.15) on the log-odds of answering 1–4. These are the fits behind the project's first blog post, except for the five countries whose programs are sequential, which are refitted with the prior N(0.35, 0.34) (below). The log-odds of answering 1–4 in survey s is α + T(year) + h·(evs − ½) + ε_s. The trend is drawn without the survey shocks:
- `accept_*`, the program-neutral level, is 100 / (1 + exp(α + T)): midway between the programs.
- `accept_surveyed_*` is at the country's own program level: WVS (evs = 0) or EVS (evs = 1) where one program surveyed it, midway where both did, as the post's figures draw it. For the countries one program surveyed it goes through their surveys. For the others it equals the neutral level, and each program's surveys sit about half the program offset above or below it.

For the 23 of the 55 that one program surveyed, the data pin down the level at that program, and the neutral level is shifted by h/2. Their own posterior for h is close to its prior, which understates how much the offset varies between countries (σ_h ≈ 0.30 in the hierarchical fit). So the shift uses h drawn from N(0.35, 0.34), and their neutral level carries that uncertainty. To move a curve to one program's level, add or subtract half the program offset in `offsets.csv`.

Five countries were surveyed by both programs, but one program's surveys all came before the other's: Albania, Bosnia and Herzegovina, Canada, North Macedonia and the United States (`programs_overlap` is `sequential`). For them the offset can't be told apart from the trend, so it rests on its prior, and the change across the switch carries that assumption. Since version 0.2 they are refitted with the wider prior N(0.35, 0.34) that the single-program countries get, so their bands carry that uncertainty (`trend_fit` is `time_wide`). Unlike a single-program country, the wider prior changes their trend's shape, not just its level. Albania's rise is no longer clear: +5.0 points per decade [−0.1, +14.6], against post 1's +5.9 [+1.0, +14.9]. North Macedonia's is barely clear (+4.0 [+0.1, +9.0]). Canada, the United States and Bosnia and Herzegovina change little. So 45 of the 55 countries have a clear rise here, against 46 in post 1.

**Mode.** No adjustment for self-administered (web or mail) surveys. The curves are acceptance as surveyed. The within-survey evidence puts the mode effect at about 0.1 logits toward acceptance, not clearly different from zero ([../planning/mode_note.md](../planning/mode_note.md)). Self-administered surveys are flagged in `survey_flags.csv`.

**Sharp turns.** A smooth curve rounds off a sharp turn, so its band is too narrow there: in a synthetic country with a sharp turn and 10 surveys, the band covered the true curve in 71% of years (`calibration.csv`). `near_turn` marks years where the curve's slope changes sharply: |slope over the next w years − slope over the previous w years| (w = 8, or half the span if shorter) exceeds half the largest such change in the fitted synthetic curve. Near the ends of a span the windows are held inside it. At that factor 22 countries have at least one such year; at 0.25 and 0.75 the counts would be 35 and 17. In the synthetic country the rule flags the years around both bends of the turn, including part of where the band misses the truth, but not the last four years, where the band also misses. `late_dip` marks the four curves (Slovakia, Chile, Peru, Bulgaria) whose end rests on a single survey that dips.

**Generation gap.** Percent accepting at 18–29 minus 70+ in each country's latest survey (the larger, if two share the year), with Newcombe's hybrid score 90% interval on the Kish effective sample sizes. It is NA where either band has fewer than 30 respondents: China, Nigeria and Turkey (WVS 2018), whose 70+ bands have 27, 15 and 12.

**Age gradient.** From the project's production age-period-cohort model on interview dates: the change in log-odds of accepting per decade of age, over all surveys. Negative means older people are less accepting, as in every country here.

**Offsets.** All in log-odds of accepting, positive meaning the survey reads more accepting. EVS surveys read less accepting than WVS surveys of the same country and year: by 0.20 logits in the age-period-cohort fit and 0.50 in the 20 close overlaps. The model's smooth country trends take up part of the gap, so the truth is likely between the two.

**Survey flags.** `documented` flags come from the project's issue log, notes in pdt-wvs and pdt-evs, or the publishers' documentation, each with its source. `model` flags come from the hierarchical time fit only: a survey is flagged where the posterior probability that its shock exceeds twice the shock scale is at least 0.9. Four are: China 2001, Georgia 2018, Hungary EVS 1999 and Serbia 2006. A model flag says a survey reads off its country's curve, not that it is wrong. Each row also gives the survey's shock in the per-country fit, and `surveys.csv` lists every survey, flagged or not.

The project's review figures (`review/countries/`) mark a few more surveys, by a looser, hand-kept rule. Hungary EVS 1991, whose answers bunch at 1 and 10 with almost no age gradient (issue 6), is a documented flag here too. Bulgaria WVS 1997 and 2006, which read 12 and 17 points above the EVS surveys two years later, are not flagged: no documentation explains them, and the hierarchical fit absorbs Bulgaria's WVS–EVS gap in its country-specific program offset rather than in survey shocks (P = 0.03 and 0.13).

**Who changed.** The change in each country's log-odds splits into change within cohorts ("everyone changing") and change from cohorts replacing each other ("generations"), but how the age gap divides between aging and cohort can't be told from the data. f is the fraction of the age gap that is aging, the same for every country. At f = 0, the equal-country mean over the 55 puts 50.8% of the change in replacement [90% interval 44.3–59.4%, clustered over countries]. Population-weighted, it is about 38%, from the earlier fit on survey years rather than the production fit on interview dates ([../planning/model_results.md](../planning/model_results.md)). The table gives every f from 0 to 1, because no check can pin f down. Counting DK as accepting moves the f = 0 figure from 51% to 44% and removes the curvature for cohorts born after 1990. Both figures come from fits on survey years (S020 cells), not the production fit on interview dates; they are the rows of `who_changed.csv` with `fit` `survey_year` and `survey_year_dk`. A descriptive accounting of consecutive surveys puts 56–61% of the change within cohorts.

If some of the age gap is aging, the replacement share is smaller. Under the prior f ~ Beta(1, 4), which allows some aging but leans toward little (median 0.16, 90% of its mass below 0.44), the f = 0 headline becomes about 42% [24, 54], clustered over countries, from the production fit on interview dates ([../planning/model_plan.md](../planning/model_plan.md), section 11.4). Priors that allow f < 0 give 41–46%, with wider intervals. This number isn't in a table, because `who_changed.csv` has one row per f.

**Replacement-only change.** A counterfactual, not a forecast and not a bound: how much acceptance would change over 10, 20 and 30 years if no cohort changed its views, no new generational change arrived, and the population aged as the UN's World Population Prospects 2024 projects. New adults take the youngest observed cohort's terms. The profile by single year of age 18–89 comes from the production fit at the latest survey year, with the age-band curvatures interpolated between band means; ages past the 70+ band's mean extend the linear gradient. Only the change is published, with its base year and base level. It leaves out change within cohorts, which was most of past change; any period change; new generational change; and migration and differential mortality by attitude. WPP's projection is itself a forecast. Two variants test its weakest parts: `cohort_frozen_1985` holds the cohorts born after 1985 at 1985's terms, because a synthetic check found the model overstates them, and `dk_bound` uses the fit that counts DK as accepting.

The pooled rows average the 52 countries whose latest survey is 2017 or later. At f = 0 their mean change over 20 years is +5.3 points [4.9, 5.9] in the main variant and +5.6 [5.4, 5.8] with the young cohorts frozen at 1985. At f = 1, where only the changing age mix and the cohort curvature act, it is −2.3. Read the two variants together. In a synthetic check with no cohort curvature in the truth, the fit's cohort curve bent at the youngest cohorts, so the main variant read low: 6.5 against a true 6.84, with its interval missing the truth at every f. The frozen variant covered it (6.77 [6.61, 6.94]). Details are in section 10 of the plan.

**Following generations.** `cohorts.csv` follows people born in the same decade from survey to survey: in each country, the share accepting among people born in the 1920s, 1930s, … 1980s, read off the production age-period-cohort fit at every year between the line's first and last survey. A line is shown only where:
- all ten birth years are aged 18–85 that year (the cap keeps mortality selection small; migration is not modelled);
- at least two survey years have 30 or more respondents born in the decade, counted by single birth year (`marker`; the count is in `respondents`);
- those markers are at least 8 years apart.

The 1990s are left out: no country meets the rule. The levels are program-neutral, like the trend's, and as surveyed for mode: in 11 countries whose surveys switched to web or mail for good, the change includes that switch. `within_cohort.csv` gives the change without it too.

A line's change is its change from first marker to last, per decade. A country's change is the mean of its lines' changes, and a group's is the mean of its countries'. All 55 countries have lines: 346 in all. The country's lines share one period path, so their similar shapes come from the model, not from separate evidence. On average across the 55 countries, people born in the same decade became 5.2 points a decade [4.7, 5.8] more accepting between surveys. For the five countries whose two programs came one after the other, `change_stated` is 0. Their lines cross the switch of program, which the model can't yet tell apart from change within generations, so the site states no change for them. Of the other 50, the change is a rise in 35 and unclear in 15, and none falls.

This doesn't depend on the aging fraction f. A change within cohorts mixes period change with any aging, so it says nothing about replacement.

**How well it works.** Synthetic checks with known truths ([../planning/period_cohort.md](../planning/period_cohort.md), section 10; `calibration.csv`) found the following:
- For the country statement, the 90% intervals covered the truth in 84–93% of countries, so they may be slightly narrow.
- Differences between countries are overstated by about a sixth to a fifth (calibration slope 0.81–0.86).
- The direction was wrong in at most 3.6% of countries.
- Where no country changed, a rise or fall was stated in 14.5% of them.
- The group means are well calibrated.

Each scenario had one seed, so these are rough.

**Two models on one page.** The trend comes from each country's own fit; the lines come from a model of all 55 countries. At 314 surveys, the median difference between the two is 1.4 points. `two_models.csv` lists the 10 surveys where the site says they differ: the latest survey of the four late-dip countries, and the six where the lines' level at the survey falls outside the trend's 90% band.

**The turn around 1999.** In the model of all 55 countries, the common period curve rose 1.00 logits a decade [0.85, 1.15] in 1990–98, then 0.43 in 1998–2007 and 0.45 in 2007–18. The largest change of slope at any year is at 1999 (−0.58 [−0.80, −0.37]): change in the 1990s was about twice as fast as after. The turn is a pooled finding; no single country resolves it alone ([../planning/model_plan.md](../planning/model_plan.md), section 11.3). `period_turn.csv` has the slopes and bends.

**Survey details.** `survey_details.csv` gives, for each survey used, the share answering 7–10, because accepting (5–10) is a low bar: 5 and 6 are the middle of the scale. It also gives the change in acceptance per 10 years of age, from a weighted linear fit within the survey over ages 18–79. In 311 of the 317 surveys that record ages, older respondents are less accepting, by a median of 4.5 points per 10 years of age.

**Per-country and regional rows.** The who-changed and drift tables have country or regional rows only where synthetic checks show the model recovers them ([../planning/estimates_v01.md](../planning/estimates_v01.md), sections 5 and 10). Since version 0.2 the who-changed table has regional rows, with model intervals, and no country rows. The regions are the four groups of the project's first post: Western Europe and Oceania (18 countries), Post-communist Europe and the Caucasus (19), the Americas (9), and Asia and Africa (9). The drift table is pooled only. `within_cohort.csv` has country rows, group rows and the mean of all 55. `countries.csv` gives each table's level in `who_changed_level`, `drift_level` and `within_cohort_level`, and each country's group in `region`.

**The 23 more countries.** Version 0.4 adds 23 countries that fall short of the 55's rule ([../planning/coverage_options.md](../planning/coverage_options.md)). Their rows are in the four `_more` tables.

The 17 have three or more surveys over 10 or more years: Azerbaijan, Croatia, Cyprus, Greece, Hong Kong, Indonesia, Iran, Jordan, Kyrgyzstan, Malaysia, Moldova, Pakistan, Puerto Rico, Singapore, Thailand, Vietnam and Zimbabwe (`coverage` is `trend`).
- Each is fitted alone with the same per-country time model as the 55, at the same settings, and its curve, change and direction are computed the same way. Their curves are in `trend_more.csv`.
- Azerbaijan, Croatia, Greece and Moldova were surveyed by both programs, one after the other, so they get the wider offset prior N(0.35, 0.34), like the five sequential countries of the 55 (`trend_fit` is `time_wide`).
- Their latest level is the program-neutral curve in their last survey year.

The 6 have two surveys 10 or more years apart: Algeria, Andorra, Bangladesh, Ethiopia, Guatemala and Morocco (`coverage` is `two_survey`).
- They get a change from the first survey to the second. Its 90% interval allows for sampling error on the Kish n, for a survey shock at the scale the hierarchical time fit finds (σ_surv), and for the program offset where the two surveys come from different programs. All six were surveyed only by the WVS, so the offset cancels.
- Their latest level is the latest survey's share, with its Wilson 90% interval.
- Every survey of theirs is in `surveys_more.csv`, with its interval.

The method was checked on short synthetic series before these countries were added. The results are the `short_series_*` rows of `calibration.csv`.

All 23 get the 18–29 minus 70+ gap in their latest survey, under the same 30-respondent rule as the 55. It is NA for 8: Azerbaijan (EVS 2018), Bangladesh, Ethiopia, Guatemala, Malaysia, Morocco, Pakistan and Vietnam, whose 70+ bands have 6 to 29 respondents.

One survey reads 0% accepting: Pakistan 2001, where every valid answer is 1–4. `surveys_more.csv` gives it as 0.0 with its Wilson interval [0.0, 0.14]. The time model takes the count as it is.

The 23 are in no group or pooled result. Their numbers come only from their own surveys, plus the scale of the survey shocks and the offset prior described above. The who-changed, within-cohort, drift, offset, period-turn and birth-decade tables, the regions and the comparisons use the 55 only. None of the 55's numbers changed in version 0.4.

## Comparisons

**Our World in Data.** OWID publishes the share answering 1–4, with DK and no answer in the denominator, at wave-end years ("never_just_agg_homosexuality"). `owid_years.csv` takes each of its 288 cells for the 55 countries and steps from OWID's value to ours:
1. DK convention: our raw share among valid answers from the same pooled surveys (the median difference from OWID's complement is −2.4 points, and up to 38 where DK is common);
2. the correction of Sweden 1996's reversed coding;
3. smoothing: our curve at each survey's fieldwork year and program (median 1.3 points);
4. the program offset: the program-neutral level (median 3.0 points).

**Global Acceptance Index.** The Williams Institute's 2021 report (Flores 2021) gives 2017–2020 averages for 175 countries in its Table A.2. The report has no licence, so `gai_comparison.csv` copies none of its values. It gives our program-neutral trend averaged over the years of 2017–2020 inside each country's span, with the report's country name for joining. For the 52 countries with such years, the rank correlation with Table A.2, computed locally, is 0.93. The two measure different things: the index is a latent score pooled across surveys and items.

## Limits and risks

- It is one survey item. It is not a measure of safety, of legal rights or of how LGBTI people are treated.
- In countries where homosexuality is criminalized or dangerous, fear and refusal may bias the answers, and DK is more common.
- The 55 countries are those the WVS and EVS surveyed often enough, and the 23 more are those surveyed at least twice over 10 or more years. Together they aren't a sample of the world, and the equal-country means, which cover the 55, are not world figures.
- Saying homosexuality is "justifiable" isn't the same as supporting rights.
- Intervals are model-based and ignore clustering, so they are too narrow by the design effect.

## Layout and the PublicDataToolkit standard

This is a derived dataset, so PublicDataToolkit's STANDARD.md applies only in part. [dataset.yaml](dataset.yaml) names the dataset, its terms, its release and its tables. [sources.yaml](sources.yaml) lists every input. [provenance.json](provenance.json) gives the SHA-256 of every fit and input, the pdt commits, the DOIs and the git commit it was built from. The parts of the standard for publishers' metadata don't apply: variable records under `metadata/` (the codebook takes their place), `download.py`, the common-format parquet file, `pdt check`, and a data release (the tables are small and committed).

**Versions.** Patch: a fix that changes no published value beyond rounding, or documentation. Minor: new rows, columns or tables, or values that move because a fit or input was updated. Major: a change of definition, scale or key. See [CHANGELOG.md](CHANGELOG.md).

## Citation

Cite this dataset, and both survey files:

- Downey, Allen. 2026. Acceptance of homosexuality across countries, 1981–2023: estimates from the WVS and EVS trend files. Version 0.4.0.
- EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0, doi:10.4232/1.14021.
- Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris, E. Ponarin & B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set. Madrid, Spain & Vienna, Austria: JD Systems Institute & WVSA Secretariat. Version 4.0.0, doi:10.14281/18241.27. (This dataset uses the file released as v4.1.)

The drift table also uses United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024. CC BY 3.0 IGO.

## How to rebuild

You need the survey files from the publishers, the local repos pdt-wvs and pdt-evs, and the project's fits in `data/models/` (not distributed). Then, from the project root:

```
python scripts/build_estimates.py
python scripts/check_estimates.py
```

`scripts/gai_table_a2.py` reads the GAI report's Table A.2 into `data/gai/` for the rank correlation; without it the build skips that number.
