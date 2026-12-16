# Brief: one summary post on acceptance of homosexuality in 55 countries

*Task 17. Written 2026-12-16 by red, after Allen decided the same day that one summary post replaces posts 1 and 2. Sources: post 1's draft, [jb/acceptance_wvs.md](../jb/acceptance_wvs.md); [post1_brief.md](post1_brief.md); [post2_brief.md](post2_brief.md); [site_revision.md](site_revision.md), section 5; [period_cohort.md](period_cohort.md), sections 8 and 10. Written before any draft, as Allen's rule for reader-facing pages asks: reader, problem, order, facts, words to avoid. A cold review follows. Drafting waits for Allen's approval.*

## What is already decided

| Decision | By | What it means for the post |
|---|---|---|
| One summary post replaces posts 1 and 2 | Allen, 2026-12-16 | Post 1's draft isn't published. Its intro, data section, framing and Sweden sidebar are reused; post 2's argument is cut to one section |
| The site and Task 16 ship together as estimates 0.3.0 | Allen, 2026-12-16 | Every number in the post comes from the 0.3.0 tables, and every result links to its page on the site |
| Acceptance framing: "acceptance has increased" at the high level, the scale decoded once where results are shown | Allen, 2026-12-12 ([post1_brief.md](post1_brief.md), "Framing") | Kept |
| The headline split is "about half", at little aging (f ≈ 0), with the sweep always shown | Allen ([post2_brief.md](post2_brief.md), "Fixed by Allen's decisions") | Kept, with the sweep figure |
| Equal-country pooling is primary: "the typical country" | The same | Defined once |
| Per-country within-generation change is published, under the relaxed bars | Allen, 2026-12-15 ([period_cohort.md](period_cohort.md), section 8, call (a)) | The post can count countries, and links to their pages |
| The Sweden sidebar is facts only: the report date and the evidence, not the Secretariat's reply | Allen, 2026-12-12 | Kept |
| The site has no ranks, tiers or fastest lists | [country_pages.md](country_pages.md), section 1 | Whether the post keeps post 1's fastest list is call 2 |

## Timing

1. Allen approves this brief, after its cold review and triage.
2. Drafting starts once estimates 0.3.0 is built and the combined site is built locally ([site_revision.md](site_revision.md), section 5.10, steps 1–2). The draft's numbers are read from the 0.3.0 tables, and its links are checked against the local build.
3. The draft is reviewed against this brief.
4. Publishing comes only after 0.3.0 and the site are live, so that every link resolves and every number matches the page it links to.
5. After publishing, Allen sends the post's link to the WVS and the EVS, as the IVS Conditions of Use ask.

## Reader

The readers of post 1 and post 2: readers of *Probably Overthinking It* and people who saw Allen's PyData Global talk. Curious and numerate, at ease with a chart and a percentage, not statisticians. They read for the story and check the figures. They don't know the WVS or the EVS. Some will follow a link to their own country's page; most won't.

## The problem the post solves

People who see the US result from the GSS ask about other countries. The post answers that in one read, with three results, and sends anyone who wants more to the site, where each country, each group and each method has its own page. It is a summary, not a report: each result gets a paragraph or two, a figure where it helps, and a link to its detail.

What readers should leave with:
1. Acceptance of homosexuality has increased in most of these 55 countries, not only the US, and in none has it clearly fallen.
2. Younger people are more accepting than older people almost everywhere.
3. Both generations replacing each other and people changing their minds contributed. People born in the same decade became more accepting over the years in most countries. How the rise divides between the two depends on an assumption the surveys can't check; under little aging, it's about half each.

## The post, in order

Target length: about 1,800–2,200 words, with four figures. Post 1 was about 2,350 words and post 2's brief planned 2,500–2,800, so most of the detail goes to the site.

| # | Section | Content | Figure | Links |
|---|---|---|---|---|
| 1 | Intro | Post 1's intro, Allen's words: the PyData Global talk, the GSS example, people asking about other countries, the Public Data Toolkit. Then the short answer: acceptance has increased in most countries; younger people are more accepting; and about half of the rise is generations replacing each other, if people's views change little as they age | — | The talk |
| 2 | The data | Post 1's data section, shortened: the two programs, the question, the 55 countries and why, the region table, "these 55 countries, not the world". The scale decoded once: accepting means 5 or higher on 1–10, a low bar | — | methods#measure, methods#countries |
| 3 | Result 1: acceptance has increased in most countries | One curve per country, fitted to its surveys alone, with six named. The count of rises, unclear changes and falls, and the typical rise per decade. Two sentences on uncertainty: the bands, and the countries whose two survey programs came one after the other (Albania is the example: its change is unclear). Every country has its own page | Figure 1 | country pages (one named country's page in the text, for example `USA.html`); the index; methods#trend, methods#intervals, methods#programs |
| 4 | Result 2: younger people are more accepting | The gap between 18–29-year-olds and people 70 and over in each country's latest survey; the count where it is clear; the six named countries; that older people are less accepting across all of every country's surveys | Figure 2 | methods#age; the country pages' `#age` |
| 5 | Result 3: generations, or everyone changing? | Three steps. (a) Following people born in the same decade from survey to survey: in most countries they became more accepting over the years, so the rise isn't only replacement. (b) The one thing the surveys can't tell: how much of the steady age gap is aging. (c) The split: about half at little aging, why little aging, the sweep, and the "don't know" sensitivity. Then the groups' figures | Figures 3 and 4 | methods#generations, methods#who-changed, `pooled.html#{group}`, `pooled.html#all-55`, the country pages' `#same-decade` |
| 6 | Sidebar: Sweden 1996 | Post 1's sidebar, facts only (below) | — | data.html#owid |
| 7 | What this doesn't tell you | One short paragraph: one survey question; not safety, rights or treatment; fear and refusal where homosexuality is criminalized; these 55 countries, not the world | — | methods#limits |
| 8 | Notes and citations | The model in words, the intervals, the two programs, web and mail surveys, flagged surveys, the citations | — | methods, data.html#cite |

### Section 5: how to say it

From [post2_brief.md](post2_brief.md) and [period_cohort.md](period_cohort.md), section 6, with one rule that governs the order:

- **The within-generation result is descriptive.** "People born in the same decade became more accepting over the years" holds at every assumption about aging. It shows that people who were already adults changed. It does not say how much of the rise is the times changing rather than aging: a within-generation rise is both together, split by the same unknown. So no sentence beside the within-generation count says "so X% is everyone changing" ([period_cohort.md](period_cohort.md), section 6, second row).
- **The count is over the countries where it is stated.** The five countries whose programs came one after the other get no stated change (Albania, Bosnia and Herzegovina, Canada, North Macedonia, the United States). The post says "in 35 of the 50 countries where we can say", not "37 of 55" (see "Facts").
- **Its calibration in one clause,** with a link to methods#generations: the per-country intervals may be slightly narrow, and the direction is right in nearly every country.
- **The split keeps its condition in the same sentence:** "If people's views change little as they age, about half of the rise in the typical country came from younger generations replacing older ones, and the rest from people changing their minds." Then the sweep figure, and the direction of departures: if people grow less accepting as they age, more of the rise is people changing; if more accepting, less of it.
- **Why little aging,** in two sentences: one US panel study that follows the same people finds individual attitudes stable, and the post says it is one US study. The second study ([post2_brief.md](post2_brief.md), section 5) goes in a note, with its own assumption. The panel study's authors and claims are checked against the paper before drafting, as post 2's brief required.
- **"Don't know":** about 44% if "don't know" counts as accepting, in a clause wherever the split appears.
- **The typical country** is the 55 averaged with equal weight, defined once.
- **Groups:** one sentence per group, in pooled.html's words ("on average across these 18 countries"), linking to it. No comparison of groups that reads as a ranking.
- **Not in the post:** the 1999 turn, unless call 3 adds it to 0.3.0 (see "Left out").

## Facts

Every number comes from estimates 0.3.0, not from post 1's fits or post 2's results files. 0.3.0 isn't built, so each row names its table and column and quotes the 0.2.2 value, or the check result from [period_cohort.md](period_cohort.md) section 10, as a placeholder. 0.3.0 changes no 0.2.2 value ([period_cohort.md](period_cohort.md), section 7.3), so the 0.2.2 placeholders should hold; the draft reads them afresh.

### The data

| Fact | Table and column | Placeholder (0.2.2) |
|---|---|---|
| Surveys of the 55 used | `surveys`, rows with `used == 1`, by `program` | 320 (183 WVS, 137 EVS) |
| People who answered | `surveys.respondents`, summed over used rows | 443,554 |
| Span | `countries.first_year` minimum, `last_year` maximum | 1981–2023 |
| Surveys per country | `countries.surveys` | 4 to 10 |
| Asked the question anywhere (449 surveys in 116 countries) and the region table | Not in the estimates | From [coverage.md](coverage.md), as post 1 has them. With the Sweden sidebar's, the only numbers in the post not from 0.3.0; the data note says so |

### Result 1: the trend

| Fact | Table and column | Placeholder (0.2.2) |
|---|---|---|
| Countries where acceptance rose, was unclear, fell | `countries.change_direction` | 45 rise, 10 unclear, 0 fall |
| Unclear | the same | Albania, Armenia, Belarus, Bosnia and Herzegovina, Georgia, Nigeria, Peru, Serbia, Turkey, Ukraine |
| Typical rise | median of `countries.change_per_decade_med` | about 10 points per decade (9.97) |
| The six named countries, first and last years | `trend.accept_med`, `accept_lo90`, `accept_hi90` at `countries.first_year` and `last_year` | United States 25% (1982) to 68% (2017); Japan 18% (1981) to 76% (2019); Spain 30% to 84%; Sweden 50% to 92%; Russia 6% to 20%; Nigeria 4% to 4%, unclear |
| Programs one after the other | `countries.programs_overlap == sequential` | five countries |

### Result 2: the age gap

| Fact | Table and column | Placeholder (0.2.2) |
|---|---|---|
| Countries with a clear gap in the latest survey | `countries.gap_young_old_lo90` > 0, among rows with a gap | 49 of 52 |
| No clear gap in the latest survey | the same | Chile, the United Kingdom, the Netherlands |
| No gap given: too few people 70 and over | `countries.gap_note` | China, Nigeria, Turkey |
| Typical gap | median of `countries.gap_young_old_med` | about 21 points |
| Older people less accepting across all surveys | `countries.age_gradient_hi90` < 0 | all 55 |
| The six named countries, 18–29 against 70+ | `age_latest.accept_pct` | United States 75% against 61%; Japan 95% against 54%; Spain 85% against 71%; Sweden 94% against 82%; Russia 28% against 17%; Nigeria: no 70+ band |

### Result 3: generations, or everyone changing

| Fact | Table and column | Placeholder |
|---|---|---|
| Countries where people born in the same decade became more accepting | `within_cohort` (0.3.0), country rows with `change_stated == 1`, `change_direction` | 35 rise, 15 unclear, 0 fall, of 50 stated; 5 not stated. From R3 ([period_cohort.md](period_cohort.md), section 10.2): 37 rise and 18 unclear over all 55, less Canada and the United States (rise) and Albania, Bosnia and Herzegovina and North Macedonia (unclear), which aren't stated |
| The same, on average across all 55 and by group | `within_cohort`, `scope` = `equal_country_mean_55` and the four groups, `change_per_decade_pts_*` | No value yet; GW passed (coverage 1.00, slope 0.97) |
| Calibration of the per-country statement | `calibration` (0.3.0), T2c rows | coverage 0.84–0.93; wrong direction in at most 3.6% of countries |
| The split, little aging | `who_changed`, `scope == equal_country_mean_55`, `fit == dated`, `interval == clustered`, `f == 0`, `cohort_share_*` | 51% [44, 59] |
| The sweep | the same, at every `f` | 38% at 0.25, 26% at 0.5, 13% at 0.75, about 1% at 1 |
| "Don't know" counted as accepting | `who_changed`, `fit == survey_year_dk`, `interval == clustered`, `f == 0` | about 44% (43.9 [37, 53]) |
| The groups at little aging | `who_changed`, the four regions, `fit == dated`, `interval == model`, `f == 0` | about 45%, 70%, 35% and 50% (rounded to 5, as on pooled.html) |
| With an assumption that allows some aging | Not in the estimates | 42% [24, 54] in post 2's brief, from a results file. Call 3 |
| Weighted by population | Not in the estimates | about 38%. Call 3 |

### Where post 1 and the estimates differ

The post uses the estimates.

| Point | Post 1's draft | Estimates 0.2.2 |
|---|---|---|
| Countries where acceptance rose | 46 of 55; 9 unclear | 45; 10 unclear |
| Albania | rises from 6% to 18%, with a hedge | unclear: +10 points [−0.1, +29], 6% to 16% |
| United States in 1982 | about 26% | 25% |
| Japan | about 20% in 1981 to about 79% in 2019 | 18% to 76% |
| Typical rise | about 10 points per decade (10.1) | about 10 (9.97) |
| Young more accepting | 311 of 317 surveys, median 4.5 points per 10 years of age, from a script | Not in the estimates per survey. The post uses the latest-survey gap and the all-surveys direction above. Call 3 |

## Figures

All drawn from the 0.3.0 tables, in `scripts/make_post_figures.py`, with the site's colors and axes where they overlap.

| # | Figure | What it says | Data |
|---|---|---|---|
| 1 | Acceptance over time, 55 countries: all in light grey, six named in color | Acceptance rose in most countries, from very different starting points | `trend.accept_med`; bands for the named six |
| 2 | Acceptance by age band in the six named countries' latest surveys | Younger people are more accepting | `age_latest` |
| 3 | People born in the same decade, followed over the years, in one example country | Each generation became more accepting as the years passed | `cohorts` (0.3.0). Germany, recommended (call 4): 9 surveys over 1981–2018, both programs overlapping, no late dip, sharp turn or two-models note, latest survey interviewed, and a rise in R3. 0.3.0 has no pooled lines to draw, so one country stands for the pattern, with a link to every country's |
| 4 | The sweep: the share of the rise from generations replacing each other, against the share of the age gap that is aging | About half at little aging, falling to about none if the whole gap is aging | `who_changed`, all 55, dated, clustered. Post 2's revisions to the sweep figure apply: "f" only in the caption, the right end labelled "about 1%", the "don't know" clause in the caption |

Not used: post 1's 2×2 by region (the groups' sections on pooled.html replace it), post 2's toy picture (two sentences replace it), post 1's late-dip figure (the country pages carry it).

## Sidebar: Sweden 1996

As in [post1_brief.md](post1_brief.md), "Sidebar: Sweden 1996": facts only, with the report date (2026-12-09) and the evidence, and nothing about the reply. Its numbers are in OWID's convention (the 1–4 share, with "don't know" in the denominator), so they come from [owid_reproduction.md](owid_reproduction.md): 54.6% against OWID's 20.6%. OWID's value is also `owid_years.owid_reject_pct` (20.61). The corrected survey is Sweden's WVS 1996 row in `surveys`, with its `reversed_coding` flag in `survey_flags`. The sidebar links to data.html#owid.

## Caveats and where they go

| Caveat | Where |
|---|---|
| These 55 countries, not the world | The data section, and section 7 |
| "Accepting" is a low bar (5 or higher; much early movement is to 5–6) | The data section. Post 1's footnote on the 7–10 share isn't from the estimates; it is dropped unless call 3 adds it |
| One question; not safety, rights or treatment; fear and refusal | Section 7 |
| Two survey programs; five countries whose programs came one after the other | Section 3, two sentences, with methods#programs |
| Few surveys per country: the shape between surveys is mostly smoothing; don't read one country's timing | Section 3, one sentence |
| Intervals too narrow by the surveys' clustering | Notes, once |
| Web and mail surveys in 11 countries | Notes |
| The split depends on how much of the age gap is aging | Section 5, in the sentence with the number, and the sweep |
| The within-generation statement: calibration, and no replacement conclusion beside it | Section 5 |
| "Don't know" | Section 5, a clause |
| The panel study is US-only | Section 5 |
| Group figures aren't any one country's | Section 5, where the groups appear |

## Left out

| Item | Why |
|---|---|
| A list of the fastest or slowest countries | The site has none; call 2 |
| The 1999 turn and the faster 1990s | Not in the estimates. Unless call 3 adds it, the post links to methods#who-changed, where [period_cohort.md](period_cohort.md) section 5.3 puts the pooled period bend |
| Per-country splits | Not published: the per-country check failed |
| The late dips in Slovakia, Chile, Peru and Bulgaria | On their country pages |
| The ordinal models and other thresholds | Allen's decision: the binary model is the headline |
| Generations born after 1985, beyond direction | As in post 2's brief |
| GSS numbers | Only if Allen supplies them with a source, as for post 1 |

## Words to avoid

[post1_brief.md](post1_brief.md)'s list and [post2_brief.md](post2_brief.md)'s additions apply, with the site's jargon list ([site_revision.md](site_revision.md), section 5.6) for the main text. The notes may name a technical term once, in a footnote.

| Avoid | Use instead |
|---|---|
| "fewer say it's never justifiable" at the high level | "acceptance has increased"; decode the scale once |
| logit, log-odds | "on a scale that doesn't let countries near the ceiling count for less"; log-odds in a footnote |
| RW2, time model, hierarchical, pooled, posterior, prior | "a smooth curve fitted to each country's surveys"; "a model fitted to all the countries at once"; "our estimate"; "the assumption" |
| cohort, trajectory, within-cohort | "people born in the same decade", "generation" |
| period effect, APC, age-period-cohort | "everyone changing at the same time"; "separating aging, the times and generations" |
| f, sweep | "the share of the age gap that is aging"; the figure, described |
| program offset, program-neutral, house effect | "differences between the two survey programs"; "midway between the two programs" |
| clustered interval, Bayesian bootstrap | "the range, allowing for which countries happened to be surveyed" |
| fastest, slowest, top, leading, ranked | describe regions and named examples |
| "every country turned", early or late movers | the typical country; single countries' timing isn't resolved |
| "so half of the change is people changing their minds" beside the within-generation count | keep the split in its own paragraph, with its condition |

## Citations

Every published result cites both files (CLAUDE.md). The notes give the version actually used, in the publishers' formats, as [post1_brief.md](post1_brief.md) gives them, plus the estimates:
- Downey, Allen. 2026. Acceptance of homosexuality in 55 countries, 1981–2023: estimates from the WVS and EVS trend files. Version 0.3.0.
- The WVS Trend File, version 4.0.0 (the file released as v4.1), doi:10.14281/18241.27.
- The EVS Trend File, ZA7503 version 3.0.0, doi:10.4232/1.14021.

With the line "The DOIs' landing pages may now show later versions", and a link to data.html#cite.

## Calls for Allen

| # | Question | Options | Recommendation |
|---|---|---|---|
| 1 | The intro | (a) Post 1's intro, which Allen said he would revise himself; (b) a new, shorter one | (a), cut to two paragraphs; Allen revises it in the draft |
| 2 | Named countries and the fastest list | (a) Six named countries as examples, regions described, no fastest or slowest list, as on the site; (b) keep post 1's list of the fastest (Taiwan, Iceland, Chile, Argentina, Japan, Spain) | (a). The post sends readers to a site built to avoid ranking, and the list isn't in the estimates |
| 3 | Numbers the post wants that 0.3.0 doesn't have: the split with some aging allowed (42% [24, 54]), the population-weighted split (about 38%), the count of surveys with an age gap (311 of 317), the 1999 turn, the 7–10 shares | (a) Add them to 0.3.0 before it is built: rows in `who_changed` for the first two, columns in `surveys` for the third and fifth, a small table for the fourth; (b) leave them out and link to the site; (c) cite the planning results files, as posts 1 and 2 did | (a) for the some-aging split, which Allen made the stated sensitivity, and the population weighting, which says "typical country, not typical person"; (b) for the rest, which the post can do without. (c) breaks "numbers from 0.3.0". It affects the 0.3.0 build, so it should be decided before step 1 of [site_revision.md](site_revision.md) section 5.10 |
| 4 | The example country for Figure 3 | (a) Germany; (b) another country; (c) no per-country figure, only the counts | (a), by the rule in "Figures" |
| 5 | Title | (a) Post 1's working title, "Acceptance of Homosexuality Has Increased Almost Everywhere"; (b) "… in Most Countries", to match 45 of 55 | (b) is the more accurate. Allen's call |

## After approval

1. Wait for 0.3.0 and the local site build.
2. Build Figures 1–4 in `scripts/make_post_figures.py`, writing to `figures/` and `jb/figs/`.
3. Draft the post in `jb/`, replacing post 1's draft, with a draft-notes box listing the choices above. Post 1's draft stays in the history.
4. Review the draft against this brief, checking every number against 0.3.0 and every link against the local build.
5. Publish after 0.3.0 and the site are live; then Allen sends the link to the WVS and the EVS.
