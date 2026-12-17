# Brief: one summary post on acceptance of homosexuality in 55 countries

**Status:** approved for drafting (Allen, 2026-12-17), once the combined site is built. Allen's decisions on the seven calls are in "Decisions". Estimates 0.3.0 is final (dfa12a2, 8db61c8, exact counts), and every value below marked 0.3.0 was reread from it on 2026-12-17.

*Task 17. Written 2026-12-16 by red, after Allen decided the same day that one summary post replaces posts 1 and 2. Revised the same day after a cold review (triage at the end), and updated on 2026-12-17 with Allen's decisions. Sources: post 1's draft, [jb/acceptance_wvs.md](../jb/acceptance_wvs.md); [post1_brief.md](post1_brief.md); [post2_brief.md](post2_brief.md); [site_revision.md](site_revision.md), section 5; [period_cohort.md](period_cohort.md), sections 8 and 10. Written before any draft, as Allen's rule for reader-facing pages asks: reader, problem, order, facts, words to avoid. Drafting waits for Allen's approval.*

## What is already decided

| Decision | By | What it means for the post |
|---|---|---|
| One summary post replaces posts 1 and 2 | Allen, 2026-12-16 | Post 1's draft isn't published. Its intro, data section, framing and Sweden sidebar are reused; post 2's argument is cut to one section |
| The site and Task 16 ship together as estimates 0.3.0 | Allen, 2026-12-16 | Every number in the post comes from 0.3.0, and every result links to its page on the site |
| The intro is Allen's own, and he revises it himself | Allen, 2026-12-12 ([post1_brief.md](post1_brief.md), post 1's order, row 1) | Kept as it stands, not cut (decision 1) |
| Acceptance framing: "acceptance has increased" at the high level, the scale decoded once where results are shown | Allen, 2026-12-12 ([post1_brief.md](post1_brief.md), "Framing") | Kept |
| The headline split is "about half", at little aging (f ≈ 0), with the sweep always shown | Allen ([post2_brief.md](post2_brief.md), "Fixed by Allen's decisions") | Kept, with the sweep figure |
| The sensitivity is the split with some aging allowed: 42% [24, 54] (f ~ Beta(1, 4)) | The same | Given beside the headline. It doesn't fit `who_changed`'s key (one row per f), so 0.3.0's README states it, with its source ([model_plan.md](model_plan.md), section 11.4), and the post cites that |
| The binary model is the headline; the ordinal models only corroborate | The same | One sentence in the notes, with no numbers |
| Equal-country pooling is primary: "the typical country" | The same | Defined once; population weighting is a caveat |
| Per-country within-generation change is published, under the relaxed bars | Allen, 2026-12-15 ([period_cohort.md](period_cohort.md), section 8, call (a)) | The post counts countries and links to their pages |
| The Sweden sidebar is facts only: the report date and the evidence, not the Secretariat's reply | Allen, 2026-12-12 | Kept |
| No ranks, tiers or fastest lists on the site | [country_pages.md](country_pages.md), section 1 | The site's rule. The post keeps post 1's fastest list, with intervals and a statement that they overlap (decision 2) |

## Timing

1. Allen approved this brief and decided its calls (2026-12-17).
2. Drafting starts once estimates 0.3.0 is built and the combined site is built locally ([site_revision.md](site_revision.md), section 5.10, steps 1–2). The draft's numbers are read from the 0.3.0 tables, and its links are checked against the local build.
3. The draft is reviewed against this brief.
4. Publishing comes only after 0.3.0 and the site are live, so that every link resolves and every number matches the page it links to.
5. After publishing, Allen sends the post's link to the WVS and the EVS, as the IVS Conditions of Use ask.

## Reader

The readers of post 1 and post 2: readers of *Probably Overthinking It* and people who saw Allen's PyData Global talk. Curious and numerate, at ease with a chart and a percentage, not statisticians. They read for the story and check the figures. They don't know the WVS or the EVS. Some will follow a link to their own country's page; most won't.

## The problem the post solves

People who see the US result from the GSS ask about other countries. The post answers that in one read, with three results, and sends anyone who wants more to the site, where each country, each group and each method has its own page. It is a summary, not a report: each result gets a paragraph or two, a figure where it helps, and a link to its detail.

What readers should leave with:
1. Acceptance of homosexuality has increased in most of these 55 countries, not only the US, and in none has it clearly fallen. Where countries started, and how fast they moved, differs by region and by country.
2. Younger people are more accepting than older people almost everywhere.
3. In most countries, people born in the same decade became more accepting over the years, so adults changed their minds; that holds under any assumption about aging. How much of the rise came from younger generations replacing older ones depends on an assumption the surveys can't check: about half if people's views change little as they age, and down to about 1% if the whole age gap is aging.

## The post, in order

Target length: about 1,800–2,200 words, with four figures. Post 1 was about 2,350 words and post 2's brief planned 2,500–2,800, so most of the detail goes to the site.

| # | Section | Content | Figure | Links |
|---|---|---|---|---|
| 1 | Intro | Allen's intro from post 1, as it stands (decision 1): the PyData Global talk, the GSS example, people asking about other countries, the Public Data Toolkit. Then the short answer, with takeaway 3's condition | — | The talk |
| 2 | The data | Post 1's data section, shortened: the two programs, the question, the 55 countries and why, the region table, "these 55 countries, not the world". The scale decoded once: accepting means 5 or higher on 1–10; 5 and 6 are the middle of the scale, so it is a low bar, with a footnote on the 7–10 shares in the six named countries' latest surveys | — | methods#measure, methods#countries |
| 3 | Result 1: acceptance has increased in most countries | One curve per country, fitted to its surveys alone, with six named; the line is drawn midway between the two survey programs, stated once (decision 4). The count of rises, unclear changes and falls, and the typical rise per decade. Post 1's fastest six, each with its rise per decade and interval, and a sentence saying the intervals overlap, so the order isn't a strict ranking (decision 2). One paragraph on the four groups, with no figure (decision 5). Two sentences on uncertainty: the bands, and the countries whose two survey programs came one after the other (Albania is the example: its change is unclear). Every country has its own page | Figure 1 | country pages (one named country's page in the text, for example `USA.html`); the index; methods#trend, methods#intervals, methods#programs; `pooled.html#{group}` for the groups |
| 4 | Result 2: younger people are more accepting | The count of surveys in which older people are less accepting; the gap between 18–29-year-olds and people 70 and over in each country's latest survey, and the count where it is clear; the six named countries; and that, across all of every country's surveys, older people are less accepting | Figure 2 | methods#age; the country pages' `#age` |
| 5 | Result 3: generations, or everyone changing? | Four steps; the draft puts (c) before (b), so the 1990s follow the within-generation result they come from (accepted after the cold read, 2026-12-17). (a) Following people born in the same decade from survey to survey: in most countries they became more accepting over the years. (b) The one thing the surveys can't tell: how much of the steady age gap is aging. (c) The faster 1990s: a model fitted to all the countries at once finds the change was about twice as fast in the 1990s as after, slowing around 1999. (d) The split: the mechanism in two sentences, about half at little aging, why little aging, what the data supply and what the assumption supplies, the sweep, 42% with some aging allowed, and the "don't know" clause. (e) The groups, in pooled.html's words | Figures 3 and 4 | methods#generations, methods#who-changed, `pooled.html#{group}`, `pooled.html#all-55`, the country pages' `#same-decade` |
| 6 | Sidebar: Sweden 1996 | Post 1's sidebar, facts only (below) | — | data.html#owid |
| 7 | What this doesn't tell you | One short paragraph: one survey question; not safety, rights or treatment; fear and refusal where homosexuality is criminalized; these 55 countries, not the world | — | methods#limits |
| 8 | Notes and citations | The items in "Notes" below, and the citations | — | methods, data.html#cite |

### Section 5: how to say it

From [post2_brief.md](post2_brief.md) and [period_cohort.md](period_cohort.md), sections 6 and 10.4:

- **The within-generation result is about each country as a whole.** "People born in the same decade became more accepting over the years" holds at every assumption about aging, and shows that people who were already adults changed. It does not say how much of the rise is the times changing rather than aging: a within-generation rise is both together, split by the same unknown. So no sentence beside the within-generation count says "so X% is everyone changing" ([period_cohort.md](period_cohort.md), section 6, second row). No sentence per generation either: the lines share one path over time.
- **The count is over the countries where we state a change:** "in 35 of the 50 countries where we state a change". The five countries whose programs came one after the other get no statement (Albania, Bosnia and Herzegovina, Canada, North Macedonia, the United States).
- **Calibration, in the methods page's words,** with a link to methods#generations: the per-country intervals may be slightly narrow; differences between countries are overstated by about a sixth to a fifth; and a few of the 35 may not be real rises, since in a simulated test where no one changed, a rise or fall was claimed in about one country in seven (14.5%). So readers shouldn't compare countries' within-generation figures; the count and the average across countries are what the post reports.
- **The mode switch.** In the 11 countries whose latest surveys were answered mostly by web or mail, Japan among them, the within-generation change includes that switch. One sentence, with the countries listed in a note.
- **Everyone changing, or the surveys changing.** A change that hit every survey at once, in how the surveys were done, would look like everyone changing. Each program shows the pattern on its own, but a shift common to both can't be ruled out ([post2_brief.md](post2_brief.md), finding 5; [period_cohort.md](period_cohort.md), section 5.3: "period or survey-wide"). One sentence, where the split is explained.
- **The mechanism, in two sentences** ([post2_brief.md](post2_brief.md), section 5): "At every survey, older people are less accepting than younger ones. If that gap is purely a difference between generations, then as older generations die out and younger ones come of age, acceptance rises even if no one changes their mind."
- **The split keeps its condition in the same sentence:** "If people's views change little as they age, about half of the rise in the typical country came from younger generations replacing older ones, and the rest from people changing their minds." Then "the data supply the half, given the assumption; the assumption supplies the rest". Then the sweep, 42% [24, 54] with some aging allowed, and the direction of departures: if people grow less accepting as they age, more of the rise is people changing; if more accepting, less of it.
- **Why little aging,** in two sentences: one US panel study that follows the same people finds individual attitudes stable, and the post says it is one US study. The second study ([post2_brief.md](post2_brief.md), section 5) goes in a note, with its own assumption. The panel study's authors and claims are checked against the paper before drafting, as post 2's brief required.
- **The 1999 turn** ([post2_brief.md](post2_brief.md), section 3): "a model fitted to all the countries at once finds the change was about twice as fast in the 1990s as after, slowing around 1999". It is a pooled finding: never "every country turned". It is change in the times, or in how all the surveys were done then, as the next item says.
- **"Don't know":** about 44% if "don't know" counts as accepting, in a clause wherever the split appears.
- **The typical country** is the 55 averaged with equal weight, defined once.
- **Groups:** one sentence per group, in pooled.html's words ("on average across these 18 countries"), and for all 55 "on average across these 55 countries", linking to each. No comparison of groups that reads as a ranking.

## Facts

Every number comes from estimates 0.3.0, not from post 1's fits or post 2's results files. Each row names its table and column. Rows first written from 0.2.2 hold in 0.3.0, which moved no 0.2.2 value; rows marked 0.3.0 were read from its final build (2026-12-17). The draft still reads every value afresh.

### The data

| Fact | Table and column | Placeholder (0.2.2) |
|---|---|---|
| Surveys of the 55 used | `surveys`, rows with `used == 1`, by `program` | 320 (183 WVS, 137 EVS) |
| People who answered | `surveys.respondents`, summed over used rows | 443,554 |
| Span | `countries.first_year` minimum, `last_year` maximum | 1981–2023 |
| Surveys per country | `countries.surveys` | 4 to 10 |
| Median span | median of `countries.last_year` − `first_year` | 28 years |
| Missing answers | median of `surveys.dk_pct` over used rows | about 4.6% |
| The 7–10 shares in the six named countries' latest surveys, for the footnote | `survey_details.high_pct` (weighted) | 0.3.0: United States 48% (2017), Japan 55% (2019), Spain 62% (2017), Sweden 83% (2017), Russia 11% (WVS 2017, the age-gap survey; EVS 2017 is 7%), Nigeria 2% (2018) |
| Asked the question anywhere (449 surveys in 116 countries) and the region table | Not in the estimates | From [coverage.md](coverage.md), as post 1 has them. With the Sweden sidebar's 54.6%, the only numbers in the post not from 0.3.0; the data note says so |

### Result 1: the trend

| Fact | Table and column | Placeholder (0.2.2) |
|---|---|---|
| Countries where acceptance rose, was unclear, fell | `countries.change_direction` | 45 rise, 10 unclear, 0 fall |
| Unclear | the same | Albania, Armenia, Belarus, Bosnia and Herzegovina, Georgia, Nigeria, Peru, Serbia, Turkey, Ukraine |
| Typical rise | median of `countries.change_per_decade_med` | about 10 points per decade (9.97) |
| The six named countries, first and last years, on the midway line (decision 4) | `trend.accept_med`, `accept_lo90`, `accept_hi90` at `countries.first_year` and `last_year` | United States 25% (1982) to 68% (2017); Japan 18% (1981) to 76% (2019); Spain 30% to 84%; Sweden 50% to 92%; Russia 6% to 20%; Nigeria 4% to 4%, "changed little, if at all", the change between −3 and +3 points (`change_pts_lo90`, `hi90`) |
| The fastest six, with intervals (decision 2) | `countries.change_per_decade_med`, `_lo90`, `_hi90` | Taiwan 16.2 [8.7, 23.7]; Iceland 16.0 [11.8, 19.1]; Chile 15.7 [10.2, 23.1]; Argentina 15.2 [11.2, 17.9]; Japan 15.2 [12.8, 17.6]; Spain 15.0 [13.9, 16.4] points per decade. The intervals overlap each other and the next countries' (Switzerland, Norway and Austria, at about 14.5, fall inside all six), so the order isn't a strict ranking. The draft takes the six from 0.3.0 by the same rule, the six largest medians, and checks that they are still post 1's |
| The four groups (decision 5) | `countries.region`, `change_direction`, `change_per_decade_med` | Rises: Western Europe and Oceania 18 of 18, the Americas 8 of 9, post-communist Europe and the Caucasus 12 of 19, Asia and Africa 7 of 9. Median rise per decade: 12.4, 12.3, 5.2 and 4.5 points |
| Programs one after the other | `countries.programs_overlap == sequential` | five countries |
| Bands too narrow near a sharp turn | `calibration`, `sharp_turn_band_coverage` | 71% of years, not 90% |

### Result 2: the age gap

| Fact | Table and column | Placeholder (0.2.2) |
|---|---|---|
| Surveys in which older people are less accepting | `survey_details.age_gradient_pts_per_10y` < 0, over rows where it isn't NA | 0.3.0: 311 of 317; median −4.47, "about 4.5 points lower per 10 years of age" |
| Countries with a clear gap in the latest survey | `countries.gap_young_old_lo90` > 0, among rows with a gap | 49 of 52 |
| No clear gap in the latest survey | the same | Chile, the United Kingdom, the Netherlands |
| No gap given: too few people 70 and over | `countries.gap_note` | China, Nigeria, Turkey |
| Typical gap | median of `countries.gap_young_old_med` | about 21 points |
| Older people less accepting across all of a country's surveys | `countries.age_gradient_hi90` < 0, from the project's age-period-cohort model (the production fit on interview dates), which separates age from the times and generations | all 55 |
| The six named countries, 18–29 against 70+ | `age_latest.accept_pct` | United States 75% against 61%; Japan 95% against 54%; Spain 85% against 71%; Sweden 94% against 82%; Russia 28% against 17%; Nigeria: no 70+ band |

### Result 3: generations, or everyone changing

| Fact | Table and column | Placeholder |
|---|---|---|
| Countries where people born in the same decade became more accepting | `within_cohort`, country rows with `change_stated == 1`, `change_direction` | 0.3.0: 35 rise, 15 unclear, 0 fall, of 50 stated; 5 not stated. Unchanged by the exact-count rebuild, though 14 country statements moved by up to 0.9 points per decade (Austria 9.05, Iceland 11.33) |
| The same, on average across all 55 and by group | `within_cohort`, `scope` = `equal_country_mean_55` and the four groups, `change_per_decade_pts_*` | 0.3.0: all 55, +5.18 points per decade [4.66, 5.75]; Western Europe and Oceania 7.60 [6.81, 8.44]; the Americas 8.15 [6.55, 9.72]; post-communist Europe and the Caucasus 2.26 [1.47, 3.10]; Asia and Africa 3.49 [2.27, 4.79]. GW passed (coverage 1.00, slope 0.97) |
| Calibration of the per-country statement | `calibration` (0.3.0), T2c rows: coverage, slope, wrong-sign rate, S2's false-claim rate. [period_cohort.md](period_cohort.md) section 7.3 now requires all four | coverage 0.84–0.93; slope 0.81–0.86 (differences overstated by about a sixth to a fifth); wrong sign in at most 3.6% of countries; false claims 14.5% in S2 |
| Countries where the change includes a switch to web or mail | `countries.latest_selfadm == 1`; the codebook's `within_cohort` mode note | 11: Australia, Canada, Switzerland, Denmark, Finland, the United Kingdom, Iceland, Japan, the Netherlands, New Zealand, the United States |
| The split, little aging | `who_changed`, `scope == equal_country_mean_55`, `fit == dated`, `interval == clustered`, `f == 0`, `cohort_share_*` | 51% [44, 59] |
| The sweep | the same, at every `f` | 38% at 0.25, 26% at 0.5, 13% at 0.75, about 1% at 1 |
| The faster 1990s and the slow-down around 1999 | `period_turn`: rows `quantity == slope` (`per_decade_med`, `_lo90`, `_hi90`) and `quantity == largest_bend` | 0.3.0: slopes 1.00, 0.43 and 0.45 per decade on the log-odds scale over 1990–98, 1998–2007 and 2007–18, so "about twice as fast" in the 1990s; the largest bend at 1999, −0.58 [−0.80, −0.37] (negative: the change slowed) |
| With some aging allowed | 0.3.0's README, citing [model_plan.md](model_plan.md) section 11.4 (decided; it doesn't fit `who_changed`'s key) | 42% [24, 54] |
| "Don't know" counted as accepting | `who_changed`, `fit == survey_year_dk`, `interval == clustered`, `f == 0` | about 44% (43.9 [37, 53]) |
| Weighted by population | [../estimates/README.md](../estimates/README.md), "Who changed" | about 38% |
| A simple accounting of consecutive surveys | the same: 56–61% within generations | 39–44% from replacement, in a footnote |
| The groups at little aging | `who_changed`, the four regions, `fit == dated`, `interval == model`, `f == 0` | 0.3.0, whole numbers as on pooled.html: Western Europe and Oceania 45%, the Americas 33%, post-communist Europe and the Caucasus 70%, Asia and Africa 52% |

### Where post 1 and the estimates differ

The post uses the estimates.

| Point | Post 1's draft | Estimates 0.2.2 |
|---|---|---|
| Countries where acceptance rose | 46 of 55; 9 unclear | 45; 10 unclear |
| Albania | rises from 6% to 18%, with a hedge | unclear: +10 points [−0.1, +29], 6% to 16% |
| United States in 1982 | about 26% | 25% |
| Japan | about 20% in 1981 to about 79% in 2019 | the same at the WVS's own level (`accept_surveyed_med`), which post 1 drew for one-program countries; the post uses the midway line, 18% to 76% (decision 4) |
| Nigeria | between 4% and 7% in every survey (raw shares) | 5% to 5% at the WVS's level, 4% to 4% midway; "changed little, if at all" |
| Typical rise | about 10 points per decade (10.1) | about 10 (9.97) |
| Young more accepting | 311 of 317 surveys, median 4.5 points per 10 years of age, from a script | The same in 0.3.0 (`survey_details`): 311 of 317, median 4.47 |
| The 7–10 shares (footnote) | United States 50%, Japan 55%, Spain 61%, Sweden 81%, Russia 11%, Nigeria 2% | 0.3.0's weighted `survey_details.high_pct`: United States 48%, Spain 62%, Sweden 83%; the other three the same. The post uses 0.3.0's. Post 1's draft is superseded and left as it is |

## Figures

All drawn from the 0.3.0 tables, in `scripts/make_post_figures.py`, with the site's colors and axes where they overlap.

| # | Figure | What it says | Data |
|---|---|---|---|
| 1 | Acceptance over time, 55 countries: all in light grey, six named in color | Acceptance rose in most countries, from very different starting points | `trend.accept_med`, the midway line for every country (decision 4); bands for the named six |
| 2 | Acceptance by age band in the six named countries' latest surveys | Younger people are more accepting | `age_latest` |
| 3 | People born in the same decade, followed over the years, in Poland (decision 6) | People born in the same decade became more accepting as the years passed. The message is about the country as a whole, not one result per generation. The caption says the lines share one path over time, so their similar shapes come from the model | `cohorts`, Poland (0.3.0: its statement is a rise, 5.57 points per decade [2.58, 8.45]; the 1950s go from 14% in 1989 to 32% in 2017). 0.3.0 has no pooled lines to draw, so one country stands for the pattern, with a link to every country's `#same-decade`. First drafted with Czechia |
| 4 | The sweep: the share of the rise from generations replacing each other, against the share of the age gap that is aging | About half at little aging, falling to about none if the whole gap is aging | `who_changed`, all 55, dated, clustered. Post 2's revisions to the sweep figure apply: "f" only in the caption, the right end labelled "about 1%", the "don't know" clause in the caption |

Not used: post 1's 2×2 by region (a paragraph and pooled.html replace it, decision 5), post 2's toy picture (two sentences replace it), post 1's late-dip figure (the country pages carry it).

## Sidebar: Sweden 1996

As in [post1_brief.md](post1_brief.md), "Sidebar: Sweden 1996": facts only, with the report date (2026-12-09) and the evidence, and nothing about the reply. Its numbers are in OWID's convention (the 1–4 share, with "don't know" in the denominator):
- OWID's 20.6%: `owid_years.owid_reject_pct`, Sweden, 1998 (20.61).
- Our reading of the current file, 54.6%: from [owid_reproduction.md](owid_reproduction.md), since it is in OWID's convention and no table holds it.
- Sweden's 50% in 1990 and 16% in 1999 (EVS): `owid_years.owid_reject_pct`, Sweden, 1993 and 2004 (50.05 and 16.13).
- The corrected survey is Sweden's WVS 1996 row in `surveys`, with its `reversed_coding` flag in `survey_flags`.

It links to data.html#owid.

## Caveats and where they go

| Caveat | Where |
|---|---|
| These 55 countries, not the world | The data section, and section 7 |
| "Accepting" is a low bar: 5 and 6 are the middle of the scale | The data section, with the footnote on the 7–10 shares |
| One question; not safety, rights or treatment; fear and refusal | Section 7 |
| Two survey programs; five countries whose programs came one after the other | Section 3, two sentences, with methods#programs |
| Few surveys per country: the shape between surveys is mostly smoothing; don't read one country's timing | Section 3, one sentence |
| Bands too narrow near a sharp turn (71% of years) | Notes, with methods#sharp-turns |
| Intervals too narrow by the surveys' clustering | Notes, once |
| Missing answers, about 4.6% of respondents in the median survey, left out | Notes |
| Web and mail surveys in 11 countries; the within-generation change includes the switch | Section 5, one sentence; the list of countries in the notes |
| A change in how all the surveys were done would look like everyone changing | Section 5, one sentence |
| The split depends on how much of the age gap is aging | Section 5, in the sentence with the number, and the sweep |
| The within-generation statement: calibration; don't compare countries; no replacement conclusion beside it | Section 5 |
| "Don't know" | Section 5, a clause |
| Weighting by population gives about 38%: the typical country, not the typical person | Section 5, one clause, or notes |
| The panel study is US-only; the second study has its own assumption | Section 5, and a note |
| Group figures aren't any one country's | Section 5, where the groups appear |

## Notes

The post's notes section carries:
- the model in words: a smooth curve per country, a model fitted to all the countries at once for generations;
- the intervals: 90%, too narrow by clustering, and near sharp turns;
- the two programs, and the midway line: why Japan's curve sits a little below its own surveys (decision 4);
- web and mail surveys, with the 11 countries;
- flagged surveys: Sweden 1996 (corrected) and Hungary EVS 1999 (kept);
- missing answers;
- the question's wording and its sources: the WVS-7 master questionnaire, Q182, page 14, and the EVS variable report for ZA7503, variable F118, page 537, as post 1 cites them;
- one sentence on the ordinal models: a model of all ten answers gives the same trend (Allen's decision: they corroborate, no numbers);
- the simple accounting, 39–44%, as a footnote to section 5;
- the second study behind "little aging", with its own assumption;
- the citations.

## Left out

| Item | Why |
|---|---|
| A list of the slowest countries | Decision 2 keeps post 1's fastest list only; the unclear countries are named instead |
| Per-country splits | Not published: the per-country check failed |
| The late dips in Slovakia, Chile, Peru and Bulgaria | On their country pages |
| Other thresholds | Allen's decision: the binary model is the headline |
| Generations born after 1985, beyond direction | As in post 2's brief |
| GSS numbers | Only if Allen supplies them with a source, as for post 1 |

## Words to avoid

This table is the complete list for the post's main text. It combines [post1_brief.md](post1_brief.md)'s list, [post2_brief.md](post2_brief.md)'s additions and the site's jargon list ([site_revision.md](site_revision.md), section 5.6). The notes may name a technical term once, in a footnote.

| Avoid | Use instead |
|---|---|
| "fewer say it's never justifiable", "disapproval fell", "the decline" at the high level | "acceptance has increased", "the rise"; decode the scale once |
| logit, log-odds, logistic | "on a scale that doesn't let countries near the ceiling count for less"; log-odds in a footnote |
| RW2, random walk, time model, hierarchical, pooled, per-country fit | "a smooth curve fitted to each country's surveys"; "a model fitted to all the countries at once" |
| posterior, prior, "Allen's prior", "main" | "our estimate", "the assumption", "an assumption supported by a study that follows the same people" |
| APC, age-period-cohort | "separating aging, the times and generations" |
| identification, unidentified | "the surveys can't tell apart" |
| cohort, trajectory, within-cohort, cohort share, unexplained | "people born in the same decade", "generation" |
| period effect | "everyone changing at the same time" |
| f, sweep, "f =" | "the share of the age gap that is aging"; the figure, described |
| bend, curvature | "turn", "speed-up", "slow-down" |
| clustered interval, Bayesian bootstrap, design effect, Kish, effective sample size | "the range, allowing for which countries happened to be surveyed"; "the surveys' clustering" |
| Wilson, Newcombe | "90% interval" |
| program offset, offset, program-neutral, neutral level, house effect | "differences between the two survey programs"; "midway between the two programs" |
| self-administered | "answered mostly by web or mail" |
| synthetic | "a test on simulated data" |
| ISO3, OWID entity, survey IDs, snake_case column names | country names; plain descriptions |
| flagged for its level | "reads low for a documented reason" |
| slowest, top, leading, ranked; "fastest" except in the fastest-six sentence | describe regions and named examples. The fastest six (decision 2) are given with their intervals and the statement that they overlap; no other ranking language |
| "every country turned", early or late movers | the typical country; single countries' timing isn't resolved |
| "so half of the change is people changing their minds" beside the within-generation count | keep the split in its own paragraph, with its condition |

## Citations

Every published result cites both files (CLAUDE.md). The notes give the version actually used, in the publishers' formats, as [post1_brief.md](post1_brief.md) gives them, plus the estimates:
- Downey, Allen. 2026. Acceptance of homosexuality in 55 countries, 1981–2023: estimates from the WVS and EVS trend files. Version 0.3.0.
- The WVS Trend File, version 4.0.0 (the file released as v4.1), doi:10.14281/18241.27.
- The EVS Trend File, ZA7503 version 3.0.0, doi:10.4232/1.14021.

With the line "The DOIs' landing pages may now show later versions", and a link to data.html#cite.

## Decisions

Allen decided the brief's seven calls on 2026-12-16 and 2026-12-17. The options and recommendations are in the history (commit 41fbc73).

| # | Question | Decision (Allen, 2026-12-16/17) | Recommendation it replaced |
|---|---|---|---|
| 1 | The intro's length | Post 1's intro as it stands, not cut | Cut to two paragraphs |
| 2 | A list of the fastest countries | Post 1's list is kept: the six, with their rises per decade and intervals from 0.3.0's `countries.change_per_decade_*`, and a statement that the intervals overlap, so it isn't a strict ranking | No list |
| 3 | The count of surveys with an age gap (311 of 317), the 1999 turn, the 7–10 shares | Added to 0.3.0 by teal: `survey_details.age_gradient_pts_per_10y` and `high_pct`, and `period_turn` (2026-12-17) | Leave them out |
| 4 | Which line for the 23 one-program countries | The midway line everywhere, stated once. Japan reads 18% to 76% | The same |
| 5 | A regional view | One paragraph on the four groups from `countries.csv`, linking to pooled.html, with no figure | The same |
| 6 | The example country for Figure 3 | Poland (Allen, 2026-12-17, reopened after the draft's cold read): its programs agree at every pair, with no flags and no switch to web or mail. Czechia was the first decision; its surveys swing between programs (1991: EVS 41%, WVS 62%) | Czechia |
| 7 | Title | "Acceptance of Homosexuality Has Increased in Most Countries" | The same |

## After approval

1. Wait for the local site build (0.3.0 is final).
2. Build Figures 1–4 in `scripts/make_post_figures.py`, writing to `figures/` and `jb/figs/`.
3. Draft the post in `jb/`, replacing post 1's draft, with a draft-notes box listing the choices above. Post 1's draft stays in the history.
4. Review the draft against this brief, checking every number against 0.3.0 and every link against the local build.
5. Publish after 0.3.0 and the site are live; then Allen sends the link to the WVS and the EVS.

## Review triage (cold review, 2026-12-16)

A cold review checked every 0.2.2 placeholder and every anchor, and found them correct. It made 17 findings; the coordinator accepted all of them. "Call n" in the last column is now decision n under "Decisions".

| # | Finding | Decision | Where |
|---|---|---|---|
| 1 | Blocking: the calibration wording overstated it ("right in nearly every country") | Accepted. The methods page's words: slightly narrow intervals, differences overstated by about a sixth to a fifth, a few of the 35 may not be real rises (14.5% false claims in S2); don't compare countries | Section 5, "how to say it"; Facts, result 3; Caveats |
| 2 | Blocking: two caveats missing: the mode switch inside the within-generation change, and a change in how all the surveys were done | Accepted | Section 5, "how to say it"; Caveats; Facts, result 3 |
| 3 | Blocking: Figure 3 needs the shared-path note and a country-level message; Germany unchecked | Accepted. Caption and message revised. Germany checked: EVS 1981 is West Germany only, EVS 2017 self-administered; Czechia recommended | Figures; call 6 |
| 4 | Blocking: midway or own-level curves is a call; Japan's 20% to 79% wasn't an error | Accepted. New call; the "differ" table corrected for Japan and Nigeria | Call 4; Facts, result 1; "Where post 1 and the estimates differ" |
| 5 | Blocking: the regional takeaway was dropped without saying so | Accepted. A paragraph from `countries.csv`, as a call | Call 5; reader takeaway 1; the order, section 3; Facts, result 1 |
| 6 | Blocking: takeaway 3 read as unconditional | Accepted. Adults changed under any assumption; replacement's share depends on one, down to about 1% | "The problem the post solves" |
| 7 | 42% is settled, not open; 38% and 39–44% are in the README | Accepted. 42% listed as decided, sourced from 0.3.0's README; 38% and 39–44% cited from the README; call 3 re-scoped | Decided table; Facts, result 3; call 3 |
| 8 | 0.3.0's calibration should carry T2c's slope, wrong-sign and false-claim rates | Accepted. Required here, and added to [period_cohort.md](period_cohort.md) section 7.3 (commit 3d88e32) | Facts, result 3 |
| 9 | The 55-country figure's wording | Accepted. "On average across these 55 countries" | Section 5, "how to say it" |
| 10 | The intro is Allen's; only its length is open | Accepted | Decided table; call 1 |
| 11 | Call 2 argued from the wrong reason | Accepted. Argued from the overlapping intervals and the no-rank rule | Call 2 |
| 12 | Nigeria's wording | Accepted. "Changed little, if at all", as on the site | Facts, result 1 |
| 13 | "Of the 50 countries where we state a change" | Accepted | Section 5, "how to say it" |
| 14 | Settled points dropped without a place | Accepted. Sharp turns, missing answers, the wording's source, the ordinal sentence in the notes; the data-versus-assumption line and the mechanism in section 5 | Notes; Section 5, "how to say it"; Caveats |
| 15 | Sources for the median span, the sidebar's 50% and 16%, and the model behind the age direction | Accepted | Facts; Sidebar |
| 16 | site_revision.md said no gap interval includes zero in 0.2.2 | Accepted. Fixed there (commit cecc0cd) | [site_revision.md](site_revision.md), section 5.2, Section 4 |
| 17 | Words to avoid: partial list | Accepted. The table is now the complete list | Words to avoid |
