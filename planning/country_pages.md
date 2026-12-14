# Country pages: one page per country, generated from the estimates

Task 96. Written 2026-12-13 by teal, after Allen's direction the same day: the posts are on hold, and the focus is results and the country site. A cold review's findings are triaged in section 7, and the body below is revised to match. The site was built on 2026-12-14 (section 9). The mock-ups the review read (`review/country_pages_mock/`, from `scripts/mock_country_pages.py`) were removed once the build superseded them; they are in the history at commit a927116.

**Order of work.** PublicDataToolkit's [acceptance_report.md](../../PublicDataToolkit/planning/acceptance_report.md) puts the country pages fifth, "once the outputs exist", after the measurement record (Output 2), the laws timing (Output 3) and A124_09. Allen's direction of 2026-12-13 brings them forward, built on the estimates alone. Recording that reordering in acceptance_report.md is for main. The pages leave room for Outputs 2 and 3 (section 6).

## 1. Who the page is for and what it answers

The pages are measurement for others to take in, not a competing report. They carry no ranks, no tiers and no "fastest" lists, and nothing on a page compares the country with another one by name.

| Reader | What they come for | What the page gives them |
|---|---|---|
| Our World in Data | A modelled series to set beside its raw WVS/EVS chart, and why the two differ | The trend by calendar year with its band; ISO3 and OWID entity name; the step from OWID's figure to ours for each wave, with the don't-know share; CC BY 4.0 |
| The Williams Institute (Global Acceptance Index) | Per-country corrections and survey-level detail it doesn't have; data after 2020 | The survey list with documented and model flags; the program offset with a formula to use it; our 2017–2020 average at the index's country key |
| A journalist or researcher looking up one country | Has acceptance changed here, how sure are we, and is there a generation gap? | A plain summary sentence, the chart, the age gap, the caveats that apply to this country |

The questions a page answers, in order:
1. What share of adults say homosexuality can be justified, and how has that changed since the first survey?
2. How certain is that, and where is it less certain than the band shows?
3. Are the young more accepting than the old in the latest survey?
4. Which surveys is it built on, and what is known to be wrong or odd about any of them?
5. How much of the change is generations replacing each other? For now, only for the country's group of countries.
6. How does it compare with OWID's figure, and how do I cite it?

**Risks.** These are from acceptance_report.md's "Risks" and the estimates README's "Limits and risks". Each has a fixed place on every page, so no page can be read without it.

| Risk | Where it is handled |
|---|---|
| One item, not a safety assessment; "justifiable" isn't support for rights | The "What this measures" box at the top of every page and the index, above the chart |
| Fear and refusal in repressive countries | The same box, on every page. The Comparisons table shows, for each wave, the share who said "don't know" or didn't answer, worked out from OWID's and our raw figures, so the reader sees where non-response is high. No list of "dangerous" countries made by us (judgment call 4) |
| The 55 aren't a global sample | The index's opening paragraph and every page's footer. No page shows a world figure; the 55-country mean is labelled "all 55" with equal weight |
| Assumptions behind who changed | Shown at five values of f, never at one alone; f stated to be common to all countries; the DK sensitivity beside it |
| Reading the band as exact | The caption says the band is for the smooth trend and single surveys scatter more. The sharp-turn strip, the late-dip note, the note on model-flagged surveys pulling nearby years, the program-switch note, and the footer on clustering |

## 2. The contents of a page

Section by section, as in the mock-ups. Every value comes from a table in `estimates/tables/`; the column names are in [../estimates/codebook.yaml](../estimates/codebook.yaml).

| Section | What it shows | Table and columns |
|---|---|---|
| Header | Country, span, estimates version, ISO3 and OWID entity, breadcrumb to its group on the index | `countries`: `country`, `iso3`, `owid_entity`, `first_year`, `last_year`; `VERSION` |
| What this measures | Fixed text: the item, the 5–10 definition, the risks above | none (template text) |
| Trend: summary | One generated sentence: surveys used, first and last year's level with intervals (and at the program's own level for single-program countries), the change in points and per decade, or "unclear"; hedged where the programs never overlap | `trend`: `accept_*`, `accept_surveyed_med` at the first and last years; `countries`: `surveys`, `surveys_wvs`, `surveys_evs`, `program_level`, `change_direction`, `change_pts_*`, `change_per_decade_med` |
| Trend: chart | Program-neutral median and 90% band; for single-program countries a dashed line at the program's own level; a strip over each run of `near_turn` years; survey markers below the axis, by program (color and shape), hollow if self-administered, a cross if left out, ringed if flagged for its level; per-year hover | `trend`: `accept_*`, `accept_surveyed_med`, `near_turn`, `nearest_survey_years`; the survey list (see "Gaps"); `survey_flags`: `flag` |
| Trend: table | The trend at the survey years and the ends, folded; the own-program column only for single-program countries | `trend` |
| Reading this curve | The caveats that apply, each from data: single program; programs that never overlap; each sharp-turn run, worded for runs that cover most of the span; late dip; self-administered latest survey, with the mode offset; each model-flagged survey; excluded surveys | `countries`: `program_level`, `notes`, `late_dip`, `latest_selfadm`; `trend`: `near_turn`; the survey list; `survey_flags`: `flag_kind`, `eps_hier_med`; `offsets`: `mode_selfadm` |
| Change | Total change and change per decade with intervals; for single-program countries, also at their program's level | `countries`: `change_pts_*`, `change_per_decade_*`, `change_per_decade_surveyed_*` |
| Age in the latest survey | The gap, 18–29 minus 70+, with its interval, "no clear gap" where the interval spans zero, or why it isn't given; a dot-and-interval chart by band with a table; the age gradient over all surveys, in words | `countries`: `gap_young_old_*`, `gap_survey`, `gap_note`, `age_gradient_*`; `age_latest`: all columns |
| Surveys | Every survey: year, program, ID, self-administered or not flagged, used, and each flag in plain words | the survey list; `survey_flags`: `flag`, `flag_kind`, `eps_hier_med` (wording); `description` and `source` stay in the CSV |
| Who changed | At the level `who_changed_level` says. In 0.1 that is the group, so the page says plainly that the figures are not the country's, then gives the group's cohort share and the 55-country mean at five f, both with model intervals | `countries`: `who_changed_level`; `who_changed`: `scope`, `f`, `interval == model`, `n_countries`, `cohort_share_*`, `share_published` |
| Program offset | How to move the curve to one program's level, as a formula with a worked example; the country's EVS − WVS offset by method, marking the one the trend uses; the common offset and its spread between countries | `offsets`: `offset` in `program_evs_minus_wvs`, `program_sigma_h`; `scope` = the country or `all_55` |
| Comparisons | Each OWID wave cell: OWID's complement, the don't-know share, our raw share among those who answered, our trend at the surveys' program, our program-neutral trend; the 2017–2020 average at the Global Acceptance Index's country key, with no index values | `owid_years`: `year`, `surveys`, `owid_reject_pct`, `owid_complement_pct`, `raw_published_pct`, `raw_corrected_pct`, `trend_surveyed_pct`, `trend_pct_med`; `gai_comparison` |
| Download | The country's rows of each per-country table as CSV; the pooled tables on the methods page | all tables, filtered by `iso3` |
| Cite and reuse | See section 5 | `VERSION`, `LICENSE`, `NOTICE` |

**Who changed, later per country.** The section is driven by `countries.who_changed_level`. If purple's work gives country rows a pass and the column reads `country`, the same template picks the row with `scope == iso3` and drops the callout; the group's rows stay as the comparison column. Nothing else on the page changes.

**Why the group's who-changed is on the page but the drift isn't.** Both are pooled figures under a country's heading. The who-changed split is a description of past change, and the group is the finest level the support checks pass; the callout says in its first sentence that the figures are not the country's. The drift is a counterfactual about the future, published only for 52 countries pooled, and under a country's name it reads as that country's forecast. So drift goes on the methods page (judgment call 2), and the group's who-changed stays, with the callout (judgment call 6).

**Late dips and sharp turns** are shown in the Slovakia mock-up: two sharp-turn runs, worded as covering most of its span, and the late-dip note.

### Gaps in estimates/ that the pages need

Reported to the coordinator. The mock generator has a commented workaround for each, to delete when the estimates change.

| Need | What estimates/ has | Workaround in the mock | What would fix it |
|---|---|---|---|
| The survey list (year, program, ID, mode, used) | No surveys table. `trend.surveys_in_year` gives counts; `survey_flags` lists only flagged surveys | Rebuilt from `owid_years.surveys` and `fieldwork_years`, minus `used == 0` in `survey_flags`. Checked against `trend.surveys_in_year` by year and against `surveys_wvs` and `surveys_evs`; both agree for all 55 | A `surveys.csv`: one row per survey, with program, year, used, mode, respondents, the raw weighted share with its interval, and the DK share |
| The country's group | `who_changed` has regional rows, but `countries` has no region column | Copies the `region4()` rule from `ivs/drift.py`, reading `planning/coverage_countries.csv`; checked against `who_changed.n_countries` | A `region` column in `countries.csv` |
| Survey values, to plot as points | None per survey. `owid_years` has one survey in 253 of 288 cells | Not plotted (section 7, finding 7) | The raw share in `surveys.csv` |
| Programs that never overlap | Only Albania has a note | Computed from the survey list: both programs, years that don't interleave, no pair within a year. Gives Albania, Bosnia and Herzegovina, Canada, North Macedonia and the United States | A structured column in `countries.csv`, and the offset treatment in the next row |
| Their program offset | The per-country fit uses the prior SD 0.15 for these five; single-program countries get SD 0.34, because σ_h ≈ 0.31 | The page hedges the change and labels the offset "close to its prior" | For the estimates' owner: whether to treat these five like single-program countries (estimates_v01 finding 9). Albania's offset is −0.30 [−0.55, −0.06] in its own fit but +0.06 [−0.40, +0.73] in the hierarchical fit |
| Numbers in the README but in no table | The 71% band coverage near a sharp turn; the DK sensitivity, 51% to 44% | Constants in the script, keyed to the estimates version, so a new version stops until they are checked | A machine-readable file of the README's headline numbers, or columns |

Two smaller points for the estimates' owner. `review/countries/` (scripts/make_review_figures.py) rings Hungary EVS 1991 and Bulgaria WVS 1997 and 2006 as flagged, but `survey_flags.csv` has no rows for them. And the README says `accept_surveyed_*` "goes through the country's own surveys", which is true only for single-program countries; for the rest it equals the neutral level.

## 3. Where the site lives and how it is built

Generation is one script, rerunnable from `estimates/` alone: a new estimates version rebuilds every page with no other input.

| Option | For | Against |
|---|---|---|
| A. A section of the jb/ book | One site, one theme, MyST's search and cross-references; built by the existing `make` | The book is a blog. 56 pages would swamp its table of contents. MyST embeds an SVG as an image, so the hover tooltips are lost unless every chart becomes a widget. Each estimates release would need a book rebuild. And deploying the book publishes post 1, which is on hold |
| B. A separate MyST site | MyST's theme, search and citations; kept apart from the posts | A second Node toolchain and config to maintain. The same loss of SVG hover. The script would write Markdown for MyST to turn into HTML, two steps where one does |
| C. Static HTML generated from estimates/ | One Python script, no new dependencies (pandas only). Inline SVG keeps hover and dark mode. Same axes and layout on every page by construction. Fast to rebuild. Works from any static host | We write and own the template and CSS. No search, though 55 countries on one index page don't need it |

**Recommendation: C.** It is the mock-up's approach, made into the site.
- **Script:** `scripts/build_country_pages.py`, grown from the mock. It reads `estimates/tables/*.csv`, `VERSION`, `LICENSE` and `NOTICE`, and nothing else once estimates/ has the survey list and the region. It writes `site/`: an index, a methods page, one page per country (named by ISO3, e.g. `GBR.html`, with the display name in the title), `LICENSE`, `NOTICE`, and a `csv/` folder with each country's rows (not `data/`, which the repo's .gitignore and its no-microdata rule reserve).
- **Axes:** the year range comes from `trend.csv`, the same on every page; a new survey widens it everywhere.
- **Checks in the script:** every country in `countries.csv` gets a page and every page renders; the survey list agrees with `trend.csv` and `countries.csv`; the group membership agrees with `who_changed.n_countries`; the age table's survey is `gap_survey`; the README constants match the version; every page carries the box and the footer. Small cells can't reach a page, because estimates/ suppresses them, but the script asserts that no `age_latest` row has fewer than 30 respondents.
- **Committed:** the script and its template. `site/` is generated and gitignored (to be added to .gitignore with the script).
- **Served:** separately from the book, for now. The book's `make deploy` force-pushes `jb/_build/html` to gh-pages, and the book contains post 1, which is on hold; the repo also has no remote yet. Where the site is hosted (a gh-pages branch of its own repo, or a folder copied into the book's build once post 1 is released) is judgment call 5.
- **Per release:** rebuild estimates, run the script, deploy, and send the citation to the EVS and WVS (section 5). The footer carries the estimates version, and the methods page notes what changed (from `CHANGELOG.md`).

## 4. The index page

Countries are found by name and by group, never in an order of their values.

- **By name:** an A–Z jump bar and the 55 names, alphabetical.
- **By group:** the four groups the group-level who-changed figures use, each a table of country, years, number of surveys and programs. No value column: a column of levels or changes invites sorting, which is a ranking.
- **No map in version 1.** A choropleth of acceptance is a ranking drawn in color, and it would cover 55 countries, leaving most of the world blank in a way that reads as "no acceptance" rather than "not surveyed often enough". A locator map, with the 55 in one color and no values, would help some readers, but the list already does the job (judgment call 3).
- **No small multiples** of all 55 trends on the index: side by side, they become a ranking by eye.

The built index is `site/index.html`.

## 5. Citations and terms on every page

From CLAUDE.md ("every published result cites both files"), the IVS Conditions of Use and [../estimates/NOTICE](../estimates/NOTICE). Every page, including the index and the methods page, ends with a "Cite and reuse" footer:
- the licence, CC BY 4.0, with links to the LICENSE and NOTICE files and the credit line from the estimates README, carrying the version;
- the three citations: the estimates, the EVS Trend File (ZA7503 v3.0.0, doi:10.4232/1.14021) and the WVS Trend File (v4.0.0, doi:10.14281/18241.27, the file released as v4.1);
- the IVS notice: the survey data aren't here, may not be redistributed, and are under the IVS Conditions of Use;
- a link to the methods page.

Credits that apply only to some sections sit with them:
- OWID's values in the Comparisons table: "Our World in Data, CC BY 4.0", in the table's note.
- WPP 2024 (CC BY 3.0 IGO) on the methods page, where the drift appears. If drift ever goes on country pages, the credit goes with it.
- The Global Acceptance Index line says that none of its values are copied.

**The publishers' copy.** The IVS Conditions ask for a citation or copy of each publication to go to the EVS and WVS. The site is a publication. When it is first deployed, and at each new estimates version, a citation goes to both. That is a step in the release list, not something the script does.

## 6. What is left out, and the judgment calls

**Left out of version 1:**
- Ranks, tiers, "fastest" lists, and any sentence that compares the country with another by name.
- Per-country who-changed and drift, until the support checks pass for them (estimates_v01 §10).
- A map with values, and small multiples on the index.
- Levels beyond the country's span: the curve starts at its first survey and ends at its last.
- Survey values as points on the chart, until estimates/ has a surveys table.
- Laws and their timing (Output 3), and item wording per survey (Output 2). Each will be a section on the page.
- A124_09, the second item, until it goes through the estimates.
- The 61 surveyed countries outside the 55.
- Any per-country "repressive" or "dangerous" label (judgment call 4).

**Judgment calls for Allen.** Each has a recommendation.

| # | Question | Options | Recommendation |
|---|---|---|---|
| 1 | Which level does the chart draw for the 23 single-program countries? | (a) Program-neutral as the main line, with a dashed line at the program's own level; (b) the program's own level only, as post 1 draws it; (c) neutral only | (a), with both levels in the summary sentence. Neutral is the estimates' primary series and is comparable across countries; the dashed line is what matches the survey figures |
| 2 | Does the pooled drift go on country pages? | (a) On the methods page only; (b) on every page, labelled as a 52-country mean | (a). On a page headed by one country, a pooled counterfactual reads as that country's forecast |
| 3 | A map on the index? | (a) None; (b) a locator map without values; (c) a choropleth | (a) for version 1. (b) is harmless if readers ask for it. (c) is a ranking in color |
| 4 | Name the countries where homosexuality is criminalized, beside the fear-and-refusal caveat? | (a) The generic caveat on every page; (b) a per-country note from a legal database; (c) (a) plus the don't-know share per wave, from the data | (c) now. (b) waits for Output 3, which needs ILGA World's or the Williams index's terms recorded, and takes the legal status from them, not from us |
| 5 | Where is the site served, and when? | (a) Its own location (a separate repo's gh-pages, or another host), published once Allen approves the pages; (b) inside the book's deploy, once post 1 is released | (a). It keeps the site's releases tied to the estimates, not to the posts, and doesn't publish the on-hold post. It needs a remote, which the repo doesn't have |
| 6 | Show the group's who-changed on country pages while per-country rows fail their checks? | (a) Yes, with the callout that the figures are not the country's; (b) no, methods page only, like the drift | (a). It is the finest level the checks support, and it is past change, not a forecast. If Allen reads it as the same risk as the drift, (b) is a one-line change |

## 7. Cold review and triage (2026-12-13)

A cold review (agent, no prior context) read this plan, the first three mock-ups, the generator, estimates/, acceptance_report.md and CLAUDE.md, and rendered the pages in light and dark. It spot-checked the numbers on all three pages against the tables and found them correct: levels, intervals, change, gap and its survey, gradients, who-changed rows, offsets, OWID cells, GAI rows and flags. It found nothing that ranks or invites ranking, and the terms and citations complete. It made 21 findings. All are accepted, except as noted, and the body above and the mock-ups are revised.

| # | Sev. | Finding | Decision and revision |
|---|---|---|---|
| 1 | High | Albania's rise rests on a prior-dominated offset (SD 0.15), shown without a hedge; the page calls the same offset both "the prior" and "per-country fit, used" | Accepted. The summary and Change hedge it, and the offset row says "close to its prior". Treating these countries like single-program ones is for the estimates' owner: reported (section 2, gaps) |
| 2 | High | Four more countries' programs never overlap (Bosnia and Herzegovina, North Macedonia, Canada, United States); only Albania's note triggers the caveat | Accepted. The generator computes it from the survey list (five countries; Switzerland's 2007/2008 pair is close enough to identify the offset). A structured column requested |
| 3 | High | Deploying through the book publishes the on-hold post 1; the repo has no remote | Accepted. The site is served separately; hosting is judgment call 5 |
| 4 | Medium | The sharp-turn note merges runs into one span, and reads oddly where runs cover most of the span; no mock exercises the strip or the late dip | Accepted. Each run is listed; runs over three quarters of the span get their own wording. Slovakia added as a fourth mock (two runs and a late dip) |
| 5 | Medium | Numbers hard-coded in the template (mode 0.1, 71%, DK 51→44, axis years, region rule) break "from estimates/ alone" | Accepted in part. The mode offset now comes from `offsets.csv` and the axis years from `trend.csv`; the region is checked against `who_changed.n_countries`. The 71% and the DK figures are in no table, so they are constants keyed to the version, and a machine-readable source is requested |
| 6 | Medium | The band's meaning isn't stated; single surveys fall outside it | Accepted. The caption says it is the interval for the smooth trend and that single surveys scatter more |
| 7 | Medium | Survey values could be plotted now from the 253 single-survey OWID cells | Not accepted for version 1. Points for some surveys and not others, at the program level against a neutral curve, would invite reading misfit where there is none. Wait for `surveys.csv` (requested). The plan's wording on what exists is corrected |
| 8 | Medium | The Comparisons table merges smoothing and the program offset; a DK share can be computed | Accepted. Added `trend_surveyed_pct`, and the don't-know share, 1 − OWID's share answering 1–4 / (100 − our raw share), labelled approximate. It also serves the fear-and-refusal risk (judgment call 4) |
| 9 | Medium | The own-program column is identical to the neutral one for both-program countries | Accepted. Shown only for single-program countries. The README's wording reported |
| 10 | Medium | Regional who-changed under a country's heading has the drift's risk; mixed interval types; missing statements (f common, log-odds, five f, DK from an earlier fit) | Accepted. Both columns use model intervals; the callout says the figures are not the country's; the statements are added. Whether to keep it on the page is judgment call 6 |
| 11 | Medium | Offset instructions unusable; σ_h not shown | Accepted. A formula with a worked example, and the between-country spread |
| 12 | Medium | Internal jargon and repo references in flag text | Accepted. Plain wording per flag type; the full description and source stay in the CSV, linked |
| 13 | Medium | "Interviewer" overclaims for unflagged surveys | Accepted. "Not flagged" |
| 14 | Medium | Dark mode leaves the page white outside the column; band too faint | Accepted. The root is themed and the band's opacity is higher in dark mode |
| 15 | Medium | The plan cites step 5 without saying it is being done early | Accepted. Noted at the top; recording it in acceptance_report.md is for main |
| 16 | Low | Rug overlaps tick labels; grey legend glyphs; hollow means two things; same-year pairs overlap; dashed line not in the caption; Sweden's corrected coding ringed | Accepted. Rug below the labels; legend uses the real glyphs; a cross for left-out surveys; same-year pairs side by side; caption names the dashed line; only level flags that remain (model, battery) are ringed |
| 17 | Low | Whiskers hidden by dots; age chart lacks a description | Accepted. Smaller dots, whiskers on top with caps; title and description added. Tables stay folded, with hover as an extra |
| 18 | Low | "Surveyed N times" counts used surveys; summary change doesn't match the Change table; mixed minus signs; "somewhat too narrow"; the 71% isn't "there" | Accepted. "Use N surveys"; the summary gives the change from `change_pts`; one minus sign throughout; "too narrow by the design effect"; the 71% is attributed to the synthetic test |
| 19 | Low | Download lists four tables; placeholder links; `data/` folder name | Accepted. All per-country tables; LICENSE, NOTICE and methods links; `csv/` |
| 20 | Low | The age section hard-codes "70+" and ignores `gap_survey` | Accepted. It asserts the age table's survey is `gap_survey` and names the missing band from the data |
| 21 | Low | The survey-list check compares only counts by year | Accepted. Also checks WVS and EVS counts per country; per-survey checks wait for `surveys.csv` |

The review's view of the judgment calls: it agreed with 1, 2, 3 and 5, and suggested the don't-know share for 4 and applying 2's reasoning to the group's who-changed. Call 4 now recommends the don't-know share, and the who-changed question is call 6.

## 8. Decisions (2026-12-13)

| Question | Decision | By |
|---|---|---|
| Per-country who-changed on the pages | Regional figures for now, with the callout. The multi-seed check ([cohort_bend.md](cohort_bend.md), option B) is not run | Allen |
| Judgment calls 1–4 and 6 in section 6 | As recommended there | Coordinator, with Allen's silence on them |
| Hosting | A public GitHub remote for this repo; how the site is served from it is still open | Allen |
| Next | Green fixes the estimates gaps the mock-ups found (version 0.1.1), then the site is built from them | Allen |

## 9. Built (2026-12-14)

Built by teal from estimates 0.2.0, after Allen approved the build on 2026-12-14. Nothing is pushed or deployed. The commit is the one that adds this section.

- **Build:** [../scripts/build_country_pages.py](../scripts/build_country_pages.py) reads `estimates/` alone (VERSION, LICENSE, NOTICE, codebook.yaml, tables/) and writes `site/`, which is gitignored. The site has 55 country pages named by ISO3 (`GBR.html`), `index.html`, `methods.html`, the estimates' LICENSE, NOTICE and codebook, and `csv/`: every table whole, and each country's rows of the per-country tables, copied from the source text.
- **Check:** [../scripts/check_country_pages.py](../scripts/check_country_pages.py) passes. Each number from a table is written as a `<data>` element naming its source cell, and the check compares all of them (9,638 in 0.2.0) with the tables, read afresh. It also checks:
  - that country pages cite only their own rows, their group's or pooled ones;
  - that there are no stray decimals or percents outside those elements, and that each chart's line is the table's trend;
  - that there are no ranking words, and the index lists countries alphabetically within the fixed group order, with no values;
  - that all 55 countries are present and linked twice from the index;
  - that the box, licence, both citations, IVS notice and version are on every page, with the OWID and WPP credits where they apply;
  - that every internal link and anchor resolves;
  - that a rebuild is byte-identical.

  A mutation test (a changed number, a dropped credit, an edited index) made it fail as expected.
- **Mock-ups:** deleted. The build supersedes them, and the mock script no longer ran against 0.2.0.

**What differs from the plan:**

| Plan | Built | Why |
|---|---|---|
| No survey points on the chart until estimates/ has a surveys table | Each used survey's raw share is plotted with its Wilson interval, at its own program's level, ringed if flagged for its level | `surveys.csv` now exists, so the condition in section 6 is met. The caption and the "Reading this curve" note say that EVS points sit below the midway line and WVS points above it |
| Don't-know share worked out from OWID's figures | `surveys.dk_pct`, per survey, in the Surveys table | Now published directly |
| Workarounds for the survey list, the region and the README constants | None: `surveys.csv`, `countries.region`, `countries.programs_overlap` and `calibration.csv` | Estimates 0.1.1 and 0.2.0 |
| The program-switch caveat computed by the generator | Driven by `programs_overlap == sequential` | The column now exists |
| The program-switch summary hedge | Only where `change_direction` is rise or fall; where it is unclear (Albania, Bosnia and Herzegovina in 0.2.0) the sentence says so with the interval | The direction comes from the table |
| The 55-country DK sensitivity as a fixed sentence | On the methods page, as a table at every f from the `survey_year` and `survey_year_dk` rows | `who_changed.fit` now labels them |
| The `notes` text shown as is | Shown, except for the sequential countries, whose caveat is generated | Albania's note still says "its rise", which 0.2.0 made wrong (reported to the coordinator) |
| Download folder `csv/` with per-country rows | As planned, plus every table whole on the methods page | So that the site's links resolve without the repo |

**For the estimates' owner:**
- Albania's `notes` says "its rise coincides with the switch of program", but its `change_direction` is `unclear` in 0.2.0.
- The codebook's `programs_overlap` definition says the sequential countries' offset rests on "the per-country fit's N(0.35, 0.15)"; since 0.2.0 they use N(0.35, 0.34).

**Still open:** where the site is served (Allen). Each deploy, and each new estimates version, sends a citation to the EVS and WVS (section 5).
