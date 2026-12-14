# Country site revision: making the pages accessible to their audience

Task 15. Started 2026-12-14, at Allen's request. The site is live at [allendowney.github.io/HomophobiaWVS](https://allendowney.github.io/HomophobiaWVS/), built from estimates 0.2.2 by `scripts/build_country_pages.py`. The plan it was built from is [country_pages.md](country_pages.md).

**Status:** audience, goal and structure decided (Allen, 2026-12-14). Plan of changes drafted (section 5, red, 2026-12-14); next, a cold review and triage, and two calls for Allen (below). Nothing is built.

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

Drafted 2026-12-14 by red, from sections 1–3, the built site (estimates 0.2.2), [country_pages.md](country_pages.md) and the estimates' [README](../estimates/README.md) and [codebook](../estimates/codebook.yaml). It is an outline for the build; nothing is built. A cold review and triage follow, as usual.

The revision changes presentation only. Every number on a revised page is a cell of an estimates 0.2.2 table, as now, and some numbers leave the country pages (5.4). Nothing on any page ranks countries, and the index keeps its order by name and group ([country_pages.md](country_pages.md), sections 1 and 4).

### 5.1 Site map

| Page | URL | Purpose |
|---|---|---|
| Index | `index.html` | Find a country by name or group. A two-sentence statement of what the item measures and doesn't, and links to the three reference pages. Unchanged otherwise: no values, no map |
| Country pages (55) | `USA.html`, `ALB.html`, … (unchanged) | Answer the four questions of section 2 for one country, in the four-part form, with no model internals |
| How the estimates are made | `methods.html` (unchanged URL) | Every method, once, each under a stable anchor that country pages link to. Plain first, with a technical paragraph at the end of a section where a specialist needs one |
| Figures for groups and all 55 | `pooled.html` (new) | Results that belong to no single country: who changed by group and for all 55, the replacement-only change, and the offsets common to the 55. One anchor per group, so a country page can link to its own group |
| Data, comparisons and citation | `data.html` (new) | For Our World in Data, the Williams Institute and other reusers: every table to download, the codebook, country identifiers, how our figures differ from OWID's and from the Global Acceptance Index, the licence and the citations |

No regional pages. The group is the finest level of the who-changed figures, and `pooled.html` gives each group an anchor. A page of a group's countries would invite comparing them by eye, which the index avoids ([country_pages.md](country_pages.md), section 4). Task 16 may revisit this if it plans period and cohort results by group (5.5).

The old anchors on `methods.html` (`#what`, `#risks`, `#reading`, `#who-changed`, `#drift`, `#offsets`, `#download`, `#cite`) keep resolving, because the site is live. Each stays as an `id` on the section that now holds its content, or as a one-line pointer to the page it moved to.

### 5.2 The country page, section by section

The page opens with a header, then seven sections, then a footer.

- **Header:** the country's name; "Acceptance of homosexuality, 1982–2017, from the World Values Survey and the European Values Study"; the breadcrumb (all 55 · its group · methods); one short paragraph: "One survey question: whether homosexuality can be justified, on a scale from 1 to 10. Accepting means answering 5 to 10. It doesn't measure safety, legal rights or how LGBTI people are treated: see What this doesn't tell you (`#limits`)." The paragraph keeps the main risk above the chart on every page, as [country_pages.md](country_pages.md) section 1 requires. The ISO3 code and the OWID entity leave the header (5.4).
- **Navigation:** short labels for the seven sections: Trend, How sure, Surveys, Age, Generations, Limits, OWID. The headings themselves are the questions.
- **Footer:** this country's data files, the licence, the credit and both citations, the IVS notice, the estimates version, and links to the three reference pages (5.4).

Each section below gives the four parts of section 3. "Gloss" is the one sentence of method, with its link. Table and column names are from the [codebook](../estimates/codebook.yaml). The example wording uses 0.2.2's values; on the page each number is a `<data>` element, as now.

#### Section 1. Trend (`#trend`)

**Question:** "How many people here say homosexuality can be justified, and has that changed?"

**Gloss:** "The line is a smooth trend through this country's surveys, estimated with a Bayesian model; the shaded band is its 90% credible interval." Links: methods#trend, methods#intervals. (Anchors are written `page#anchor`; `methods` is `methods.html`.)

**Result:**
- The chart as now: trend line, band, survey points with intervals, the dashed line at the surveying program's level for single-program countries, the sharp-turn strip. The caption shrinks to a legend; what the band and points mean moves to methods#intervals and methods#programs.
- Two numbers in the text: the level in the first and last years with intervals, and the change with its interval and per decade.
- A folded table: the trend at the survey years, as now, plus two rows for the change (total, per decade), replacing the Change section.

Sources: `trend`: `accept_med`, `accept_lo90`, `accept_hi90`, `accept_surveyed_med`, `near_turn`; `countries`: `first_year`, `last_year`, `surveys`, `surveys_wvs`, `surveys_evs`, `program_level`, `change_pts_*`, `change_per_decade_*`, `change_per_decade_surveyed_*`, `change_direction`; `surveys`: `year`, `program`, `used`, `accept_pct`, `accept_lo90`, `accept_hi90`, `selfadm`, `respondents`; `survey_flags`: `flag`, `flag_kind`.

**Interpretation,** by `change_direction`:

| Case | Template |
|---|---|
| rise | "Acceptance rose. About {first}% of adults said homosexuality can be justified in {first_year}, and about {last}% in {last_year}: a rise of {change} points, or about {per_decade} a decade on average." |
| fall | The same, with "fell". No country falls in 0.2.2; the template exists so that a new version can't reach an unworded case |
| unclear | "We can't tell whether acceptance changed. The estimate is {change} points, but the 90% interval, {lo} to {hi}, includes no change." |
| Sequential programs, clear change | Adds: "Part of this {rise} rests on an assumption: see How sure (`#certainty`)." |
| Single program, any direction | Adds: "The {program} surveys themselves read about {surveyed_first}% and {surveyed_last}%: see How sure (`#certainty`)." |

The level words ("about a quarter", "two thirds") are optional and decided in 5.7. Caveats don't go here; this section says what the estimate is, and section 2 says how far to trust it.

**United States:** "Acceptance rose. About 25% of adults [20, 32] said homosexuality can be justified in 1982, and about 68% [61, 74] in 2017: a rise of 43 points [30, 52], or about 12 a decade on average. Part of this rise rests on an assumption: see How sure (`#certainty`)."

**Albania:** "We can't tell whether acceptance changed. About 6% of adults [3, 12] said homosexuality can be justified in 1998, and about 16% [9, 34] in 2018. The estimate of the change is +10 points, but its 90% interval, −0.1 to +29, includes no change."

#### Section 2. How sure (`#certainty`)

**Question:** "How sure are those numbers?"

**Gloss:** "A 90% credible interval means that, given the model and the surveys, the value is in that range with probability 90%. Some sources of error aren't in the band; those that apply to this country are listed below." Links: methods#intervals.

**Result:** a short list of the caveats that apply, each one sentence with its own link, in this order. Only those that apply are shown (5.7). Every page ends the list with the clustering item.

| Caveat | When shown | Source | Links |
|---|---|---|---|
| Few surveys | `surveys` ≤ 4, or the longest gap to the nearest survey is 5 years or more | `countries.surveys`; `trend.nearest_survey_years` | methods#trend |
| One program only | `program_level` is WVS or EVS | `countries.program_level` | methods#programs |
| Programs one after the other | `programs_overlap == sequential` | `countries.programs_overlap`; `surveys.program`, `year` (to name which came first) | methods#programs |
| Sharp turn | any `near_turn` year; each run named | `trend.near_turn`; `calibration` (the 71%) | methods#sharp-turns |
| Late dip | `late_dip == 1` | `countries.late_dip` | methods#sharp-turns |
| Latest survey by web or mail | `latest_selfadm == 1` | `countries.latest_selfadm` | methods#mode |
| A survey off the curve or with a known problem | a model flag, or a documented flag that affects the level | `survey_flags`: `flag`, `flag_kind` | methods#flags, #surveys (`#surveys`) |
| Clustering | always | none | methods#intervals |

What the reader needs from the program offset is here, in two caveats, without the term:
- One program only: "Only the EVS surveyed Austria. The two survey programs read differently, EVS surveys less accepting than WVS surveys of the same country and year, and the line is drawn midway between them, so its level rests partly on an assumption about that difference. The change is less affected. The dashed line is the level the EVS surveys read."
- One after the other: "The EVS surveyed the United States in 1982 and 1990, and the WVS from 1995 on. A change across that switch can't be told apart from the difference between the two programs, so part of the rise rests on an assumption about how they compare. The band and the change include that assumption's uncertainty."

**Interpretation:** one sentence that answers the question, chosen by case:

| Case | Template |
|---|---|
| Clear change, no caveat beyond clustering | "The {rise} is clear: even the low end of its interval is {lo} points." |
| Clear change, with caveats | "The {rise} is clear, but {the main caveat, in a clause}." The main caveat is the first in the order above |
| Unclear change | "The level is known roughly; whether it changed isn't. {The main caveat, in a clause}." |
| Wide band at the end | Adds, where the last year's interval is wider than 20 points: "The latest level is the least certain." |

**United States:** "The rise is clear: even the low end of its interval is 30 points. But part of it rests on an assumption about how the two survey programs compare, because the EVS surveyed the United States before 1995 and the WVS after. The latest survey was answered by mail, which may read slightly more accepting than interviews; the evidence says the effect is small. And all intervals here are somewhat too narrow, because the surveys' clustering isn't in the files."

**Albania:** "The level is known roughly, low throughout; whether it changed isn't. The WVS surveyed Albania in 1998 and 2002 and the EVS in 2008 and 2018, so a change across the switch can't be told apart from the difference between the programs. The latest level is the least certain: 9% to 34%."

#### Section 3. Surveys (`#surveys`)

**Question:** "Which surveys is this built on, and is anything known to be wrong with them?"

**Gloss:** "Each survey's weighted share accepting, among those who answered, with its 90% interval; notes come from the publishers' documentation, this project's checks, or the model finding a survey off the trend." Links: methods#surveys, methods#flags.

**Result:** the survey table as now, with these changes: the survey ID column goes (it stays in the CSV); "Mode" reads "interview" or "web or mail"; the notes stay in plain words. Sources: `surveys`: `year`, `program`, `mode_code`, `selfadm`, `respondents`, `accept_pct`, `accept_lo90`, `accept_hi90`, `dk_pct`, `used`, `not_used_reason`; `survey_flags`: `flag`, `flag_kind`.

**Interpretation:**

| Case | Template |
|---|---|
| No flags, all used | "All {n} surveys are used, and none has a known problem." |
| Documented flags only | "All {n} are used. {k} have notes from the documentation, none of which changes the level" or, for level flags (`battery_reads_low`, `reversed_coding`), "{survey} {reads low for a documented reason}" |
| Model flag | "The {program} {year} survey reads {more/less} accepting than the trend through the others. That doesn't make it wrong, but the curve leans toward it." |
| Surveys left out | "{k} surveys aren't used: {reason}." |

**United States:** "All 7 surveys are used. The 2017 survey was answered mostly by mail."

**Albania:** "All 4 surveys are used, and none has a known problem."

#### Section 4. Age (`#age`)

**Question:** "Are younger people more accepting than older people?"

**Gloss:** "From the latest survey alone: the share accepting in each age band, with 90% intervals, and the gap between 18–29-year-olds and people 70 and over." Links: methods#age.

**Result:** the dot-and-interval chart and its folded table as now, and the gap as a number. Sources: `countries`: `gap_young_old_*`, `gap_survey`, `gap_note`, `age_gradient_hi90` (its sign only); `age_latest`: all columns. The age gradient's value leaves the page (5.4); its sign gives the sentence about all surveys.

**Interpretation:**

| Case | Template |
|---|---|
| Clear gap | "Yes. In the {program} {year} survey, 18–29-year-olds were {gap} points more accepting than people 70 and over. Across all of the country's surveys, older people were less accepting." |
| Interval spans zero | "Not clearly, in the latest survey: the gap is {gap} points, with an interval from {lo} to {hi}. Across all of the country's surveys, older people were less accepting." |
| No gap (`gap_note`) | "The latest survey had too few people 70 and over to say. Across all of the country's surveys, older people were less accepting." |

Every case ends: "A gap by age can come from people growing older or from younger generations differing; one survey can't tell which. See Generations (`#generations`)."

**United States:** "Yes. In the WVS 2017 survey, 18–29-year-olds were 14 points [6, 22] more accepting than people 70 and over."

**Albania:** "Yes. In the EVS 2018 survey, 18–29-year-olds were 20 points [14, 25] more accepting than people 70 and over: 22% against 2%."

#### Section 5. Generations (`#generations`)

**Question:** "Did acceptance change because people changed their minds, or because younger generations replaced older ones?"

This section holds two things: the group's who-changed figures, revised below, and the slot for Task 16 (5.5). Allen decided on 2026-12-13 to keep the group's figures on country pages with the callout ([country_pages.md](country_pages.md), section 8); this outline keeps them.

**Gloss:** "We split the change in each group of countries into the part from generations replacing each other and the part from people changing their minds; the split depends on an assumption the data can't check, so it is shown over the whole range of that assumption." Links: methods#who-changed, pooled.html#{group}.

**Result:** the table as now, with the f column in words: "the age gap is all generation", "three quarters generation", "half", "one quarter", "all growing older". The group's column and the all-55 column, with intervals. Sources: `who_changed`: `scope`, `f`, `fit == production`, `interval == model`, `cohort_share_*`; `countries`: `region`, `who_changed_level`. The note about log-odds goes to methods#who-changed.

**Interpretation:** opens with the callout: "These figures are for {group}, not for {country}: the model can't split the change country by country." Then: "Depending on that assumption, between almost none and about {share at f=0}% of the change in {group} came from younger generations replacing older ones; the rest came from people changing their minds."

**United States:** "These figures are for the Americas, not for the United States. Depending on that assumption, between almost none and about 33% [29, 39] of the change there came from younger generations replacing older ones; the rest came from people changing their minds."

**Albania:** "These figures are for Post-communist Europe and the Caucasus, not for Albania. Depending on that assumption, between almost none and about 70% [58, 86] of the change there came from younger generations replacing older ones; the rest came from people changing their minds."

#### Section 6. Limits (`#limits`)

**Question:** "What doesn't this tell me?"

**Gloss:** "The estimates rest on one survey question, answered by people willing to answer it." Links: methods#measure, methods#limits.

**Result:** the largest share, over this country's surveys, who said "don't know" or didn't answer, with a pointer to that column of the Surveys table. Sources: `surveys`: `dk_pct`, `year`, `program`.

**Interpretation:** fixed text, then one sentence by case.
- Fixed: "It measures whether people say homosexuality can be justified. It doesn't measure safety, legal rights or how LGBTI people are treated, and calling something justifiable isn't the same as supporting rights. Where homosexuality is criminalized or dangerous, fear may lead people to give the expected answer or not to answer."
- Where some survey has `dk_pct` of 10 or more: "In the {program} {year} survey, {dk}% didn't answer. Where many don't answer, the share among those who did is less certain than its interval shows."
- Otherwise: "In every survey here, fewer than 10% didn't answer."
- Where Output 3 exists later: a line on laws, with its source.

**United States:** fixed text, then "In every survey here, fewer than 10% didn't answer (the most was 7.3%, in 1995)."

**Albania:** fixed text, then "In the WVS 1998 survey, 11.1% didn't answer. Where many don't answer, the share among those who did is less certain than its interval shows."

#### Section 7. Comparison with Our World in Data (`#owid`)

**Question:** "Why don't these numbers match Our World in Data's?"

**Gloss:** "OWID shows each wave's raw survey figure, counting 'don't know' in the denominator; ours leaves out people who didn't answer, smooths across surveys, and draws the line midway between the two survey programs." Links: data.html#owid.

**Result:** the Comparisons table, folded, with plain column names: "OWID's figure", "Surveys, among those who answered", "Our trend, at the surveys' program", "Our trend, as on this page". The Global Acceptance Index sentence follows the table. Sources: `owid_years`: `year`, `surveys`, `owid_complement_pct`, `raw_corrected_pct`, `trend_surveyed_pct`, `trend_pct_med`; `gai_comparison`: `gai_country`, `years_in_period`, `accept_period_mean_*`. The OWID credit stays in the table's note.

**Interpretation:** "In OWID's latest wave, {year}, its figure is {owid}% and ours is {trend}%." Then, by case: where `owid_complement_pct` − `raw_corrected_pct` exceeds 5 points in any wave, "Most of the difference in {year} is people who didn't answer, whom OWID counts as not rejecting"; otherwise, "The two differ by smoothing and by the line being midway between the programs; see Data (`data.html#owid`)." The difference only picks the sentence and isn't shown, so it needs no new transform.

**United States:** "In OWID's 2022 wave, its figure is 71.9% and ours is 68.0%. The two differ by smoothing and by the line being midway between the programs."

**Albania:** "In OWID's 1998 wave, its figure is 16.9% and ours is 6.0%. Most of that difference is people who didn't answer, whom OWID counts as not rejecting. By 2022 the two are close: 16.3% and 16.0%."

### 5.3 The reference pages

#### `methods.html`: How the estimates are made

| Anchor | What it explains |
|---|---|
| `#measure` | The item, the 1–10 scale, accepting as 5–10 among those who answered, weights. Why "don't know" is left out and what that does where many don't answer |
| `#countries` | Which 55 countries and why; they aren't a sample of the world. The duplicate rule for WVS and EVS surveys of the same country and year |
| `#trend` | The Bayesian model in plain words: a smooth curve by calendar year through each country's surveys, each survey allowed its own error, fitted country by country. What "change per decade" means. A technical paragraph: random walk of order 2 on the log-odds, survey shocks, priors |
| `#intervals` | 90% credible intervals: what they mean, that the band is for the smooth trend and single surveys scatter more, and what they leave out (clustering; sharp turns; the latest survey) |
| `#programs` | The program offset, now here alone: EVS surveys read less accepting than WVS ones; the line is midway; single-program countries and their dashed line; the five sequential countries; the pooled offsets by method (close overlaps −0.50, hierarchical −0.21, production −0.20, between-country spread 0.31); the formula to move a curve to one program's level, with its worked example. The per-country offsets are in each country's `offsets` rows, linked from here and from data.html |
| `#sharp-turns` | Sharp turns (the 71% coverage, from `calibration`) and late dips; the grey strip on the chart |
| `#mode` | Web and mail surveys: no adjustment, the within-survey evidence (+0.10 [−0.02, +0.22]), and the mode table now under "Offsets" |
| `#surveys` | The survey table's columns: raw weighted share, Wilson intervals on the effective sample size, the don't-know share, surveys not used and why |
| `#flags` | Survey flags: documented and model, what each kind means, which ones change a level, why a model flag doesn't make a survey wrong, and the ring on the chart |
| `#age` | The age gap (18–29 minus 70+, latest survey, Newcombe intervals, the 30-respondent floor) and the age gradient over all surveys, with its unit. Age against generation |
| `#who-changed` | The split into within-generation change and replacement; f in words and as a number; why it is by group and not by country; shares of the change in log-odds. The figures are on pooled.html |
| `#limits` | The limits and risks: one item, not safety or rights, fear and refusal, the 55 aren't the world, intervals too narrow |

Old anchors: `#what` on `#measure`, `#risks` on `#limits`, `#reading` on `#intervals`, `#offsets` on `#programs`, and pointers for `#drift`, `#download` and `#cite`.

#### `pooled.html`: Figures for groups and all 55

| Anchor | What it holds |
|---|---|
| `#who-changed` | The table by group and for all 55, model and clustered intervals, from `who_changed`; the "don't know" sensitivity table. Method at methods#who-changed |
| `#western-europe-and-oceania`, `#post-communist-europe-and-the-caucasus`, `#the-americas`, `#asia-and-africa` | Each group's countries (linked) and its column, so a country page links to its own group |
| `#drift` | The replacement-only change, as now, with the WPP credit |
| `#offsets` | The offsets common to the 55, program and mode, by method, from `offsets` with `scope == all_55` |
| `#periods` | Slot for Task 16's pooled results, if its plan puts them here (5.5) |

#### `data.html`: Data, comparisons and citation

| Anchor | What it holds |
|---|---|
| `#download` | Every table whole, the codebook, the per-country files and how they are named, LICENSE and NOTICE |
| `#keys` | The country identifiers: name, ISO3 code, OWID entity, the Global Acceptance Index's name, group. No values |
| `#owid` | How our figures relate to OWID's: wave-end years, the four steps (don't know, Sweden 1996, smoothing, program level) with their medians, `owid_ready` for OWID's grapher. Country tables stay on country pages |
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
| "What this measures" box, country pages | Header paragraph (two sentences) and Section 6; full text at methods#measure and methods#limits |
| "What this measures" box, index | A two-sentence version, linking to methods#limits |
| Trend summary sentence | Section 1, result and interpretation |
| Trend chart | Section 1 |
| Chart caption | Section 1, cut to a legend; the rest to methods#intervals and methods#programs |
| Chart's accessible text: the SVG title and description | Kept |
| Chart's accessible text: per-year hover list ("trend 26% accepting [22, 33]; 1 years to the nearest survey") | Kept as "1983: 26% accepting [22, 33]; 1 year from the nearest survey", grammar fixed. Same `data` elements |
| Chart's accessible text: per-survey hover | Kept; "self-administered" becomes "by web or mail" |
| Table after the trend chart | Section 1, folded, with the two change rows added |
| "Reading this curve": the program note | Section 2 (one program; one after the other) |
| "Reading this curve": sharp turns, late dip, web or mail, model flags, `notes` | Section 2, each one sentence with a link; the mode estimate's number to methods#mode |
| Change table | Section 1 (text and folded table) |
| Per-decade explanation | methods#trend |
| Age section, chart and table | Section 4 |
| Age gradient sentence with its log-odds value | Section 4 keeps the direction in words; the value goes to `countries.csv` and methods#age |
| Surveys table | Section 3, without the survey ID column (kept in the CSV) |
| Surveys table note | methods#surveys; one line left |
| Who changed section | Section 5, f in words; method to methods#who-changed; all groups to pooled.html#who-changed |
| Program offset section: explanation and formula | methods#programs |
| Program offset section: this country's offsets by method | The country's `offsets` CSV rows, linked from the footer and methods#programs. Dropped from the page |
| Program offset section: offsets for all 55 | methods#programs and pooled.html#offsets |
| Program offset hedges ("close to its prior", "rests partly on the assumed program offset") | Section 2, in plain words |
| Comparisons table | Section 7, columns renamed |
| Global Acceptance Index line | Section 7; method at data.html#gai |
| Download section | Footer line: "This country's data: trend, surveys, … (CSV)"; data.html#download |
| Cite and reuse footer | Kept on every page: licence, credit, both survey citations, IVS notice, version. Its methods sentence (the 55, clustering) moves to Section 2 and methods#intervals |
| methods.html `#what` | methods#measure, #countries, #trend |
| methods.html `#risks` | methods#limits |
| methods.html `#reading` | methods#programs, #intervals, #sharp-turns, #flags, #mode |
| methods.html `#who-changed` | Method at methods#who-changed; tables at pooled.html#who-changed |
| methods.html `#drift` | pooled.html#drift |
| methods.html `#offsets` | Program rows to methods#programs; mode rows to methods#mode; the table whole to pooled.html#offsets |
| methods.html `#download`, `#cite` | data.html#download, data.html#cite |
| Index "By name" and "By group" | Kept; each group heading links to its pooled.html anchor |

Nothing is dropped from the site as a whole. Dropped from country pages: the ISO3 code and OWID entity, the survey ID, the country's offsets by method, the age gradient's value, and the mode estimate's value. Each is in the CSV and on a reference page.

### 5.5 Slot for Task 16

Section 5, Generations (`#generations`), holds Task 16's per-country result, if its plan puts one on country pages. The question it would answer: "Has each generation become more accepting as it aged, and how much of the change came from new generations?" Its content, method gloss, result and interpretation come from [period_cohort.md](period_cohort.md), being written separately. Whether its result replaces the group's who-changed figures in that section or sits beside them is for that plan. `pooled.html#periods` is the slot for its pooled or group results. Until Task 16 is built, Section 5 holds the who-changed figures as in 5.2.

### 5.6 Checks

All in [../scripts/check_country_pages.py](../scripts/check_country_pages.py), extended; the existing checks stay.

| Check | How |
|---|---|
| Jargon | A list of terms that may not appear in a country page's visible text, including SVG titles, descriptions and table headers: "program offset", "program-neutral", "neutral level", "logit", "log-odds", "logistic", "RW2", "random walk", "prior", "posterior", "hierarchical", "per-country fit", "ISO3", "OWID entity", "flagged for its level", "self-administered", "Kish", "Wilson", "Newcombe", "cohort share", "f =", "σ", "h + u". Reference pages are exempt. A mutation test adds one term and expects failure |
| Four parts | Each country section has a heading that ends in "?", a gloss paragraph with at least one link to a reference-page anchor that exists, a result (figure, table or `data` element) and an interpretation paragraph, marked by classes, in that order |
| Numbers unchanged | The existing `data` check against the 0.2.2 tables, read afresh. Plus a one-off comparison of the old and new site: every source cell on the old site is either on the new site or in the list of numbers dropped in 5.4. The plan adds no transform |
| Byte-reproducible | The existing rebuild check |
| Links and anchors | The existing check, extended to the new pages and the old `methods.html` anchors |
| Terms and credits | The existing checks, with the required text updated: the header paragraph on every country page; the footer on every page; the OWID credit with each OWID table; the WPP credit on pooled.html and data.html#cite |
| No ranking | The existing check, applied to the new pages; pooled.html and data.html#keys list countries alphabetically within groups |
| Reader test | Section 2's: an agent with no project context, told it has basic statistics vocabulary, answers the four questions from the United States, Albania, Austria (one program) and Georgia (unclear change, a model flag, a sharp turn). Its answers are graded against the tables. Then Allen, or someone he chooses |

### 5.7 Open choices

Mine to recommend; the cold review can challenge them.

| # | Choice | Options | Recommendation |
|---|---|---|---|
| 1 | How many methods pages | (a) one `methods.html` with everything; (b) one page per method; (c) three pages: methods, pooled figures, data | (c). It separates methods from results, as section 3 asks, keeps the general reader's page free of download and citation detail, and gives OWID and the Williams Institute one page. (b) scatters a short text over many files |
| 2 | Regional pages | (a) none, with group anchors on pooled.html; (b) a page per group | (a), until Task 16 has group results that need one |
| 3 | The caveat list in Section 2 | (a) only those that apply; (b) every caveat, with "applies" or "doesn't apply" | (a). It is shorter, and the list's absence says enough. The clustering item, on every page, keeps it from ever being empty |
| 4 | Level words ("about a quarter") in Section 1 | (a) add them; (b) numbers only | (b). Words for fractions add a rounding rule the check can't read, and the numbers are clear |
| 5 | Keep the Comparisons table on country pages | (a) Section 7, folded; (b) data.html only | (a). The question is one a journalist asks when OWID's chart differs, and it is per country |
| 6 | The age gradient's value | (a) drop from the page, keep the direction; (b) keep the value as an odds ratio per decade | (a). An odds ratio needs a new transform and a unit the reader doesn't need to answer "are younger people more accepting?" |
| 7 | Old `methods.html` anchors | (a) keep them resolving; (b) drop | (a), because the site is live |
| 8 | The "don't know" threshold in Section 6 | 10%, 15% or 20% | 10%. It flags 18 countries in 0.2.2, and the sentence is mild |

### 5.8 Calls for Allen

1. Publishing the revision before Task 16 is built, with Section 5 holding the who-changed figures. Recommendation: yes, once the reader tests pass, since Task 16 waits on fits.
2. Who reads the pages for the second reader test (section 2 leaves it to him).

## Decisions needed from Allen

Audience and structure decided 2026-12-14 (sections 1 and 3). Two calls from the plan of changes ([5.8](#58-calls-for-allen)):

1. Publish the revision before Task 16 is built, with the Generations section holding the group's who-changed figures? Recommendation: yes, once the reader tests pass.
2. Who reads the pages for the second reader test?
