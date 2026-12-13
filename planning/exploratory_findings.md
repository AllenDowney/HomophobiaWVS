# Findings of Steps 4 and 5

Results of 2026-12-09 from [`notebooks/exploratory.ipynb`](../notebooks/exploratory.ipynb) and [`notebooks/accounting.ipynb`](../notebooks/accounting.ipynb), with pdt 0.6.1, pdt-wvs 9b1d150 and pdt-evs cefd588. These are descriptive findings, revised after a cold review (triage at the end). They are not a post.

**Conventions:**
- **Countries:** the 55 the rule selects ([country_rule.md](country_rule.md)).
- **Outcome:** the share saying homosexuality is never or rarely justified (1–4), among those who answered ([outcome_choice.md](outcome_choice.md)).
- **Unit:** the survey at its fieldwork year, by program ([duplicate_rule.md](duplicate_rule.md)).

**Flags:**
- Sweden 1996 is corrected ([issue 1](issues.md)).
- Hungary EVS 1999 is kept but flagged: its whole justifiability battery reads less accepting, cause unknown ([issue 6](issues.md)).
- The four odd-scale surveys are left out of threshold work ([issue 4](issues.md)).
- India's item asks about "physical relations between people of the same sex", per pdt-wvs's note.

**Intervals** are 95%, from the Kish effective N of the weights, or a respondent bootstrap. Both ignore strata and PSUs, which the files don't have, so they are too narrow by the design effect. Counts of "intervals excluding zero" below are generous, and with about 190 pairs some would exclude zero by chance.

## 1. Almost everywhere, fewer people say "never or rarely justified"

- **The trend.** The share falls in 48 of the 55 countries, by a median of 10.7 points per decade. It is flat in 4 and rises in 3: Georgia, Albania and Armenia, which are already above 85%. Each country's rate comes from a fit of its survey shares on year, with a program term where both programs surveyed it.
- **Fastest:** Taiwan, Switzerland, Chile, Iceland, Japan, Norway and Spain, all at 16–18 points per decade.
- **Slowest:** most post-communist countries outside central Europe (Russia, Romania, Ukraine, Belarus, North Macedonia, Bosnia and Herzegovina), plus India, the Philippines, Turkey, Nigeria and Peru.
- **The house effect.** Within countries both programs survey, EVS runs a median 4.1 points above WVS. The per-country estimates are noisy, from −11.7 (Albania) to +27 (Serbia), because program and year are partly collinear. The same-year gap in Spain 1990 is 14 points.

Figure: [`explore_all_countries.png`](../figures/explore_all_countries.png).

## 2. The movement goes through the middle of the scale, not only to the far end

In the chosen stories ([`explore_chosen_split.png`](../figures/explore_chosen_split.png)), as the 1–4 share falls, 5–6 grows first and 7–10 later:
- **Japan:** 5–6 is near 30% from 2000 to 2005, and 7–10 reaches 55% in 2019.
- **The United States:** 5–6 reaches about 28% in 2006–2011.

Where acceptance is high, 7–10 dominates: 62% in Spain 2017. This matches the ordinal view's finding that changes are a little larger at the upper cutpoints ([ordinal_view.md](ordinal_view.md)).

## 3. Older people are less accepting, and within a country the age gap is roughly stable

**Direction.** In 313 of 320 surveys with ages, the 1–4 share rises with age, by a median of 4.5 points per 10 years (`data/age_gradients.csv`). On the current set, without the three odd-scale surveys, it is 311 of 317 (recounted 2026-12-13, [scripts/age_gradient_count.py](../scripts/age_gradient_count.py)).

**Across all surveys,** the median gradient falls by decade of fieldwork: from 6.1 points per 10 years in the 1980s to 2.2 in the 2020s. Among the 131 surveys with a 1–4 share between 30% and 70%, it falls from 7.7 to 4.9 through the 2010s.

**Within countries, it barely moves.** Each country's gradient fitted on year changes by a median of −0.18 points per decade, and shrinks in only 30 of 55 countries. So the decline across decades comes mostly from which countries were surveyed in which decade, and from floors. The gradient is largest where the share is near 50% ([`explore_age_gradient.png`](../figures/explore_age_gradient.png)).

## 4. At a fixed age, the old change as fast as the young

This is the comparison that needs no identifying assumption. It compares the 1–4 share among people aged 25–34, and among people aged 55–64, across surveys of the same country.

| Scale | Ages 25–34, per decade | Ages 55–64, per decade | Young faster in |
|---|---|---|---|
| Points | −10.2 | −11.0 | 21 of 55 countries |
| Logits | −0.56 | −0.71 | 18 of 55 countries |

- **Both ages.** 46 countries fall at both ages, and the two rates correlate at 0.76.
- **Floors.** Points understate change among the young, who are near the floor in the most accepting countries: in Japan 2019, 5% of people in their 20s say 1–4. The logit scale removes that. On it, the older group changes faster.
- **Consistent with section 3:** if both ages fall at about the same rate, the gap between them stays about the same within a country.
- **The limits.** At a fixed age, a later survey holds later cohorts, so this comparison mixes cohort and period. The two ages also come from slightly different sets of surveys: cells need at least 50 answers. Figure: [`explore_fixed_age.png`](../figures/explore_fixed_age.png).

## 5. Somewhat over half of the change happens within cohorts

The accounting covers 230 consecutive same-program pairs in 55 countries, with a median gap of 9 years. Of these, 189 pairs aren't saturated ([`accounting_pairs.png`](../figures/accounting_pairs.png)). Each pair uses the ages both surveys cover, clamped to the ages observed.

**Over the 189 unsaturated pairs:**
- **Within cohorts:** 56% of the total change. The cohorts present in both surveys changed their answers.
- **Replacement:** 44% (entry 26%, exit 17%).
- **Robustness:** 54% with DK counted as 1–4, and 58% with DK counted as 5–10. The stay-group logit change is 63% of the total logit change. That is a ratio, not a split, since logit changes don't add.
- **Per year of the gap:** the medians are −0.61 points within cohorts and −0.45 from replacement.

**Mode and design.** The recorded interview mode changes in 59 of the 189 pairs. Most are "face to face", the code for every WVS survey in waves 1–6 and every EVS survey to 1999, becoming CAPI or PAPI. That is an interview either way, but it changes with the wave and its questionnaire.
- In pairs with a mode change, the within share is 38%. In pairs without, it is 61%.
- So the size of the within term depends on comparisons that are clean of design changes. The 61% figure for pairs without a mode change is the better estimate.

**Replacement points toward acceptance in 186 of 189 pairs.** That is close to built in: where the young are more accepting at every date, entering cohorts are below the average almost by construction. It confirms the age gradient, not a cohort effect.

**Within-cohort change mostly points toward acceptance** (138 of 189 pairs). In 28 unsaturated pairs in 22 countries, cohorts became less accepting, with an interval that excludes zero. Of these:
- **15 coincide with a change in recorded mode.** Among them are the EVS 1999–2008 pairs in Belarus, Czechia, Estonia, Lithuania, Russia and Slovenia, Chile 2012–18, South Korea 2010–18, Taiwan 2012–19 and Peru 2012–18.
- **13 don't.** These include Albania, Belarus, Bulgaria and North Macedonia (EVS 2008 onward, all PAPI), Germany WVS 2006–13, Japan 1981–90, Peru 1996–2001, Serbia 1996–2001 and Ukraine WVS 2006–11.

These reversals may reflect mode or design, not only attitudes.

**DK.** Some surveys record no DK at all: Canada 2020, Colombia 2018, Czechia 1991, Mexico 1981, Nigeria 2000 and 2012, the Philippines 2019, South Korea 2005 and 2018, Taiwan 2019 and Ukraine 2011. That suggests DK wasn't offered or was coded away. The DK bounds change the sign of the within term in some pairs.

**Limits.** Within-cohort change mixes aging and period, and replacement mixes cohort and age. Composition, mortality and migration are in both. This is accounting, not mechanism.

Summed along a country's chain of pairs, the terms don't equal the change from the first survey to the last: each pair has its own age window, so one pair's end isn't the next pair's start. The chained sums below are sums of the pairs, not end-to-end changes.

## 6. The chosen stories

Chosen by the author, not by a rule. Each line is one program's chain of consecutive pairs (`data/accounting_pairs.csv`). Figures: [`accounting_chosen.png`](../figures/accounting_chosen.png) and [`explore_lexis_chosen.png`](../figures/explore_lexis_chosen.png).

| Country | What the data show | Chained change | Within cohorts | Replacement |
|---|---|---|---|---|
| United States | WVS: 59% (1995) to 29% (2017), flat from 1999 to 2006. EVS 1982 and 1990 (78%, 68%) are the other program. The 2017 survey was web-based | WVS 1995–2017: −30.2 | −23.2 | −7.0 |
| Spain | A large decline in both programs: EVS 74% (1981) to 20% (2017), with −27 in 1990–99 alone; WVS 49% (1990) to 15% (2011). In 1990 the two programs differ by 14 points | EVS: −55.8; WVS: −35.2 | −29.5; −22.8 | −26.3; −12.4 |
| Japan | Fast but uneven: +2.7 in 1981–90, −31 in 1990–2000, −3.7 in 2005–10, then −22.9 in 2010–19. The 2019 survey was by mail. In 2019, 5% of people in their 20s say 1–4, against 40–56% at 70 and over | WVS 1981–2019: −62.3 | −37.5 | −24.8 |
| Poland | A decline with a pause: EVS 88% (1990), 74–75% in 1999–2008, then 59% (2017), when the mode changed from PAPI to CAPI. WVS falls more evenly | EVS: −30.1; WVS: −27.5 | −17.5; −16.5 | −12.6; −11.0 |
| Russia | A decline from 95% (1990) to 79% (2006), then flat (WVS 2006–17: 78%). The EVS pairs show cohorts becoming less accepting (+3.9 in 1999–2008, with a mode change; +2.3 in 2008–17), offset by replacement. WVS shows no reversal | WVS: −16.2; EVS: +0.5 | −7.6; +6.3 | −8.6; −5.7 |
| Peru | No trend: 66, 75, 61 and 73%. The swings are within cohorts, and young adults answer about like everyone else, so replacement adds little. The 2018 survey changed mode. Period change, sample differences or design could each produce it | WVS 1996–2018: +6.9 | +13.3 | −6.4 |

**Hungary,** not a chosen story, rests on one flagged survey. With EVS 1999, its EVS chain shows +15.4 within cohorts in 1991–99 and −23.2 in 1999–2008. Without it, the EVS chain from 1991 to 2008 is a decline (−12.1: −4.5 within cohorts, −7.6 replacement).

## 7. Other measurement notes

- **Self-administered modes.** 15 surveys answered at least 20% by web or mail, all from 2009 on and all in countries with low levels (4–29%). They are marked ▲. The Japan 2019 drop coincides with one; the effect of mode isn't tested here.
- **DK changes.** Between consecutive surveys of one program, DK changes by more than 5 points in 55 of 236 pairs, and by more than 10 in 9.

## For phase 2

- **The quantity to explain.** The within-cohort share of change, about 55–60%, or 61% in pairs without a design change. Phase 2 has to attribute it to aging or period. The fixed-age comparisons point to large period change, but that needs a model with assumptions.
- **Program and design terms.** A program term is needed (median 4.1 points), and so is a term for wave or design changes, which this accounting can't separate from attitude change. Care is needed in post-communist countries, where the gaps and the reversals cluster.

## Review

A cold review by a Sonnet agent, 2026-12-09, checked this document against the code, the CSVs and the figures, given the plan but not the conclusions. It verified:
- the accounting identity (to 4e-14 in all 230 pairs);
- the pair counts;
- the shares in section 1;
- the chain sums;
- the figures for the chosen stories.

| # | Finding | Decision |
|---|---|---|
| 1 | The shared age range started at 10, though respondents are 15 or older. So in 36 pairs the entering group was empty, people coming of age during the gap counted as "stay", and the within share was inflated (84% in those pairs). | **Accepted; fixed.** The range is clamped to ages observed in both surveys. No pair now has an empty entering group. The within share fell from 62% to 56%. The DK bounds are 54–58%, and the logit fraction 63%. All numbers above are recomputed. |
| 2 | The intervals weren't described; they ignore clustering. Replacement's sign is nearly guaranteed by the age gradient. | **Accepted.** Intervals are described at the top. Replacement's sign is stated as confirming the gradient, not a cohort effect. |
| 3 | Sections 3 and 4 were in tension: a shrinking age gap against old and young falling at the same rate. The comparison isn't floor-safe. | **Accepted; resolved.** Within countries, the gradient barely changes (−0.18 per decade); the shrinking across decades is country mix and floors. The fixed-age rates are also given in logits, where the old change faster. |
| 4 | Many reversals coincide with mode changes, and the counts mixed denominators. | **Accepted.** Pairs carry their recorded modes. The within share is 38% with a mode change and 61% without. Reversals are counted on the 189 unsaturated pairs (28, of which 15 change mode), with that caveat stated. |
| 5 | Stories overreached: the US mixed programs; chained sums aren't end-to-end; Japan "steady" and Poland "slow and steady" were wrong; Russia's reversal is EVS-only; Peru's lack of replacement was the method artifact of finding 1. | **Accepted.** All six are rewritten from the corrected run. After the fix, Peru's replacement is small but no longer zero by construction. |
| 6 | The DK count didn't reproduce. | **Accepted.** Restated on one denominator: 55 of 236 consecutive same-program pairs. |
| 7 | The "slowest" list left out India and the Philippines. | **Accepted.** Added. |
| 8 | The logit "share" isn't a split. | **Accepted.** Renamed: the stay-group logit change as a fraction of the total logit change. |
| Main | Hungary EVS 1999 (issue 6, pdt-evs 6e57dc1). | Flagged in figures (×). Hungary is reported with and without it, and section 6 says it drives Hungary's reversal. |
