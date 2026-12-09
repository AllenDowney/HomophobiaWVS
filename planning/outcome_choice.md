# The outcome for Steps 4 and 5

Written 2026-12-09 by Claude (blue), for review. The plan held this choice until the distributions were seen ([ordinal_view.md](ordinal_view.md), [outcome_variants.md](outcome_variants.md)).

## What the evidence says

- **The ends dominate.** 1 and 10 take a median of 60% of valid answers, and over half answer 1 in 231 of 449 surveys.
- **The thresholds tell one story.** Within a country and program, changes move all nine cumulative logits the same way in 84% of the larger shifts, with a nearly constant size. 1–4, exactly 1 and 7–10 agree on rankings (ρ ≈ 0.97) and directions (91%). The middle, 5–6, doesn't.
- **DK matters for level only where it's large.** It is a median 3.8% of respondents. Dropping it moves a few non-European surveys by 10–32 points, but changes rankings and directions very little.
- **Some surveys have odd scales.** Four use a shortened scale ([issue 4](issues.md)), and 26 heap at 6. Binary thresholds near the middle are the most exposed; 1 and 10 the least.

## Options

| | Outcome | For | Against |
|---|---|---|---|
| A | OWID's: 1–4 among valid answers plus DK and no answer | Comparable with OWID's published chart | DK counts as "not intolerant", which mixes nonresponse with attitude, and DK varies by country and mode |
| B | 1–4 among valid answers (DK and no answer excluded) | The same threshold as OWID, with nonresponse separate; robust to heaping at 5 or 6 | Differs from OWID where DK is large |
| C | Exactly 1, among valid answers | The modal answer; the least exposed to scale oddities | Saturates near 100% in the least accepting countries, and drops information |
| D | The mean of 1–10 | Uses the whole scale | Treats an ordinal scale as interval; sensitive to heaping and to the odd scales |

## Recommendation

**B as the primary outcome,** "never or rarely justified (1–4), share of those who answered", for every figure and for the accounting in Step 5.

**Companions** in the fixed-age comparisons and trajectories:
- **10, "always justifiable",** the accepting end, where the ordinal view found change a little faster;
- **the DK and no-answer share,** reported separately, so nonresponse isn't hidden.

Each country figure also shows OWID's A as a dashed line where it differs from B by more than 2 points, so the link to the published chart stays visible.

The full distributions (Step 4) are shown as they are, without a threshold. Phase 2 decides between a binary and an ordinal model.

## Review

A cold review by a Sonnet agent, 2026-12-09, agreed with B as the primary outcome, with the full distributions in Step 4 and the binary-versus-ordinal choice left to phase 2.

| # | Finding | Decision |
|---|---|---|
| 1 | Excluding DK makes B conditional on answering. A falling DK share can move B with no change in attitude, and DK differs by age and wave. | **Accepted.** Step 5 reports bounds: DK counted as 1–4 (OWID's A), and DK counted as 5–10. Cells with DK over 10% are flagged. B is described as "among those who answered". |
| 2 | "DK matters only where it's large" is weakly supported. | **Accepted; checked.** DK changes by more than 5 points in 65 of 268 consecutive survey pairs in the 55 countries, and by more than 10 in 7. 44 of 323 surveys have DK over 10%. Some report no DK at all (Canada 2020, Taiwan 2019, Ukraine 2011), which suggests DK wasn't offered there. The bounds of finding 1 handle this. |
| 3 | 1–4 saturates near 0 and 100%, and additive accounting fails near the bounds. | **Accepted.** 43 of 323 surveys are under 10% or over 90%. The accounting is repeated on the logit scale, and saturated cells are marked. |
| 4 | The companions are lopsided: the middle is missing. | **Accepted.** The companion is a three-way split, 1–4 / 5–6 / 7–10, shown as stacked bands, with the share at 10 kept in tables. |
| 5 | Odd scales and heaping can put a code on either side of the cut. | **Accepted.** The four odd-scale surveys are drawn hollow and left out of the accounting. Surveys that heap at 6 are unaffected by the 1–4 cut, since 6 is outside it either way, but they are listed. |
| 6 | OWID's A in the figures isn't comparable (units, years, pooling), and a 2-point rule is arbitrary. | **Accepted.** A goes in a table per survey, not in the figures. |
| 7 | Movement into 10 is faster, so B may understate change at the accepting end. | **Accepted** as a stated limitation; the three-way split shows it. |
| 8 | No uncertainty rule. | **Accepted.** Intervals use the Kish effective N; they ignore clustering, which the files can't describe, and are too narrow by the design effect. Cells with fewer than 50 valid answers are suppressed in Lexis maps and fixed-age comparisons. |

## Decision

B, with the changes above, decided 2026-12-09.
