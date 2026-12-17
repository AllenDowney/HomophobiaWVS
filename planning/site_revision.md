# Country site revision: making the pages accessible to their audience

Task 15. Started 2026-12-14, at Allen's request. The site is live at [allendowney.github.io/HomophobiaWVS](https://allendowney.github.io/HomophobiaWVS/), built from estimates 0.2.2 by `scripts/build_country_pages.py`. The plan it was built from is [country_pages.md](country_pages.md).

**Status:** audience, goal and structure decided (Allen, 2026-12-14). Plan of changes (section 5) drafted, cold-reviewed and revised (5.9), 2026-12-14. On 2026-12-16 Allen decided that this revision and Task 16 ship together as estimates 0.3.0, so section 5 is now the one build plan for both (5.5, 5.10, 5.11). One call for Allen (below). Step 2 of 5.10 done on 2026-12-17: the pages are built locally from estimates 0.3.0 into `site/` (gitignored), and `check_country_pages.py`, extended with the checks in 5.6, passes. Nothing is deployed. Where the build departs from section 5: the same-decade statement for an unclear change gives the signed change and its interval rather than "more" or "less accepting"; How sure says "the least certain" only where the last year's band is the widest, and "uncertain" otherwise; pooled.html gives the group within-generation change to one decimal; data.html#owid and data.html#gai point to the README for the step medians and the rank correlation, which are in no table. After the agent reader test (2026-12-17): the who-changed sentence uses the table's whole-number share, not a share rounded to 5 points, and every table and sentence uses the one rounding rule of 5.2, which the check now enforces cell by cell; the Age section counts the surveys in which older people were less accepting (from `survey_details`), names the exceptions, and notes a flag on the latest survey; How sure's main clause names a dip only for the late-dip countries.

## 1. Audience

The first plan ([country_pages.md](country_pages.md), section 1) named three readers: Our World in Data, the Williams Institute, and "a journalist or researcher looking up one country". It served all three on the same page. The result reads like a data appendix. The first screen of the United States page has the ISO3 code and the OWID entity name, and the tabs include "Program offset". Bracketed intervals such as "25 % [20, 32]" have no explanation. The chart's text lists every year as "trend 26% accepting [22, 33]; 1 years to the nearest survey".

**Decided (Allen, 2026-12-14):** the pages are for a reader with some knowledge of basic statistics vocabulary. A page can say that the estimates come from a Bayesian model and are reported with 90% credible intervals, and use words like "median", "interval", "trend" and "sample", without explaining them. It doesn't assume knowledge of the model's internals: terms such as "program offset", "program-neutral", "RW2", "logit", "cohort share at f = 0" or "Kish-effective n" don't appear on a country page. OWID and the Williams Institute keep everything they use in the downloads, the codebook and the methods pages.

## 2. Goal

A reader with basic statistics vocabulary can answer these questions from a country page, correctly and quickly:

1. About what share of adults here say homosexuality can be justified, and how has that changed?
2. How sure are those numbers?
3. Are younger people more accepting than older people?
4. What does this measure not tell me? It is not safety, rights or how LGBTI people are treated.

How we'd check it:
- **Jargon:** a list of terms that may not appear on a country page, for example "program offset", "program-neutral", "ISO3", "OWID entity", "flagged for its level", "logit". A script checks the list.
- **Readers:** an agent with no project context, told it has basic statistics vocabulary, answers the questions from three or four pages, chosen to cover a clear rise, an unclear change and a sequential-program country such as Albania. Then Allen, or someone he chooses, does the same.
- **No change to the numbers:** the estimates stay at 0.2.2; the revision changes presentation only.

## 3. Structure (Allen, 2026-12-14)

The current pages mix results and methodology. The revision separates them.

- **Methods once, on country-independent pages.** Each method is explained in one place: how acceptance is measured, the Bayesian trend model and its credible intervals, combining the WVS and the EVS (what the pages now call the program offset), survey flags, the age comparison, who changed, and the comparison with OWID. Each gets a section with a stable anchor, so country pages can link to it.
- **Country pages explain methods only at a high level,** in a sentence or two, with a link to the methods section.
- **Every section of a country page has the same four parts, in order:**
  1. the question it answers, as its heading or first line;
  2. a gloss of the method, in a sentence, linking to the methods page;
  3. the result, as a number, chart or table;
  4. the interpretation, as an answer to the question.
- **The program offset section goes from the country pages.** What a reader needs from it becomes part of the answer to "how sure are those numbers?", for example "part of this rise rests on an assumption about how the two survey programs compare". The detail moves to the methods page.

## 4. Allen's other adjustments

To be filled in from Allen's list, if there is more than section 3, then sorted against the goal.

## 5. Plan of changes

Drafted 2026-12-14 by red, from sections 1–3, the built site (estimates 0.2.2), [country_pages.md](country_pages.md) and the estimates' [README](../estimates/README.md) and [codebook](../estimates/codebook.yaml). Revised the same day after a cold review; its findings and their triage are in 5.9. Merged with Task 16's site plan ([period_cohort.md](period_cohort.md), sections 5, 8 and 10) on 2026-12-16. It is an outline for the build; nothing is built.

The release is estimates 0.3.0 (Allen, 2026-12-16). It adds Task 16's tables and changes no existing value ([period_cohort.md](period_cohort.md), section 7.3). So the revision changes the presentation of every number already on the site, and adds Task 16's new ones. Every number on a page is a cell of a 0.3.0 table, as now. Some numbers leave the country pages; 5.4 lists them. Nothing on any page ranks countries, and the index keeps its order by name and group ([country_pages.md](country_pages.md), sections 1 and 4).

Settled for the merged plan:
- One release, 0.3.0, with this revision and Task 16 together (Allen, 2026-12-16).
- No group pages. Group results go at `pooled.html#{group}` (coordinator, 2026-12-14).
- The group's who-changed figures stay on country pages, with the callout (Allen, 2026-12-13, confirmed 2026-12-15 in [period_cohort.md](period_cohort.md), section 8).
- Task 16's country section is added as [period_cohort.md](period_cohort.md) section 5.2 specifies, at `#same-decade`. The methods page gets `#generations`, and `#who-changed` is extended. pooled.html gets the group sections (coordinator, 2026-12-16).

Anchors are written `page#anchor`, and `methods` means `methods.html`.

### 5.1 Site map

| Page | URL | Purpose |
|---|---|---|
| Index | `index.html` | Find a country by name or group. The "what this measures" paragraph, and links to the three reference pages. Unchanged otherwise: no values, no map |
| Country pages (55) | `USA.html`, `ALB.html`, … (unchanged) | Answer the four questions of section 2 for one country, in the four-part form, with no model internals |
| How the estimates are made | `methods.html` (unchanged URL) | Every method, once, each under a stable anchor that country pages link to. Plain first, with a technical paragraph at the end of a section where a specialist needs one |
| Figures for groups and all 55 | `pooled.html` (new) | Results that belong to no single country: a section for each group and for all 55 (within-generation change, who changed, limits), the replacement-only change, and the offsets common to the 55 |
| Data, comparisons and citation | `data.html` (new) | For Our World in Data, the Williams Institute and other reusers: every table to download, the codebook, country identifiers, how our figures differ from OWID's and from the Global Acceptance Index, the licence and the citations |

No group pages and no regional pages (coordinator, 2026-12-14). Each group has a section on `pooled.html`, with the group's slug as its anchor, for example `pooled.html#the-americas`. A page of a group's countries would invite comparing them by eye, which the index avoids ([country_pages.md](country_pages.md), section 4).

Live ids keep resolving, because the site is live:
- On `methods.html`: `#what`, `#risks`, `#reading`, `#who-changed`, `#drift`, `#offsets`, `#download`, `#cite`. Each stays as an `id` on the section that now holds its content, or as a one-line pointer to the page it moved to.
- On country pages: `#trend`, `#change`, `#age`, `#surveys`, `#who-changed`, `#offsets`, `#compare`, `#download`, `#cite`. Each is on the content that now holds it (5.2).

### 5.2 The country page, section by section

The page opens with a header, then eight sections, then a footer.

| Order | Section | id | Question |
|---|---|---|---|
| 1 | Trend | `#trend` | How many people here say homosexuality can be justified, and has that changed? |
| 2 | How sure | `#certainty` | How sure are those numbers? |
| 3 | Surveys | `#surveys` | Which surveys is this built on, and is anything known to be wrong with them? |
| 4 | Age | `#age` | Are younger people more accepting than older people? |
| 5 | Same decade (Task 16) | `#same-decade` | Did people born in the same decade become more accepting over the years? |
| 6 | Who changed | `#who-changed` | Did acceptance change because people changed their minds, or because younger generations replaced older ones? |
| 7 | Limits | `#limits` | What doesn't this tell me? |
| 8 | Comparisons | `#compare` | Why don't these numbers match Our World in Data's? |

- **Header:** the country's name; "Acceptance of homosexuality, 1982–2017, from the World Values Survey and the European Values Study"; the breadcrumb (all 55 · its group · methods); and one paragraph, the current box shortened: "One survey question: whether homosexuality can be justified, on a scale from 1 to 10. Accepting means answering 5 to 10, among people who answered. It doesn't measure safety, legal rights or how LGBTI people are treated, and calling something justifiable isn't the same as supporting rights. Where homosexuality is criminalized or dangerous, fear may lead people to give the expected answer or not to answer at all." It keeps every risk above the chart, as [country_pages.md](country_pages.md) section 1 requires. The ISO3 code and the OWID entity leave the header (5.4).
- **Navigation:** the short labels in the table. The headings are the questions.
- **Footer:** the line "This country's data: the trend, the surveys, …" (CSV links, with plain link text), with id `#download`; then, with id `#cite`, the licence, the credit, both survey citations, the IVS notice, the estimates version, links to the three reference pages, and the sentence "The 55 countries are those the WVS and EVS surveyed often enough over a long enough span; they aren't a sample of the world."

Each section gives the four parts of section 3. "Gloss" is the one sentence of method, with its links. Column names are from the [codebook](../estimates/codebook.yaml).

**Rounding.** Percentages and points are whole numbers, except where a rounded end of an interval would read 0: then that number has one decimal ("−0.1"). The Comparisons section keeps one decimal, as the table does.

**Drafts.** The United States and Albania drafts below are the templates' output, filled by a scratch script from the 0.2.2 tables, not written by hand; 0.3.0 changes none of those values. Section 5's drafts wait for 0.3.0's new tables and show their numbers as placeholders. The build implements the same templates. On a page, each number is a `<data>` element, as now.

#### Section 1. Trend (`#trend`)

**Question:** "How many people here say homosexuality can be justified, and has that changed?"

**Gloss:** "The line is a smooth trend through this country's surveys, estimated with a Bayesian model; the shaded band is its 90% credible interval." Links: methods#trend, methods#intervals.

**Result:**
- The chart as now: trend line, band, survey points with intervals, the dashed line at the surveying program's level for single-program countries, the sharp-turn strip. The caption shrinks to a legend; what the band and points mean moves to methods#intervals and methods#programs.
- The levels and the change in the interpretation's text.
- A folded table: the trend at the survey years, as now. Below it, with id `#change`, two rows for the change (total, per decade, and per decade at the program's level for single-program countries), replacing the Change section.

Sources: `trend`: `accept_med`, `accept_lo90`, `accept_hi90`, `accept_surveyed_med`, `near_turn`; `countries`: `first_year`, `last_year`, `surveys`, `surveys_wvs`, `surveys_evs`, `program_level`, `programs_overlap`, `change_pts_*`, `change_per_decade_*`, `change_per_decade_surveyed_*`, `change_direction`; `surveys`: `year`, `program`, `used`, `accept_pct`, `accept_lo90`, `accept_hi90`, `selfadm`, `respondents`; `survey_flags`: `flag`, `flag_kind`.

**Interpretation.** {levels} is "In {first_year}, about {a}% [{lo}, {hi}] of people said homosexuality can be justified, and in {last_year} about {b}% [{lo}, {hi}]".

| Case | Template |
|---|---|
| `change_direction` rise or fall | "Acceptance {rose/fell}. {levels}: a {rise/fall} of {change} points [{lo}, {hi}], about {per_decade} a decade on average." No country falls in 0.2.2; the case exists so that a new version can't reach an unworded one |
| unclear, both ends of `change_pts` within ±5 | "Acceptance changed little, if at all. {levels}. The change is between {lo} and {hi} points." Nigeria in 0.2.2 |
| unclear, otherwise | "We can't tell whether acceptance changed. {levels}. The change is estimated at {change} points, but its 90% interval, {lo} to {hi}, includes no change." |
| Sequential programs, any case | Adds: "Part of this change rests on an assumption about the two survey programs: see How sure." |
| Single program, any case | Adds: "At the {program}'s own level (the dashed line), the trend runs from about {a'}% to {b'}%." from `accept_surveyed_med` |

Caveats don't go here: this section says what the estimate is, and Section 2 says how far to trust it.

**United States:** "Acceptance rose. In 1982, about 25% [20, 32] of people said homosexuality can be justified, and in 2017 about 68% [61, 74]: a rise of 43 points [30, 52], about 12 a decade on average. Part of this change rests on an assumption about the two survey programs: see How sure."

**Albania:** "We can't tell whether acceptance changed. In 1998, about 6% [3, 12] of people said homosexuality can be justified, and in 2018 about 16% [9, 34]. The change is estimated at +10 points, but its 90% interval, −0.1 to +29, includes no change. Part of this change rests on an assumption about the two survey programs: see How sure."

#### Section 2. How sure (`#certainty`)

**Question:** "How sure are those numbers?"

**Gloss:** "The 90% credible intervals include the uncertainty from the surveys' samples and from the model's assumptions; the list below says what they rest on, and what they leave out." Links: methods#intervals.

**Result:** a list of the caveats that apply, in this order, each with its link. The list is the result; there is no chart. Every page ends the list with the clustering item, so it is never empty.

| Order | Caveat | When shown | Source | Link |
|---|---|---|---|---|
| 1 | Program switch (id `#offsets`) | `programs_overlap == sequential` | `countries.programs_overlap`; `surveys`: `program`, `year`, `used` | methods#programs |
| 2 | One program (id `#offsets`) | `program_level` is WVS or EVS | `countries.program_level` | methods#programs |
| 3 | Sharp turn, or late dip | any `near_turn` year; `late_dip == 1` | `trend.near_turn`; `countries.late_dip`; `calibration`: `sharp_turn_band_coverage` | methods#sharp-turns |
| 4 | A survey off the trend, or one that reads low for a documented reason | a model flag; a documented `battery_reads_low` or `distribution_unusual` flag | `survey_flags`: `flag`, `flag_kind`, `program`, `year`, `eps_hier_med` (its sign) | methods#flags |
| 5 | Latest survey by web or mail | `latest_selfadm == 1` | `countries.latest_selfadm`; `surveys.mode_code` of the latest survey | methods#mode |
| 6 | Few surveys | `surveys` ≤ 4, or a year 5 or more years from the nearest survey | `countries.surveys`; `trend.nearest_survey_years` | methods#trend |
| 7 | Clustering | always | none | methods#intervals |

No country is both sequential and single-program, so `#offsets` is on at most one item. Countries with neither keep `#offsets` on the gloss, so the old link lands on this section.

The sentences:

| Caveat | Sentence |
|---|---|
| Program switch | "The {p1} surveyed {country} in {years1}, and the {p2} in {years2}. The two programs read differently, and a change across that switch can't be told apart from the difference between them, so part of the change rests on an assumption about how they compare. The band includes that assumption's uncertainty." |
| One program | "Only the {program} surveyed {country}. The two survey programs read differently, EVS surveys less accepting than WVS surveys of the same country and year, and the line is drawn midway between them, so its level rests partly on an assumption about that difference. The change rests on it much less. The dashed line is the level the {program} surveys read." |
| Sharp turn | "The curve turns sharply in {runs}. A smooth curve rounds off sharp turns, so the band is too narrow there: in a test on simulated data, it held the true curve in {coverage}% of years, not 90%." Where the runs cover three quarters of the span or more: "The curve changes pace sharply over most of its span ({runs}). …" |
| Late dip | "The curve ends on a single survey that reads lower than the ones before it. Until the next survey, the last few years are less certain than the band shows." |
| Model flag | "The {program} {year} survey reads {more/less} accepting than the trend through the others. The curve leans toward it, so nearby years carry part of that difference. See Surveys." |
| Documented level flag | "The {program} {year} survey {reads low for a documented reason, in the Surveys table's words}. See Surveys." |
| Web or mail | "The latest survey was answered {mostly / partly} by web or mail. The curve isn't adjusted for that; within the same surveys, answering that way read slightly more accepting, by an amount not clearly different from zero." "Mostly" where the survey's most common mode is web or mail (`mode_code`), "partly" where it is 20% or more but not the most common |
| Few surveys | "The trend rests on {n} surveys, and some years are {k} years from the nearest one; between surveys, the line is the model's smooth path from one to the next." |
| Clustering | "All intervals here are somewhat too narrow, because they leave out the surveys' clustering, which the files don't record." |

The `countries.notes` text leaves the pages. Its content is in these sentences (Albania's note is also out of date: [country_pages.md](country_pages.md), section 9).

**Interpretation:** an opening by case, then the main caveat's clause, which is the first caveat in the order above that applies.

| Case | Opening |
|---|---|
| Clear rise or fall | "The {rise/fall} is clear: the end of its interval nearest zero is {bound} points." |
| Little or no change | "Acceptance changed little, if at all, and the level is known to within its band." |
| Unclear | "The level is known roughly; whether it changed isn't." |

| Main caveat | Clause |
|---|---|
| Program switch | "Part of the change rests on an assumption about how the two survey programs compare." |
| One program | "The level rests partly on an assumption about how the two survey programs compare; the change much less." |
| Sharp turn or late dip | "But the band is too narrow where the curve turns sharply or ends on a dip." |
| Flag | "But one survey reads off the trend, and nearby years lean toward it." |
| Web or mail | "The latest survey was answered by web or mail, which may read slightly more accepting." |
| Few surveys | "It rests on only {n} surveys." |
| Clustering only | "Beyond the band, the only known gap is the surveys' clustering, which makes every interval somewhat too narrow." |

Where the last year's interval is wider than 20 points, it adds: "The latest level is the least certain: {lo}% to {hi}%."

**United States:**
- List: "The EVS surveyed the United States in 1982 and 1990, and the WVS in 1995 to 2017. The two programs read differently, and a change across that switch can't be told apart from the difference between them, so part of the change rests on an assumption about how they compare. The band includes that assumption's uncertainty." / "The latest survey was answered mostly by web or mail. The curve isn't adjusted for that; within the same surveys, answering that way read slightly more accepting, by an amount not clearly different from zero." / "All intervals here are somewhat too narrow, because they leave out the surveys' clustering, which the files don't record."
- Interpretation: "The rise is clear: the end of its interval nearest zero is 30 points. Part of the change rests on an assumption about how the two survey programs compare."

**Albania:**
- List: "The WVS surveyed Albania in 1998 and 2002, and the EVS in 2008 and 2018. The two programs read differently, and a change across that switch can't be told apart from the difference between them, so part of the change rests on an assumption about how they compare. The band includes that assumption's uncertainty." / "The trend rests on 4 surveys, and some years are 5 years from the nearest one; between surveys, the line is the model's smooth path from one to the next." / the clustering sentence.
- Interpretation: "The level is known roughly; whether it changed isn't. Part of the change rests on an assumption about how the two survey programs compare. The latest level is the least certain: 9% to 34%."

#### Section 3. Surveys (`#surveys`)

**Question:** "Which surveys is this built on, and is anything known to be wrong with them?"

**Gloss:** "Each survey's weighted share accepting, among those who answered, with its 90% interval; notes come from the publishers' documentation, this project's checks, or the model finding a survey off the trend." Links: methods#surveys, methods#flags.

**Result:** the survey table as now, with these changes: the survey ID column goes (it stays in the CSV); "Mode" reads "interview", "mostly web or mail" or "partly web or mail"; the notes stay in plain words. Sources: `surveys`: `year`, `program`, `mode_code`, `selfadm`, `respondents`, `accept_pct`, `accept_lo90`, `accept_hi90`, `dk_pct`, `used`, `not_used_reason`; `survey_flags`: `flag`, `flag_kind`, `eps_hier_med`.

**Interpretation:** "All {n} surveys are used." or "{k} of {n} surveys are used; {reason} for the rest." Then, if no survey has a flag: "None has a known problem." Otherwise one clause per flag, "{program} {year}: {the flag in plain words}.", with model flags worded as in Section 2.

**United States:** "All 7 surveys are used. WVS 2017: answered mostly by web or mail."

**Albania:** "All 4 surveys are used. None has a known problem."

#### Section 4. Age (`#age`)

**Question:** "Are younger people more accepting than older people?"

**Gloss:** "From the latest survey alone: the share accepting in each age band, with 90% intervals, and the gap between 18–29-year-olds and people 70 and over." Links: methods#age.

**Result:** the dot-and-interval chart and its folded table as now, and the gap in the text. Sources: `countries`: `gap_young_old_*`, `gap_survey`, `gap_note`, `age_gradient_hi90`; `age_latest`: all columns. The age gradient's value leaves the page (5.4). The sentence about all surveys depends on its sign, so the build asserts `age_gradient_hi90 < 0` for every country (true for all 55 in 0.2.2) and stops if a new version breaks it.

**Interpretation:**

| Case | Template |
|---|---|
| Clear gap (`gap_young_old_lo90` > 0) | "Yes. In the {program} {year} survey, 18–29-year-olds were {gap} points [{lo}, {hi}] more accepting than people 70 and over." |
| Interval includes zero | "Not clearly, in the {program} {year} survey: the gap is {gap} points, with an interval from {lo} to {hi}." Chile, the United Kingdom and the Netherlands in 0.2.2 |
| No gap (`gap_note`) | "The {program} {year} survey, the latest, had too few people 70 and over to say." China, Nigeria and Turkey in 0.2.2 |

Every case continues: "Across all of {country}'s surveys, older people were less accepting. A gap by age can come from people growing older or from younger generations differing; one survey can't tell which." Then a link to Same decade (`#same-decade`).

**United States:** "Yes. In the WVS 2017 survey, 18–29-year-olds were 14 points [6, 22] more accepting than people 70 and over. Across all of the United States's surveys, older people were less accepting. A gap by age can come from people growing older or from younger generations differing; one survey can't tell which."

**Albania:** "Yes. In the EVS 2018 survey, 18–29-year-olds were 20 points [14, 25] more accepting than people 70 and over. Across all of Albania's surveys, older people were less accepting. A gap by age can come from people growing older or from younger generations differing; one survey can't tell which."

**Nigeria** (the no-gap case; the first draft's script mishandled it): "The WVS 2018 survey, the latest, had too few people 70 and over to say. Across all of Nigeria's surveys, older people were less accepting. A gap by age can come from people growing older or from younger generations differing; one survey can't tell which."

#### Section 5. Same decade (`#same-decade`)

Task 16's section, as [period_cohort.md](period_cohort.md) section 5.2 specifies it; this plan adds only the sources, the cases and the drafts. Its numbers come from 0.3.0's new tables, so the drafts have placeholders.

**Question:** "Did people born in the same decade become more accepting over the years?"

**Gloss:** "We follow people born in the same decade from survey to survey, using a model fitted to all 55 countries together. The lines share one path over time, so their similar shapes come from the model. 90% credible intervals." Links: methods#generations.

**Result:**
- the chart, one line per birth decade, separate from the trend chart and on its year axis, with markers at survey years with 30 or more of the decade;
- the country statement: "On average over the {k} decades shown, people born in the same decade became {x} points a decade [{lo}, {hi}] more accepting between surveys", or "less accepting" for a negative change;
- a folded table;
- in the 11 countries whose latest surveys switched to web or mail: "This includes the switch to web or mail surveys in {year}." Where no change is stated, "The lines include the switch …".

Sources: `cohorts` (0.3.0): `birth_decade`, `year`, `accept_*`, `marker`, `respondents`; `within_cohort` (0.3.0) with `scope` = the country: `change_per_decade_pts_*`, `change_direction`, `change_stated`, `n_trajectories`; `countries`: `within_cohort_level`, `surveys`, `first_year`, `last_year`, `latest_selfadm`, `programs_overlap`.

**Interpretation,** by direction only, with no conclusion about replacement and no sentence per decade:

| Case | Template |
|---|---|
| Rise | "People who were already adults became more accepting as the years passed." |
| Fall | "People who were already adults became less accepting as the years passed." No country in 0.3.0's checks (R3) |
| Unclear | "No clear change within generations here. With {n} surveys over {span} years, there may be too little data to tell." |
| Programs one after the other (`change_stated` = 0) | The chart, with no statement and no direction. Instead: "We don't state a change here. {Country}'s surveys switched from the {p1} to the {p2} in {year}, and the model can't yet tell that switch apart from change within generations." Albania, Bosnia and Herzegovina, Canada, North Macedonia and the United States |
| The two-models note | Adds, in Slovakia, Chile, Peru and Bulgaria (late dips) and in the United States, the United Kingdom and Spain (R2): "Near {year}, this chart and the trend above differ by {n} points. The trend follows that survey more closely; this chart comes from a model of all 55 countries." |

**United States:** the chart, then "We don't state a change here. The United States's surveys switched from the EVS to the WVS in 1995, and the model can't yet tell that switch apart from change within generations. The lines include the switch to web or mail surveys in 2017. Near 1999, this chart and the trend above differ by {n} points. The trend follows that survey more closely; this chart comes from a model of all 55 countries." R2 also lists 1990; whether the note names both years or the larger is for the build (5.11).

**Albania:** the chart, then "We don't state a change here. Albania's surveys switched from the WVS to the EVS in 2008, and the model can't yet tell that switch apart from change within generations."

#### Section 6. Who changed (`#who-changed`)

**Question:** "Did acceptance change because people changed their minds, or because younger generations replaced older ones?"

It keeps the group's figures, with the callout, as Allen decided on 2026-12-13 and confirmed on 2026-12-15. Its sentence uses the same words and the same rounding as the group's section on pooled.html ([period_cohort.md](period_cohort.md), section 2.3), so the two pages say the same thing.

**Gloss:** "We split the change in each group of countries into the part from younger generations replacing older ones and the part from people changing their minds. The split depends on an assumption the surveys can't check, how much of the age gap comes from growing older, and the same assumption is made for every country, so the result is shown over its whole range." Links: methods#who-changed, pooled.html#{group}.

**Result:** the table as now, with the f column in words: "all generation", "three quarters generation", "half and half", "one quarter generation", "all growing older". The group's column and the all-55 column, with 90% intervals. The table's note says: "Shares of the change on the model's scale, not in percentage points. The 55 aren't a sample of the world." Sources: `who_changed` with `fit == dated` and `interval == model`: `scope`, `f`, `n_countries`, `cohort_share_*`; `countries`: `region`, `who_changed_level`.

**Interpretation:** opens with the callout, then names the assumption.
- "These figures are for {group}, not for {country}: the model can't split the change country by country, so they are the average of the {n} countries in the group, each weighted equally."
- "If people's views don't change as they age, about {s0}% of the change in the group came from younger generations replacing older ones, and the rest from people changing their minds. If the whole age gap is aging, almost none of it did. The surveys can't tell which is true, and the same assumption is made for every country." {s0} is the f = 0 share rounded to the nearest 5 points, as on pooled.html; the table gives it exactly, with its interval. "Almost none" is used only where the f = 1 interval lies within ±5 points, as for all four groups in 0.2.2.

**United States:** "These figures are for the Americas, not for the United States: the model can't split the change country by country, so they are the average of the 9 countries in the group, each weighted equally. If people's views don't change as they age, about 35% of the change in the group came from younger generations replacing older ones, and the rest from people changing their minds. If the whole age gap is aging, almost none of it did. The surveys can't tell which is true, and the same assumption is made for every country."

**Albania:** "These figures are for Post-communist Europe and the Caucasus, not for Albania: the model can't split the change country by country, so they are the average of the 19 countries in the group, each weighted equally. If people's views don't change as they age, about 70% of the change in the group came from younger generations replacing older ones, and the rest from people changing their minds. If the whole age gap is aging, almost none of it did. The surveys can't tell which is true, and the same assumption is made for every country."

#### Section 7. Limits (`#limits`)

**Question:** "What doesn't this tell me?"

**Gloss:** "The estimates rest on one survey question, answered by people willing to answer it." Links: methods#measure, methods#limits.

**Result:** the survey with the largest share who said "don't know" or didn't answer, with a pointer to that column of the Surveys table. Sources: `surveys`: `dk_pct`, `year`, `program`.

**Interpretation:** a fixed sentence, then one by case.
- Fixed: "This is what people say about one question in a survey. It doesn't measure safety, legal rights or how LGBTI people are treated, and calling something justifiable isn't the same as supporting rights."
- Where the largest `dk_pct` is 10 or more: "In the {program} {year} survey, {dk}% said "don't know" or didn't answer. Where many don't answer, the share among those who did is less certain than its interval shows, and where homosexuality is criminalized or dangerous, it may lean toward the expected answer."
- Otherwise: "In every survey here, fewer than 10% said "don't know" or didn't answer; the most was {dk}%, in the {program} {year} survey."
- When Output 3 exists: a line on laws, with its source.

**United States:** the fixed sentence, then "In every survey here, fewer than 10% said "don't know" or didn't answer; the most was 7.3%, in the WVS 1995 survey."

**Albania:** the fixed sentence, then "In the WVS 1998 survey, 11.1% said "don't know" or didn't answer. Where many don't answer, the share among those who did is less certain than its interval shows, and where homosexuality is criminalized or dangerous, it may lean toward the expected answer."

#### Section 8. Comparisons (`#compare`)

**Question:** "Why don't these numbers match Our World in Data's?"

**Gloss:** "OWID shows each wave's raw survey figure, counting "don't know" in the denominator; ours leaves out people who didn't answer, smooths across surveys, and draws the line midway between the two survey programs." Links: data.html#owid.

**Result:** a folded table, one row per OWID wave, with three columns: "OWID's figure", "The surveys, among those who answered", and "Our trend". The middle column is there because it shows the don't-know effect that the interpretation names; the other steps (Sweden 1996's coding, the trend at the surveys' program) stay in the CSV and on data.html#owid. The Global Acceptance Index sentence follows the table. Sources: `owid_years`: `year`, `fieldwork_years`, `owid_complement_pct`, `raw_corrected_pct`, `trend_pct_med`; `gai_comparison`: `gai_country`, `years_in_period`, `accept_period_mean_*`. The OWID credit stays in the table's note.

**Interpretation:**
- "In OWID's latest wave, {year} (our survey of {fieldwork}), its figure is {owid}% and ours is {trend}%."
- If another wave has the largest difference, |`owid_complement_pct` − `trend_pct_med`|: "The two differ most in its {year} wave (our survey of {fieldwork}): {owid}% against {trend}%." If the latest wave has it, the next sentence refers to the latest.
- For that wave, if the don't-know part, `owid_complement_pct` − `raw_corrected_pct`, is more than half of the difference: "Most of that difference is people who said "don't know" or didn't answer, whom OWID counts as not rejecting." Otherwise: "Most of that difference comes from smoothing and from our line being midway between the two survey programs."

The differences only choose the wave and the sentence. They aren't shown, so they need no new transform.

**United States:** "In OWID's latest wave, 2022 (our survey of 2017), its figure is 71.9% and ours is 68.0%. The two differ most in its 2004 wave (our survey of 1999): 56.8% against 45.7%. Most of that difference comes from smoothing and from our line being midway between the two survey programs."

**Albania:** "In OWID's latest wave, 2022 (our survey of 2018), its figure is 16.3% and ours is 16.0%. The two differ most in its 2010 wave (our survey of 2008): 23.2% against 10.4%. Most of that difference is people who said "don't know" or didn't answer, whom OWID counts as not rejecting."

### 5.3 The reference pages

#### `methods.html`: How the estimates are made

| Anchor | What it explains |
|---|---|
| `#measure` | The item, the 1–10 scale, accepting as 5–10 among those who answered, weights. Why "don't know" is left out and what that does where many don't answer |
| `#countries` | Which 55 countries and why; they aren't a sample of the world. The duplicate rule for WVS and EVS surveys of the same country and year |
| `#trend` | The Bayesian model in plain words: a smooth curve by calendar year through each country's surveys, each survey allowed its own error, fitted country by country. What "change per decade" means. A technical paragraph: random walk of order 2 on the log-odds, survey shocks, priors |
| `#intervals` | 90% credible intervals: what they mean, that the band is for the smooth trend and single surveys scatter more, and what they leave out (clustering, sharp turns, the latest survey) |
| `#programs` | The program offset, explained here alone: EVS surveys read less accepting than WVS ones; the line is midway; single-program countries and their dashed line; the five sequential countries; the formula to move a curve to one program's level, with a worked example. The pooled values are in pooled.html#offsets, linked; each country's own are in its `offsets` rows |
| `#sharp-turns` | Sharp turns (the 71% coverage, from `calibration`) and late dips; the grey strip on the chart |
| `#mode` | Web and mail surveys: no adjustment; "mostly" and "partly"; the within-survey evidence, with a link to its values in pooled.html#offsets |
| `#surveys` | The survey table's columns: raw weighted share, Wilson intervals on the effective sample size, the don't-know share, surveys not used and why |
| `#flags` | Survey flags: documented and model, what each kind means, which ones bear on a level, why a model flag doesn't make a survey wrong, and the ring on the chart |
| `#age` | The age gap (18–29 minus 70+, latest survey, Newcombe intervals, the 30-respondent floor) and the age gradient over all surveys, with its unit. Age against generation |
| `#who-changed` | Extended, as [period_cohort.md](period_cohort.md) section 5.3 says: the split into within-generation change and replacement; f in words and as a number; that f is the same for every country; why the split depends on f, with the sweep; why it is by group and not by country; the rates on the log-odds scale; the pooled period bend and cohort curvature, worded as "period or survey-wide". The figures are on pooled.html |
| `#generations` | "Following generations", as [period_cohort.md](period_cohort.md) sections 5.3 and 10.4 say: what a line by birth decade is and its definitions; that it doesn't depend on f; that, per country, within-generation change is the f = 0 "everyone changing" part; the calibration in plain words (intervals may be slightly narrow, differences between countries overstated by about a sixth to a fifth, the direction wrong in at most 3.6% of countries, group means well calibrated), from `calibration`; the age cap at 85, migration and mortality; the two models, and why they differ; why the five countries whose programs came one after the other get no stated change; what the simulated truths lack |
| `#limits` | The limits and risks: one item, not safety or rights, fear and refusal, the 55 aren't the world, intervals too narrow |

Old ids: `#what` on `#measure`, `#risks` on `#limits`, `#reading` on `#intervals`, `#offsets` on `#programs`, `#who-changed` as above, and pointers for `#drift`, `#download` and `#cite`.

#### `pooled.html`: Figures for groups and all 55

| Anchor | What it holds |
|---|---|
| `#who-changed` | The table by group and for all 55, model and clustered intervals, from `who_changed`; the "don't know" sensitivity table. Method at methods#who-changed. Kept as the id the live methods page's pointer targets |
| `#western-europe-and-oceania`, `#post-communist-europe-and-the-caucasus`, `#the-americas`, `#asia-and-africa`, `#all-55` | One section each, in the four-part form, as [period_cohort.md](period_cohort.md) section 5.1 specifies: (1) "Did people born in the same decade become more accepting over the years?", the group's within-generation change from `within_cohort`, "on average across these {n} countries", linking methods#generations; (2) "How much of the change came from generations replacing each other, and how much from everyone changing?", the f = 0 sentence rounded to 5 points with the group's sweep chart beside it and the 55-country line faint, linking methods#who-changed; (3) what this doesn't tell you: the assumption, the "don't know" sensitivity, and that the figures aren't any one country's. Then the group's countries, linked, alphabetical, no values. Country pages link to their group's section |
| `#drift` | The replacement-only change, as now, with the WPP credit |
| `#offsets` | The one home of the offsets common to the 55, program and mode, by method, from `offsets` with `scope == all_55`. methods#programs and methods#mode link here |

#### `data.html`: Data, comparisons and citation

| Anchor | What it holds |
|---|---|
| `#download` | Every table whole, the codebook, the per-country files and how they are named, LICENSE and NOTICE |
| `#keys` | The country identifiers: name, ISO3 code, OWID entity, the Global Acceptance Index's name, group. No values |
| `#owid` | How our figures relate to OWID's: wave-end years, the four steps (don't know, Sweden 1996, smoothing, program level) with their medians, `owid_ready` for OWID's grapher |
| `#gai` | The Global Acceptance Index comparison: what `gai_comparison` holds, the rank correlation 0.93, why no values are copied |
| `#cite` | Licence, credit line, the three citations, the IVS notice, the publishers' copy, the WPP credit |
| `#versions` | The estimates version and what changed, from `CHANGELOG.md` |

### 5.4 Where each piece of the current site goes

| Current section or element | New home |
|---|---|
| Header: span, programs, version | Country page header; version in the footer |
| Header: ISO3 code and OWID entity | data.html#keys. The country's file names in the footer still carry the code |
| Breadcrumb | Kept |
| Tab bar | Kept, relabelled (5.2) |
| "What this measures" box, country pages | The header paragraph, with every clause, shortened; Section 7; methods#measure and methods#limits |
| "What this measures" box, index | The same paragraph |
| Trend summary sentence | Section 1, interpretation |
| Trend chart | Section 1 |
| Chart caption | Section 1, cut to a legend; the rest to methods#intervals and methods#programs |
| Chart's accessible text: the SVG title and description | Kept |
| Chart's accessible text: per-year hover list ("trend 26% accepting [22, 33]; 1 years to the nearest survey") | Kept as "1983: 26% accepting [22, 33]; 1 year from the nearest survey", grammar fixed. Same `data` elements |
| Chart's accessible text: per-survey hover | Kept; "self-administered" becomes "mostly by web or mail" or "partly by web or mail" |
| Table after the trend chart | Section 1, folded |
| "Reading this curve": the program notes | Section 2 (program switch; one program), with id `#offsets` |
| "Reading this curve": sharp turns, late dip, web or mail, model flags | Section 2, each one sentence with a link; the mode estimate's value to pooled.html#offsets |
| "Reading this curve": the `countries.notes` text | Dropped from the pages; its content is in the Section 2 sentences, and the column stays in the CSV |
| Change table, id `#change` | Section 1, the change rows under the folded table, with id `#change` |
| Per-decade explanation | methods#trend |
| Age section, chart and table | Section 4 |
| Age gradient sentence with its value | Section 4 keeps the direction in words; the value stays in `countries.csv` and is explained at methods#age |
| Surveys table | Section 3, without the survey ID column |
| Surveys table note | methods#surveys; one line left |
| Who changed section, id `#who-changed` | Section 6, same id, f in words; method to methods#who-changed; all groups to pooled.html#who-changed |
| Program offset section, id `#offsets`: explanation and formula | methods#programs; the id moves to Section 2's program caveat |
| Program offset section: this country's offsets by method | Dropped from the page; the country's `offsets` rows in the CSV, linked from the footer |
| Program offset section: offsets for all 55 | pooled.html#offsets |
| Program offset hedges ("close to its prior", "rests partly on the assumed program offset") | Section 2, in plain words |
| Comparisons section, id `#compare` | Section 8, same id, cut to three columns |
| Comparisons columns "Our trend at the surveys' program" and the corrected step | The CSV and data.html#owid |
| Global Acceptance Index line | Section 8; method at data.html#gai |
| Download section, id `#download` | Footer line, same id; data.html#download |
| Cite and reuse footer, id `#cite` | Kept on every page, same id: licence, credit, both survey citations, IVS notice, version, and the "55 aren't a sample of the world" sentence. Its clustering sentence moves to Section 2 |
| methods.html `#what` | methods#measure, #countries, #trend |
| methods.html `#risks` | methods#limits |
| methods.html `#reading` | methods#programs, #intervals, #sharp-turns, #flags, #mode |
| methods.html `#who-changed` | Method at methods#who-changed; tables at pooled.html#who-changed |
| methods.html `#drift` | pooled.html#drift |
| methods.html `#offsets` | pooled.html#offsets, the one place for the values; methods#programs and #mode explain them |
| methods.html `#download`, `#cite` | data.html#download, data.html#cite |
| Index "By name" and "By group" | Kept; each group heading links to its pooled.html section |

Dropped from the country pages: the ISO3 code and OWID entity (now on data.html#keys), the survey ID, the country's offsets by method, the age gradient's value, the mode estimate's value (now on pooled.html#offsets), the `notes` text, and two of the Comparisons columns. The survey ID, the country's offsets, the gradient's value, the notes and the two columns appear on no page; they stay in the CSV files, which every country page links, and the reference pages explain them.

### 5.5 Task 16 in this build

Task 16's site pieces are part of this plan, as [period_cohort.md](period_cohort.md) sections 5, 8 and 10.4 give them. That plan owns their definitions and checks; this one places them.

| Piece | Where | In this plan |
|---|---|---|
| Lines by birth decade and the country statement | Country pages, Section 5, `#same-decade` | 5.2, Section 5 |
| No stated change for the five countries whose programs came one after the other | Section 5 | 5.2, Section 5 |
| The two-models note | Section 5, on the 4 late-dip countries and the R2 list (United States, United Kingdom, Spain) | 5.2, Section 5 |
| The web or mail sentence | Section 5, in the 11 mode-switch countries | 5.2, Section 5 |
| Group within-generation change, components and sweep | `pooled.html#{group}` and `#all-55` | 5.3 |
| "Following generations" | methods#generations | 5.3 |
| who-changed, extended | methods#who-changed | 5.3 |
| The group's who-changed figures on country pages | Section 6, kept with the callout | 5.2, Section 6 |

### 5.6 Checks

All in [../scripts/check_country_pages.py](../scripts/check_country_pages.py), extended; the existing checks stay.

| Check | How |
|---|---|
| Jargon | Terms that may not appear in a country page's visible text, including SVG titles, descriptions and table headers, matched case-insensitively at word boundaries: "program offset", bare "offset", "program-neutral", "neutral level", "logit", "log-odds", "logistic", "RW2", "random walk", "prior", "posterior", "hierarchical", "per-country fit", "synthetic", "age-period-cohort", "APC", "design effect", "effective sample size", "ISO3", "OWID entity", "flagged for its level", "self-administered", "Kish", "Wilson", "Newcombe", "cohort", "trajectory", "sweep", "within-cohort", "f =", "σ", "h + u". Two patterns: survey IDs (`\b(WVS|EVS):\d+`) and snake_case words (`\b[a-z]+_[a-z_]+\b`), in visible text only, not in link targets. Reference pages are exempt. A mutation test adds one term and expects failure |
| Four parts | Each country section has a heading that ends in "?", a gloss paragraph with at least one link to a reference-page anchor that exists, a result (a figure, a table, a list or a `data` element) and an interpretation paragraph, marked by classes, in that order |
| Numbers unchanged | The existing `data` check against the 0.3.0 tables, read afresh. Two more: every cell of the 0.2.2 tables is identical in 0.3.0, as [period_cohort.md](period_cohort.md) section 7.3 promises; and a one-off comparison of the old site with the new: every source cell on the old site is either on the new site or in the dropped list of 5.4. One transform is added, rounding to the nearest 5 points, for the who-changed sentence on country pages and pooled.html |
| Age gradient's sign | The build asserts `age_gradient_hi90 < 0` for every country (5.2, Section 4) |
| Same decade | Every country page has `#same-decade`; the five sequential countries have no statement and no direction word in it; the two-models note is on exactly the countries [period_cohort.md](period_cohort.md) section 10.4 lists; the web or mail sentence on exactly the 11 |
| Byte-reproducible | The existing rebuild check |
| Links and anchors | The existing check, extended to the new pages. Plus a fixed list of the live ids, checked to resolve: on `methods.html` `#what`, `#risks`, `#reading`, `#who-changed`, `#drift`, `#offsets`, `#download`, `#cite`; on every country page `#trend`, `#change`, `#age`, `#surveys`, `#who-changed`, `#offsets`, `#compare`, `#download`, `#cite`. New ids, `#certainty`, `#same-decade`, `#limits` and the pooled.html group anchors, join the list once published |
| Terms and credits | `check_terms` stays, with its required text updated: the header paragraph, with the fear-and-refusal clause, on every country page and the index; the footer with the "not a sample of the world" sentence on every page; the OWID credit with each OWID table; the WPP credit on pooled.html and data.html#cite |
| No ranking | The existing check, applied to the new pages; pooled.html and data.html#keys list countries alphabetically within groups |

**Reader test** (section 2), on the combined pages. An agent with no project context, told it has basic statistics vocabulary, answers the four questions, and Task 16's two ([period_cohort.md](period_cohort.md), section 7.2: "Did people born in the same decade become more accepting here?" and "Does the group's share depend on an assumption? Which?"), from seven country pages and their groups' sections of pooled.html, read as text without hover:

| Page | Why |
|---|---|
| United States | Clear rise; programs one after the other; latest survey by mail |
| Albania | Unclear change; programs one after the other; a survey with many "don't know" |
| Austria | One program |
| Georgia | Unclear change; a model flag; a sharp turn |
| China | One program; a model flag; no age gap given |
| Nigeria | Little or no change; no age gap given |
| Great Britain | Clear rise; many surveys; documented flags |

It passes if every factual answer (a level, a change, the gap, the within-generation change) is within the page's interval, every "is it clear?" answer matches the table's direction, no answer reads the group's who-changed figure as the country's, no answer states a within-generation change for the United States or Albania, and the assumption is named for the group's share. Its answers are graded against the tables.

### 5.7 Open choices

Mine to recommend; the cold review can challenge them.

| # | Choice | Options | Recommendation |
|---|---|---|---|
| 1 | How many methods pages | (a) one `methods.html` with everything; (b) one page per method; (c) three pages: methods, pooled figures, data | (c). It separates methods from results, as section 3 asks, keeps the general reader's page free of download and citation detail, and gives OWID and the Williams Institute one page. (b) scatters a short text over many files |
| 2 | The caveat list in Section 2 | (a) only those that apply; (b) every caveat, with "applies" or "doesn't apply" | (a). It is shorter. The clustering item, on every page, keeps it from ever being empty |
| 3 | Level words ("about a quarter") in Section 1 | (a) add them; (b) numbers only | (b). Words for fractions add a rounding rule the check can't read, and the numbers are clear |
| 4 | The Comparisons table on country pages | (a) Section 8, folded, three columns; (b) all five columns; (c) data.html only | (a). The journalist's question is why OWID's chart shows a different number for this country; the interpretation answers it, and the three columns show the two figures and the don't-know step that most often explains them. The other steps are for OWID, in the CSV and on data.html#owid |
| 5 | The age gradient's value | (a) drop from the page, keep the direction; (b) keep the value as an odds ratio per decade | (a). An odds ratio needs a new transform and a unit the reader doesn't need to answer "are younger people more accepting?" |
| 6 | The "don't know" threshold in Section 7 | 10%, 15% or 20% | 10%. It applies to 18 countries in 0.2.2, and the sentence is mild |
| 7 | Where "justifiable isn't the same as supporting rights" goes | (a) the header paragraph and Section 7; (b) Section 7 only | (a). The header is longer by one clause, and every risk stays above the chart |

### 5.8 Calls for Allen

1. **Publishing, as one release, 0.3.0.** Decided (Allen, 2026-12-16): one release, 0.3.0, after the sequence in 5.10: the agent reader test on the combined pages, a report before publishing, then a human reader. Publishing itself still needs Allen's approval at the end.

The group's who-changed figures stay on country pages (Allen, 2026-12-15); that call is closed. Respondent counts are decided (Allen, 2026-12-17): 0.3.0 uses exact counts by single birth year, so step 1 of 5.10 has no gate.

### 5.9 Review and triage (2026-12-14)

A cold review read section 5 as committed in f3d0e5b, with the site, the build script and the tables. It checked every number in the United States and Albania drafts against the tables and found them all correct. It made 15 findings; all are accepted (coordinator, 2026-12-14). Section numbers in this table are those of that version: its Sections 5, 6 and 7 are now 6, 7 and 8.

| # | Finding | Decision | Where fixed |
|---|---|---|---|
| 1 | Blocking: conflicts with Task 16's plan (group pages, a section after Age, methods#generations, the group's figures moving) | Accepted. Section 5 takes `#who-changed`; `#generations` is reserved for Task 16. Then decided by the coordinator after both reviews: no group pages, group results at `pooled.html#{group}`, the revision ships first on 0.2.2 and Task 16 follows as 0.3.0. The one structure call left, whether the group's figures stay on country pages, is being put to Allen; the plan keeps them. Call 1 is restated | 5.1, 5.2, 5.3, 5.5, 5.8 |
| 2 | Live country-page ids would break | Accepted. `#change`, `#who-changed`, `#offsets`, `#compare`, `#download` and `#cite` stay on the content that holds them; a fixed list of old ids joins the links check | 5.1, 5.2, 5.4, 5.6 |
| 3 | The header dropped the fear-and-refusal clause and the "not a sample of the world" sentence, weakening `check_terms` | Accepted. The header keeps every clause; the sentence is in the footer and the who-changed note; `check_terms` stays. Moving the rights clause is choice 7 | 5.2, 5.6, 5.7 |
| 4 | Section 2's gloss implied the band leaves these uncertainties out | Accepted. The gloss says the band includes them, and the list says what it rests on or leaves out | 5.2, Section 2 |
| 5 | The main caveat's order wasn't by substance | Accepted. Program switch, one program, sharp turn or late dip, flags, web or mail, few surveys, clustering | 5.2, Section 2 |
| 6 | The drafts didn't follow the templates | Accepted. The drafts are now filled from the templates by a script | 5.2 |
| 7 | "Unclear" covered both a wide interval and a near-zero change; "0" hid a −0.1 | Accepted. A "little or no change" case for both ends within ±5; one decimal where a rounded end is 0 | 5.2, Sections 1 and 2 |
| 8 | Single-program wording | Accepted. "At the EVS's own level (the dashed line), the trend runs from about X% to Y%." | 5.2, Section 1 |
| 9 | Who changed: scale, the common assumption, the assumption's name, the fit | Accepted. The note says the model's scale, not points; the gloss and interpretation say the assumption is the same everywhere and name it; `fit == dated` | 5.2, Section 5 |
| 10 | Comparisons: which survey a wave is, when the don't-know sentence applies, which wave | Accepted. "Its 2022 wave (our survey of 2017)"; the don't-know sentence only when that part is more than half the difference; the wave with the largest difference is named | 5.2, Section 7 |
| 11 | Jargon list incomplete; `notes` text and undrafted caveats could leak jargon | Accepted. Terms and two patterns added; `notes` dropped from the pages; every caveat sentence drafted | 5.2, 5.4, 5.6 |
| 12 | Reader test too narrow and without a pass rule | Accepted. Seven pages, read without hover; a pass rule; room for Task 16's questions | 5.6 |
| 13 | The claim that every dropped item is on a reference page was wrong; the pooled offsets were in two places | Accepted. The dropped list says which are on no page; the pooled offsets live only at pooled.html#offsets, linked from methods | 5.3, 5.4 |
| 14 | The four-part check had no place for a list; "low end" is wrong for a fall; the gradient's sign was assumed; "web or mail" overstated | Accepted. A list counts as a result; "the end nearest zero"; the build asserts the sign; "mostly" or "partly" by web or mail | 5.2, 5.6 |
| 15 | The Comparisons choice didn't say why the table serves the journalist; the call on who reads the pages was premature | Accepted. The table is cut to three columns, with the reason; the call on who reads the pages is dropped until the agent test passes | 5.7, 5.8 |

### 5.10 Sequence of work

| Step | What | Who decides it's done |
|---|---|---|
| 1 | Build estimates 0.3.0 ([period_cohort.md](period_cohort.md), section 7.3), with exact respondent counts by single birth year (Allen, 2026-12-17) | `check_estimates.py`, extended |
| 2 | Extend `build_country_pages.py` and `check_country_pages.py` to this plan, and build the pages locally into `site/` (gitignored). Nothing is deployed | `check_country_pages.py` passes, with the checks in 5.6 |
| 3 | The agent reader test on the combined pages (5.6) | Its pass rule |
| 4 | Report to the coordinator: the check results, the reader test's answers and grades, and any wording changed after it. No publishing before this | Coordinator |
| 5 | A human reader, named by Allen, reads the same pages | Allen |
| 6 | Publish, if Allen approves (call 1), and send a citation of the site to the EVS and WVS ([country_pages.md](country_pages.md), section 5) | Allen |

### 5.11 Where the two plans conflicted, and how this plan resolves them

[period_cohort.md](period_cohort.md) isn't edited here. Where it says something this plan now does differently, the row says so, for its owner to bring into line.

| # | Point | period_cohort.md | This plan |
|---|---|---|---|
| 1 | Release order | Updated: one release, 0.3.0 | One release, 0.3.0 (Allen, 2026-12-16). Resolved |
| 2 | "Numbers unchanged" baseline | Moves to 0.3.0 at its step 6 | 0.3.0 from the start, plus a check that 0.2.2's cells are unchanged in it (5.6) |
| 3 | Country anchor | `#same-decade`, with `#generations` for methods | The same. This plan's earlier reservation of `#generations` on country pages is withdrawn |
| 4 | Which countries get no stated change | The five sequential countries: one program's surveys all came before the other's | The same five. The coordinator's note of 2026-12-16 calls them countries whose surveys "alternate"; they are the reverse, and the `programs_overlap == sequential` rule is used |
| 5 | The who-changed sentence | Group sections: "if people's views don't change as they age", rounded to 5 points | Country pages now use the same words and rounding, which adds one transform to the site check (5.2, Section 6; 5.6) |
| 6 | The two-models note's number | "Differ by N points", from R2 | No 0.3.0 table in section 7.3 holds R2's differences, so the site's `data` check has no cell to read. Resolved by the coordinator (2026-12-16): 0.3.0 adds a small `two_models.csv` (period_cohort.md 7.3), and the note gives each listed year's difference, so the United States names both 1990 and 1999 |
| 7 | A pooled anchor for all 55 | Section 5.1 covers "each of the four groups and all 55" | `pooled.html#all-55` |
| 8 | Jargon on country pages | Its country-section wording has none of the listed terms | "cohort", "trajectory", "sweep" and "within-cohort" join the jargon list, so its wording stays plain |
| 9 | The web or mail sentence where no change is stated | "This includes the switch …" | "The lines include the switch …" where there is no statement for "this" to refer to (the United States) |

### 5.12 Decisions after the agent reader test (2026-12-17)

The agent reader test of 5.10 step 3 passed the rule in 5.6, and it found problems. The fixes that needed no call are in the status line above. Decided by Allen on 2026-12-17, as recommended:

| # | Point | Decision | Built as |
|---|---|---|---|
| 6 | The headline is the midway level, so a single-program country's figure isn't what its surveys read (Austria 81% against 78%) | Add a clause at the headline | Section 1, single-program countries: "These figures are midway between the two survey programs, so countries can be compared. The EVS's own surveys read about {N} points {higher/lower} in {last_year} (the dashed line: …)". N is `accept_surveyed_med − accept_med` in the last year, a `data` element that names both cells, and the check reads both |
| 7 | US WVS 1999 is 10 points off the trend with no flag, while China WVS 2001 (3.6 points) has one | One sentence on methods#flags; `survey_flags` unchanged | The gap is judged on the log-odds scale, relative to the level (US 1999: 0.41; China 2001: −1.46), with the two surveys as the example |
| 8 | The sequential five show rising lines but state no change, and the group means include them | Keep the lines; explain; name them on pooled.html. Revisit when U1 is run ([period_cohort.md](period_cohort.md)) | Section 5, where the lines rise (Canada, United States): "We don't state a change here. The lines rise, but part of that rise may be the switch from the {p1} to the {p2} in {year} rather than people changing their views, and the model can't yet tell the two apart." pooled.html: each group's mean names its sequential countries and says their lines enter it as they are |

The glosses of item 9 were decided by the coordinator as wording:

| Term | Gloss, beside the term, with the methods link kept |
|---|---|
| "credible interval" | "a range that holds the true value with 90% probability, given the model" (Section 1 gloss) |
| "on the model's scale" | "Shares of the change in the odds of accepting (the model's scale), so they don't convert directly to percentage points" (Section 6 table note) |
| "Sharp turn" | "a year where the trend changes pace quickly, so its band is too narrow there" (note under the trend table) |
| "this chart and the trend above differ" | "The trend is fitted to this country alone and follows that survey closely; this chart comes from one model of all 55 countries, which smooths single surveys more" (two-models note) |

**Second reader test (2026-12-17).** It passed the rule again. Fixed in the build, at the coordinator's request:
- Comparisons: OWID's definition is stated once (the share answering 1–4 out of everyone asked; the page compares 100 minus it, so people who didn't answer count as not rejecting). The wave with the largest difference gets its split in numbers ("People who said “don't know” or didn't answer add {x} points to OWID's figure; smoothing and the midway line account for the rest"), so no "most" claim can be false. Differences are computed from the displayed, rounded values.
- The single-program clause's N is the difference of the two rounded levels shown (China: 17% against 14%, so 3).
- A change that doesn't equal the difference of its rounded levels gets a note that it is estimated directly (18 countries; the largest gap is 1.4 points).
- The midway clause is on every two-program page, and How sure has a "both programs" item for the 27 two-program countries whose surveys overlap; the sequential five keep their switch item.
- Surveys: an unflagged survey whose interval misses the band as drawn gets "This survey sits outside the band but isn't flagged; see how flags are judged" (25 surveys). Nigeria 2012 doesn't qualify: its interval overlaps the band.
- The two-models note gives the direction ("4 points lower near 1990 and 6 points higher near 1999").
- Shares of the change can be below zero; the table note says what that means. They aren't clipped.
- pooled.html: the mode-excluded figure explained in words, and given only for groups with a mode-switch country; the "don't know" sensitivity given as a shift, with the earlier fits' shares in a labelled table under `#who-changed` (`#dk-f0`); f labels by how much of the age gap is aging ("a quarter of it (f = 0.25)"), on country pages too.
- Who changed, for a country with no clear change: "The group's figures describe the change across its countries. We can't tell whether {country}'s own acceptance changed, so they say little about it."

Considered and left as is: Georgia's sharp turn on a nearly flat curve (the rule works on the log-odds scale, where the turn is real); Austria's wide 1990 band (an early survey at the edge of the curve, with the midway assumption); the UK 2022 pattern of young below middle ages; China's 70+ count; Nigeria's criminalization note, which is in every page's header by design.

## Decisions needed from Allen

Audience and structure decided 2026-12-14 (sections 1 and 3). The group's who-changed figures stay on country pages (2026-12-15). One release, 0.3.0 (2026-12-16). The release plan is decided ([5.8](#58-calls-for-allen)); publishing needs Allen's approval after the human reader. The reader-test calls 6–8 are decided (2026-12-17, [5.12](#512-decisions-after-the-agent-reader-test-2026-12-17)); call 8 is to be revisited when U1 is run.
