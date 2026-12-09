# The rule for duplicate surveys and duplicate cases

Task 3, written for Task 2's variations. Written 2026-12-09 by Claude (blue). This is a decision, to be reviewed by an agent and then recorded.

The analysis decides two things: what to do where the WVS and the EVS both surveyed a country in one wave, and what to do with the respondents EVS flags as duplicates.

Every number below comes from the IVS built from pdt-wvs 7c2f0a7 and pdt-evs cefd588, with F118 in 1–4 and OWID's denominator. Sweden 1996 is flagged; see [issue 1](issues.md).

## What OWID does

OWID pools. Every respondent of every survey in a (country, wave year) cell goes into one mean weighted by S017, and the flagged cases stay in. Each survey's S017 sums to its sample size within 3% (all 466 surveys), so pooling weights each survey by its N.

## What the data show

**Duplicate surveys.** OWID's wave-year cells combine more than one survey in 37 places:
- 36 combine a WVS and an EVS survey;
- one combines Colombia's two WVS wave-3 surveys (1997 and 1998, which share S024).

In 5 of the 36, the two surveys share a fieldwork year: Czechia 1991, Spain 1990, Romania 2018, Russia 2017 and Ukraine 2020. In the rest they are 1–5 years apart.

**The two programs disagree, systematically.** In 30 of the 36 WVS–EVS cells, EVS has the higher share ("never or rarely justified"), by 7.7 points on average. Surveys years apart can differ through real change, so the evidence is split by timing (revised after the review):

| Timing | Cells | EVS higher | Mean gap | Mean gap, age-standardized |
|---|---|---|---|---|
| Same fieldwork year | 5 | 5 | 11.2 | 10.8 |
| EVS later | 22 | 18 | 8.7 | 8.5 |
| EVS earlier | 9 | 7 | 3.1 | 3.3 |

- **Same-year cells** carry the strongest evidence: EVS is higher in all five, by 2.5 to 20.2 points.
- **EVS-later cells** point the same way. Change toward acceptance would make the later EVS lower, yet it is higher in 18 of 22.
- **EVS-earlier cells** have the smallest gap, where time alone would make EVS higher.

So the gap isn't a time trend. It survives standardizing for age (four age bands, weighted to the cell's pooled age mix), and it doesn't come from DK handling: dropping DK and no answer leaves a mean gap of 7.3, and the DK shares differ by under 1 point.

Largest gaps:

| Cell | WVS | EVS | Gap (EVS − WVS) |
|---|---|---|---|
| Serbia, wave 2010 | 2006: 45.5 | 2008: 86.0 | +40.5 |
| Serbia, wave 2022 | 2017: 55.1 | 2018: 81.3 | +26.3 |
| Slovenia, wave 2010 | 2005: 36.9 | 2008: 57.3 | +20.4 |
| Czechia, 1991 (same year) | 37.8 | 58.0 | +20.2 |
| Spain, 1990 (same year) | 45.9 | 61.9 | +16.0 |
| Ukraine, 2020 (same year) | 60.8 | 73.2 | +12.4 |

Some surveys behind the large gaps look odd, and need Step 1's documentation before the gap is read as a house effect:
- **Czechia WVS 1991** puts 13% at 6 and 4% at 5. Every other survey heaps at 5, so the mid-point here may be shifted.
- **Serbia WVS 2006** has 36% at 1, against 79% in EVS 2008. Its age gradient is near zero (+0.03), against −0.06 to −0.21 in Serbia's other surveys.

Neither looks reversed, but both are flagged for the ordinal view and the documentation.

The rest look like house effects. Mode, translation, the item's place in the questionnaire and the show card could each cause one, and Step 1's documentation of mode and wording is where to look. Whatever the cause, the cohort-replacement question rests on change over time, so these gaps are central to it.
- **Pooling hides the gap.** In a pooled cell it averages away.
- **Switching programs fakes change.** A country whose series moves from one program to the other gets a step that isn't change in attitudes.

**Duplicate cases (S036).** EVS flags a respondent if "a defined set of answers ... is identical to that of another respondent". There are 578 flagged respondents:
- 528 in the United States in 1982;
- 42 in Latvia in 2008;
- 2 each in four other surveys.

Dropping them changes the share by 0.02 points in US 1982 and 0.2 in Latvia 2008. The WVS file has no such flag.

## Options

**Duplicate surveys:**

| | Rule | For | Against |
|---|---|---|---|
| A | Pool respondents by wave year (OWID) | Reproduces OWID; one number per cell | Hides a systematic gap; tied to wave years, which the analysis doesn't use (Step 4 uses fieldwork years) |
| B | Keep every survey as its own observation, at its fieldwork year, labeled by program | No information lost; the house effect stays visible and can be modeled; no rule needed for which survey to keep | Two points in some country-years; trajectories must show program |
| C | One program per country: keep the program with more surveys of that country, and drop the other's | Smooth series with no program switches | Throws away about a quarter of the European surveys; the choice of program sets the level |
| D | Average the surveys' shares equally | Simple | Ignores sample size, and hides the gap like A |

**Duplicate cases:**

| | Rule | For | Against |
|---|---|---|---|
| a | Keep the flagged cases (OWID) | Reproduces OWID | Keeps cases the publisher says may be fabricated or duplicated |
| b | Drop them | Follows the publisher's flag | Applies to EVS only, since the WVS has no flag. The effect is at most 0.2 points |

## Recommendation

**B and b.**

- **The unit is the survey,** identified by (S001, S025), placed at its fieldwork year (S020) and labeled WVS or EVS. No survey is dropped for being a "duplicate".
- **Descriptive outputs** (Steps 4 and 5) show the two programs' points separately, as distinct markers in one country's trajectory. Any summary that needs one number per country-year combines surveys only when they share a fieldwork year, by pooling respondents as OWID does, and says so.
- **Phase 2's models** carry a program term (a house effect), identified by within-country contrasts: country effects plus country trends, with the same-year cells as the cleanest contrast. The program term may vary by region; the gaps are largest in post-communist countries, and they may be multiplicative on the logit scale rather than additive.
  - Run the models with and without the term, and on single-program subsets (EVS only, WVS only).
  - Model at the respondent level with S017 and survey effects, clustered by survey (S001, S025). Don't pool before modeling.
  - The cohort and period estimates are conditional on how the house effect is modeled, and the phase-2 plan says so.
- **Coverage** (Step 2) counts surveys from both programs. The country rule (at least 4 surveys spanning at least 20 years) applies to all surveys. The table also reports each program separately and marks countries that pass only with both programs combined. Phase 2 applies the rule within a program as a sensitivity check.
- **Flagged cases** (S036 = 1) are dropped from every analysis except the OWID reproduction and its variations, which keep OWID's choice. The number dropped is reported.
  - The rule is asymmetric, since the WVS has no flag. A cheap check of identical response patterns in the WVS can come later if needed.
  - S017 isn't rescaled after the drop; the change in a survey's weight sum is at most 4%, in Latvia 2008.
- **Sweden 1996** is used as published and flagged in every output until the correction in pdt-wvs lands.

For the variations in Step 3, "the duplicate rule varied" means B: one point per survey at its fieldwork year, compared with OWID's pooled cell. It reports how much the published picture changes, not only the gap. Colombia's two WVS wave-3 surveys become two points a year apart in one program. The effect on the cohort and period decomposition is a phase-2 comparison, A against B.

## Review

A cold review by a Sonnet agent, 2026-12-09, agreed with the recommendation, B and b, as the default. It said the evidence first offered, 23 of 37 cells beyond 3 standard errors, didn't establish a house effect.

| # | Finding | Decision |
|---|---|---|
| 1 | Cells years apart differ through real change, and the standard errors ignore design effects, so the 3-SE count isn't evidence. | **Accepted.** Replaced by the gap by timing, with the same-year cells as the headline. |
| 2 | "A time trend would make EVS lower" is unsupported. Some EVS surveys are earlier, and trends aren't monotone. | **Accepted.** Tabulated by timing: same year +11.2 (5 of 5 cells), EVS later +8.7 (18 of 22), EVS earlier +3.1 (7 of 9). Interpolating within countries is left to phase 2. |
| 3 | Alternative explanations: composition, weights, item context and mode, coding errors, response style. | **Partly done.** The gap survives age standardization. Two odd surveys (Czechia WVS 1991, Serbia WVS 2006) are flagged. Education standardization, mode and wording wait for Step 1's documentation, and response style for the ordinal view. |
| 4 | The house effect is hard to identify: program and time are collinear, and the effect may vary by region or work on the logit scale. | **Accepted for phase 2.** Within-country contrasts, a region-varying term, the logit scale, and leave-one-country-out are recorded above. |
| 5 | Program is confounded with region, and with the cohort and period estimates. | **Accepted for phase 2.** Models are run with and without the term and on single-program subsets. |
| 6 | Pooling same-year surveys weights by N; it's better to model respondents with survey effects. | **Accepted.** Pooling is only for one-number summaries and is labeled as weighting by N. Models use respondents. |
| 7 | The country rule can be passed only through two programs combined. | **Accepted.** Coverage marks such countries; a within-program rule is a sensitivity check. |
| 8 | The S036 rule is asymmetric, and dropping cases changes the weight sums. | **Accepted.** Both are stated; the effect is at most 0.2 points. |
| 9 | The variation should show the change in the picture and in the decomposition, not just the gap. | **Accepted.** The picture is shown here; the decomposition is compared in phase 2. |
| 10 | Say what happens to Colombia's two surveys. | **Accepted.** |

## Decision

**B and b, as recommended,** decided 2026-12-09 after the review. The unit is the survey at its fieldwork year, labeled by program. Flagged EVS cases are dropped outside the OWID reproduction. The house effect is carried into phase 2 as a modeling question, not resolved by choosing a program.
