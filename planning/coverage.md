# Coverage of F118

Plan, Step 2 (board Task 3). Results of 2026-12-09 from [`notebooks/coverage.ipynb`](../notebooks/coverage.ipynb), with pdt 0.6.1, pdt-wvs 9b1d150 and pdt-evs cefd588. The duplicate rule applies: the unit is the survey, and EVS's 578 flagged duplicate cases are dropped.

## The tables

**`data/coverage_surveys.csv`** (gitignored; one row per survey):
- the country, program, fieldwork year and wave year;
- respondents; valid answers (F118 1–10); DK; no answer; not asked (−4); not applicable (−3); other missing (−5);
- the effective sample size from S017;
- age: 5th and 95th percentile, minimum and maximum;
- the birth-year range;
- interview mode with counts;
- flags.

**[`coverage_countries.csv`](coverage_countries.csv)** (one row per country):

| Column | Meaning |
|---|---|
| surveys, WVS, EVS | Surveys asking F118 |
| periods | Distinct 5-year periods of fieldwork |
| first, last, span | Fieldwork years |
| min_pair_bands | The fewest ten-year age bands (each with 50+ valid answers) shared by consecutive surveys |
| common_ages_p5_p95 | The age range common to every survey's 5th–95th percentile range, for description |
| born | The birth-year range |
| passes, passes_WVS, passes_EVS | The rule, with all surveys or within one program |
| only_combined | Passes only with both programs |
| pct30, pct40 | The earlier percentile rules, as a sensitivity check |
| design_capped | Surveys whose oldest respondent is 65 or under |
| young | Surveys with a 95th percentile under 60 and no cap |
| no_ages | Surveys with no ages recorded |
| flags | Open data issues |

## What it shows

**Surveys:**
- 466 surveys in 118 countries; 449 asked F118, in 116 countries. Kuwait and Tajikistan never asked it.
- 17 surveys didn't ask it at all: −4 for every respondent. Among them are Egypt 2008–2018, Iraq 2004–06, Turkey 1996 and 2001, Morocco 2001 and 2007, and EVS Italy 2009, whose item was about "homosexual behaviour".
- No survey asked F118 of only part of its sample.

**Item nonresponse** (DK and no answer) is a median of 3.8% of respondents, at most 34.6%. Valid answers are a median of 96% of respondents.

**Mode.** The trend files record:
- **"Face to face"** with no further detail in 305 surveys: all of WVS waves 1–6 (228) and EVS 1981–1999 (77).
- **WVS wave 7:** CAPI, PAPI, web or mail.
- **EVS 2008 and 2017:** CAPI (36 surveys) or PAPI (39). Sweden 2009 was entirely by mail and Finland 2009 entirely by web.
- **EVS 2017 mixed-mode** in Czechia, Denmark, Finland, Germany, Iceland, Latvia, the Netherlands, Norway, Russia and Switzerland: two interview modes (Czechia, Russia) or interviews plus web, mail or telephone.

Mode changes are marked on trajectories (Step 4).

**Ages and cohorts:**
- Birth years run from 1881 to 2004.
- 6 surveys are design-capped, 23 have young samples, and 3 WVS surveys from 1981–82 have no ages at all ([issue 5](issues.md)).
- In the passing countries, cohorts born from the 1920s to the 1970s are each observed in at least seven 5-year periods (figure: `figures/coverage_cohorts.png`).

**Countries:** 55 pass the country rule ([country_rule.md](country_rule.md)): 33 in Europe, 9 in Asia, 6 in South America, 3 in North America, 2 in Africa and 2 in Oceania. They hold 447,699 of the 605,817 valid answers.

Figures:
- `figures/coverage_countries_by_year.png`: surveys by country and fieldwork year; ● marks a passing country.
- `figures/coverage_by_year.png`: countries and valid answers by year, by program.
- `figures/coverage_surveys_per_country.png`.
- `figures/coverage_cohorts.png`: valid answers by birth decade and period, in the passing countries.
