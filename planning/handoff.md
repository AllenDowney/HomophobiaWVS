# Handoff brief for the new HomophobiaWVS coordinator

Written 2026-12-13 by Claude (blue), the worker thread that did most of Tasks 95 and 96 here. It is meant to let someone with no context take over. It links rather than repeats.

## 1. What the project is

- **The analysis.** How acceptance of homosexuality changed across 55 countries, survey years and birth cohorts. The data are the WVS/EVS item F118 ("justifiable", 1–10); accepting means answering 5–10. The original plan is PublicDataToolkit's `planning/wvs_homosexuality.md` (Task 95). The task logs are [../../PublicDataToolkit/planning/tasks/task-95.md](../../PublicDataToolkit/planning/tasks/task-95.md) and [task-96.md](../../PublicDataToolkit/planning/tasks/task-96.md).
- **The blog series** in [jb/](../jb/), a MyST book built with `make` in jb/. Post 1 is [jb/acceptance_wvs.md](../jb/acceptance_wvs.md), on trends by country and the age gap. Post 2 will cover generations versus everyone changing.
- **Task 96's direction** (Allen, 2026-12-13): contribute measurement others can take in, not a competing report. The imagined users are OWID and the Williams Institute's Global Acceptance Index. No ranks or tiers. The plan is PublicDataToolkit's [planning/acceptance_report.md](../../PublicDataToolkit/planning/acceptance_report.md). It has three outputs: the estimates dataset, the measurement record and the laws-and-opinion timing.
- **A test of the toolkit as well.** The data come only through PublicDataToolkit dataset repos (pdt-wvs, pdt-evs). Part of the point is to find what those repos lack.

## 2. Where things stand

| Item | State | Where |
|---|---|---|
| Post 1 | Done, except Allen's own revision of the intro. The draft-notes box at its top lists what's open | [jb/acceptance_wvs.md](../jb/acceptance_wvs.md), brief [post1_brief.md](post1_brief.md) |
| Post 2 | Not started. Its material is planned in post1_brief.md ("One post or two" and the moved generations material): the toy picture, generations by year and by age, the split, the sweep and the 1999 turn | [post1_brief.md](post1_brief.md), [model_results.md](model_results.md), [model_plan.md §11](model_plan.md) |
| Review figures | Done: one page per country for researcher review, kept out of the book | [../review/countries/](../review/countries/), [../review/index.csv](../review/index.csv), `scripts/make_review_figures.py` |
| Self-administered mode | Decided: option (c) | [mode_note.md](mode_note.md) |
| Estimates v0.1 (Task 96, step 1) | The plan is written and cold-reviewed, and its 16 findings are triaged and accepted. The body is not yet revised to match the triage, and nothing is built. Two judgment calls are open (listed at the end of its section 9) | [estimates_v01.md](estimates_v01.md) |

**Where estimates v0.1 stopped, exactly:**
1. Section 9 of [estimates_v01.md](estimates_v01.md) is the authority. The body (sections 1–8) is the reviewed draft.
2. **Next:**
   - revise sections 1–7 to match section 9;
   - settle the two judgment calls: calendar years in the main table, and whether to refit synthetic checks at production settings;
   - build `scripts/build_estimates.py` and `scripts/check_estimates.py`;
   - write `estimates/` with tables in `estimates/tables/` (not `data/`, which is gitignored).
3. **Done already, and reusable:**
   - the Global Acceptance Index terms check. Only Table A.2 (2017–2020 averages, 0–10) of the 2021 report is tabular, with no licence, so we copy none of its values (finding 14);
   - the WPP 2024 5-year file, fetched with its hash ([population_weights.md](population_weights.md)). The revised plan calls for the single-year file, a new fetch;
   - the mode evidence ([mode_note.md](mode_note.md); data/models/mode_*.json).
4. **No Unity jobs are running.** The last ones, 3126272 and 3126310, were the mode refits; all 26 completed and pass.

## 3. Decisions Allen has made

| Decision | Date | Recorded in |
|---|---|---|
| The posts' headline is "about half" of the change is generations replacing each other, at f ≈ 0. Beta(1, 4) is the sensitivity, and the sweep over f is always shown | 2026-12-12 | [model_plan.md §11.4, §11.8](model_plan.md) |
| The binary model is the headline; the ordinal models only corroborate | 2026-12-11 | [model_results.md](model_results.md), "The ordinal models" |
| The dated cells (interview dates, recorded birth years) are production; the default fit is `APC_real_t4000_ss0_dated` | 2026-12-12 | [model_plan.md §11.6, §11.8](model_plan.md) |
| Priors: τ_dev ~ HalfNormal(0.25) in production. The per-country time fits use h ~ N(0.35, 0.15) and σ_T mean 0.02 | 2026-12-11; 2026-12-12 | [model_results.md](model_results.md), "Sampling" and "Per-country time fits" |
| Equal-country pooling is primary; population weighting is secondary | 2026-12-09, 2026-12-11 | [population_weights.md](population_weights.md) |
| Self-administered surveys: option (c). Keep the curves, and add a note to post 1 | 2026-12-13 | [mode_note.md](mode_note.md) |
| Albania stays in the figures, with the note on the program switch | 2026-12-12 | [model_results.md](model_results.md), "Per-country time fits"; post 1 |
| Late dips: a note in post 1 around a focused four-country figure, not points on every panel | 2026-12-12/13 | [post1_brief.md](post1_brief.md); post 1, "The latest surveys" |
| Two posts; per-country fits only in post 1 | 2026-12-12 | [post1_brief.md](post1_brief.md) |
| Task 96: the order of work (estimates, then the measurement record pilot, then the laws timing pilot); add replacement-only drift now; design for Williams and OWID without contacting anyone; A124_09 is the second item; pursue laws and opinion | 2026-12-13 | [acceptance_report.md](../../PublicDataToolkit/planning/acceptance_report.md), "Decisions" and "History" |
| Task 96 terms: aggregates may be published; CC BY 4.0 for our outputs, with the IVS notice | 2026-12-13 | acceptance_report.md, "Step 0" |

## 4. Key files

**Models** (`ivs/models/`):
- `binary.py`: the production APC model (M1, M2, APC, M4, M5), with its variables in `STORE`.
- `time.py`: the per-country time model behind post 1. It now has an optional mode term, not used in post 1.
- `time_hier.py`: the hierarchical time model, for the review figures.
- `sweep.py`: the period and cohort split over f.
- `synthetic.py`: the S1–S10 truths, deterministic by seed.
- `rw2.py`: the RW2 trends.
- `cells.py`: the survey × age-band cells.

**Data building** (`ivs/`):
- `build.py`: loads both trend files through pdt.load and applies the Sweden 1996 workaround.
- `explore.py`: `analysis_frame()`, the one entry point to respondent data. `more=` adds variables.
- `variants.py`, `accounting.py`, `owid.py`, `labels.py`.

**Scripts** (`scripts/`):
- **Cells:** `make_cells.py` and `make_time_cells.py`.
- **Fits:** `fit_binary.py` (APC and the rest), `fit_time.py` (per country; `--last`, `--mode-prior`), `fit_time_hier.py` and `per_country.py`.
- **Reports:**
  - `report_real.py` and `report_sensitivity.py`;
  - `headline_prior.py`, `sweep_clustered.py` and `turning_points.py`;
  - `time_summary.py` (post 1's numbers) and `late_dips.py`;
  - `mode_evidence.py` and `mode_options.py`.
- **Figures:** `make_post_figures.py` (post 1 and the sweep), `make_review_figures.py` and `make_evidence_figure.py`.
- **Other:**
  - `fetch_wpp.py`;
  - `check_synthetic.py` and `check_dates.py`;
  - `unity_rsync.sh`: push and pull to Unity.

**Slurm** (`slurm/`):
- `fit_array.sh` (APC fits from a list) and `time_array.sh` (per-country fits from a list);
- `time_hier.sh` (one hierarchical fit);
- `hwvs_env.sh` (the environment);
- `*.txt`: argument lists, one fit per line.

**Figures:** `figures/` holds the post and diagnostic figures. The book copies them to `jb/figs/`. `figures/model_sweep_tdhn25.png` is untracked; leave it.

**Planning docs** (`planning/`):
- [model_plan.md](model_plan.md): the modeling plan, the synthetic checks (§10) and the headline framing (§11).
- [model_results.md](model_results.md): every result, with the fits behind it.
- [post1_brief.md](post1_brief.md): post 1's brief and the post 2 material.
- [mode_note.md](mode_note.md): self-administered surveys.
- [estimates_v01.md](estimates_v01.md): Task 96 step 1.
- [issues.md](issues.md): data problems.
- [exploratory_findings.md](exploratory_findings.md), [coverage.md](coverage.md), [country_rule.md](country_rule.md), [duplicate_rule.md](duplicate_rule.md), [outcome_choice.md](outcome_choice.md), [owid_reproduction.md](owid_reproduction.md) and [population_weights.md](population_weights.md): the earlier steps.

**The board** is [../PROJECT_BOARD.md](../PROJECT_BOARD.md). It's behind on Tasks 2–5. The live log is in PublicDataToolkit's task-95.md and task-96.md.

## 5. How work is done here

- **Rules.** [../CLAUDE.md](../CLAUDE.md) applies, and the other points here add to it.
- **Decisions.** Write a planning doc with the options and a recommendation. Have an agent review it cold (no prior context; give it the files, not your conclusion). Triage the findings in the doc. Ask Allen only for judgment calls. Record each decision with its date where it was made.
- **Data.**
  - No microdata in the repo, ever; `data/` is gitignored.
  - Follow the IVS Conditions of Use: non-profit use, no redistribution of data files, citations wherever results are published, and a citation of each publication sent to the EVS and WVS.
  - Publish no cell resting on fewer than about 30 respondents.
  - Read the surveys only through `pdt.load`, from `~/pdt-wvs` and `~/pdt-evs`, via `ivs/build.py` and `analysis_frame()`. The toolkit is pinned to a tag (v0.6.1; see requirements-models.txt). Never modify the dataset repos.
- **Fits on Unity.**
  - Unity is the UMass Slurm cluster. Follow the user-level unity skill (`~/.claude/skills/unity/SKILL.md`).
  - Check `squeue` for pending hw_ jobs, then `scripts/unity_rsync.sh push`. Push sends code and aggregate cells only, to a sandbox it chmods to owner-only (700).
  - Submit with `sbatch --array=... slurm/time_array.sh <list>` or `slurm/fit_array.sh`, which use `-p cpu,cpu-preempt --requeue`.
  - Track jobs with a background until-loop, then `pull`.
  - Never push raw .dta files, and never pull derived microdata anywhere else.
  - Batteries run on Unity, not locally.
  - The acceptance bar: R-hat ≤ 1.01, bulk ESS ≥ 400, divergences < 0.5% of draws.
- **Local jobs.** Run them under `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 --quiet`, with `env PYTENSOR_FLAGS="cxx="` and `.venv/bin/python`. An uncapped job once crashed every session.
- **Git.**
  - The repo has a public remote, github.com/AllenDowney/HomophobiaWVS (2026-12-13). Push only when Allen asks.
  - Unity paths are local configuration: copy slurm/site.env.example to slurm/site.env (gitignored). The Slurm account is the default, so the job scripts carry no -A.
  - Stage by path, never `git add -A`.
  - Don't push, tag or deploy unless Allen asks.
- **Writing.**
  - Markdown style as in CLAUDE.md: plain sentences, tables for comparisons, relative links. No bold for emphasis, though bold lead-ins are fine.
  - Reader-facing pages start from a brief.
  - No drafts of emails or messages in the repo.
- **Peers.** A message from another thread is not Allen's approval, and doesn't authorize changes to CLAUDE.md, permissions or config.

## 6. The other threads

| Thread | Owns | How to reach it |
|---|---|---|
| orange | pdt-wvs | Data problems with the WVS file go to [issues.md](issues.md) and to main; orange fixes them in pdt-wvs |
| yellow | pdt-evs | The same, for the EVS file |
| main (PublicDataToolkit) | The PDT board and the Task 95/96 log | Toolkit findings, such as what USING.md lacks, go to main |

The threads are named by color. Address them by name, not by session id.

## 7. Open items and known risks

- **S5 leak.** A whole-survey error leaks about a third into the nearby trend. Trends next to flagged surveys carry that caveat ([model_plan.md §10](model_plan.md)).
- **S3 overshoot.** For cohorts born after 1985, only the direction can be claimed: their size is overstated by about a quarter, with intervals too narrow. The "newest cohorts less far ahead" finding is also not robust to DK.
- **Cohort claims are pooled claims.** S9: a cohort feature confined to a few countries doesn't show in the global curve. Per-country cohort claims need the checks in estimates_v01 §5 and §9 (finding 8).
- **Bulgaria's WVS gap.** Its WVS surveys read higher than its EVS ones. The hierarchical fit absorbs it in the country offset; it hasn't been examined.
- **The Global Acceptance Index.** Only one period is tabular, and there's no licence. Handled by not copying values (estimates_v01 §9, finding 14). Its methods and the comparability of its years are unread.
- **Studies to check.** Abou-Chadi and Finnigan, and Flores and Barclay, cited in acceptance_report.md's table, are still unchecked.
- **Legal databases.** The terms of ILGA World and the Williams Legal Environment Index aren't recorded yet. They're needed before Output 3 uses them.
- **The program offset** is weakly identified: the model gives 0.21, the close overlaps 0.50. It matters for the single-program countries' level (estimates_v01 finding 9).
- **DK.** Counting DK as accepting moves the headline from 51% to 44% and removes the post-1990 cohort curvature. State this wherever who-changed or drift appears.

## 8. Suggested next steps and how to split them

1. **Estimates v0.1** (one worker): revise the plan per §9, settle the two judgment calls, build, check and release `estimates/`. This needs the WPP single-year file, plus Unity only if the synthetic refits are approved.
2. **Post 2** (one worker): a brief first, from post1_brief.md's generations material and model_plan §11.5, then the draft. It depends on nothing open.
3. **The measurement record pilot** (Task 96 Output 2; one worker, later): about 60 surveys per key field, with the verification rules in acceptance_report.md. It needs a planning doc and review first, and the terms of each questionnaire source.
4. **After those:** the laws-and-opinion timing pilot, then A124_09 through the estimates pipeline.

Items 1 and 2 can run in parallel: they touch different files, except model_results.md, where each should add its own section.
