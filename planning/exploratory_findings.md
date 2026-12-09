# Findings of Steps 4 and 5

Results of 2026-12-09 from [`notebooks/exploratory.ipynb`](../notebooks/exploratory.ipynb) and [`notebooks/accounting.ipynb`](../notebooks/accounting.ipynb), with pdt 0.6.1, pdt-wvs 9b1d150 and pdt-evs cefd588. These are descriptive findings for review, not a post.

**Conventions:**
- **Countries:** the 55 the rule selects ([country_rule.md](country_rule.md)).
- **Outcome:** the share saying homosexuality is never or rarely justified (1–4), among those who answered ([outcome_choice.md](outcome_choice.md)).
- **Unit:** the survey at its fieldwork year, by program ([duplicate_rule.md](duplicate_rule.md)).
- **Flags:** Sweden 1996 is corrected ([issue 1](issues.md)). The four odd-scale surveys are flagged and left out of threshold work ([issue 4](issues.md)). India's item asks about "physical relations between people of the same sex", per pdt-wvs's note.

## 1. Almost everywhere, fewer people say "never or rarely justified"

- **The trend.** The share falls in 48 of the 55 countries, by a median of 10.7 points per decade. It is flat in 4 and rises in 3: Georgia, Albania and Armenia, which are already above 85%.
- **Fastest:** Taiwan, Switzerland, Chile, Iceland, Japan, Norway and Spain, all at 16–18 points per decade.
- **Slowest:** most post-communist countries outside central Europe (Russia, Romania, Ukraine, Belarus, North Macedonia, Bosnia and Herzegovina), plus Turkey, Nigeria and Peru.
- **The house effect.** Within countries both programs survey, EVS runs a median 4.1 points above WVS.

Figure: [`explore_all_countries.png`](../figures/explore_all_countries.png).

## 2. The movement goes through the middle of the scale, not only to the far end

In the chosen stories ([`explore_chosen_split.png`](../figures/explore_chosen_split.png)), as the 1–4 share falls, 5–6 grows first and 7–10 later:
- **Japan:** 5–6 is near 30% from 2000 to 2005, and 7–10 reaches 55% in 2019.
- **The United States:** 5–6 reaches about 28% by 2006–2011.

Where acceptance is high, 7–10 dominates: 62% in Spain 2017. This matches the ordinal view's finding that changes are a little larger at the upper cutpoints ([ordinal_view.md](ordinal_view.md)).

## 3. Older people are less accepting, but the age gap is shrinking

- **Direction.** In 313 of 320 surveys with ages, the 1–4 share rises with age, by a median of 4.5 points per 10 years.
- **Over time.** The median gradient falls by decade of fieldwork: 6.1 points per 10 years in the 1980s, then 5.2, 4.1 and 3.5, and 2.2 in the 2020s.
- **Not only floors and ceilings.** The gradient is largest where the share is near 50%, and small near 0% and 100% ([`explore_age_gradient.png`](../figures/explore_age_gradient.png)). Part of the shrinking comes from levels moving toward the floor, but it holds in the middle too. Among the 131 surveys with a 1–4 share between 30% and 70%, the median gradient by decade is 7.7, 7.1, 5.9 and 4.9 from the 1980s to the 2010s; the 2020s have only 3 such surveys.

## 4. At a fixed age, the decline is as fast among the old as among the young

This is the comparison that needs no identifying assumption.
- **The rates.** The median change per decade is −10.2 points at ages 25–34 and −11.0 at ages 55–64.
- **Both ages.** 46 of 55 countries fall at both ages. The two rates correlate at 0.76 across countries.

People aged 55–64 in 2017 were much more accepting than people aged 55–64 in 1990 ([`explore_fixed_age.png`](../figures/explore_fixed_age.png)). Since those are different cohorts, this alone doesn't separate cohort from period. But change is not confined to the young.

## 5. Most change happens within cohorts; replacement is smaller but steadier

The accounting covers 230 consecutive same-program pairs in 55 countries, with a median gap of 9 years. Of these, 189 pairs aren't saturated ([`accounting_pairs.png`](../figures/accounting_pairs.png)).

**Over the 189 unsaturated pairs:**
- **Within cohorts:** 62% of the total change. The cohorts present in both surveys changed their answers.
- **Replacement:** the rest, 38% (entry 21%, exit 17%).
- **Robustness:** the within share is 60% with DK counted as 1–4, 64% with DK counted as 5–10, and 68% on the logit scale.
- **Per year:** the medians are −0.66 points within cohorts and −0.35 from replacement.

**The two parts differ in kind:**
- **Replacement is steady.** It points toward acceptance in 185 of 189 pairs, and its interval excludes zero in 89%. Entering cohorts are more accepting than the ones they replace, nearly everywhere.
- **Within-cohort change is larger and goes both ways.** It points toward acceptance in 141 of 189 pairs. In 37 pairs across 29 countries, cohorts became less accepting, with an interval that excludes zero. These are mostly post-communist countries in the 2000s (Albania, Belarus, Bulgaria, Czechia, Estonia, Serbia, Slovenia, Ukraine, Russia EVS 1999–2008), plus recent reversals: Chile 2012–18, South Korea 2010–18, Taiwan 2012–19, Peru 1996–2001 and 2012–18.

**Limits.** Within-cohort change mixes aging and period, and replacement mixes cohort and age. Composition, mortality and migration are in both. This is accounting, not mechanism. The per-pair split understates replacement over long spans, because few cohorts enter or leave in 9 years. Summed along a country's chain of pairs, replacement in Japan (1981–2019) is −24.8 points against −37.5 within cohorts.

## 6. The chosen stories

Chosen by the author, not by a rule. Figures: [`accounting_chosen.png`](../figures/accounting_chosen.png) and [`explore_lexis_chosen.png`](../figures/explore_lexis_chosen.png).

| Country | Story | Change in the 1–4 share | Within cohorts | Replacement |
|---|---|---|---|---|
| United States | Steady decline, from 78% (1982) to 29% (2017); flat from 1999 to 2006, then falling again | WVS 1995–2017: −30.2 | −23.2 | −7.0 |
| Spain | The fastest large decline in Europe: 74% (1981) to 20% (2017); EVS 1990–99 alone, −27 | EVS 1981–2017: −56.8 | −37.1 | −19.7 |
| Japan | The fastest steady decline in one program: 78% (1981) to 20% (2019). The age gradient was large; in 2019, 5% of people in their 20s say 1–4, against 40–56% at 70 and over | WVS 1981–2019: −62.3 | −37.5 | −24.8 |
| Poland | Post-communist, slow and steady: 89% to 59%; replacement is a large share | EVS 1990–2017: −30.1 | −17.5 | −12.6 |
| Russia | Post-communist and flat since 1999 at about 80%. In the EVS pairs, cohorts became less accepting while replacement pushed the other way | WVS 1990–2017: −16.5; EVS 1999–2017: +0.5 | −9.6; +6.3 | −6.9; −5.7 |
| Peru | No trend: 66, 75, 61 and 73%. The swings are within cohorts, with almost no replacement, which looks like period change or sample differences | WVS 1996–2018: +7.1 | +9.5 | −2.4 |

## 7. Measurement findings along the way

- **Hungary 1998–99.** The two programs' surveys disagree by 31 points ([issue 6](issues.md)). EVS 1991–1999 gives Hungary's largest within-cohort reversal (+15.4), which may not be real.
- **Self-administered modes.** 15 surveys answered at least 20% by web or mail, all from 2009 on and all in countries with low levels (4–29% saying 1–4). In the trajectories, a jump at a self-administered survey isn't obvious (marked ▲), but this hasn't been tested.
- **DK.** It changes by more than 5 points between consecutive surveys in 65 of 268 pairs. The bounds above show it doesn't change the overall split.

## For phase 2

- **The split.** The within-cohort share of change (about 60–70%) is the quantity phase 2 has to attribute to aging or period. The fixed-age comparisons and the shrinking age gradient suggest period change is large, but that needs a model with assumptions.
- **The house effect.** A program term is needed (median 4.1 points), with care in post-communist countries, where the gaps are largest and the reversals cluster.
