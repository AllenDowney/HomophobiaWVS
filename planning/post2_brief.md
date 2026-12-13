# Brief: post 2, generations or everyone changing

*Brief for the second post in the series (Task 95). Written 2026-12-13 by Claude (red), from the post 2 material in [post1_brief.md](post1_brief.md) ("One post or two" and "Post 2 (moved from post 1)"), [model_plan.md §11](model_plan.md) and [model_results.md](model_results.md). Revised after a cold review (triage at the end). Written before any draft, as Allen's rule for reader-facing pages asks. Drafting waits for Allen's approval.*

## Fixed by Allen's decisions

These aren't open in this brief ([handoff.md §3](handoff.md); [model_plan.md §11.8](model_plan.md)):

| Decision | What it means for the post |
|---|---|
| The headline is "about half", at f ≈ 0 | The answer leads with 51%, stated as conditional on little aging |
| Beta(1, 4) is the sensitivity, and the sweep over f is always shown | The sweep figure is in the post; 42% [24, 54] is given beside the headline |
| The binary model is the headline; the ordinal models only corroborate | One sentence in the notes; no shares other than 5–10 from a model |
| The dated cells (`APC_real_t4000_ss0_dated`) are production | The headline, the sweep and the turn come from that fit |
| Equal-country pooling is primary | "The typical country", defined once as the 55 countries averaged with equal weight; population weighting is secondary, one item in section 6 |
| The "newest cohorts less far ahead" observation stays out | Not in the post (§7, decision 4) |

## Reader

The same readers as post 1: readers of *Probably Overthinking It* and people who saw the PyData Global talk. Curious and numerate, not statisticians. Most will have read post 1, but the post has to stand alone for those who haven't, so it recaps post 1 in a short paragraph.

What readers already have from post 1 ([jb/acceptance_wvs.md](../jb/acceptance_wvs.md)):
- the two programs, the question, the 1–10 scale and "accepting" as 5 or higher;
- the 55 countries, mostly European, and "these countries, not the world";
- acceptance rose in 46 of 55, by a median of about 10 points per decade;
- younger people are more accepting in nearly every survey, by a median of 4.5 points per 10 years of age (post 1's count of surveys is being rechecked; see gap 5);
- the closing question: is the increase generations replacing each other, or people of every age changing their minds? Post 1 said the answer needs "an assumption about how people's views change as they age".

## The claim in one sentence

If people's views change little as they age, as the studies that follow attitudes over people's lives suggest, then in the typical country about half of the increase in acceptance came from younger, more accepting generations replacing older ones, and the other half from people of every age changing their minds, most quickly in the 1990s.

What readers should leave with:
1. Both happened, in roughly equal parts, under an assumption the post states and defends.
2. The evidence that everyone changed: the big steps came in the same years for every generation, not at the same ages, and the change was fastest in the 1990s.
3. The surveys can't tell how much of the steady age gap is aging, so the split depends on that assumption. The sweep shows how.

## The post, in order

Target length: about 2,500–2,800 words with three figures. That is longer than post 1 (about 2,350 including its notes), because section 4 is conceptual. Section 5 keeps its numbers few and lets the sweep figure carry the rest.

| # | Section | What it shows | Figure | Numbers used |
|---|---|---|---|---|
| 1 | Intro | Recap post 1 in three sentences, and restate its closing question. Then the short answer, conditional, as post 1 gave one up front | — | 46 of 55; "nearly every survey"; 4.5 points per 10 years; "about half" |
| 2 | What could produce the age gap and the rise | Two facts from post 1 to explain: the young are more accepting than the old, and acceptance has risen. Three simple stories. Generations differ, and no one changes: every survey shows an age gap, and the average rises as older generations are replaced. Everyone changes at the same time: the average rises, but on its own it makes no age gap. People grow less accepting as they age: every survey shows an age gap, but the average doesn't rise. The real data have both facts, so the truth is some mix | Figure 1, toy picture (new) | none |
| 3 | Following generations across surveys | Group people by birth decade and follow each group from survey to survey. In the by-year view, the big steps come in the same years for every generation, and the first step, in the 1990s, is the steepest for every generation seen in it (those born 1920–69). In the by-age view, the same steps come at different ages. So the steps are tied to calendar years, not to particular ages: change in the times, or in how all the surveys were done then (section 6 comes back to this). The figure can't show whether there is also a steady aging effect. Then the model: change was about twice as fast in the 1990s as after; the slow-down around 1999 came in the same years for young, middle-aged and old; and both programs show it, the WVS less strongly | Figure 2, the evidence figure, redrawn | 11–17 points; −0.2 and −0.5 (oldest); "about twice"; 1999 |
| 4 | The one thing the surveys can't tell | In any single survey, older people are less accepting. That gap could be generational (they were always less accepting) or aging (people become less accepting as they age), or a mix. In Figure 1, the first and third stories look the same in any one survey. Because birth year = survey year − age, a steady gap of either kind leaves the same pattern across surveys too. The steps in section 3 can be dated, but a steady aging effect has no step to date | Points back to Figure 1 | none |
| 5 | About half | The answer under little aging: 51% [44, 59], the other half everyone changing. The mechanism in two sentences (from post1_brief.md). Why little aging: one US panel study and one US analysis of repeated surveys, and the steps in section 3 as weak support. Then the sweep figure, and one alternative: with an assumption that allows some aging, 42% [24, 54]. One sentence on the two ranges: the first holds for a fixed assumption, the second also spreads over the assumption. The direction of any departure depends on which way aging runs. One clause: about 44% if "don't know" counts as accepting (section 6) | Figure 3, the sweep, revised | 51% [44, 59]; 42% [24, 54]; 44%. The figure carries 26% and about 1% |
| 6 | What else could change the answer | Three short items. "Don't know" answers: about 44% if counted as accepting, since they are more common among older people. Weighting by population: about 38%, because China and India carry over half the weight (43% without India); the typical country, not the typical person. Change in how all the surveys were done: a shift that hit every survey at once would look like everyone changing; each program shows the 1990s pattern on its own, but a shift common to both can't be ruled out | — | 44%; 38%; 43% |
| 7 | Conclusion | Both forces, roughly equal, under a stated assumption; the change in the times was concentrated in the 1990s; generational replacement keeps working as long as the young are more accepting than the old | — | — |
| 8 | Notes | The model in words; the scale; the simpler accounting (footnote); the intervals; what's pooled; the ordinal corroboration; the data note and citations | — | below |

### Section 3: what the figure and the text can carry

From [post1_brief.md](post1_brief.md), "What Figure 2 can and can't carry", revised:
- **The fast 1990s show in the figure, but the date of the turn doesn't.** The pooled panel has four time points. Its first step is the steepest for every generation seen in it (born 1920–69; the 1970s and 1980s lines start later): about 1.9 points per year, against 0.5 and 0.8 after ([model_plan.md §11.2](model_plan.md)). The model dates the slow-down: "a model fitted to all the countries at once finds the change was about twice as fast in the 1990s as after, slowing around 1999". The production fit gives slopes of 1.00, 0.43 and 0.45 per decade on the log-odds scale over 1990–98, 1998–2007 and 2007–18. The largest turn anywhere peaks at 1999, and it is a slow-down ([turning_points_APC_real_t4000_ss0_dated.json](../data/models/turning_points_APC_real_t4000_ss0_dated.json), gitignored). The post doesn't mention the speed-up around 1990, which the figure starts too late to show.
- **The oldest generations** (born in the 1920s and 1930s) are essentially flat from 1995–2001 to 2005–09, moving −0.2 and −0.5 points in the accepting share. The 1940s–60s generations gain 4–5 points, and the 1970s generation 2 (§11.2, stated there in the 1–4 share). The caption says so. So the text says "the big steps came in the same years for every generation", not "every generation rose in the same years".
- **The by-age view can't show the absence of aging.** Each generation becomes more accepting as it ages, but that is aging and the times together. The caption says the steps line up by year, not by age, and doesn't say "aging isn't happening".
- **It's a pooled finding.** In the 15 longest series fitted one at a time, the turn has the same direction in 12, and no country shows it clearly alone (§11.3, "Per-country fits"). Never write "every country turned".
- **Same years at every age** is "no evidence that the slow-down differs between ages 18–39, 40–59 and 60+". The test would catch a difference as large as the turn itself, and could miss smaller ones (§11.3, S10).
- **Each program alone** turns around 1999, the EVS clearly (+0.64) and the WVS less strongly (+0.35, with fewer long series). So it isn't a difference between the WVS and the EVS. A change common to both at once can't be ruled out. The post says "change in the times, or in how all the surveys were done then" in section 3, and explains it in section 6.
- **Japan's 2019 survey was self-administered** (web and mail; [mode_note.md](mode_note.md)), and its last step is steep. Japan's main step, in the 1990s, was in interviewed surveys. The caption says so in one clause, pointing to post 1's note.

### Section 5: how to say it

From post1_brief.md, kept:
- **The mechanism.** "At every survey, older people are less accepting than younger ones. If that gap is purely a difference between generations, then as older generations die out and younger ones come of age, acceptance rises even if no one changes their mind. That replacement accounts for about half of the rise, and the rest is people changing."
- **The other half.** Under the headline assumption, the other half is everyone changing. The post doesn't give 49% [41, 56] separately.
- **The direction of departures.** If people grow less accepting as they age, more of the change is everyone changing. If they grow more accepting as they age, less of it is. The post doesn't say "at least half is everyone changing".
- **Why little aging** (§11.4):
  - a GSS panel study, which follows the same people (2006–2014), finds individual attitudes toward homosexuality stable, and more stable with age. Its authors read this as generational replacement;
  - Danigelis, Hardy and Cutler (2007) analyze the repeated GSS surveys (1972–2004), not a panel. They find change within generations mostly toward tolerance. That analysis rests on an identifying assumption of its own, and the post says so in a note;
  - both are US studies, and the post says so;
  - the steps in section 3 come in particular years, not at particular ages. That is consistent with little aging, but it can't measure a steady aging effect.
- **What the data supply.** The data supply the 51%, given the assumption; the assumption supplies the rest. The post doesn't present the 51% as measured without it.
- **The panel study's reference.** §11.4 gives only its title and DOI (doi:10.1080/00918369.2021.2004795). Before drafting, get its authors and check its claims ("more stable with age", the authors' reading) against the paper. The headline's assumption leans on it most.
- **The scale.** "On a scale that doesn't let countries near the ceiling count for less", with log-odds named in a footnote. The split of the rise in acceptance equals the split of the fall in the 1–4 share on that scale.

## Figures

| # | Figure | What it says | Status |
|---|---|---|---|
| 1 | What could produce the age gap and the rise | Three small panels on the same axes (survey year against the accepting share), each with four generations' lines and the population average as a bold line. (a) Generations differ, no one changes: flat lines at different levels; the average rises as older lines end and newer ones begin. (b) Everyone changes at the same time: all lines rise together; no gap between them. (c) People grow less accepting as they age: each line falls as its generation ages; every survey shows an age gap, but the average stays flat. A marker on (a) and (c) at one survey year shows the same age gap. No data; labeled as made up | New, schematic. Add to `scripts/make_post_figures.py` as `toy_figure` → `figures/post2_toy.png` |
| 2 | Generations followed over time, by year and by age | In the by-year view, the big steps come in the same years for every generation, and the first is the steepest. In the by-age view, the steps come at different ages | Redraw of [`figures/evidence_cohorts.png`](../figures/evidence_cohorts.png) as `figures/post2_generations.png`: the accepting share (5–10), not the 1–4 share; the pooled panel plus Japan only; "born in the 1950s" labels. The caption states the 35 countries, that each line keeps the same countries, the oldest generations' flat step, and that Japan's 2019 survey was self-administered |
| 3 | How much of the rise is generations replacing each other | 51% at little aging, 26% at half, about 1% at all; the band for a given assumption | Revision of [`figures/post_sweep.png`](../figures/post_sweep.png) as `figures/post2_sweep.png` (the diagnostic stays). Changes: "rise in acceptance", not "decline"; drop "(cohort)" and "(period)"; name the x-axis "share of the age gap that is aging", with "f" only in the caption, once; the caption measures the rise in the accepting share (5–10) and adds "about 44% at the left end if 'don't know' answers count as accepting"; move "log-odds" to the post's footnote; put the citations in the caption. Label the right end "about 1%", since its band crosses zero. Numbers unchanged: the same CSV |

Not used: [`figures/model_sweep.png`](../figures/model_sweep.png) (diagnostic), `accounting_*.png` (the accounting is a footnote), `explore_lexis_chosen.png` and `coverage_cohorts.png` (internal).

## Key numbers and their sources

All from the production fit on interview dates unless the source says otherwise. All intervals are 90%; the split's intervals are clustered by country, "allowing for which countries happened to be surveyed".

| Number | Value | Source |
|---|---|---|
| Recap: countries where acceptance rose | 46 of 55, median about 10 points per decade | Post 1; [model_results.md](model_results.md), "Per-country time fits" |
| Recap: young more accepting | nearly every survey; median 4.5 points per 10 years of age. Post 1's "313 of 320" isn't repeated until recounted (gap 5) | Post 1; [exploratory_findings.md §3](exploratory_findings.md) |
| Surveys in the model | 317: post 1's 320, less the 3 with no ages recorded | model_plan.md §11.6; model_results.md, "Per-country time fits" |
| Headline, f = 0 | 51% [44, 59] (50.8% [44.3, 59.4]) | [real_sweep_APC_dated_clustered.csv](../data/models/real_sweep_APC_dated_clustered.csv); [headline_prior_APC_real_t4000_ss0_dated.json](../data/models/headline_prior_APC_real_t4000_ss0_dated.json) (both gitignored); §11.4 |
| Everyone changing, f = 0 | the other half (49% [41, 56]; not quoted) | complement of the headline |
| Sweep at f = 0.5, 1 (on the figure) | 26% [23, 30]; about 1% (band −1 to 3, so no interval in the text) | real_sweep_APC_dated_clustered.csv |
| Sensitivity, f ~ Beta(1, 4) | 42% [24, 54]; this range spreads over the assumption as well as the data | headline_prior_..._dated.json, clustered; §11.4 |
| Priors allowing f < 0 (notes only) | 41–46%, upper ends 62–65% | §11.4 table |
| The 1990s were faster | slopes 1.00, 0.43, 0.45 logits per decade over 1990–98, 1998–2007, 2007–18; "about twice as fast" | [turning_points_APC_real_t4000_ss0_dated.json](../data/models/turning_points_APC_real_t4000_ss0_dated.json), period_global |
| The slow-down | +0.57 [0.36, 0.79] at 1998 (a change of slope toward slower change); the knot grid peaks at 1999, +0.58 [0.37, 0.80] | the same file; §11.6 table |
| Same at every age | 1998 turn +0.61, +0.59, +0.56 at 18–39, 40–59, 60+; young minus old +0.05 [−0.01, 0.15] | §11.3, shared-bends test (fit on the survey-year cells, `pba`) |
| Each program alone | WVS +0.35 [0.08, 0.69], EVS +0.64 [0.40, 0.91], both peaking at 1999; the WVS fit has 9 long series, 4 with a positive turn; the EVS fit misses the bar on a key parameter, though its turn mixes well | §11.3 (fits on the survey-year cells) |
| Countries alone | same direction in 12 of 15; none clear alone | §11.3, per-country fits |
| Pooled generations figure | every generation born 1920–69 gains 11–17 points between 1989–93 and 1995–2001; from 1995–2001 to 2005–09 the 1920s and 1930s generations move −0.2 and −0.5 points, the 1940s–60s gain 4–5 and the 1970s 2; about 1.9, 0.5 and 0.8 points per year over the three steps | §11.2 (stated there for the 1–4 share; the 5–10 share is its complement among those who answered, and the figure averages logits, so the changes carry over with the sign flipped). Recheck after the redraw |
| DK bound | about 44% if "don't know" counts as accepting | model_results.md, Sensitivities (survey-year cells: 43.8% [40.1, 47.6], model-based, not clustered) |
| Population weighting | about 38%; 43% without India; China and India carry over half the weight | model_results.md, Sensitivities (survey-year cells); [population_weights.md](population_weights.md) |
| Other sensitivities | priors, shock distribution, sample-size scaling, mode coding, dropping Hungary 1999 or India: 49–52% | model_results.md, Sensitivities (survey-year cells) |
| Simple accounting | 39–44% (footnote) | model_results.md, "Beside it, the descriptive accounting"; [exploratory_findings.md](exploratory_findings.md) |
| Ordinal corroboration | a model of all ten answers gives the same trend in the 1–4 share (−0.53 and −0.54 per decade, against −0.55) | model_results.md, "The ordinal models" |

The DK, population-weighting and other sensitivity numbers come from the fits on survey years, not interview dates. The interview-date fit moved the headline by 0.2 points (§11.6), so the post cites them as "about".

## Caveats and where they go

| Caveat | Where | How |
|---|---|---|
| The split depends on how much aging there is, which the surveys can't measure | Sections 4 and 5, and the sweep caption | Stated as the condition of the headline; the sweep always shown |
| The studies behind "little aging" are US-only; Beta(1, 4) excludes people growing more accepting with age | Section 5 | One sentence each; the f < 0 priors in a note |
| DK: 51% becomes 44% if "don't know" counts as accepting | Sections 5 and 6, and the Figure 3 caption | Wherever the split appears (handoff §7): a clause in section 5 and the caption, the explanation in section 6. The intro's short answer points to section 5. The post-1990 curvature it removes isn't in the post |
| Pooled, not per country (S9) | Section 3 and the notes | "The typical country"; never "every country turned"; no per-country split. A generational feature confined to a few countries wouldn't show in the pooled result |
| Generations born after 1985 (S3) | Figure 2 caption and the notes | No modeled claim about them beyond direction; the post can say the youngest are the most accepting (descriptive), not by how much in the model. The 1980s line in the pooled panel has two points |
| Same years at every age: limits of the test | Section 3 | "No evidence that the turn differs between three broad age groups"; would miss smaller differences |
| Change in the times or in how all surveys were done | Sections 3 and 6 | "Change in the times, or in how all the surveys were done then" in section 3, where the evidence is read (§11.5 item 1, §11.8); explained in section 6: each program alone turns, a shift common to both can't be ruled out |
| Japan's 2019 survey self-administered | Figure 2 caption | One clause, pointing to post 1's note; Japan's main step, in the 1990s, was interviewed |
| Differences between the programs | Notes | The model allows for them; it separates them from change over time only by smoothness |
| A survey that is off as a whole (S5) | Notes | One sentence with both parts: such a survey pulls its country's nearby trend about a third of the way toward it, and dropping the one flagged survey, Hungary 1999, leaves the split unchanged (51.0%) |
| Equal countries, not people | Section 1 (defined once) and section 6 | "The typical country" means the 55 averaged with equal weight, not the median country; population weighting gives about 38% |
| The split is a ratio of averages over countries with different spans | Notes | One sentence |
| The two ranges mean different things | Section 5 | [44, 59] is for a fixed assumption; [24, 54] also spreads over the assumption |
| The Danigelis study has its own identifying assumption | Notes | One clause |
| Intervals too narrow by the design effect | Notes | Once, as in post 1 |
| These 55 countries, not the world | Intro recap | One clause |

## Left out

| Item | Why |
|---|---|
| The post-1990 "newest generations less far ahead" observation | Allen's decision (§7): not robust to DK, and S3 limits it to direction |
| The 1950 cohort turn (replacement slowed for the postwar generations) | A second result to explain, it shrinks under DK (+0.14 to +0.05), and the post's argument doesn't need it. A choice for Allen below |
| The turn around 1990 (a speed-up, −0.54 on the knot grid) | The evidence figure starts too late to show it, and it isn't needed |
| The WVS and EVS differing after 2007 | Doesn't bear on the split |
| Per-country splits and per-country turns | Not resolved by single countries (§11.3); per-country fits are post 1's |
| Shares at other thresholds, ordinal models beyond one sentence | Allen's decision: the binary model is the headline |
| The house effect's size, the self-administered term | Post 1 covers the programs; neither moves the split |
| Logits, the model's equations, priors by name | Notes in words only; the repository has the rest |
| A conversion of the split into points per decade ("5 of the 10 points") | The split is on the log-odds scale, so halving post 1's points would be wrong; no such number exists |

## Words to avoid

As in [post1_brief.md](post1_brief.md), "Words to avoid", with these for post 2:
- "the decline" at the high level: say "the increase in acceptance" or "the rise";
- "cohort", "period", "APC": "generation", "people born in the same decade", "everyone changing at the same time", "separating aging, the times and generations";
- "f": "the share of the age gap that is aging", named once on the sweep figure;
- "bend": "turn", "speed-up", "slow-down";
- "prior", "Allen's prior": "the assumption", "an assumption supported by studies that follow the same people".

## Gaps: numbers and figures that don't exist yet

None needs a fit. All are figure or script work from existing results files.

1. **Figure 1, the toy picture:** new code.
2. **Figure 2, the redraw** as the accepting share, pooled plus Japan. The caption's numbers (11–17 points; −0.2 and −0.5; 4–5 and 2) should be recomputed from the redraw rather than carried over. If the redraw moves to interview years (a choice below), the 35-country count may change too.
3. **Figure 3, the revised sweep:** labels and caption only; the CSV exists.
4. **DK on the dated cells, and a clustered DK interval:** don't exist. The post gives "about 44%" with no interval. Refitting isn't needed for that.
5. **The recap's age count.** Post 1 says "313 of the 320 surveys that record ages", from phase 1 (exploratory_findings.md §3), whose set of 323 surveys still had the 3 odd-scale ones. On the current set, 317 surveys record ages. The 313 needs recounting on the 317 (a descriptive count, no fit), and post 1 has the same wording. For main to decide; this brief doesn't edit post 1.

## Choices Allen may want to redirect

1. **Evidence before the answer, with a short answer in the intro.** §11.5 says lead with the evidence, then the estimate. I kept that order, but the intro states "about half, if views change little with age" up front, as post 1 gave its short answer. The alternative is to hold the number until section 5.
2. **The toy picture: three stories, framed by the two facts.** Panels (a) and (c) show the same age gap in a single survey, which sets up section 4 without a separate figure. The alternative is to drop Figure 1 and explain in words, which saves a figure but makes section 4 harder.
3. **Figure 2: the pooled panel plus Japan,** as post1_brief.md planned. Japan shows the same-years staircase plainly, but its 2019 survey was self-administered (a caption clause covers it). Sweden shows the pattern as plainly, but its big step runs through the 1996 survey that post 1 corrects. One country keeps the figure small.
4. **Figure 2 on survey years or interview years.** It is descriptive, built on survey years (S020) before the dated cells were adopted. Five-to-seven-year windows make the difference small. I'd redraw on interview years for consistency with production, and recheck the caption numbers.
5. **The 1950 generational turn is left out.** It's interesting (replacement slowed for those born after 1950), but it adds a result and is weaker under DK.
6. **DK in the text, population weighting in a short section.** Both could go to the notes. I kept them in the text because the handoff asks that DK be stated wherever the split appears, and "typical country, not typical person" is a real difference readers should see.
7. **Beta(1, 4) in the text, the other priors in a note.** The text gives one alternative assumption (42%) beside the sweep, not the table of six priors.
8. **Title.** Working title: "Generations, or Everyone Changing?" Allen's call.
9. **Length.** About 2,500–2,800 words, longer than post 1, because section 4 has to explain the one thing the surveys can't tell. To keep it nearer post 1, the notes could shrink to the scale, the accounting and the citations.

## After approval

1. Build Figures 1–3 in `scripts/make_post_figures.py`, writing to `figures/` and `jb/figs/`.
2. Draft post 2 in `jb/`, with a draft-notes box listing the choices above.
3. Review the draft against this brief.
4. After publication, Allen sends the link to the WVS and the EVS, as for post 1.

## Review triage (cold review, 2026-12-13)

A cold review (no prior context) was given the brief, model_plan.md §7, §7a and §11, model_results.md, post 1, post1_brief.md, handoff.md and the cited results files, and asked to check the numbers and claims against them. It made 18 findings: 3 errors, 9 risks and 6 suggestions. It verified the headline, the Beta(1, 4) result, the sweep, the period slopes and turns, the survey-year sensitivities, and the framing against Allen's decisions.

| # | Finding | Decision | What changed |
|---|---|---|---|
| 1 | The toy figure treated aging as a way acceptance can rise; aging explains the age gap, not the rise | Accepted (error) | Section 2 and Figure 1 reframed: three stories for the age gap and the rise; aging gives the gap with no rise. Panels (a) and (c) set up section 4. The optional fourth panel is dropped |
| 2 | "The speed-up came in the same years at every age": the tested turn is a slow-down after the 1990s | Accepted (error) | "The slow-down around 1999"; the numbers row renamed |
| 3 | The oldest generations' step has the wrong sign in the accepting share; the 1970s generation moved 2, not 4–5 | Accepted (error) | −0.2 and −0.5; 1940s–60s 4–5, 1970s 2 |
| 4 | "Studies that follow the same people" overstates: only the GSS 2006–2014 study is a panel; its reference lacks authors | Accepted | One panel study and one analysis of repeated surveys, the latter with its own assumption; checking the panel study's reference is a pre-draft step |
| 5 | "Survey-wide" was held back to section 6; §11.5 and §11.8 put it where the evidence is read | Accepted | One clause in section 3, pointing to section 6; "not of aging" now "tied to calendar years, not to particular ages" |
| 6 | DK isn't carried wherever the split appears | Accepted | A clause in section 5 and in the Figure 3 caption; explained in section 6 |
| 7 | "Every generation became more accepting in the same years" is contradicted by the flat oldest generations | Accepted | "The big steps came in the same years for every generation" |
| 8 | The pooled panel does show the fast 1990s | Accepted | The figure shows the steepest first step; the model dates the slow-down to about 1999 |
| 9 | Japan's 2019 survey was self-administered and its last step is steep | Accepted in part | A caption clause, pointing to post 1's note. Japan kept, since its main step (the 1990s) was interviewed and Sweden's runs through the corrected 1996 survey; choice 3 |
| 10 | The fixed-decisions table put population weighting in a note; the rest of the brief puts it in section 6 | Accepted | Table fixed; why it gives 38% added (China and India) |
| 11 | S5 was replaced by a robustness result | Accepted | The note states the leak and the Hungary result together |
| 12 | Length and number density | Accepted | Target 2,500–2,800 words (choice 9); section 5 quotes 51%, 42% and 44%, and the figure carries 26% and about 1%; 49% dropped |
| 13 | The two kinds of interval need explaining | Accepted | One sentence in section 5; a caveats row |
| 14 | "Typical country" can be read as the median country | Accepted | Defined once as the 55 averaged with equal weight |
| 15 | Keep the WVS/EVS asymmetry | Accepted | "Both programs show it, the WVS less strongly"; the fits' limits in the numbers table |
| 16 | Don't repeat 313 of 320 in the recap | Accepted | "Nearly every survey" until recounted (gap 5) |
| 17 | The 1% has an interval crossing zero | Accepted | "About 1%", with no interval, in the text and on the figure |
| 18 | Bold sentences used as emphasis; unlinked sources | Accepted | A bold label instead; relative links added (the data/models links point at gitignored files, so they resolve only locally) |
