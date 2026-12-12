# Brief: first post on the decline in disapproval of homosexuality

*Brief for the first HomophobiaWVS post (Task 95), 2026-12-12. Revised after a cold review (triage at the end), with main's citation rule and the per-country result. Written before any draft, as Allen's rule for reader-facing pages asks. Drafting waits for Allen's approval.*

## Reader

Readers of Allen's blog, *Probably Overthinking It*. They are curious and numerate, and at ease with a chart and a percentage, but they aren't statisticians. They read for the story and check the figures. They don't know the World Values Survey (WVS) or the European Values Study (EVS), and haven't met the problem of telling aging apart from generations.

What they should leave with:
1. Disapproval fell in almost every country surveyed.
2. If people's attitudes change little as they age, about half of that fall is generations replacing each other, and the rest is people of every age changing their minds.
3. That "if" is the one thing the surveys can't check. The post says so, says why it is a reasonable assumption, and shows what happens if it's wrong.

## The question

In most countries surveyed, fewer people now say homosexuality is never or rarely justifiable (1–4 on a scale of 1 to 10) than at the country's first survey, which for most was in 1981–1995. Is that because older, less accepting generations are being replaced by younger, more accepting ones? Or did people of every age change their minds?

## The answer

All intervals are 90%, allowing for which countries happened to be surveyed. The post states this once.

| Assumption | Share of the decline from generations replacing each other | Source |
|---|---|---|
| **Attitudes change little with age itself (the headline)** | **about half: 51% [44, 59]** | [model_plan.md §11.4](model_plan.md), f = 0, clustered, fit on interview dates |
| Some aging toward disapproval allowed | about 42% [24, 54] | §11.4, f ~ Beta(1, 4) |
| Priors that also allow people to grow *more* accepting with age | 41–46%, with wider intervals (upper ends 62–65%) | §11.4 |
| Half of the age gap is aging | 26% | [model_results.md](model_results.md), sensitivities table; `figures/post_sweep.png` |
| All of the age gap is aging | about 1% | the same |

The rest, in each row, is everyone changing.

**How to say it.** Under the headline assumption, about half is everyone changing (49% [41, 56]). The direction of any departure depends on which way aging runs:
- if people grow more disapproving as they age, more of the decline is everyone changing;
- if they grow more accepting as they age, less of it is.

The post doesn't say "at least half is everyone changing" (review 1).

**The mechanism, in two sentences for the post.** At every survey, older people disapprove more than younger ones. If that gap is purely a difference between generations (not something that happens to people as they age), then as older generations die out and younger ones come of age, disapproval falls even if no one changes their mind. That replacement accounts for about half of the fall, and the rest is people changing.

**The scale.** The split is computed on the log-odds scale, which treats a change from 90% to 80% as about as hard as one from 20% to 10%. The post says the split is "on a scale that doesn't let countries near the floor count for less", with log-odds named in a footnote. In points, the typical country's share fell by a median of 10.7 points per decade ([exploratory_findings.md §1](exploratory_findings.md)). The simple accounting (comparing consecutive surveys in points) gives 39–44%, and it goes in a footnote as model_results.md drafts it.

**Why little aging is the headline** (the post must say this; §11.4):
- **Studies that follow the same people over time** don't find them becoming more disapproving with age. A GSS panel study (2006–2014) finds individual attitudes toward homosexuality stable, and its authors read this as generational replacement. Danigelis, Hardy and Cutler (2007) find change within generations mostly toward tolerance.
- **Both are US studies.** The post says so.
- **The turns in the surveys** (Figure 3) come in particular years, not at particular ages. That is consistent with little aging, but it can't measure a steady aging effect.
- **The data supply the 51%,** given the assumption. The assumption supplies the rest. The post doesn't present the 51% as measured without it.

## Figures, in order

| # | Figure | What it says | Status |
|---|---|---|---|
| 1 | Decline almost everywhere | The share falls in 48 of 55 countries, by a median of 10.7 points per decade. It is flat in 4 and rises in 3 (Georgia, Albania, Armenia), all already above 85% (exploratory_findings.md §1) | The diagnostic, `figures/explore_all_countries.png`, is 55 panels. The post version is a median line with the spread across countries, plus a few named countries |
| 2 | Young people are more accepting | In 313 of the 320 surveys that record ages, the share rises with age, by a median of 4.5 points per 10 years (§3 there). "Almost every survey" | New: share by age band in a few countries' latest surveys. `explore_age_gradient.png` shows the gradient's size, not this, and isn't used |
| 2a | A toy picture | Three ways a decline can happen: generations replacing each other, everyone changing at once, people changing as they age. The reader needs this before Figure 3 | New, schematic, no data |
| 3 | Generations followed over time, by year and by age | In the by-year view, every generation's line drops in the same years. In the by-age view, the lines don't line up: the drops come at different ages for different generations but in the same calendar years. That is the mark of change in the times, not of aging | `figures/evidence_cohorts.png`. Post version: the pooled panel, plus Japan, and Sweden if the sidebar is linked |
| 4 | The split, and how it shifts with aging | 51% at f = 0, 26% at 0.5, 1% at 1 | `figures/post_sweep.png`. Revise for the post: drop "(cohort)" and "(period)"; move "bends", "log-odds" and "f" into the footnote; name the x-axis "share of the age gap that is aging"; put the citations in the caption |
| 5 | Sidebar: Sweden 1996 | See below | Text, or a small before/after |

**What Figure 3 can and can't carry:**
- **The 1999 turn isn't visible** in the pooled panel, which has four time points. The text attributes it to the model: "a model fitted to all the surveys finds the decline was about twice as fast in the 1990s as after" (§11.3, slopes −1.01 then −0.44 and −0.49 on the log-odds scale per decade, production fit on survey years; the dated fit agrees, §11.6).
- **The oldest generations** (born in the 1920s and 1930s) barely move from 1995–2001 to 2005–09 (+0.2 and +0.5 points), while the others drop 4–5. The caption says so, and doesn't claim every line moves by the same amount.
- **The by-age view can't show the absence of aging.** Each generation becomes more accepting as it ages, but that is aging plus the change in the times together, which this view can't separate (§11.1). The caption says the drops line up by year, not by age, and doesn't say that "aging isn't happening".
- **It's a pooled finding.** In the 15 longest series fitted one at a time, the countries agree in direction (12 of 15 have a positive turn), but no single country shows the 1999 turn clearly: each has only 2–6 surveys in 1990–2007 (§11.3, "Per-country fits"; `scripts/per_country.py`). Never write "every country turned".

## Sidebar: Sweden 1996

Facts ([owid_reproduction.md](owid_reproduction.md), [issues.md §1](issues.md)):
- Reproducing Our World in Data's chart from the WVS trend file matched every country and year except one. Sweden's 1996 WVS survey, which OWID plots as 1998, gave 54.6% where OWID shows 20.6%.
- Reversing the 1–10 scale for that survey gives 20.61447, OWID's value to the last digit. So in the file re-issued on 2026-02-14, the survey's answers run the other way from the copy OWID used.
- The evidence indicates the re-issued file is reversed:
  - in every other Swedish survey, disapproval rises with age, and in this one it falls;
  - its correlation with age is the largest positive one among the 446 WVS and EVS surveys with over 100 answers;
  - 54.6% doesn't fit between Sweden's 50% in 1990 and 16% in 1999 (EVS), and 20.6% does;
  - the whole battery of "justifiable" questions in that survey is reversed, not only this one (pdt-wvs 9b1d150).
- This analysis reverses it back. The EVS's own 1999 survey shows 16% independently, so Sweden's place in Figure 3 doesn't rest on the correction alone.
- **Reported to the WVS:** the post says the issue was reported to the WVS on 2026-12-09, gives the evidence above, and stops there. It doesn't characterize the Secretariat's reply, which is private (Allen, 2026-12-12; "looking into it" is out). Correspondence stays outside this repo.

Tone: factual, no blame. It's a small file error caught by reproducing a published chart, and it makes the case for reproducing published charts.

## Key numbers and their sources

| Number | Value | Source |
|---|---|---|
| Countries, surveys, years | 55 countries, 317 surveys, 1981–2023 (320 of the WVS and EVS surveys in these countries record ages; 317 enter the model) | model_plan.md §11.6; [country_rule.md](country_rule.md) |
| Outcome | share answering 1–4 on a 1–10 scale (1 = never justifiable), among those who answered | [outcome_choice.md](outcome_choice.md) |
| Generations' share, little aging | 51% [44, 59] | §11.4 |
| With some aging allowed | 42% [24, 54] | §11.4 |
| Sweep points | 51%, 26% and 1% at f = 0, 0.5 and 1 | model_results.md; post_sweep |
| Typical decline in points | median 10.7 points per decade | exploratory_findings.md §1 |
| The 1990s were faster | about twice as fast as after 1999 | §11.3 |
| Shared across ages | no evidence that the turn differs between ages 18–39, 40–59 and 60+ | §11.3, shared-bends test |
| Shared across programs | the WVS alone and the EVS alone both turn around 1999 (WVS weaker: +0.35, against +0.64) | §11.3 |
| Countries alone | same direction in 12 of 15, none clear alone | §11.3, per-country fits |
| DK sensitivity | about 44% if "don't know" counts as accepting | [model_results.md, Sensitivities](model_results.md) |
| Population weighting | about 38% if countries are weighted by population (China and India carry over half) | model_results.md; [population_weights.md](population_weights.md) |
| Simple accounting | 39–44% | model_results.md, footnote text |

The DK and population-weight figures come from the fits on survey years, not interview dates. The interview-date fit moved the headline by 0.2 points (§11.6), so the post cites them as "about".

## Caveats the post must carry

In plain words, from §11.5 and the review:
1. **Typical country, not any one country.** The split is for the typical country, averaged over 55 with equal weight. The turn around 1999 is clear only when countries are pooled.
2. **The one thing the surveys can't tell.** They show when attitudes turned, but not how much of the steady gap between young and old is aging. The headline assumes little, on the grounds above. The sweep shows what happens otherwise.
3. **Change in the times, or change in the surveys.** A shift that hits everyone in a survey at once looks like real change. The turn appears in both the WVS and the EVS, so it isn't a difference between the two programs. A change common to both can't be ruled out.
4. **The test for "same years at every age" has limits.** It finds no difference between three broad age groups. It would catch a difference as large as the turn itself (a simulation shows this), but it could miss smaller ones.
5. **The two programs differ.** The EVS reads somewhat less accepting than the WVS in the same country and year. The model allows for this, and the post mentions it in the methods note.
6. **Don't know:** counting "don't know" as accepting gives about 44%.
7. **Weighting:** weighting countries by population gives about 38%. Equal weights answer "the typical country" and population weights "the typical person". The post uses the first and says so.
8. **The newest generations** (born after 1985): no claims about them in post 1.
9. **Flagged surveys:** Sweden 1996 (corrected, see the sidebar) and Hungary EVS 1999 (kept; the model treats it as a one-off, and the result is unchanged without it). Both are named in the methods note.

## Words to avoid

| Avoid | Use instead |
|---|---|
| logit, log-odds | "on a scale that doesn't let countries near the floor count for less"; log-odds only in a footnote |
| RW2 | "a smooth curve" |
| APC, age-period-cohort | "separating aging, the times and generations" |
| identification, unidentified | "the surveys can't tell apart" |
| posterior, prior | "our estimate", "the assumption" |
| cohort, unexplained | "generation" or "people born in the same decade"; define "cohort" once if it's used |
| period effect | "everyone changing at the same time" |
| f | "the share of the age gap that is aging", named once on the sweep figure |
| bend, curvature | "turn", "speed-up" or "slow-down" |
| clustered interval, Bayesian bootstrap | "the range, allowing for which countries happened to be surveyed" |
| house effect | "differences between the two survey programs" |
| "Allen's prior", "main" | internal; the post says "an assumption, supported by studies that follow the same people" |

## Data citations and terms

**Rule (main, 2026-12-12): cite the version actually used, in the publisher's format.** Don't cite a later version we haven't seen. The data note adds one line: "The DOIs' landing pages may now show later versions."

- **WVS:** Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris, E. Ponarin & B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set. Madrid, Spain & Vienna, Austria: JD Systems Institute & WVSA Secretariat. Data File Version 4.0.0 (re-issued 2026-02-14; file Trends_VS_1981_2022_Stata_v4_1.dta, downloaded 2026-12-09). doi:10.14281/18241.27.
- **EVS:** EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0, doi:10.4232/1.14021.

**Terms basis** (recorded 2026-12-12, under the standing rule):
- **What the IVS Conditions of Use allow** (pdt-wvs and pdt-evs READMEs, read 2026-12-09): use for non-profit purposes ("scientific publications, research, teaching and similar"), no redistribution of the data files, and correct citations wherever results are published, in the footnotes or references. They also ask for a citation or copy of each publication to be sent to the WVS and the EVS.
- **Why the post qualifies:** it is a non-commercial blog post that publishes aggregate results, not data, and it is research writing of the "similar" kind. So it complies.
- **GESIS's own ZA7503 terms** ("academic research and teaching") couldn't be read in full, because their site blocks scripts. Nothing read prohibits this use, so we proceed.
- **After the post is published:** Allen sends its link to the WVS and the EVS.

## Out of scope for post 1

- Thresholds other than 1–4, and the ordinal models.
- The newest generations.
- Country-by-country splits and turns.
- The modeling details: these go in a methods note or a later post.

## After approval

Draft in `jb/` (the Jupyter Book folder, set up 2026-12-12 on MarriageNSFG's model), with the post's figures in `jb/figs/`, written there by `scripts/make_post_figures.py`. Make the post versions of Figures 1–4 and the toy figure. Then review the draft against this brief.

## Review triage (cold review, Sonnet, 2026-12-12)

| # | Finding | Decision |
|---|---|---|
| 1 | "About half or more" fails when people grow more accepting with age | Accepted: the direction now depends on which way aging runs |
| 2 | No plain mechanism for the 51%; scale; where the 39–44% goes | Accepted: mechanism, scale and points per decade added; the accounting goes in a footnote |
| 3 | Figure 3 can be read as aging; the 1999 turn isn't visible; the oldest generations are flat | Accepted: "What Figure 3 can and can't carry" |
| 4 | Why little aging is the headline isn't stated; takeaway 2 unconditional | Accepted: grounds added; takeaway conditional |
| 5 | The per-country claim had no source | Accepted: §11.3 now holds it (commit 8132d12); model_results "Still to do" updated |
| 6 | The Secretariat reply is in no source; publishing a private reply | Accepted. Allen decided (2026-12-12): facts only, the report date and the evidence; the reply isn't characterized |
| 7 | The citation unresolved | Resolved by main's rule: version 4.0.0 as used, full string |
| 8 | "Never justifiable" and "1981–1990" are wrong | Accepted |
| 9 | Wrong source for the 26% row | Accepted |
| 10 | The interval level isn't stated | Accepted |
| 11 | post_sweep breaks the word list; no citations | Accepted: revision for the post listed |
| 12 | Figure 2 doesn't show what's claimed | Accepted: new figure |
| 13 | Figure 1 is 55 panels; no toy picture | Accepted: post version and toy figure 2a |
| 14 | The Sweden sidebar is stated too firmly; the OWID year | Accepted: "the evidence indicates"; OWID's 1998; EVS 1999 corroborates. pdt-wvs found no other reversal in 306 surveys, but WVS's original wave-3 file wasn't checked, so "indicates" stays |
| 15 | Missing caveats (test power, programs, house effect, S5) | Accepted, except S5: a whole-survey error leaking into the trend is a methods-note detail, since no claim in post 1 rests on one survey |
| 16 | Terms basis not recorded | Accepted: dated basis added |
| 17 | Internal labels; 317 against 320; the fit cited | Accepted |
