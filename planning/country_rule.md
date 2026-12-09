# The country rule: what "overlapping age ranges" means

Task 3. Written 2026-12-09 by Claude (blue), for review.

The plan selects countries with **at least 4 surveys asking F118, spanning at least 20 years, with overlapping age ranges**. It doesn't say how much overlap. This decides that.

## The facts

Each survey's age range is taken as its 5th to 95th percentile of age among valid F118 answers, so a few outliers don't set it. A country's common range is the youngest 95th percentile minus the oldest 5th percentile.

Run with pdt-wvs 9b1d150, pdt-evs cefd588 and the duplicate rule ([coverage notebook](../notebooks/coverage.ipynb)):
- 116 countries asked F118.
- 66 have at least 4 surveys spanning at least 20 years, before any age condition.

| Common age range required | Countries that pass |
|---|---|
| 25 years | 58 |
| 30 years | 58 |
| 35 years | 56 |
| 40 years | 50 |

**The eight countries that fail at 40 but pass at 30** are all long WVS series outside Europe: South Korea (7 surveys, 1982–2018), Mexico (7, 1981–2018), India (6, 1990–2023), China (6, 1990–2018), Brazil (5), Nigeria (5), Colombia (5) and Turkey (6). In each, one survey sets the limit:
- Brazil 1991 stops at age 55, its maximum;
- Mexico 1981 has its 95th percentile at 55;
- Nigeria 2000 at 50;
- China 2001's maximum is 65.

Their common ranges run from 19–50 (Nigeria) to 22–61 (Korea).

## Options

| | Rule | Countries | For | Against |
|---|---|---|---|---|
| A | A common range of 40 years | 50 | Wide overlap; cohorts are compared over most of adult life | Drops every long series in Asia, Latin America and Africa but Japan, Argentina, Chile and South Africa. The selection becomes mostly European because of one capped survey per country |
| B | 30 years | 58 | Keeps the long non-European series. 30 years (e.g. 21–55) still gives every cohort comparison its core adult ages | The comparisons rest on fewer ages in those countries |
| C | 30 years for the country, and analyses that need a wider range check each pair of surveys | 58 | As B; and a capped survey limits only the comparisons that involve it | A little more bookkeeping |

## Recommendation, revised after review

The first recommendation was C: a 30-year common percentile range across all surveys. The review found three problems:
- 30 was not tied to any analysis;
- percentiles aren't the sample's support;
- a common range across all surveys is the wrong test for a method that compares consecutive pairs.

It also found the rule let two surveys a year apart count as two time points. The rule now says what the analyses need.

**The rule:**
1. **Time points:** at least 4 surveys asking F118, in at least 4 distinct 5-year periods of fieldwork, spanning at least 20 years.
2. **Shared ages:** every consecutive pair of surveys shares at least 3 ten-year age bands, each with at least 50 valid answers in both surveys. Step 5 compares consecutive pairs on their shared ages, and Step 4's fixed-age comparisons use ten-year bands. Three bands (30 years, e.g. 30–59) is the smallest range that compares young, middle and older adults.
3. **No ages, no count:** surveys with no ages recorded don't count, since they can't enter age or cohort analyses. These are WVS Finland 1981, Hungary 1982 and South Korea 1982 ([issue 5](issues.md)).

**Result:** 55 of 116 countries pass.
- 26 pass within WVS alone, and 25 within EVS alone. 8 pass only with both programs combined: Albania, Armenia, Belarus, Bosnia and Herzegovina, Canada, Georgia, North Macedonia and Switzerland. Their series depend on the house effect ([duplicate_rule.md](duplicate_rule.md)).
- Countries that fail: 55 have fewer than 4 surveys; 3 span under 20 years; Croatia has only 3 distinct periods; Montenegro and Northern Ireland have pairs that share under 3 bands, because their samples are small.
- **Sensitivity:** the percentile rules give 58 countries (30 years) and 50 (40 years).

| Region (OWID) | Countries asked | Pass |
|---|---|---|
| Europe | 42 | 33 |
| Asia | 34 | 9 |
| Africa | 17 | 2 |
| North America | 10 | 3 |
| South America | 9 | 6 |
| Oceania | 2 | 2 |

**Selection.** The passing countries are mostly European and mostly long-surveyed, and Africa and Asia are thin. Any claim across countries describes these 55. Results are reported by region, and a pooled estimate states its weights (phase 2).

**Capped and young surveys.** These are flagged, not dropped:
- **Design-capped,** with the oldest respondent 65 or under: 6 surveys, among them Brazil 1991, China 2001, South Africa 1996 and Peru 2001.
- **Young,** with a 95th percentile under 60 but no cap: 23 surveys, among them all five of Nigeria's.

In pairwise comparisons they narrow only their own pairs. In phase 2's pooled cohort models a cap truncates cohorts, so phase 2 runs them three ways: with the capped surveys, without them, and restricted to age-matched windows.

## Review

A cold review by a Sonnet agent, 2026-12-09.

| # | Finding | Decision |
|---|---|---|
| 1 | The 30-year threshold isn't argued. | **Accepted.** The threshold is now 3 ten-year bands, tied to Steps 4 and 5. |
| 2 | Percentiles aren't support; use age cells with a minimum count. | **Accepted.** Ten-year bands with at least 50 valid answers. Five-year bands at 50 drop good series of about 1,000 respondents (Finland, Iceland, Hungary), so ten-year bands it is. |
| 3 | A common range across all surveys is the wrong test for a pairwise method. | **Accepted.** The test is every consecutive pair. |
| 4 | Surveys clustered in time count twice. | **Accepted.** At least 4 distinct 5-year periods are required. This drops Croatia. |
| 5 | Capped surveys in pooled cohort models; a design cap differs from a young sample. | **Accepted.** The two are split (6 design-capped, 23 young), and phase 2 runs the three variants above. |
| 6 | Selection bias toward European, long-surveyed countries. | **Accepted.** The table by region is above; claims are scoped and reported by region. The 8 countries that pass only with both programs are named. |
| 7 | Define the columns so the table reads without the notebook. | **Accepted.** [coverage.md](coverage.md) defines them. |
| 8 | The age condition barely binds below 35 years. | **Noted.** With pairwise bands it binds for 2 countries (Montenegro and Northern Ireland). The sample-size floor matters more than the width. |

## Decision

The revised rule, decided 2026-12-09: 55 countries.
