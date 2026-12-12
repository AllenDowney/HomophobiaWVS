# Working in this repo

An analysis: how attitudes toward homosexuality (WVS/EVS F118, later A124_09) changed across countries, survey years and birth cohorts. `PROJECT_BOARD.md` holds the numbered tasks and findings; `planning/` holds the designs. The plan is PublicDataToolkit's `planning/wvs_homosexuality.md` (Task 95), reviewed in `planning/review_5.md` there.

## Data

- No microdata in this repo, ever: the IVS Conditions of Use forbid redistributing the data files. `data/` is gitignored. Figures and aggregate tables are fine.
- Read the surveys only through `pdt.load` from the local dataset repos `~/pdt-wvs` and `~/pdt-evs`, as their `USING.md` says. Learn the interface from `USING.md`, `agent/index.md` and `agent/SKILL.md`, not from the toolkit's source or planning notes: this project tests whether those are enough.
- The IVS is built here, from the two, with the publishers' merge script, recorded with its version. Analysis decisions live here, not in the dataset repos: outcome definitions, the rule for duplicate WVS/EVS surveys, year assignment.
- Pin the toolkit to its tag. Don't modify the dataset repos from here.
- Every published result cites both files (README), and a citation of each publication goes to the EVS and WVS repositories.

## When the data is wrong or missing

pdt-wvs and pdt-evs have no GitHub remote, so log each problem in `planning/issues.md`: what you asked for, what came back, what you expected, the evidence from the publisher's documentation. Keep a commented workaround until it's fixed. Main triages them.

## Models

Phase 2 reuses ~/CultureWar's models (time_model, cohort_model, model10, model11, ordinal). Copy code into this repo with the source commit recorded; never modify CultureWar.

## Decisions

For a choice of method or scope, write the options and a recommendation in `planning/`, have an agent review it, then decide and record the decision. Ask Allen only what needs his judgment.

## Notebooks

`notebooks/*.md` (jupytext) is the source; the `.ipynb` is generated and committed with its outputs.

## Writing markdown

For every `.md` file in this repo — the board, the planning docs, the README, and anything under `jb/`:

Plain, specific sentences. Tables for comparisons, short lists for steps. Relative links.

No bold for emphasis inside a sentence. Use italics where a word genuinely needs marking; otherwise let the sentence carry it. A bold lead-in that labels a bullet or paragraph (`**Status:**`) is fine.
