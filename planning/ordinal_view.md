# The ordinal view of F118

Plan, Step 3. Results of 2026-12-09 from [`notebooks/ordinal_view.ipynb`](../notebooks/ordinal_view.ipynb), with pdt 0.6.1, pdt-wvs 9b1d150 and pdt-evs cefd588.

**Setup:**
- The unit is the survey at its fieldwork year: 449 surveys with 100 or more valid answers. 17 surveys didn't ask F118.
- EVS's 578 flagged duplicate cases are dropped.
- Sweden 1996 is corrected ([issue 1](issues.md)).
- Shares are of valid answers, 1–10.

The per-survey distributions are in `data/f118_distributions.csv`, which is gitignored. Figures:
- [`figures/f118_mass_1_10.png`](../figures/f118_mass_1_10.png)
- [`figures/f118_shapes.png`](../figures/f118_shapes.png)
- [`figures/f118_threshold_profile.png`](../figures/f118_threshold_profile.png)

## Mass at 1 and 10

The scale is used mostly at its ends. 1 and 10 together take a median of 60% of valid answers.

- **At 1** ("never justifiable"): a median of 52%, from 2% to 100%. Over half the respondents answer 1 in 231 of 449 surveys.
- **At 10:** a median of 5%. Over half answer 10 in 17 surveys.
- **Both ends above 20%:** 29 surveys, where opinion is split between the two ends.

So "exactly 1" carries most of what 1–4 measures, and it tracks 1–4 closely ([outcome_variants.md](outcome_variants.md)). In the most accepting countries, the action is at 10. The figure of the latest survey in 16 countries shows the shapes:
- Iceland 2017: 75% at 10;
- Brazil 2018: 34% at 1, 19% at 5 and 22% at 10;
- Egypt 2001: 100% at 1.

## Heaping

**At 5.** Respondents heap at 5, the nearest thing to a middle on a 1–10 card. The share at 5 is a median 3.0 times the mean of 4 and 6 in EVS surveys, and 2.5 times in WVS surveys.

**At 6.** 26 surveys have more at 6 than at 5:
- Slovenia's five surveys, WVS and EVS;
- Czechia and Slovakia 1990–91 (WVS);
- Canada, Malta and the Netherlands 1990 (EVS);
- Mexico and Turkey 1990;
- Vietnam 2020;
- Cyprus 2006, Iraq 2018, Malaysia 2018 and Romania 2018;
- a few with almost no middle answers (Jordan, Nigeria, Pakistan, Qatar, Rwanda, Zimbabwe);
- Sweden 1996 after the correction.

Sweden is the clue. With its codes reversed, the heap moves from 5 to 6, as it would if respondents heaped at the card's own "5" on a card printed from 10 to 1. A heap at 6 may therefore mark a card printed in reverse that was harmonized correctly. Czechia WVS 1991, one of the large WVS–EVS gaps ([duplicate_rule.md](duplicate_rule.md)), is one of them.

Whether the card's direction moves answers is a measurement question for Step 1's documentation. The heap location is a cheap way to find the surveys to check.

**Empty categories.** Four WVS surveys use only some of the ten codes:
- Korea 1990: only 1, 6 and 10;
- India 2006: 1, 4, 6, 8 and 10;
- Venezuela 2021: 1, 3, 5, 8 and 10;
- India 2001: mostly odd codes.

These look like shorter scales mapped onto 1–10, so thresholds mean something different there. Logged as [issue 4](issues.md). Four more surveys have one empty high category (8 or 9) in an otherwise extreme distribution, which is unremarkable.

## Shapes across countries

The shapes differ beyond a shift along one scale. The most rejecting surveys are J-shaped, with almost everything at 1. The most accepting are J-shaped the other way, with the mode at 10. In between, 115 of the 449 surveys have three modes, at 1, 5 and 10, each a local peak with at least 10% of answers.

A single latent variable cut at fixed thresholds can produce all three, since end categories absorb wide stretches of the latent scale. The DK share differs too: up to 15% in Brazil 2018, and near 0 in many surveys.

## Do the thresholds move together?

This takes consecutive surveys of a country in the same program, 294 pairs, with 219 shifts larger than 0.25 logits. For each pair, it measures the change in each cumulative logit, logit P(F118 ≤ k) for k = 1…9.

- **Direction.** In 84% of the larger shifts, all nine cumulative logits move the same way; in 65% of all pairs.
- **Size.** Oriented toward acceptance, the median change is nearly constant across cutpoints: −0.67 logits at k = 1–5, −0.71 to −0.74 at k = 6–9. This is the proportional-odds pattern that one latent dimension with a fixed response scale predicts.
- **The departure.** It is small, and in one direction: changes are somewhat larger at the upper cutpoints. The median ratio of the shift at k = 1 to the shift at k = 9 is 0.72. So movement into 10 is a little larger than movement out of 1.

For the outcome: the binary thresholds at the rejecting end (1–4, exactly 1) and the accepting end (7–10) mostly tell one story, and an ordinal model with shared cutpoints fits the typical change. The departures are where a threshold choice matters:
- the upper cutpoints moving faster;
- the 16% of larger shifts that don't move together;
- the surveys with odd scales or a heap at 6.

Phase 2's test of a shared scale across countries (country-specific cutpoints) is still needed. This is within-country change only.
