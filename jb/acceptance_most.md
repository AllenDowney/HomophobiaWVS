# Acceptance of Homosexuality Has Increased in Most Countries

:::{admonition} Draft notes for Allen (remove before publishing)
:class: warning

- Brief: [planning/summary_post_brief.md](../planning/summary_post_brief.md), with your decisions of 2026-12-16 and 17: the intro as it stands, the fastest six with their intervals, the midway line everywhere, one paragraph on the four groups, Poland for Figure 3 (reopened after the cold read), and this title.
- Every number comes from estimates 0.3.0, except the coverage counts and the region table in "The data", which are from the coverage notebook as in post 1, and the Sweden sidebar's 54.6%. `scripts/check_summary_post.py` checks each number against its table cell.
- Post 1's draft, [acceptance_wvs.md](acceptance_wvs.md), is left as it is.
- Ekstam (2023) and Danigelis, Hardy and Cutler (2007) are checked against their abstracts only, not the full papers.
- Poland's within-generation change is given in whole numbers, as its page shows it; the fastest six keep one decimal, as decision 2 asked, while the country pages show whole numbers.
:::

In my recent [talk at PyData Global](https://pretalx.com/pydata-global-2026/talk/8EPHAH/), one of the examples was the General Social Survey question about homosexuality, which shows that acceptance of homosexuality in the US has increased quickly since about 1990. When I present results like that, people often ask about other countries, and I feel guilty presenting only US data at a global conference.

At the same time, I've been working on the [Public Data Toolkit](https://github.com/AllenDowney/PublicDataToolkit), a set of tools for turning public datasets into well-documented repositories. So this is a chance to answer a frequent question and test the new tools at the same time.

The short answer: acceptance of homosexuality has increased in most countries with long enough data, not only in the US, and it hasn't clearly fallen in any of them. Younger people are more accepting than older people almost everywhere. And people who were already adults changed their minds: in most countries, people born in the same decade became more accepting as the years passed, unless how the surveys were done changed everywhere at once (in 11 countries, the latest survey moved to web or mail). How much of the rise came from younger generations replacing older ones depends on an assumption the surveys can't check: about half if people's views change little as they age, and almost none if the whole gap between young and old comes from growing older.

Every country has its own page, with its trend, its surveys and its uncertainty, on the [companion site](https://allendowney.github.io/HomophobiaWVS/countries.html).

## The data

The data come from two long-running programs of international surveys:

* The [World Values Survey](https://www.worldvaluessurvey.org/) (WVS), which has surveyed countries around the world in waves since 1981, most recently in 2017–2023.

* The [European Values Study](https://europeanvaluesstudy.eu/) (EVS), which has surveyed European countries since 1981, most recently in 2017–2018.

Both ask the same question. In the words of the WVS questionnaire, "Please tell me for each of the following actions whether you think it can always be justified, never be justified, or something in between, using this card." Homosexuality is one of the items, and the card's scale runs from 1, "Never justifiable", to 10, "Always justifiable".

Between them, the two programs asked this question in 449 surveys in 116 countries. To follow trends, I selected countries with at least four surveys, spread over at least 20 years. That leaves 55 countries, with 320 surveys (183 WVS and 137 EVS) from 1981 to 2023, and 443,554 people who answered the question. Each country has 4 to 10 surveys, and the median country's series spans 28 years.

| Region | Countries asked | Countries with long series |
|---|---|---|
| Europe | 42 | 33 |
| Asia | 34 | 9 |
| South America | 9 | 6 |
| North America | 10 | 3 |
| Africa | 17 | 2 |
| Oceania | 2 | 2 |

So the countries with long series are mostly in Europe, and Africa and much of Asia are thin. The results that follow are about these 55 countries, not the world ([how the countries were chosen](https://allendowney.github.io/HomophobiaWVS/methods.html#countries)).

I count someone as accepting if they answered 5 or higher, which means they did not say homosexuality is never or rarely justifiable. That is a low bar: 5 and 6 are in the middle of the scale, and in many countries much of the early movement was from the bottom of the scale into the middle ([the question](https://allendowney.github.io/HomophobiaWVS/methods.html#measure)).[^high]

[^high]: For a sense of how far up the scale people go: in the latest surveys, the share answering 7–10 was 48% in the United States (2017), 55% in Japan (2019), 62% in Spain (2017), 83% in Sweden (2017), 11% in Russia (2017) and 2% in Nigeria (2018).

## Acceptance has increased in most countries

To summarize each country's trend, I fit a smooth curve to its surveys, one country at a time ([the trend](https://allendowney.github.io/HomophobiaWVS/methods.html#trend)). EVS surveys tend to find a little less acceptance than WVS surveys of the same country and year, so every curve is drawn midway between the two programs, which puts all the countries on one scale ([the two programs](https://allendowney.github.io/HomophobiaWVS/methods.html#programs)).

![Acceptance of homosexuality over time in 55 countries](figs/summary_trends.png)

Each line in this figure is one country. Six are highlighted:

* In the [United States](https://allendowney.github.io/HomophobiaWVS/USA.html), the percentage accepting went from about 25% in 1982 to about 68% in 2017.

* Japan started lower, at about 18% in 1981, and rose faster, to about 76% in 2019.

* Spain went from about 30% in 1981 to 84% in 2017, and Sweden from about 50% in 1982 to 92% in 2017.

* In Russia, acceptance rose in the 1990s, from about 6% in 1990, and was about 20% in 2017.

* In Nigeria, acceptance changed little, if at all: about 4% in 1990 and in 2018, with a change between −3 and +3 points.

A few curves dip at the end, in [Bulgaria](https://allendowney.github.io/HomophobiaWVS/BGR.html), [Chile](https://allendowney.github.io/HomophobiaWVS/CHL.html), [Peru](https://allendowney.github.io/HomophobiaWVS/PER.html) and [Slovakia](https://allendowney.github.io/HomophobiaWVS/SVK.html), each resting on a single survey; see their pages.

Overall, acceptance increased in 45 of the 55 countries, in the sense that the 90% interval for the change is above zero. In the other 10, the change is too small or too uncertain to be sure of its direction: Albania, Armenia, Belarus, Bosnia and Herzegovina, Georgia, Nigeria, Peru, Serbia, Turkey and Ukraine. No country shows a clear decrease. The median change is about 10 points per decade.

The fastest changes were in Taiwan (16.2 points per decade, with a 90% interval from 8.7 to 23.7), Iceland (16.0, from 11.8 to 19.1), Chile (15.7, from 10.2 to 23.1), Argentina (15.2, from 11.2 to 17.9), Japan (15.2, from 12.8 to 17.6) and Spain (15.0, from 13.9 to 16.4). These intervals overlap each other, and those of the next few countries, so the order isn't a strict ranking.

The countries fall into four groups ([figures for each group](https://allendowney.github.io/HomophobiaWVS/pooled.html)). In [Western Europe and Oceania](https://allendowney.github.io/HomophobiaWVS/pooled.html#western-europe-and-oceania), acceptance rose in all 18 countries, with a median change of 12.4 points per decade. In [the Americas](https://allendowney.github.io/HomophobiaWVS/pooled.html#the-americas), it rose in 8 of 9, with a median of 12.3. In [post-communist Europe and the Caucasus](https://allendowney.github.io/HomophobiaWVS/pooled.html#post-communist-europe-and-the-caucasus), most countries started lower and changed more slowly: acceptance rose in 12 of 19, with a median of 5.2. In [Asia and Africa](https://allendowney.github.io/HomophobiaWVS/pooled.html#asia-and-africa), it rose in 7 of 9, with a median of 4.5.

With four to ten surveys per country, the shape of a curve between surveys is mostly smoothing, so don't read too much into the timing of changes in any one country ([intervals](https://allendowney.github.io/HomophobiaWVS/methods.html#intervals)). In five countries, all the surveys of one program came before all the surveys of the other, so a change across the switch can't be told apart from the difference between the programs. In [Albania](https://allendowney.github.io/HomophobiaWVS/ALB.html), for example, that makes the change unclear.

## Younger people are more accepting

In almost every survey, younger people are more accepting than older people. In 311 of the 317 surveys that record ages, acceptance is lower among older respondents, by a median of about 4.5 points per 10 years of age ([age](https://allendowney.github.io/HomophobiaWVS/methods.html#age)).

![Acceptance of homosexuality by age in six countries](figs/summary_age.png)

This figure shows the latest survey in each of the six highlighted countries. In Japan, 95% of people aged 18–29 are accepting, compared with 54% of people 70 and older. In the United States, it's 75% compared with 61%; in Spain, 85% and 71%; in Sweden, 94% and 82%; and in Russia, 28% and 17%. In Nigeria, acceptance is low at every age, and the survey had too few people 70 and over to compare.

Across the 55 countries, the gap between 18–29-year-olds and people 70 and over in the latest survey is clear in 49 of the 52 where it can be measured, and the median gap is about 21 points. The exceptions are Chile, the Netherlands and the United Kingdom, where the latest survey shows no clear gap; China, Nigeria and Turkey had too few people 70 and over. Over all of a country's surveys together, older respondents are less accepting in all 55 countries. Each country page shows [its own age gap](https://allendowney.github.io/HomophobiaWVS/USA.html#age).

## Generations, or everyone changing?

Did acceptance rise because younger generations replaced older ones, or because people of every age changed their minds?

**Following people born in the same decade.** The surveys don't follow the same people, but they do let us follow people born in the same decade from one survey to the next. A model fitted to all the countries at once estimates the share accepting among people born in each decade, in every year between their first and last survey ([following generations](https://allendowney.github.io/HomophobiaWVS/methods.html#generations)).

![People born in the same decade, followed over the years, in Poland](figs/summary_generations.png)

In [Poland](https://allendowney.github.io/HomophobiaWVS/POL.html#same-decade), people born in the same decade became more accepting as the years passed, by about 6 points per decade on average, with a 90% interval from 3 to 8. Among people born in the 1950s, acceptance went from 14% in 1989 to 32% in 2017. Its two survey programs agree closely. The lines share one path over time, so their similar shapes come from the model; the result is about the country as a whole.

In 35 of the 50 countries where we state a change, people born in the same decade became more accepting between surveys. In the other 15, the change is unclear, and in none did they clearly become less accepting. We don't state a change for the five countries whose programs came one after the other. On average across all 55 countries, those five included, the rise was 5.2 points per decade, with a 90% interval from 4.7 to 5.8. Tests on simulated data suggest that a few of the 35 may not be real rises and that differences between countries are overstated, so don't compare one country's figure with another's; each test was run once, so these are rough ([following generations](https://allendowney.github.io/HomophobiaWVS/methods.html#generations)).

[^mode]: The 11 countries are Australia, Canada, Denmark, Finland, Iceland, Japan, the Netherlands, New Zealand, Switzerland, the United Kingdom and the United States.

This holds whatever we assume about aging, unless how the surveys were done changed everywhere at once: people who were already adults changed their minds. In the 11 countries whose latest surveys were answered mostly by web or mail, Japan among them, the change includes that switch.[^mode] But it doesn't say how much of the rise came from generations replacing each other.

**The faster 1990s.** In the same model, the shift common to all the countries was about twice as fast in the 1990s as after, slowing around 1999. Single countries' timing isn't resolved.

**The one thing the surveys can't tell.** At every survey, older people are less accepting than younger ones. If that gap is purely a difference between generations, then as older generations die out and younger ones come of age, acceptance rises even if no one changes their mind. But some of the gap might come from people growing less accepting as they age, and no survey of this kind can tell how much.

**The split.** If people's views change little as they age, about half of the rise in the typical country came from younger generations replacing older ones, and the rest from people changing their minds: 51%, with a 90% interval from 44% to 59%. The typical country means the 55 averaged with equal weight; weighted by population, the share is about 38%. The surveys give that number only once the assumption is made, and the assumption itself comes from outside the surveys.

![The share of the rise from younger generations replacing older ones, by how much of the age gap is aging](figs/summary_sweep.png)

The figure shows how the answer depends on the assumption. If half of the age gap comes from growing older, replacement accounts for 26% of the rise; if all of it does, about 1%. With an assumption that allows some aging but leans toward little, the share is 42%, with a 90% interval from 24% to 54%. Moving right means people grow less accepting with age; if instead they grow more accepting, replacement's share would be more than half. Counting "don't know" as accepting gives about 44% instead of 51% ([who changed](https://allendowney.github.io/HomophobiaWVS/methods.html#who-changed)).[^accounting]

[^accounting]: A simpler accounting, which compares consecutive surveys without a model, puts 39–44% of the change in replacement.

Why assume little aging? A study that followed the same Americans over several years found their attitudes toward homosexuality stable, and more stable with age (Ekstam 2023). Stable there means people kept their places relative to each other, which still allows everyone to shift together. It is one US study.[^danigelis] And a change in how all the surveys were done would look like everyone changing; each program shows the pattern on its own, but a shift common to both can't be ruled out.

[^danigelis]: Danigelis, Hardy and Cutler (2007), using the General Social Surveys from 1972 to 2004, studied attitudes toward historically subordinate groups, civil liberties and privacy. People born in the same years changed as they aged, mostly toward tolerance, including people 60 and older. So growing older didn't make people less tolerant: evidence against the right side of the figure. Their analysis rests on its own assumption about separating aging from generations. Checked against the paper's abstract only.

**By group.** If views change little with age, replacement's share of the rise is about 45% on average across [Western Europe and Oceania](https://allendowney.github.io/HomophobiaWVS/pooled.html#western-europe-and-oceania), 33% across [the Americas](https://allendowney.github.io/HomophobiaWVS/pooled.html#the-americas), 70% across [post-communist Europe and the Caucasus](https://allendowney.github.io/HomophobiaWVS/pooled.html#post-communist-europe-and-the-caucasus) and 52% across [Asia and Africa](https://allendowney.github.io/HomophobiaWVS/pooled.html#asia-and-africa). These are averages over each group's countries, not any one country's figures.

## Sweden in 1996

When I started this project, I tried to reproduce [Our World in Data's chart](https://ourworldindata.org/) of the same question, which is computed from the WVS. My results matched theirs for every country and year except one: for Sweden's 1996 WVS survey (which their chart shows as 1998), I got 54.6% saying homosexuality is never or rarely justifiable, where their chart shows 20.6%.

Reversing the 1–10 scale for that survey gives 20.6%, matching their value to the last digit. So in the current version of the WVS file, that survey's answers seem to run in the opposite direction from the version they used. Several things indicate the current file is the one that's reversed:

* In every other Swedish survey, older people are less accepting. In this one, as recorded, they are more accepting.

* In Sweden's other surveys, the percentage saying never or rarely justifiable was 50% in 1990 and 16% in the EVS survey of 1999. 54.6% doesn't fit between them, and 20.6% does.

So for this analysis, I reversed the scale for that survey. I reported the issue to the WVS on December 9, 2026. How our figures relate to Our World in Data's is on [the data page](https://allendowney.github.io/HomophobiaWVS/data.html#owid).

## What this doesn't tell you

This is what people say about one survey question. It doesn't measure safety, legal rights or how LGBTI people are treated, and calling something justifiable isn't the same as supporting rights. Where homosexuality is criminalized or dangerous, fear may lead people to give the expected answer or not to answer at all. And these are 55 countries that were surveyed often enough, not a sample of the world ([limits](https://allendowney.github.io/HomophobiaWVS/methods.html#limits)).

To see more, find your own country's page on the [companion site](https://allendowney.github.io/HomophobiaWVS/countries.html), or the four groups and all 55 together on [one page](https://allendowney.github.io/HomophobiaWVS/pooled.html).

## Notes

**The models.** Each country's trend is a smooth curve fitted to its own surveys, allowing for surveys that are off as a whole. The results on generations come from a model fitted to all the countries at once, which separates aging, the times and generations; it can split the age gap between aging and generations only under an assumption about aging. A model of all ten answers, rather than accepting or not, gives the same trend.

**Uncertainty.** Intervals are 90%. The files don't identify how respondents were sampled in clusters, so the intervals are probably too narrow for that reason. Near a sharp change, a smooth curve's band is too narrow too: in a test on simulated data, it covered the true curve in 71% of years, not 90% ([sharp turns](https://allendowney.github.io/HomophobiaWVS/methods.html#sharp-turns)).

**The two programs.** Every curve is drawn midway between the two programs. For a country only one program surveyed, the curve sits a little off that program's own surveys: Japan's curve ends at 76% in 2019, while the level its WVS surveys read is 79%. Each country page shows the program's own level as a dashed line.

**Web and mail surveys.** In 11 countries, the latest survey was answered mostly by web or mail rather than in an interview. People sometimes give more accepting answers when no interviewer is present. The curves aren't adjusted for that: where the same survey used both ways of answering, web and mail answers read a little more accepting, by an amount not clearly different from zero ([web and mail](https://allendowney.github.io/HomophobiaWVS/methods.html#mode)).

**Flagged surveys.** Sweden 1996 is corrected, as described above. In the EVS survey of Hungary in 1999, all of the "justifiable" questions show less acceptance than the surveys before and after, for reasons I don't know. I kept it, and the curves allow for surveys that are off as a whole ([survey notes](https://allendowney.github.io/HomophobiaWVS/methods.html#flags)).

**Missing answers.** The percentages are among people who answered the question; "don't know" and refusals are left out. In the median survey they are about 4.6% of respondents.

**The question.** The wording above is from the WVS-7 master questionnaire (2017–2021), question Q182, page 14. The EVS asks the same question about "statements" instead of "actions" (EVS Trend File 1981–2017 Variable Report, ZA7503, variable F118, p. 537).

**The data.** I used the WVS and EVS trend files, read through two repositories made with the Public Data Toolkit. The data can't be redistributed, but the estimates, the analysis and the figures are in the [HomophobiaWVS repository](https://github.com/AllenDowney/HomophobiaWVS), and every table can be downloaded from [the data page](https://allendowney.github.io/HomophobiaWVS/data.html#download). The coverage counts and the region table above, and the Sweden figure of 54.6%, come from the project's notebooks; every other number is from the estimates.

**References.**

* Downey, Allen. 2026. Acceptance of homosexuality in 55 countries, 1981–2023: estimates from the WVS and EVS trend files. Version 0.3.0.

* Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris, E. Ponarin & B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set. Madrid, Spain & Vienna, Austria: JD Systems Institute & WVSA Secretariat. Data File Version 4.0.0 (re-issued 2026-02-14; file Trends_VS_1981_2022_Stata_v4_1.dta, downloaded 2026-12-09). doi:10.14281/18241.27.

* EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0, doi:10.4232/1.14021.

* Ekstam, David. 2023. Change and Continuity in Attitudes Toward Homosexuality Across the Lifespan. Journal of Homosexuality 70(5), 851–875 (published online 2022). doi:10.1080/00918369.2021.2004795.

* Danigelis, Nicholas L., Melissa Hardy and Stephen J. Cutler. 2007. Population Aging, Intracohort Aging, and Sociopolitical Attitudes. American Sociological Review 72(5), 812–830. doi:10.1177/000312240707200508.

The DOIs' landing pages may now show later versions. How to cite the estimates and the survey files: [the data page](https://allendowney.github.io/HomophobiaWVS/data.html#cite).
