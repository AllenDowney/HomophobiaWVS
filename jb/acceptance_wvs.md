# Acceptance of Homosexuality Has Increased Almost Everywhere

:::{admonition} Draft notes for Allen (remove before publishing)
:class: warning

- Brief: [planning/post1_brief.md](../planning/post1_brief.md), second version (041013c). Choices made from its recommendations, so you can redirect:
  - two posts: this one covers trends by country and the age gap; generations versus everyone changing goes to post 2;
  - per-country layout: one panel with six named countries over the other 49 in grey (Figure 1), then a 2×2 by region (Figure 2); not grouped by trend shape.
:::

In my recent [talk at PyData Global](https://pretalx.com/pydata-global-2026/talk/8EPHAH/), one of the examples was the General Social Survey question about homosexuality, which shows that acceptance of homosexuality in the US has increased quickly since about 1990. When I present results like that, people often ask about other countries, and I feel guilty presenting only US data at a global conference.

At the same time, I've been working on the [Public Data Toolkit](https://github.com/AllenDowney/PublicDataToolkit), a set of tools for turning public datasets into well-documented repositories. So this is a chance to answer a frequent question and test the new tools at the same time.

The short answer: acceptance of homosexuality has increased in almost every country with long enough data, not only in the US. But where countries started, and how fast they have moved, varies a lot.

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

So the countries with long series are mostly in Europe, and Africa and much of Asia are thin. The results that follow are about these 55 countries, not the world.

## Acceptance has increased almost everywhere

To summarize each country's trend, I fit a smooth curve to its surveys, one country at a time. The curve allows for the variation between surveys beyond what you would expect from sample size alone, and for a small systematic difference between the two programs, which I'll come back to in the notes at the end.

In the figures, I count someone as accepting if they answered 5 or higher, which means they did not say homosexuality is never or rarely justifiable. That is a low bar: 5 and 6 are in the middle of the scale, and in many countries, much of the early movement was from the bottom of the scale into the middle.[^high]

[^high]: For a sense of how far up the scale people go: in the latest surveys, the share answering 7–10 was 50% in the United States (2017), 55% in Japan (2019), 61% in Spain (2017), 81% in Sweden (2017), 11% in Russia (2017) and 2% in Nigeria (2018).

![Acceptance of homosexuality over time in 55 countries](figs/post1_trends.png)

Each line in this figure is one country. Six are highlighted:

* In the United States, the percentage accepting went from about 26% in 1982 to about 68% in 2017.

* Japan started lower, at about 20% in 1981, and rose faster, to about 79% in 2019.

* Spain went from about 30% to 84%, and Sweden from about 50% to 92%.

* In Russia, acceptance rose in the 1990s, from about 6% to about 20%, and has changed little since.

* In Nigeria, acceptance was between 4% and 7% in every survey from 1990 to 2018.

Overall, acceptance increased in 46 of the 55 countries, in the sense that the 90% interval for the change is above zero. In the other 9, the change is too small to be sure of its direction, and no country shows a clear decrease. The median increase is about 10 percentage points per decade.

The following figure groups the countries by region.

![Acceptance of homosexuality over time by region](figs/post1_regions.png)

* In Western Europe, Australia and New Zealand, acceptance was already relatively high in the 1980s, and it has increased steadily since. In the most recent surveys, it is above 90% in Iceland, the Netherlands, Denmark and Sweden.

* In post-communist Europe and the Caucasus, most countries started lower and rose more slowly. Czechia and Slovenia are the highest, at 77% and 63% in their latest surveys. In Georgia and Armenia, acceptance is below 5%, with no clear trend.

* In the Americas, Canada is the highest, followed by Uruguay, Argentina and the United States. Peru has changed little since the late 1990s.

* In Asia and Africa, Japan and Taiwan have changed fastest: in Taiwan, acceptance went from about 16% in 1995 to about 58% in 2019. In Turkey and Nigeria, it remains low.

The fastest changes, 15–17 points per decade, were in Taiwan, Iceland, Chile, Argentina, Japan and Spain. The countries with no clear change are Armenia, Belarus, Bosnia and Herzegovina, Georgia, Nigeria, Peru, Serbia, Turkey and Ukraine.

## Younger people are more accepting

In almost every survey, younger people are more accepting than older people. In 313 of the 320 surveys that record ages, acceptance is lower among older respondents, by a median of 4.5 percentage points per 10 years of age.

![Acceptance of homosexuality by age in six countries](figs/post1_age.png)

This figure shows the latest survey in each of the six highlighted countries. In Japan, 95% of people aged 18–29 are accepting, compared with 54% of people 70 and older. In the United States, it's 75% compared with 61%, and in Russia, 28% compared with 17%. In Nigeria, acceptance is low at every age, so there is little room for an age gap.

That raises a question: if younger people are more accepting, is the increase over time because older generations are being replaced by younger ones? Or have people of every age changed their minds? The surveys can partly answer that, but only with an assumption about how people's views change as they age. That will be the subject of the next article.

## Sweden in 1996

When I started this project, I tried to reproduce [Our World in Data's chart](https://ourworldindata.org/) of the same question, which is computed from the WVS. My results matched theirs for every country and year except one: for Sweden's 1996 WVS survey (which their chart shows as 1998), I got 54.6% saying homosexuality is never or rarely justifiable, where their chart shows 20.6%.

Reversing the 1–10 scale for that survey gives 20.6%, matching their value to the last digit. So in the current version of the WVS file, that survey's answers seem to run in the opposite direction from the version they used. Several things indicate the current file is the one that's reversed:

* In every other Swedish survey, older people are less accepting. In this one, as recorded, they are more accepting. In fact, its correlation with age is the most positive among the 446 WVS and EVS surveys with more than 100 answers.

* In Sweden's other surveys, the percentage saying never or rarely justifiable was 50% in 1990 and 16% in the EVS survey of 1999. 54.6% doesn't fit between them, and 20.6% does.

* The other "justifiable" questions in the same survey are reversed too, not only this one.

So for this analysis, I reversed the scale for that survey. The EVS survey of Sweden in 1999 shows about the same level as the corrected survey, independently, so Sweden's curve doesn't depend on the correction alone. I reported the issue to the WVS on December 9, 2026.

## Notes

**The two programs.** In the same country and year, EVS surveys tend to find somewhat less acceptance than WVS surveys. Within one country, it's hard to tell a program difference from a change over time, so the curves use an estimate of the difference based on all countries: a few percentage points, depending on the level. Where one program surveyed a country, its curve is drawn at that program's level; where both did, the curve runs between them. In Albania, the two WVS surveys (1998, 2002) and the two EVS surveys (2008, 2018) never overlap, so the rise can't be separated from a difference between programs. Elsewhere, though, EVS surveys find less acceptance than WVS surveys, not more, so the switch probably understates the rise.

**Uncertainty.** With four to six surveys, the shape of a country's curve between surveys is mostly smoothing, so don't read too much into the timing of changes in any one country. When I tested the method on a made-up country with a sharp change and ten surveys, the curve smoothed the change by up to 5 percentage points, and the 90% bands covered the true curve in only about 71% of years. So near a sharp change, the bands are too narrow. The intervals are based on each survey's sample size and weights. The files don't identify how respondents were sampled in clusters, so the intervals are probably too narrow for that reason too.

**The latest surveys.** Four curves turn down at the end: Slovakia, Chile, Peru and Bulgaria. In each, the turn rests on the latest survey. This figure shows each survey's result on the same axes as the curve.

![Four countries whose curves turn down at the end, with each survey's result](figs/post1_latest.png)

With no later survey to pull it back, a curve's end follows the latest survey most of the way. Fitted without its 2022 survey, Slovakia's curve reaches 72% in 2017 and is still rising. With it, the curve ends at 59%, close to the survey's 56%. In all four countries, the end of the curve moves between 80% and 92% of the way from where the earlier surveys were heading to the latest survey.

But the band is wider at the end, because the model allows for a survey that is off as a whole, and nothing after the latest survey can show whether it is. In Slovakia, the band at the end runs from 52% to 72%, compared with a width of 16 points in 2017. In Chile, whose 2018 sample is small, it runs from 53% to 82%. So none of these dips is clear. The probability that acceptance went down over the last five years is 84% in Slovakia, 68% in Bulgaria, 64% in Peru and 57% in Chile.

A second survey would change that. When I add a made-up survey to Slovakia's data, a year after the latest and with the same result, the probability of a decline rises to 96%, and the 90% interval for the change over the last five years, from −16 to −1 points, excludes no change. In the other three countries, the same test raises the probability to between 78% and 86%, still short of clear. In Peru, the surveys have gone up and down before: 34%, 25%, 39% and 27%. In Bulgaria, the dip is between two EVS surveys, 28% in 2008 and 24% in 2017. Bulgaria's two WVS surveys, in 1997 and 2006, found much more acceptance than the EVS surveys near them, by more than the usual difference between the programs.

**Flagged surveys.** Sweden 1996 is corrected, as described above. In the EVS survey of Hungary in 1999, all of the "justifiable" questions show less acceptance than the surveys before and after, for reasons I don't know. I kept it, and the curves allow for surveys that are off as a whole.

**Self-administered surveys.** In 11 countries, including the United States (2017) and Japan (2019), the latest survey was answered mostly by web or mail rather than in an interview. People sometimes give more accepting answers when no interviewer is present. In 2017, six EVS countries interviewed one random sample and gave another a web or paper questionnaire. On average, the self-administered answers were a little more accepting, though not in every country, and the difference is not clearly above zero. A difference of that size would lower the latest value for the United States from 68% to about 67%, and Japan's from 79% to about 78%.

**The question.** The wording above is from the WVS-7 master questionnaire (2017–2021), question Q182, page 14. The EVS asks the same question about "statements" instead of "actions" (EVS Trend File 1981–2017 Variable Report, ZA7503, variable F118, p. 537).

**Missing answers.** The percentages are among people who answered the question; "don't know" and refusals are left out. They are a median of about 4% of respondents.

**The data.** I used the WVS and EVS trend files, read through two repositories made with the Public Data Toolkit. The data can't be redistributed, but the analysis and figures are in the [HomophobiaWVS repository](https://github.com/AllenDowney/HomophobiaWVS).

* Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano J., M. Lagos, P. Norris, E. Ponarin & B. Puranen et al. (eds.). World Values Survey Trend File (1981-2022) Cross-National Data-Set. Madrid, Spain & Vienna, Austria: JD Systems Institute & WVSA Secretariat. Data File Version 4.0.0 (re-issued 2026-02-14; file Trends_VS_1981_2022_Stata_v4_1.dta, downloaded 2026-12-09). doi:10.14281/18241.27.

* EVS (2022): EVS Trend File 1981-2017. GESIS Data Archive, Cologne. ZA7503 Data file Version 3.0.0, doi:10.4232/1.14021.

The DOIs' landing pages may now show later versions.
