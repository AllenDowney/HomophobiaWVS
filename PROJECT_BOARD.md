# HomophobiaWVS Project Board

Numbered tasks; add new ones at the end.

### Task 1 — Set up

`DONE (2026-12-09)`. Environment pinned to PublicDataToolkit v0.6.1.

### Task 2 — Reproduce Our World in Data's indicator

`IN PROGRESS`. OWID's "share who think homosexuality is never or rarely justified" exactly as its code computes it, then one choice varied at a time (plan, Step 3). Spec, reviewed: [planning/owid_reproduction.md](planning/owid_reproduction.md) (owid/etl 59cc3b8). Reproduced 2026-12-09: 411 of 412 cells equal to 0.001; the other, Sweden 1998, is OWID's value with the scale reversed: the 2026 re-issue of the WVS file has Sweden 1996's F118 reverse-coded (issue 1). With Sweden 1996 corrected (pdt-wvs 9b1d150; workaround in ivs/build.py) all 412 match. Variations: [planning/outcome_variants.md](planning/outcome_variants.md); duplicate rule decided: [planning/duplicate_rule.md](planning/duplicate_rule.md). Ordinal view: [planning/ordinal_view.md](planning/ordinal_view.md). 

### Task 3 — Coverage

`DONE (2026-12-09)`. [planning/coverage.md](planning/coverage.md): 449 surveys ask F118 in 116 countries; 55 countries pass the reviewed rule ([planning/country_rule.md](planning/country_rule.md)), 33 of them European; duplicate rule in [planning/duplicate_rule.md](planning/duplicate_rule.md). The country × survey table and figures, the duplicate rule, and the country selection (plan, Step 2).

### Task 4 — Exploratory analysis and descriptive accounting

`IN PROGRESS`. Plan Steps 4 and 5 for the 55 countries. Outcome decided and reviewed: [planning/outcome_choice.md](planning/outcome_choice.md). Findings for review: [planning/exploratory_findings.md](planning/exploratory_findings.md). Reviewed and revised: within cohorts 56% of change (61% in pairs without a mode or design change), replacement 44%. Phase 2 waits for Allen. Chosen stories: United States, Spain, Japan, Poland, Russia, Peru.

### Task 5 — Phase 2 modeling plan

`IN PROGRESS`. [planning/model_plan.md](planning/model_plan.md), reviewed: age × period (M1) and cohort × period (M2) as the two ends; the cohort/period split as a sweep over the assumed life-course slope; binary baseline, then ordinal with a shared-scale test; synthetic checks S1–S9 on the real grid first. Waiting for Allen's approval (four decisions, §7); nothing fitted.
