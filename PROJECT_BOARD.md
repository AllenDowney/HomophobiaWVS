# HomophobiaWVS Project Board

Numbered tasks; add new ones at the end. The PublicDataToolkit logs for [Task 95](../PublicDataToolkit/planning/tasks/task-95.md) and [Task 96](../PublicDataToolkit/planning/tasks/task-96.md) have the details, kept by main. The handoff brief is [planning/handoff.md](planning/handoff.md).

**EVS data:** EVS data is processed locally by our own code, as GESIS's Data Usage Terms allow.

### Task 1 — Set up

`DONE (2026-12-09)`. Environment pinned to PublicDataToolkit v0.6.1.

### Task 2 — Reproduce Our World in Data's indicator

`DONE (2026-12-09)`. OWID's "share who think homosexuality is never or rarely justified", computed exactly as its code computes it, then one choice varied at a time (plan, Step 3). Spec, reviewed: [planning/owid_reproduction.md](planning/owid_reproduction.md) (owid/etl 59cc3b8).

The first run matched 411 of 412 cells to within 0.001. The other cell, Sweden 1998, is OWID's value with the scale reversed: the 2026 re-issue of the WVS file has Sweden 1996's F118 reverse-coded (issue 1). With Sweden 1996 corrected (pdt-wvs 9b1d150; workaround in ivs/build.py), all 412 match. Variations: [planning/outcome_variants.md](planning/outcome_variants.md); ordinal view: [planning/ordinal_view.md](planning/ordinal_view.md).

### Task 3 — Coverage

`DONE (2026-12-09)`. [planning/coverage.md](planning/coverage.md): 449 surveys ask F118, in 116 countries. 55 countries pass the reviewed rule ([planning/country_rule.md](planning/country_rule.md)), 33 of them European. Duplicate rule: [planning/duplicate_rule.md](planning/duplicate_rule.md).

### Task 4 — Exploratory analysis and descriptive accounting

`DONE (2026-12-09)`. Plan Steps 4 and 5 for the 55 countries. Outcome, reviewed: [planning/outcome_choice.md](planning/outcome_choice.md). Findings, reviewed and revised: [planning/exploratory_findings.md](planning/exploratory_findings.md). Change within cohorts is 56% of the total (61% in pairs without a change of mode or design); replacement is 44%. Chosen stories: the United States, Spain, Japan, Poland, Russia and Peru.

### Task 5 — Phase 2 modeling plan

`DONE (2026-12-09)`. [planning/model_plan.md](planning/model_plan.md), reviewed. Allen approved it on 2026-12-09: the sweep over the aging fraction f is the headline, and equal-country pooling is primary.

### Task 6 — Phase 2 fits, synthetic checks and the headline framing

`DONE (2026-12-12)`. The fits ran on Unity. Synthetic checks S1–S10 are in model_plan.md §10; S5 fails and S3 overshoots. All results, with the fits behind them: [planning/model_results.md](planning/model_results.md). Allen's decisions:

| Decision | Date | Where |
|---|---|---|
| The binary model is the headline; the ordinal models only corroborate | 2026-12-11 | model_results.md |
| τ_dev ~ HalfNormal(0.25) | 2026-12-11 | model_results.md |
| Headline "about half" from generations at f ≈ 0, with Beta(1, 4) as the sensitivity and the sweep always shown | 2026-12-12 | model_plan.md §11.4, §11.8 |
| The dated cells are production (`APC_real_t4000_ss0_dated`) | 2026-12-12 | model_plan.md §11.6, §11.8 |

### Task 7 — Post 1: trends by country and the age gap

`SUPERSEDED (Allen, 2026-12-16)` by one summary post (Task 17, [planning/summary_post_brief.md](planning/summary_post_brief.md)); its files stay as source material. Earlier: `ON HOLD (Allen, 2026-12-13)`. Brief: [planning/post1_brief.md](planning/post1_brief.md). Draft: [jb/acceptance_wvs.md](jb/acceptance_wvs.md). It's built on per-country time fits, and all 55 pass. Done except Allen's revision of the intro; the draft-notes box at the top of the post lists what's open. Decisions: two posts; Albania stays in, with a note; the late dips get a note around a four-country figure; self-administered surveys get a note (Task 8).

### Task 8 — Review figures and self-administered surveys

`DONE (2026-12-13)`. One page per country for researcher review, kept out of the book: [review/countries/](review/countries/), built from a hierarchical time fit. Mode: [planning/mode_note.md](planning/mode_note.md). Allen chose option (c) on 2026-12-13: keep the curves, and add a note to post 1.

### Task 9 — Post 2: generations and everyone changing

`SUPERSEDED (Allen, 2026-12-16)` by one summary post (Task 17, [planning/summary_post_brief.md](planning/summary_post_brief.md)); its files stay as source material. Earlier: `ON HOLD (Allen, 2026-12-13)`. The brief is written and cold-reviewed: [planning/post2_brief.md](planning/post2_brief.md). It waits for Allen's approval before drafting.

### Task 10 — Estimates dataset v0.1 (PDT Task 96, Output 1)

`BUILT (2026-12-13)`, local, in [estimates/](estimates/); all checks pass. Support checks (section 10): who-changed by region and the 55-country average, not by country; drift as the average only, with two variants side by side. Plan: [planning/estimates_v01.md](planning/estimates_v01.md), reviewed cold; all 16 findings were accepted (section 9). Terms (2026-12-13): aggregates may be published; CC BY 4.0, with the IVS notice; no cell below about 30 respondents. Allen decided on 2026-12-13:
- calendar years of fieldwork in the main table, with an OWID-ready side file on wave-end years;
- new synthetic fits at production settings for the support checks.

| Worker | Work |
|---|---|
| green | Revise the plan's sections 1–7; build `scripts/build_estimates.py`, `scripts/check_estimates.py` and `estimates/` |
| purple | Fetch the WPP single-year file; run the S2, S7 and S9-variant refits on Unity; run the section 5 support checks; write the drift and who-changed module; results in the plan's section 10 |

### Task 11 — Measurement record pilot (PDT Task 96, Output 2)

`SHELVED` 2026-12-15: the WVS site stopped serving documentation downloads; calibration is done and field definitions are at 1.6.2 ([planning/measurement_record.md](planning/measurement_record.md), status note). Originally: about 60 surveys per key field (wording, scale, mode), with the verification rules in PublicDataToolkit's [acceptance_report.md](../PublicDataToolkit/planning/acceptance_report.md). It needs a planning doc and a review first, and the terms of each questionnaire source.

### Task 12 — Laws and opinion timing pilot (PDT Task 96, Output 3)

`TODO`, after Task 11. Survey-level cells, placebo tests, and a European replication first. The terms of ILGA World and the Williams Legal Environment Index must be recorded before use.

### Task 13 — A124_09 through the estimates pipeline

`TODO`, after Task 12. "Would not like to have homosexuals as neighbours", the second item.

## Data issues

[planning/issues.md](planning/issues.md). Open: 2 (no documented way to get code labels) and 3 (S025 is unique only within a file), both for the next toolkit batch, and 7 (Chile 2012's dates, noted in pdt-wvs c3a13c6). The rest are closed.

### Task 14 — Country pages site

`PUBLISHED (2026-12-14)` at [allendowney.github.io/HomophobiaWVS](https://allendowney.github.io/HomophobiaWVS/), from estimates 0.2.2 (republished 2026-12-14 to fix NOTICE's version line). Republished 2026-12-17 from estimates 0.3.0 with the revised site (Tasks 15 and 16), built at e1cce49. Plan and decisions: [planning/country_pages.md](planning/country_pages.md). Built by `scripts/build_country_pages.py` from `estimates/` alone, checked by `scripts/check_country_pages.py`, published to the gh-pages branch by `scripts/publish_site.sh` until 2026-12-22, and since then by `make deploy` in `jb/` as part of the jb site (Task 18). Each publication needs a citation sent to the EVS and WVS repositories: sent for 0.2.2 (Allen, 2026-12-16). 0.3.0 gets its own short notice when it is published.


### Task 15 — Country site revision for its audience

`PUBLISHED (2026-12-17)` with Task 16 as one release, estimates 0.3.0. Two agent reader tests passed, with fixes after each; Allen chose to publish without a human read. Plan and decisions: [planning/site_revision.md](planning/site_revision.md).

### Task 16 — Period and cohort results on the site

`PUBLISHED (2026-12-17)` in estimates 0.3.0 and the revised site (with Task 15). Checks: all pass ([planning/period_cohort.md](planning/period_cohort.md), section 10). Earlier: planned 2026-12-14; calls decided 2026-12-15. For the next estimates version: estimates/README.md's "Following generations" says "In 37 countries the change is a rise; in 18 it is unclear", which counts the five sequential countries with no stated change; the site and the summary post say 35 and 15 of the 50 stated. Present the age-period-cohort model's results, which the production model already contains but the site doesn't show. Allen decided: per-country generation lines and statement on country pages if the local checks pass under relaxed bars for the country statement; the group's who-changed figures stay on country pages; no Unity batch for the split. Plan: [planning/period_cohort.md](planning/period_cohort.md).

### Task 17 — Summary post

`DRAFTED` (2026-12-17): [jb/acceptance_most.md](jb/acceptance_most.md), "Acceptance of Homosexuality Has Increased in Most Countries". Numbers checked against 0.3.0 by `scripts/check_summary_post.py`; cold-read and revised; Figure 3 uses Poland (Allen, 2026-12-17). Length left at about 2,550 words for Allen to trim in his revision (2026-12-18). Brief: [planning/summary_post_brief.md](planning/summary_post_brief.md). Not published. It goes on the jb site first (Task 18), and possibly becomes a blog post later (Allen, 2026-12-22).

### Task 18 — One jb site: the post and the country pages

`BUILT LOCALLY` (2026-12-22), not deployed. Allen asked for a Jupyter Book site, deployed to GitHub Pages as in his other repos, with one page per country and the summary post (Task 17); the post may become a blog post later. MyST can't take .html files in the toc, so Allen chose (2026-12-22) to keep the checked country pages as they are and list them in the toc as url entries, at their current URLs.

- MyST builds the home page ([jb/index.md](jb/index.md)) and the post. The country, groups, methods and data pages come from `scripts/build_country_pages.py` unchanged, except that the country list is now `countries.html` (MyST's home page is `index.html`).
- [jb/myst.yml](jb/myst.yml) lists the 55 countries under their four groups. Each url starts with '/', so the theme adds the base path; a headless-browser click test confirmed the post's sidebar opens the country list, methods and Poland's page.
- `make build` in `jb/` builds and checks the country pages, checks the post's numbers, runs the MyST build, and then `scripts/assemble_site.py` copies the country pages in and checks the result. `make deploy` adds `ghp-import` to gh-pages and refuses if estimates/, scripts/ or jb/ have uncommitted changes. `scripts/publish_site.sh` is removed.
- The superseded post 1 ([jb/acceptance_wvs.md](jb/acceptance_wvs.md)) is no longer in the toc.
- Every country-site page's header now starts with links to the home page and the summary post (Allen, 2026-12-22). The builder has the change, but it hasn't been run: Allen has more changes coming, so the next build and check wait for them.
- Deploy only when Allen asks, after his revision of the post removes its draft-notes box (Allen, 2026-12-22). It replaces the live site's home page, the country list, with the jb home page; every other URL stays the same.

### Task 19 — More countries: trends for 17, changes for 6

`IN PROGRESS` (2026-12-23): estimates 0.4.0 built and checked locally (15c18b0; 22 pass, the 55's tables byte-identical to 0.3.0); the dataset's title drops the country count (Allen, 2026-12-23); the site for the 23 is built and checked locally (58c34d4, 27fc60c; titles carry no country count). Deploy waits for Allen's revision of the post, which removes its author notes. Options, review and decision: [planning/coverage_options.md](planning/coverage_options.md). The 55 keep every result and their numbers don't change. 17 more countries with 3 or more surveys over 10 or more years (72 in all; Venezuela is out, since its odd-scale 2021 survey leaves two surveys 4 years apart) get trend curves from the per-country time model, the latest level and the age gap, on their own pages and outside the group statistics. 6 two-survey countries 10 or more years apart get point-to-point changes on one page. First step: check the time model on short synthetic series against bars set before the run (plan: coverage_options.md, "Short-series check (plan)"). Ships as estimates 0.4.0; the post stays on the 55. No Unity needed. Short-series check run 2026-12-23: every bar passed except the calibration slope at 10–20 years. Allen decided to publish curves for all 17 anyway, with no special note: the intervals report the uncertainty ([coverage_options.md](planning/coverage_options.md), "Decision after the check"). Next: estimates 0.4.0.
