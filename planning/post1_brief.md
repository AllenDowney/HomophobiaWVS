# Brief: posts on acceptance of homosexuality in the WVS and EVS

*Brief for the HomophobiaWVS posts (Task 95). The per-country numbers below now come from the time fits (2026-12-12); the draft is [jb/acceptance_wvs.md](../jb/acceptance_wvs.md). First version 2026-12-12, revised after a cold review (triage at the end). Second version 2026-12-12, after Allen read the first: acceptance framing, a new intro and data section, per-country trends first, and the generations material moved to post 2 (recommended; see "One post or two"). Written before any draft, as Allen's rule for reader-facing pages asks. Drafting waits for Allen's approval.*

## Reader

Readers of Allen's blog, *Probably Overthinking It*, and people who saw his PyData Global talk. They are curious and numerate, and at ease with a chart and a percentage, but they aren't statisticians. They read for the story and check the figures. They don't know the World Values Survey (WVS) or the European Values Study (EVS).

What they should leave post 1 with:
1. Acceptance of homosexuality has increased in almost every country surveyed, not only the US.
2. How fast, and from where, differs a lot by country and region.
3. In nearly every survey, younger people are more accepting than older ones. That raises the question post 2 answers: is the change generations replacing each other, or people changing their minds?

## Framing: acceptance (Allen)

"The logic of 'fewer say it's bad' can be hard to parse, so at the high level let's say that acceptance has increased, and then when we're looking at results, we can decode the scale."

- **High level** (title, intro, section openings, takeaways): acceptance has increased.
- **Where results are shown** (the first figure and its text): decode it once. The question asks whether homosexuality "can always be justified, never be justified, or something in between", on a scale of 1 (never) to 10 (always). "Accepting" here means answering 5 or higher, that is, not saying never or rarely justifiable (1–4).
- **The figures plot the accepting share (5–10)**, so they rise with the headline. The analysis's outcome is the 1–4 share ([outcome_choice.md](outcome_choice.md)), and the accepting share is its complement among those who answered. Every number converts exactly: a fall of 10.7 points in the 1–4 share is a rise of 10.7 points in acceptance.
- **Say once that 5–6 is the middle of the scale.** Much of the early movement is into 5–6, not to 7–10 (exploratory_findings.md §2), so "accepting" is a low bar. A footnote gives the 7–10 share for the latest surveys of a few named countries, so no one reads 5+ as enthusiasm.
- **Post 2's split is unchanged by the framing.** On the log-odds scale, the rise in acceptance and the fall in the 1–4 share are the same change with the sign flipped, so the shares of it are identical.

## Post 1, in order

| # | Section | Content | Source |
|---|---|---|---|
| 1 | Intro | Allen's PyData Global talk (https://pretalx.com/pydata-global-2026/talk/8EPHAH/; Allen, 2026-12-12). One of its examples is the GSS homosexuality question, which shows acceptance in the US increasing quickly since about 1990. When he presents results like that, people often ask about other countries, and presenting only US data at a global conference feels incomplete. He's also been building the Public Data Toolkit, so this answers a frequent question and tests the new data-processing tools at the same time. Allen's own words, lightly edited. Resolved 2026-12-12: the intro stays as drafted, and Allen will revise it himself | Allen, 2026-12-12. No GSS numbers in the post unless Allen supplies them with a source |
| 2 | The data | Where the surveys come from and what they cover (table below) | [coverage.md](coverage.md), [country_rule.md](country_rule.md) |
| 3 | Acceptance has increased almost everywhere | Figure 1, then Figure 2, from a smooth curve fitted to each country's surveys alone (see "Per-country trends") | New per-country fits |
| 4 | Younger people are more accepting | Figure 3. In 311 of the 317 surveys that record ages, older people are less accepting, by a median of 4.5 points per 10 years of age (exploratory_findings.md §3). It ends on the question for post 2 | exploratory_findings.md §3 |
| 5 | Sidebar: Sweden 1996 | Facts only (below). It belongs in post 1, since it's about reproducing a published chart and testing the data tools | [owid_reproduction.md](owid_reproduction.md), [issues.md §1](issues.md) |
| 6 | Next time | One paragraph: if younger people are more accepting, is the increase generations replacing each other, or people changing their minds? Post 2 takes that up | — |
| 7 | Data note and citations | Outcome definition, the two programs, the flagged surveys, the region groups, the citation rule and the full citations | Below |

### The data section: what to report

From [coverage.md](coverage.md) and [coverage_countries.csv](coverage_countries.csv) (pdt-wvs 9b1d150, pdt-evs cefd588). Recounted 2026-12-12 on the current pins (pdt-wvs 66b0bdd, pdt-evs 0a1cc7f): 449 surveys in 116 countries and 605,817 answers, unchanged. The 55 countries' counts in the post (320 surveys, 443,554 answers) come from `data/cells_time.parquet`, on the same pins, without the 3 odd-scale surveys.

| Fact | Value |
|---|---|
| Programs | WVS (1981–2023) and EVS (1981–2018), both with the same question |
| Asked the question | 449 surveys in 116 countries, 605,817 answers |
| Countries with long enough series | 55: at least 4 surveys in 4 different 5-year periods, spanning at least 20 years, with overlapping ages |
| Their surveys | 323 (186 WVS, 137 EVS); 4 to 10 per country, median 6 |
| Years | 1981–2023; median span 28 years |
| Answers | 447,699 people who answered the question |
| By region (OWID's regions) | Europe 33 of the 42 surveyed, Asia 9 of 34, South America 6 of 9, North America 3 of 10, Africa 2 of 17, Oceania 2 of 2 |

The post says plainly that the 55 are mostly European and long-surveyed, and that Africa (Nigeria, South Africa) and much of Asia are thin. Claims are about these 55 countries, not the world.

A coverage figure is optional: `figures/coverage_countries_by_year.png` (surveys by country and year) shows the shape of the data well, if a post version fits.

## Per-country trends

Allen: start "with results from the time model across different countries (maybe the individual fits before getting to anything hierarchical)", and "probably not 55 panels, though!"

### The fits

**What exists:**
- Phase 1's straight-line fit per country (exploratory_findings.md §1: survey shares on year, with a program term). It gives the 48-of-55 count and the 10.7 points per decade, but a straight line can't show a speed-up or a plateau.
- The 30 single-country fits of the 15 longest series (model_plan.md §11.3). These separate the trend from age and generations, so they aren't the trend a reader expects ("what share of adults were accepting"). Not usable here.
- The pooled production fit. It's hierarchical, which Allen wants to come later, and it's also net of age and generations.

**What's needed:** a time-only fit per country, in the style of CultureWar's time model (CultureWar `time_model_plan.md`): one smooth curve per country, with no age or generation terms.
- **Data:** each survey's accepting share and its Kish effective sample size, from all 323 surveys of the 55 countries. Without age terms, the 3 surveys with no ages recorded (Finland 1981, Hungary 1982, South Korea 1982) can enter. Each survey sits at its fieldwork year, or is split by interview year where the dates allow it, as in the production cells.
- **Model:** the log-odds of the accepting share = a level + a smooth curve over years (RW2 on a yearly grid, the production prior on its scale) + a survey-level shock (the variation between surveys beyond sampling, as in production) + the program offset.
- **The program offset** is the hard part. Within one country, program and year are partly confounded. So the offset gets a prior from the pooled estimates, not a free per-country value: the model gives 0.21 logits and the close overlaps 0.50 (model_results.md). A prior of N(0.35, 0.15) covers both. The curve is drawn at the country's own program's level where one program surveyed it, and midway where both did (changed 2026-12-12: drawn midway everywhere, single-program countries sat about h/2 off their own surveys). This matters most for the 8 countries whose series exist only with both programs combined (country_rule.md).
- **Checks:** the usual bar (R-hat, ESS, divergences) for each fit; one synthetic check, a country simulated from a known curve with 4 and with 10 surveys; and a note that with 4–6 surveys, the shape between surveys is mostly the smoothing prior. The figures show 90% bands so this is visible.
- **Cost:** new code (a time-only build, about 60 lines beside `ivs/models/binary.py`), a 55-line Slurm list and a figure script. The single-country fits with age and generation terms took 27–113 s each, and a time-only fit is smaller. That makes one Unity array of 55 tasks, about 1 CPU-hour, under 15 minutes of wall clock once scheduled. About half a day of work with the checks.
- **Numbers:** once the fits pass, the post's per-country numbers (how many countries rise, the median rise per decade) come from them. Phase 1's 48 of 55 and 10.7 points per decade are placeholders until then. If the two differ, the brief records both and why.

### How to show 55 countries: options

| | Layout | For | Against |
|---|---|---|---|
| A | Small multiples by region, countries overlaid: a 2×2 of Western Europe and Oceania (18), post-communist Europe and the Caucasus (19), the Americas (9), Asia and Africa (9). In each panel, that group's countries in color, with end labels on the ones the text names, and every other country in light grey behind | Readers find their country; regional contrasts show (Western Europe high and rising fast, post-communist countries slower, the three falling); the grey keeps the panels comparable | 18–19 lines in two panels; labels need care, so only the named countries get them and a table in the data note lists the rest |
| B | Grouped by trend shape, using a stated rule: early movers (half of the country's total rise reached before 2000), late movers (after 2000), and flat or reversing (total change under 5 points, or falling) | Tells a story about timing | Timing per country is the weakest thing the data measure: no single country resolves the 1999 turn alone (§11.3), so countries would flip groups with one survey. "Early" also depends on when a country's first survey was. Invites "every country turned" readings |
| C | One panel: all 55 curves in light grey, the median of the countries' curves in bold, and 5–6 named countries highlighted (the US first, linking back to the talk; then e.g. Japan, Spain, Sweden, Russia, Nigeria) | One picture of "almost everywhere"; ties to the intro; simple | Hides most countries; readers can't find theirs |

**Recommendation: C as Figure 1, then A as Figure 2.** C makes the main point in one panel and opens from the US, where the intro left off. A lets readers find their country and shows the regional differences that the second takeaway needs. Don't use B: it rests on timing, which single countries can't resolve.

The region groups are a stated rule. Post-communist means the countries flagged `post_communist` in the cells (`ivs/models/cells.py`, the flag the house-effect variant uses), except China, which goes with Asia. The rest follow OWID's regions, with Oceania joined to Western Europe and Africa to Asia, because each has only 2 countries. A table in the data note lists every country's group.

## One post or two

**Recommendation: two posts.** Move the generations material (the toy picture, generations by year and by age, the split, the sweep, the 1999 turn) to post 2.
- **Length.** Post 1 now has an intro, a data section, two trend figures, the age figure and the Sweden sidebar. The generations material needs its own explanation of why the surveys can't separate aging from generations, and of the assumption the answer rests on. Both together would be about twice a usual post.
- **Order.** Allen asked for individual fits "before getting to anything hierarchical". Post 1 then uses only per-country fits, and the pooled model first appears in post 2.
- **Claims.** Everything in post 1 can be read straight from the surveys, with no assumption about aging. The assumption-dependent headline gets a post that can explain it properly.
- **The hook.** Post 1's age figure ends on the question post 2 answers.

If Allen wants one post, keep post 2's toy picture, the split figure and the answer table, and drop the by-age view of the generations figure.

## Figures, post 1

| # | Figure | What it says | Status |
|---|---|---|---|
| 1 | Acceptance over time, all countries (option C) | The accepting share rises in almost every country; the US, where the talk left off, among them | New, from the per-country time fits |
| 2 | By region (option A) | How fast and from where differs by region; three countries, already the least accepting, become less accepting | New, from the same fits |
| 3 | Younger people are more accepting | The accepting share by age band in a few countries' latest surveys | New. `explore_age_gradient.png` shows the gradient's size, not this, and isn't used |
| 4 | Sidebar: Sweden 1996 | See below | Text, or a small before/after |
| 5 | The latest surveys (in the notes) | The four curves that end in a dip (Slovakia, Chile, Peru, Bulgaria), each survey's result with a 90% interval on its Kish effective sample size, on the same axes as the curve and its band; dashed, the curve fitted without the latest survey | New, `post1_latest.png`, from `scripts/late_dips.py` and `fit_time.py --last` (Allen, 2026-12-12) |

Survey points go in one focused figure, not on Figures 1 and 2. Figure 1 has 55 curves and Figure 2 has 13–20 per panel; adding 320 points with intervals would bury the curves, and the points of one program sit off a curve drawn for both. The question the points answer, how far a curve's end follows one survey, matters only where a curve turns at the end. So the points go in a small figure next to the note on the latest surveys, with each curve drawn at its latest survey's program level so the end can be read against the last point.

What the model does with the last point (`data/models/late_dips.json`). The screen takes curves whose probability of a decline over the last five years is above 0.55 with a median decline of at least 1 point; that leaves out Nigeria's 0.3 points at 4–7%.

| Country | Latest survey | Curve's end, 90% band | Gap closed | P(decline, last 5 years) | With a second, matching survey |
|---|---|---|---|---|---|
| Slovakia | WVS 2022, 56% (n_eff 880) | 59%, 52–72% | 0.89 | 0.84, change −17 to +4 | 0.96, change −16 to −1 |
| Chile | WVS 2018, 57% (n_eff 397) | 62%, 53–82% | 0.80 | 0.57 | 0.86 |
| Peru | WVS 2018, 27% (n_eff 1,132) | 30%, 21–44% | 0.81 | 0.64 | 0.78 |
| Bulgaria | EVS 2017, 24% (n_eff 1,006) | 25%, 21–38% | 0.92 | 0.68 | 0.83 |

"Gap closed" is how far the curve's end moves, from the no-last-survey fit carried along its last slope, toward the latest point. The curve follows the last point most of the way, while the band widens at the end and skews away from the point, since the survey shock can absorb it. No dip's band excludes flat; with a second survey matching the latest, Slovakia's would. All 12 fits pass the bar (the repeat fits for Slovakia, Chile and Bulgaria at target_accept 0.99 with 4,000 draws).

## Sidebar: Sweden 1996

Facts ([owid_reproduction.md](owid_reproduction.md), [issues.md §1](issues.md)). The sidebar uses OWID's measure, the 1–4 share, and decodes it there, since it's about matching OWID's chart.
- Reproducing Our World in Data's chart from the WVS trend file matched every country and year except one. Sweden's 1996 WVS survey, which OWID plots as 1998, gave 54.6% where OWID shows 20.6%.
- Reversing the 1–10 scale for that survey gives 20.61447, OWID's value to the last digit. So in the file re-issued on 2026-02-14, the survey's answers run the other way from the copy OWID used.
- The evidence indicates the re-issued file is reversed:
  - in every other Swedish survey, disapproval rises with age, and in this one it falls;
  - its correlation with age is the largest positive one among the 446 WVS and EVS surveys with over 100 answers;
  - 54.6% doesn't fit between Sweden's 50% in 1990 and 16% in 1999 (EVS), and 20.6% does;
  - the whole battery of "justifiable" questions in that survey is reversed, not only this one (pdt-wvs 9b1d150).
- This analysis reverses it back. The EVS's own 1999 survey shows 16% independently, so Sweden's curve in Figures 1 and 2 doesn't rest on the correction alone.
- **Reported to the WVS:** the post says the issue was reported to the WVS on 2026-12-09, gives the evidence above, and stops there. It doesn't characterize the Secretariat's reply, which is private (Allen, 2026-12-12; "looking into it" is out). Correspondence stays outside this repo.

Tone: factual, no blame. It's a small file error caught by reproducing a published chart. It makes the case for reproducing published charts, and for the toolkit's checks.

## Key numbers, post 1

| Number | Value | Source |
|---|---|---|
| Coverage | see "The data section" | coverage.md; country_rule.md |
| Outcome | the share answering 5–10 on a 1–10 scale (1 = never justifiable), among those who answered; the complement of the analysis's 1–4 share | outcome_choice.md |
| Countries where acceptance rises | 46 of 55 with a 90% interval above zero; 9 unclear (Armenia, Belarus, Bosnia and Herzegovina, Georgia, Nigeria, Peru, Serbia, Turkey, Ukraine); none clearly falls. Albania rises from 6% to 18%, but its two WVS surveys (1998, 2002) and two EVS surveys (2008, 2018) never overlap, so the rise can't be separated from a program difference; since EVS surveys elsewhere read less accepting (pooled offset 0.21 logits on the 1–4 share), the switch probably understates the rise. Kept in the figures (Allen, 2026-12-12). Phase 1 had Albania falling: see model_results.md | model_results.md, "Per-country time fits" |
| Typical rise | median 10.1 points per decade (phase 1: 10.7) | the same |
| Fastest | Taiwan, Iceland, Chile, Argentina, Japan and Spain, 15–17 points per decade | the same |
| Slowest | most post-communist countries outside central Europe, plus India, the Philippines, Turkey, Nigeria and Peru | exploratory_findings.md §1 |
| Young more accepting | 311 of 317 surveys with ages; median 4.5 points per 10 years of age | [scripts/age_gradient_count.py](../scripts/age_gradient_count.py), recounted 2026-12-13 on the current set without the odd-scale surveys (was 313 of 320 in exploratory_findings.md §3) |

## Caveats, post 1

1. **These 55 countries, not the world.** Mostly European and long-surveyed; Africa and much of Asia are thin (the region table).
2. **"Accepting" is a low bar.** It means 5 or higher on the scale, and much of the early movement is to the middle (5–6).
3. **Two survey programs.** The EVS reads somewhat less accepting than the WVS in the same country and year. The curves allow for this, and the data note says how.
4. **Few surveys per country.** With 4–6 surveys, a curve's shape between surveys is mostly smoothing, and the bands show it. Don't read a single country's timing off its curve.
5. **Intervals are too narrow by the design effect,** since the files don't identify sampling clusters. The data note says so once.
6. **Flagged surveys:** Sweden 1996 (corrected, see the sidebar) and Hungary EVS 1999 (kept; its whole battery of justifiability questions reads less accepting, cause unknown). Both are named in the data note.
7. **India: resolved (2026-12-13), nothing to flag.** The four India surveys used (1990, 1995, 2012, 2023) ask "Homosexuality" on the 1–10 scale (Hindi समलैंगिकता; pdt-wvs ca40234). The "physical relations between people of the same sex" wording is only in 2001 and 2006, excluded with the odd-scale surveys (issue 4). The post no longer mentions India in "Flagged surveys", and it doesn't describe the odd-scale exclusions anywhere.

## Post 2 (moved from post 1): generations or everyone changing

Recorded here so the decisions of the first version aren't lost. Post 2 gets its own brief revision before drafting, and this section is its starting point.

### The question

In most countries surveyed, acceptance has increased since the country's first survey, which for most was in 1981–1995. Is that because older, less accepting generations are being replaced by younger, more accepting ones? Or did people of every age change their minds?

### The answer

All intervals are 90%, allowing for which countries happened to be surveyed. The post states this once. On the log-odds scale, the split of the rise in acceptance equals the split of the fall in the 1–4 share.

| Assumption | Share of the change from generations replacing each other | Source |
|---|---|---|
| **Attitudes change little with age itself (the headline)** | **about half: 51% [44, 59]** | [model_plan.md §11.4](model_plan.md), f = 0, clustered, fit on interview dates |
| Some aging toward disapproval allowed | about 42% [24, 54] | §11.4, f ~ Beta(1, 4) |
| Priors that also allow people to grow *more* accepting with age | 41–46%, with wider intervals (upper ends 62–65%) | §11.4 |
| Half of the age gap is aging | 26% | [model_results.md](model_results.md), sensitivities table; `figures/post_sweep.png` |
| All of the age gap is aging | about 1% | the same |

The rest, in each row, is everyone changing.

**How to say it.** Under the headline assumption, about half is everyone changing (49% [41, 56]). The direction of any departure depends on which way aging runs:
- if people grow less accepting as they age, more of the change is everyone changing;
- if they grow more accepting as they age, less of it is.

The post doesn't say "at least half is everyone changing" (review 1).

**The mechanism, in two sentences for the post.** At every survey, older people are less accepting than younger ones. If that gap is purely a difference between generations (not something that happens to people as they age), then as older generations die out and younger ones come of age, acceptance rises even if no one changes their mind. That replacement accounts for about half of the rise, and the rest is people changing.

**The scale.** The split is computed on the log-odds scale, which treats a change from 10% to 20% accepting as about as hard as one from 80% to 90%. The post says the split is "on a scale that doesn't let countries near the ceiling count for less", with log-odds named in a footnote. The simple accounting (comparing consecutive surveys in points) gives 39–44%, and it goes in a footnote as model_results.md drafts it.

**Why little aging is the headline** (the post must say this; §11.4):
- **Studies that follow the same people over time** don't find them becoming less accepting with age. A GSS panel study (2006–2014) finds individual attitudes toward homosexuality stable, and its authors read this as generational replacement. Danigelis, Hardy and Cutler (2007) find change within generations mostly toward tolerance.
- **Both are US studies.** The post says so.
- **The turns in the surveys** come in particular years, not at particular ages. That is consistent with little aging, but it can't measure a steady aging effect.
- **The data supply the 51%,** given the assumption. The assumption supplies the rest. The post doesn't present the 51% as measured without it.

### Figures, post 2

| # | Figure | What it says | Status |
|---|---|---|---|
| 1 | A toy picture | Three ways an increase can happen: generations replacing each other, everyone changing at once, people changing as they age | New, schematic, no data |
| 2 | Generations followed over time, by year and by age | In the by-year view, every generation's line rises in the same years. In the by-age view, the rises come at different ages for different generations but in the same calendar years. That is the mark of change in the times, not of aging | `figures/evidence_cohorts.png`, redrawn as the accepting share. Post version: the pooled panel, plus Japan |
| 3 | The split, and how it shifts with aging | 51% at f = 0, 26% at 0.5, 1% at 1 | `figures/post_sweep.png`. Revise: drop "(cohort)" and "(period)"; move "bends", "log-odds" and "f" into the footnote; name the x-axis "share of the age gap that is aging"; put the citations in the caption |

**What Figure 2 can and can't carry:**
- **The 1999 turn isn't visible** in the pooled panel, which has four time points. The text attributes it to the model: "a model fitted to all the surveys finds the change was about twice as fast in the 1990s as after" (§11.3, slopes −1.01 then −0.44 and −0.49 on the log-odds scale per decade, production fit on survey years; the dated fit agrees, §11.6).
- **The oldest generations** (born in the 1920s and 1930s) barely move from 1995–2001 to 2005–09 (+0.2 and +0.5 points in the 1–4 share), while the others move 4–5. The caption says so.
- **The by-age view can't show the absence of aging.** Each generation becomes more accepting as it ages, but that is aging plus the change in the times together (§11.1). The caption says the rises line up by year, not by age, and doesn't say "aging isn't happening".
- **It's a pooled finding.** In the 15 longest series fitted one at a time, the countries agree in direction (12 of 15), but no single country shows the 1999 turn clearly: each has only 2–6 surveys in 1990–2007 (§11.3, "Per-country fits"; `scripts/per_country.py`). Never write "every country turned".

### Key numbers, post 2

| Number | Value | Source |
|---|---|---|
| Surveys in the model | 317 of the 320 with ages | model_plan.md §11.6 |
| Generations' share, little aging | 51% [44, 59] | §11.4 |
| With some aging allowed | 42% [24, 54] | §11.4 |
| Sweep points | 51%, 26% and 1% at f = 0, 0.5 and 1 | model_results.md; post_sweep |
| The 1990s were faster | about twice as fast as after 1999 | §11.3 |
| Shared across ages | no evidence that the turn differs between ages 18–39, 40–59 and 60+ | §11.3, shared-bends test |
| Shared across programs | the WVS alone and the EVS alone both turn around 1999 (WVS weaker: +0.35, against +0.64) | §11.3 |
| Countries alone | same direction in 12 of 15, none clear alone | §11.3, per-country fits |
| DK sensitivity | about 44% if "don't know" counts as accepting | model_results.md, Sensitivities |
| Population weighting | about 38% if countries are weighted by population (China and India carry over half) | model_results.md; population_weights.md |
| Simple accounting | 39–44% | model_results.md, footnote text |

The DK and population-weight figures come from the fits on survey years, not interview dates. The interview-date fit moved the headline by 0.2 points (§11.6), so the post cites them as "about".

### Caveats, post 2

1. **Typical country, not any one country.** The split is for the typical country, averaged over 55 with equal weight. The turn around 1999 is clear only when countries are pooled.
2. **The one thing the surveys can't tell.** They show when attitudes turned, but not how much of the steady gap between young and old is aging. The headline assumes little, on the grounds above. The sweep shows what happens otherwise.
3. **Change in the times, or change in the surveys.** A shift that hits everyone in a survey at once looks like real change. The turn appears in both the WVS and the EVS, so it isn't a difference between the two programs. A change common to both can't be ruled out.
4. **The test for "same years at every age" has limits.** It finds no difference between three broad age groups. It would catch a difference as large as the turn itself (a simulation shows this), but it could miss smaller ones.
5. **Don't know:** counting "don't know" as accepting gives about 44%.
6. **Weighting:** weighting countries by population gives about 38%. Equal weights answer "the typical country" and population weights "the typical person". The post uses the first and says so.
7. **The newest generations** (born after 1985): no claims about them.

## Words to avoid

| Avoid | Use instead |
|---|---|
| "fewer say it's never justifiable", "disapproval fell" at the high level | "acceptance has increased"; decode the scale where results are shown |
| logit, log-odds | "on a scale that doesn't let countries near the ceiling count for less"; log-odds only in a footnote |
| RW2, time model, hierarchical, pooled | "a smooth curve fitted to each country's surveys"; in post 2, "a model fitted to all the countries at once" |
| APC, age-period-cohort | "separating aging, the times and generations" |
| identification, unidentified | "the surveys can't tell apart" |
| posterior, prior | "our estimate", "the assumption" |
| cohort, unexplained | "generation" or "people born in the same decade"; define "cohort" once if it's used |
| period effect | "everyone changing at the same time" |
| f | "the share of the age gap that is aging", named once on the sweep figure |
| bend, curvature | "turn", "speed-up" or "slow-down" |
| clustered interval, Bayesian bootstrap | "the range, allowing for which countries happened to be surveyed" |
| house effect, program offset | "differences between the two survey programs" |
| early movers, late movers (of single countries) | describe regions or the typical country; single countries' timing isn't resolved |
| "Allen's prior", "main" | internal; the post says "an assumption, supported by studies that follow the same people" |

## Data citations and terms

**Rule (main, 2026-12-12): cite the version actually used, in the publisher's format.** Don't cite a later version we haven't seen. The data note adds one line: "The DOIs' landing pages may now show later versions."

- **WVS:** Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris, E. Ponarin & B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set. Madrid, Spain & Vienna, Austria: JD Systems Institute & WVSA Secretariat. Data File Version 4.0.0 (re-issued 2026-02-14; file Trends_VS_1981_2022_Stata_v4_1.dta, downloaded 2026-12-09). doi:10.14281/18241.27.
- **EVS:** EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0, doi:10.4232/1.14021.

**Terms basis** (recorded 2026-12-12, under the standing rule):
- **What the IVS Conditions of Use allow** (pdt-wvs and pdt-evs READMEs, read 2026-12-09): use for non-profit purposes ("scientific publications, research, teaching and similar"), no redistribution of the data files, and correct citations wherever results are published, in the footnotes or references. They also ask for a citation or copy of each publication to be sent to the WVS and the EVS.
- **Why the posts qualify:** they are non-commercial blog posts that publish aggregate results, not data, and they are research writing of the "similar" kind. So they comply.
- **GESIS's own ZA7503 terms** ("academic research and teaching") couldn't be read in full, because their site blocks scripts. Nothing read prohibits this use, so we proceed.
- **After each post is published:** Allen sends its link to the WVS and the EVS.

## Out of scope for post 1

- Generations, aging and the split (post 2).
- Thresholds other than 5+, and the ordinal models.
- The pooled model and its modeling details.

## After approval

1. Build the per-country time fits (code, synthetic check, Unity array), and replace the placeholder numbers.
2. Draft post 1 in `jb/` (the Jupyter Book folder, set up 2026-12-12 on MarriageNSFG's model), with its figures in `jb/figs/`, written there by `scripts/make_post_figures.py`.
3. Review the draft against this brief.

## Triage of Allen's reading (2026-12-12)

| # | Allen's point | Decision |
|---|---|---|
| 1 | Say "acceptance has increased" at the high level; decode the scale where results are shown | Adopted: "Framing"; the figures plot the 5+ share; a words-to-avoid row added. The 1–4 share stays as the analysis outcome, and the numbers convert exactly |
| 2 | Open on the PyData Global talk and the GSS example; why other countries; testing PDT | Adopted: the intro row, in his words lightly edited. Resolved 2026-12-12: the talk link is in, and the intro stays as drafted until Allen revises it |
| 3 | Then the data sources, with coverage | Adopted: the data table, with regions and the selection caveat |
| 4 | Then per-country trends from simple time-model fits, before anything hierarchical; not 55 panels | Adopted: the time fits are specified with their cost; layouts A–C compared; recommendation C then A, not B |
| 5 | The age, period and cohort material after the per-country trends; one post or two | Recommendation: two posts. The generations material moves to post 2, kept above as its starting point |
| — | Earlier decisions | Kept: Sweden facts only; never "every country turned"; the citation rule; the words to avoid (extended) |

## Review triage (cold review of the first version, Sonnet, 2026-12-12)

Findings about the generations material now apply to post 2.

| # | Finding | Decision |
|---|---|---|
| 1 | "About half or more" fails when people grow more accepting with age | Accepted: the direction now depends on which way aging runs |
| 2 | No plain mechanism for the 51%; scale; where the 39–44% goes | Accepted: mechanism, scale and points per decade added; the accounting goes in a footnote |
| 3 | The generations figure can be read as aging; the 1999 turn isn't visible; the oldest generations are flat | Accepted: "What Figure 2 can and can't carry" (post 2) |
| 4 | Why little aging is the headline isn't stated; takeaway unconditional | Accepted: grounds added; takeaway conditional (post 2) |
| 5 | The per-country claim had no source | Accepted: §11.3 now holds it (commit 8132d12); model_results "Still to do" updated |
| 6 | The Secretariat reply is in no source; publishing a private reply | Accepted. Allen decided (2026-12-12): facts only, the report date and the evidence; the reply isn't characterized |
| 7 | The citation unresolved | Resolved by main's rule: version 4.0.0 as used, full string |
| 8 | "Never justifiable" and "1981–1990" are wrong | Accepted |
| 9 | Wrong source for the 26% row | Accepted |
| 10 | The interval level isn't stated | Accepted |
| 11 | post_sweep breaks the word list; no citations | Accepted: revision for the post listed (post 2) |
| 12 | The age figure doesn't show what's claimed | Accepted: new figure (post 1, Figure 3) |
| 13 | Figure 1 is 55 panels; no toy picture | Accepted: post 1's Figures 1–2 replace the 55 panels; the toy picture is in post 2 |
| 14 | The Sweden sidebar is stated too firmly; the OWID year | Accepted: "the evidence indicates"; OWID's 1998; EVS 1999 corroborates. pdt-wvs found no other reversal in 306 surveys, but WVS's original wave-3 file wasn't checked, so "indicates" stays |
| 15 | Missing caveats (test power, programs, house effect, S5) | Accepted, except S5: a whole-survey error leaking into the trend is a methods-note detail, since no claim rests on one survey |
| 16 | Terms basis not recorded | Accepted: dated basis added |
| 17 | Internal labels; 317 against 320; the fit cited | Accepted |
