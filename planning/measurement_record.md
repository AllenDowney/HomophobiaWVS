# Measurement record pilot: plan

Task 11 (PublicDataToolkit Task 96, step 3, Output 2). Written 2026-12-14 by green, and revised the same day after a cold review: all 18 findings were accepted (section 10). This is a plan only. Nothing is built, no questionnaire has been downloaded or read, and nothing here quotes one. The only pages read for it are the terms pages in section 1.

The record says, for each survey that asks F118 ("Justifiable: Homosexuality", 1–10), how that survey asked it, quoted from the publisher's documents. PublicDataToolkit's [acceptance_report.md](../../PublicDataToolkit/planning/acceptance_report.md) ("Output 2: the measurement record") sets its aim and its verification rules. This plan works them out against our survey list.

## 0. Scope and frame

The frame is the surveys in [../estimates/tables/surveys.csv](../estimates/tables/surveys.csv) that asked F118.

| | WVS | EVS | All |
|---|---|---|---|
| Surveys in surveys.csv | 189 | 138 | 327 |
| Not asked (Italy 2009 EVS; Peru 2006, Turkey 1996 and 2001 WVS) | 3 | 1 | 4 |
| Asked F118 | 186 | 137 | 323 |
| of which odd_scale, not used (India 2001 and 2006, South Korea 1990) | 3 | 0 | 3 |
| Known-answer set, built first and removed before the draw (section 3.4) | 9 | 1 | 10 |
| Sampling frame | 177 | 136 | 313 |

The surveys cover 55 countries, 1981–2023. The unit of the record is one survey, as surveys.csv's `survey` column identifies it (program and S025). A WVS and an EVS survey of the same country and year are two records. A survey fielded in several languages has one record, with one entry per language version.

The WVS and the EVS are separate samples with separate bounds (section 3.3), because their documents come from different publishers under different terms.

Out of the frame: IVS surveys of the countries outside the 55, other items, and A124_09. Venezuela 2021, the fourth ODD_SCALE survey, is outside the 55; its questionnaire is used only in the known-answer set. Each bound speaks for its own frame only.

## 1. Step zero: the terms of each source

The rule is Allen's standing one: comply with what the terms require; where they are silent, proceed on a dated basis; stop on a clear prohibition. Terms that couldn't be read are not silence.

### 1.1 What the terms say

Read 2026-12-14. The WVS and EVS pages were fetched with curl and saved to a scratch directory, not the repo. Each quote below was checked as a string against the saved page's text. Phase 0 (section 6) saves them again under the record's own sources, with hashes.

| Source | Page read | What it says | Status |
|---|---|---|---|
| WVS documentation (worldvaluessurvey.org) | [AJDownloadLicense.jsp](https://www.worldvaluessurvey.org/AJDownloadLicense.jsp), the conditions shown with each data download (sha256 85d1b204…) | "These data files are available without restrictions, provided: a) that they are used for non-profit purposes; b) correct citations are provided and sent to the World Values Survey Association for each publication of results based in part or entirely on these data files; c) the data files themselves are not redistributed ; d) proper citation to the WVS data is included into the references list of the publication (citation format available for downloading in the Documentation section )". Nothing on documentation, questionnaires, quotation or automated access | Proceed on a dated basis (terms silent) |
| WVS, as above | [WVSContents.jsp?CMSID=intconduse](https://www.worldvaluessurvey.org/WVSContents.jsp?CMSID=intconduse), the conditions for the integrated IVS file (the EVS 1981–2008 and WVS 1981–2014 aggregate). It is the only terms page in the [site map](https://worldvaluessurvey.org/WVSSiteMap.jsp) (sha256 d353d2b9…) | "The data are available without restrictions, provided that 1. They are used for non-profit purposes 2. Data files are not redistributed 3. Correct citations are provided wherever results based on the data are published." Footer: "Copyright @2020 World Values Survey Association". robots.txt allows every user agent | As above |
| EVS documentation (europeanvaluesstudy.eu) | [surveys/data-access/](https://europeanvaluesstudy.eu/surveys/data-access/) (sha256 1e5a74c0…) | "Data and documentation of EVS are customized according to the Data Usage Terms of GESIS." "Publications based on EVS data should acknowledge this by means of a bibliographic citation." Footer: "Copyright © 2026 European Values Study". The site has no terms page of its own; the EVS's documents are served by GESIS | Blocked on GESIS's terms (main, 2026-12-14) |
| GESIS (search.gesis.org, the EVS's archive) | [gesis.org/en/institute/data-usage-terms](https://www.gesis.org/en/institute/data-usage-terms) and the [usage regulations of 2023-06-30](https://www.gesis.org/fileadmin/upload/Datenservices/Nutzungsbedingungen/2023-06-30_Usage_regulations.pdf) | Not read. Both answered curl, a fetch tool and headless Chrome with a Cloudflare block on 2026-12-14, as the terms page did for pdt-evs on 2026-12-09. What is known: the ZA7503 page Allen saved on 2026-12-09 (pdt-evs dataset.yaml) gives access category "A - Data and documents are released for academic research and teaching", with a login, a stated purpose and agreement to GESIS's Terms of Use. Search-engine summaries of GESIS's announcement of new terms (also blocked) say the 2023 revision concerns, among other things, cloud and AI services. That is hearsay until a person reads the terms | Blocked until read (main, 2026-12-14) |
| GESIS ZACAT | [re3data r3d100010371](https://www.re3data.org/repository/r3d100010371) (record updated 2026-08-17) | "The ZACAT server is EOL and has been taken offline", offline since 2023-01-24; it points to the variable search on search.gesis.org | Not a source. GESIS search is covered by the GESIS row |
| National questionnaires hosted elsewhere (national teams, universities, other archives) | None read | Each host has its own terms. A host is added to this table, with its terms read and quoted, before anything is fetched from it | Not cleared; one decision per host |

### 1.2 What follows for each source

- **WVS: proceed on a dated basis (terms silent).** Both conditions pages bind the data files and are silent on documentation. Basis (2026-12-14): for non-profit research, we may read the documents, archive them locally and quote short passages with citation. This is main's reading for pdt-wvs on 2026-12-09, which also allowed a hosted model to read the documentation. The copyright notice means we quote and don't republish the documents (section 4.4). Phase 0 confirms whether downloading a document (not data) brings up the registration form and its conditions. If it does, the WVS stops there: no agent fills in the form, and the WVS row goes back for a decision.
- **EVS and GESIS: blocked until the terms are read (main, 2026-12-14).** Until then:
  - no EVS or GESIS downloads, and no quoting from EVS documentation;
  - no further attempts past Cloudflare, which is a bot challenge, archive mirrors included.

  Allen is asked to save the two pages in his browser to `~/pdt-private/gesis_terms/`. A worker records them here and classifies them, and main then re-decides pdt-evs's "llm_processing" with a dated basis. pdt-evs's "llm_processing: allowed" (2026-12-09) was decided without reading these terms. They reportedly address AI services, which is how agents would read the documents. The reading must also answer whether documents in access category A may be quoted in a published record.
- **Prohibitions found: none.** Nothing read so far prohibits the use.
- **Other hosts:** outside the pilot (option 7.11).

### 1.3 How documents are fetched, later

1. Plain HTTP where the page allows it: the WVS terms pages answered curl.
2. A headless browser next. The WVS's documentation pages serve documents through a page script (pdt-wvs sources.yaml), so they need one.
3. By hand last, by Allen, with the exact clicks recorded. A worker never logs in as Allen, and never fills in a registration or conditions form. If GESIS is cleared, EVS documents come this way: GESIS blocks scripts and needs his login.

Each fetch records the URL, the date, the bytes, the sha256 and the terms entry it relies on. The WVS's documents already fetched for pdt-wvs (India, Venezuela, the Korea and Finland result files) are fetched again for the record. Their hashes are then compared with pdt-wvs's sources.yaml, as a check for silent re-issue (section 8).

## 2. What the record holds for each survey

| Field | What it holds | Typical source | Key field |
|---|---|---|---|
| Wording | Three fields kept apart: wording_original (the item and its stem in the fieldwork language, quoted), wording_en_publisher (the publisher's own English, quoted, where one exists) and wording_gloss (a model's English, an aid) | National questionnaire | Yes |
| Scale | Number of points, the codes, the labels as printed, and their direction | National questionnaire, show card | Yes |
| Mode | How the interviews were done: face to face (paper or computer), phone, mail, web or mixed, with shares where stated | Method report, technical sheet; the questionnaire's header | Yes |
| Show card | Whether a card was used for the item, its label, and whether the card text is given | National questionnaire | No |
| Position | The item's number, its battery, its place in the battery, and the master codes of the items before and after it | National questionnaire | No |
| Fieldwork dates | Start and end as documented | Method report | No; also part of the right-document gate |
| Language versions | Each language the survey was fielded in, and which versions the publisher posts | Method report, document list | No; also part of the gate |
| Don't know | Whether DK was on the card, read out, or recorded only if volunteered, and its code | National questionnaire | No |
| Differences from the master | Wording, scale, labels, card, order or instructions that differ from the wave's master questionnaire | Derived: the national text against the master, both quoted | No |
| Documents | Every document used, with its role (national questionnaire, master, method report, show cards) | Fetch log | Gate |

**Key fields.** Wording, scale and mode, as acceptance_report.md sets. The right document is a gate for all of them: a wrong document makes every key field of that survey wrong. The other fields are machine-checked like the key fields, but carry no error-rate threshold (option 7.10).

**What counts as an error** in a key field, judged by the hand checker against the archived document:
- a quote that isn't the item, scale or mode statement it claims to be, such as a neighbouring item, the master in place of the national text, or a back-translation;
- a derived value, such as the number of points or the mode class, that the quotes don't support;
- "not_found" when the documents do state it;
- a value from the wrong survey, year or language version;
- for a survey with several language versions, an error in any version. Each error counts once for the survey.

A field recorded as "not_found" that truly isn't in the documents is correct. A poor model gloss is logged, but it isn't an error, since glosses are aids.

**Confirming "not_found".** A key field is recorded as not_found only after a set search. Every document listed for the survey (questionnaire, method report, show cards) is searched by the item's number, its master code and the battery. The builder searches, and the right-document agent searches independently. The hand checker then spends up to 10 minutes looking before confirming it. The report gives, for each field, the share of surveys where it was found, beside the bound. A field that passes with few values found says little.

**Comparison with the master.** "Differences from the master" and the wording class need someone who reads the language. Each such value has one of three bases:
- derived, where the checker or a named bilingual reader reads the language;
- gloss_assisted, made with a model gloss, labelled so and never used as evidence for a flag;
- unassessed.

The master wording itself is always quoted from the wave's master questionnaire, never supplied from memory (section 8). A real comparison is possible for:
- the English-language questionnaires (about 48 surveys, 35 WVS and 13 EVS);
- the surveys where the publisher posts an English version beside the national one;
- the languages a named reader covers (judgment call 2).

Everything else is unassessed or gloss_assisted.

**Cross-checks with the data.** Three fields have a counterpart in our aggregate tables:
- the mode, against mode_code and selfadm in surveys.csv;
- the fieldwork dates, against S022–S023 and the date_conflict flags;
- DK, against dk_pct.

A disagreement between the documents and the data is logged in [issues.md](issues.md) in the usual form, not settled in the record.

## 3. Verification

### 3.1 Machine-checked quotes

- Every quote is stored with the archived document's id and sha256, the page, and an anchor: a character offset in the page's normalized text, or the item number as printed.
- **The item quote** must include the item's number or code as printed, and must occur once only on its page. **The scale quote** must be on the same page as the item, or on the show card the item names.
- `scripts/check_measurement.py` extracts the page's text with a pinned tool. It normalizes both strings and checks that the quote is a substring at its anchor:
  - Unicode NFKC;
  - whitespace collapsed;
  - line-end hyphens joined, by a rule tested in phase 1 on fixtures that include real hyphenated words.

  The normalization rules are versioned.
- The script fails on any quote that doesn't match or isn't unique, any changed hash, and any document whose terms entry isn't cleared.

### 3.2 Scans and broken text layers

- A PDF whose text layer is missing or broken counts as a scan. Phase 1 tests the detector, for example on text layers that lack the expected numerals or script or that disagree with OCR.
- **For a scan:**
  - The published value is a transcription of the page image, with basis "transcribed". It is made without seeing the OCR text.
  - The OCR text is run separately, with the engine, version and language pack recorded. Its match with the transcription is check evidence only, and is never published as the value.
  - The page image is kept with its own hash.
- Where the transcription and the OCR differ, the field goes to the hand-check queue, whether or not the survey is in the sample. Scans in non-Latin scripts are expected to fill most of that queue. Its hours are budgeted in section 6.

### 3.3 The hand-checked samples

**Two samples, one per program.** The WVS gets a sample of 60 from its 177 surveys, with its own bound. The EVS gets its own 60 from its 136 surveys, when GESIS is cleared. Neither waits for the other.

**The bound (method decision, 2026-12-14).** A key field passes if the one-sided 95% exact (Clopper–Pearson) upper bound on its error rate, unweighted, is below 5%.

| Errors found in the field | Surveys needed |
|---|---|
| 0 | 59 |
| 1 | 93 |
| 2 | 124 |
| 3 | 153 |

So each sample is 60 surveys, each checked for all three key fields. With zero errors the bound is 4.9%. One error in 60 fails the field (bound 7.7%).

- A second round must meet a stricter one-sided 97.5% bound, to allow for the second look: 72 surveys with zero errors.
- Each field's bound is at 95%. The joint claim that all three fields are below 5% holds at less than 95%: at least 85%, by Bonferroni. The report states it that way.
- No finite-population correction is used, because the record is meant to extend to new surveys. For reference, with N = 323 and "below 5%" meaning at most 16 surveys in error, zero errors in 51 would do: with 17 errors, the chance of drawing none in 51 is 0.0496. The review gave 54, which I couldn't reproduce. A two-sided 95% bound would need 72.

**Allocation (method decision, 2026-12-14, before any draw).** Within each program, the 60 are allocated in proportion to script.
- An oversampled design has a frame-weighted worst case of about 7% at zero errors (Kish design effect 1.18, effective n about 51), so it couldn't support the claim.
- Non-Latin scripts get a supplement instead. It is drawn and checked the same way and reported beside the bound, but not counted toward it.

| Stratum (proxy) | Countries | WVS frame | WVS sample | WVS supplement | EVS frame | EVS sample | EVS supplement |
|---|---|---|---|---|---|---|---|
| Latin script, English | AUS, CAN, GBR, IRL, NGA, NZL, PHL, USA, ZAF | 35 | 12 | 0 | 13 | 6 | 0 |
| Latin script, other languages | 32 countries | 91 | 31 | 0 | 100 | 44 | 0 |
| Cyrillic | BGR, BIH, BLR, MKD, RUS, SRB, UKR | 22 | 7 | 6 | 19 | 8 | 5 |
| Other scripts | ARM, CHN, GEO, IND, JPN, KOR, TWN | 29 | 10 | 3 | 4 | 2 | 2 |
| All | 55 | 177 | 60 | 9 | 136 | 60 | 7 |

- The strata here use each country's main fieldwork language as a proxy, and are provisional. The inventory (phase 2) records each survey's primary language, script and whether its document is a scan. The allocation is recomputed from it before the draw.
- Within each stratum the draw is systematic, after sorting by region, then era (1981–1999, 2000–2009, 2010–2023). That spreads the sample over regions and decades, and over scans, which fall mostly in the early era.
- The seed and the sorted frame are committed before any record is built, so the draw can't be tuned.
- Surveys with versions in several languages (for example Belgium, Switzerland, Canada, the Baltic states with Russian versions, India, South Africa and Nigeria) are checked in every version posted. They cost more (section 6) and count once toward the 60.

**The checker.**
- The checker works from a fixed form. They don't know which build process or prompt version made each record: records are shown under a neutral id, with the build metadata hidden.
- The checker first finds the national questionnaire in the publisher's listing on their own, from the survey's identifier. Only then do they open the archived copy and compare.
- For a script the checker can't read, the check is of identity and place: the same glyph string, at the item's number and position in the battery, with the scale's numerals, on the right cover. What the words mean rests on the bilingual spot-check (3.5).

### 3.4 Right-document check and the known-answer set

**Right-document check.**
- A second agent gets the survey's program, country, wave, S020 and S025.
- It runs from a prompt written by a different author from the builder's prompt, on a different model where one is available.
- It finds the national questionnaire in the publisher's listing on its own. Then it compares document identity with the builder's choice: the listing entry, title, country, wave, language and cover year. A hash match is one signal among these, not the test.

The gate passes only if all of these hold:
- the document is the national questionnaire, not the master;
- its language is a documented fieldwork language of the survey, from the method report or the interview-language variable. A document in any other language is rejected as a possible back-translation;
- the cover year, the wave and the documented fieldwork dates agree with S020 and with S022–S023.

A disagreement between the agents, or a failed gate, sends the survey to the hand-check queue. Agreement between agents is not counted as verification: only the hand check feeds the bound. Both prompts are stored with their hashes, and each record names the prompt and model that made it.

**Known-answer set.** These are built first, by the full process, and are removed from the frame before the draw:
- India's six surveys, from pdt-wvs's notes on F118. Those notes come from earlier agent reading of the WVS's documents, not from a hand check, so agreement is a consistency test, not proof.
- Korea 1990, and Venezuela 2021's questionnaire (outside the frame).
- Sweden 1996, and Hungary's EVS 1999 and WVS 1998. These are open questions (issues.md #1 and #6), not known answers: the record may add evidence, but they test nothing.

Where a record disagrees with pdt-wvs's notes, the coordinator finds which is wrong before the sample is built. If pdt-wvs is wrong, it goes to issues.md. The known-answer set is also the timed trial for the hand check (section 6).

### 3.5 Translations

- English text is evidence only where the publisher printed it: an English questionnaire, or an English version the publisher posts.
- A model's English goes in wording_gloss, labelled "aid: model gloss" with the model's name and the date. It never derives a value, except under the gloss_assisted basis (section 2), and is never shown without its label.
- A wording-variant flag (section 5) never rests on a gloss.
- **Bilingual spot-check.** Where readers can be found, three to five languages, about five surveys each, preferring languages in the sample. The reader confirms that the quoted text is the item, judges whether it carries the master's meaning, and grades the gloss. It takes about 30–60 minutes per language. It isn't part of the bound; its findings are reported beside it.

## 4. The record's format

### 4.1 Where it lives

A new directory, `measurement/`, in this repo, beside `estimates/` and built the same way:
- dataset.yaml, VERSION, CHANGELOG.md, LICENSE, NOTICE and a README;
- a JSON Schema;
- the scripts' outputs.

Its versions run on their own. Until a program's pilot passes, its quote, field and gloss tables stay in `measurement/work/`, which is gitignored, because the repo's remote is public (section 8). Only the schema, the scripts and the terms are committed. Version 0.1 is the first release after a pass. The archived documents, OCR text and page images go in `data/questionnaires/`, which is gitignored. Nothing goes into pdt-wvs or pdt-evs.

### 4.2 Tables

| File | One row per | Holds |
|---|---|---|
| `terms.yaml` | host | URL, date read, quotes, status, basis, who decided and when (section 1's table) |
| `sources.jsonl` | archived document | id, survey ids, role (national, master, method, show card), language, script, scan or digital, URL, date fetched, how fetched, bytes, sha256, terms entry; for scans, the OCR engine and version and the page images' hashes |
| `quotes.jsonl` | quoted passage | id, survey, language version, source id, page, anchor, kind (text_layer or transcribed), the text, length, check result and script version |
| `ocr.jsonl` | OCR comparison | quote id, the OCR string, engine, match result. Check evidence only, never published as a value |
| `fields.jsonl` | survey × field | the value, its basis, the ids of the quotes behind it (never the text again), who or what made it (prompt and model, or person), the date |
| `glosses.jsonl` | gloss | quote id, English text, model, date, label "aid" |
| `checks.jsonl` | check | survey, field, kind (machine, right_document, hand, bilingual), who, date, result, note |
| `sample.csv` | sampled survey | program, stratum, sort keys, seed, round, sample or supplement |
| `tables/summary.csv` | survey | the derived values the pages and estimates use, each with a `_basis` column beside it: wording_class, scale_points, scale_labels_match_master, mode_class, show_card, dk_offered, differs_from_master, plus iso3, program, year and survey to join surveys.csv, and the survey's verification status |

### 4.3 Keeping the publisher's text apart from ours

Every value in `fields.jsonl` has one basis:

| Basis | Meaning | Example |
|---|---|---|
| quoted | the publisher's text, character for character, from a text layer, with source, page and anchor | the item in a born-digital questionnaire |
| transcribed | our reading of a scanned page image, made without the OCR text | the item in a scanned 1990 questionnaire |
| derived | our reading of quoted or transcribed text, by a stated rule, by someone who reads the language | scale_points = 10, from the quoted card |
| gloss_assisted | a comparison made with a model gloss; not evidence | differences from the master in a language nobody here reads |
| corrected | the publisher's documents conflict or are wrong; we state which reading we take and why, with an issues.md link | method report and questionnaire disagree on the dates |
| aid | a model gloss | the English gloss of a Georgian item |
| unassessed | not judged, for lack of a reader | differs_from_master for a language nobody here reads |
| not_found | searched for by the rule in section 2, and absent from the documents posted | Korea 1990's questionnaire, of which pdt-wvs found no copy |

Quoted and transcribed values are never edited. A correction is a new row beside them.

### 4.4 Licence

- **Our part** is under CC BY 4.0, as Allen decided for Task 96's outputs on 2026-12-13. That covers the schema, derived values, corrections, flags and check results.
- **The quotes and transcriptions** are the publishers' text. They are included as short quotations with a citation to each document, and are not relicensed. NOTICE says so, and says the rights remain with each document's authors and publishers.
- **Glosses** are translations of that text, so they are derivatives. NOTICE treats them like the quotes, not as CC BY.
- **What may be quoted.** Only what a field needs:
  - the item and its stem;
  - the scale labels and the card label;
  - the DK instruction;
  - one sentence each on mode and dates.

  That is a few hundred characters per survey, never a page or a whole battery. Neighbouring items are recorded by number and master code, not quoted (option 7.7). The check script caps each quote at 300 characters as a starting value. For EVS documents, whether category-A documents may be quoted at all is part of the GESIS reading (section 1.2).
- **Archived copies, OCR text and page images stay local** and are not redistributed. The record publishes each document's URL, date and sha256, so anyone can fetch the same file and rerun the check. A silent re-issue by the publisher would break that (section 8).
- **Depositing copies.** One option is to ask the WVS whether we may deposit our archived copies with the record, which would protect the hashes against re-issue. That is a question for Allen (judgment call 3), not a decision.
- **Citations.** Each publication of the record cites both trend files (as the README does), plus each document quoted. A citation of each publication goes to the EVS and WVS repositories, as CLAUDE.md requires.

### 4.5 Versions and the check script

`scripts/build_measurement.py` assembles `tables/summary.csv` from the JSONL files. `scripts/check_measurement.py` checks the following and exits non-zero on any failure:
- the schema, and every row's basis;
- every quote, as in 3.1, wherever the local copies exist. Without them, it checks that hashes are recorded and reports that the quotes went unchecked;
- that every derived value cites quotes;
- that every gloss is labelled an aid;
- that no quote is over the cap, and every item quote is unique on its page;
- that every source has a cleared terms entry;
- that the sample can be redrawn from its seed;
- that the hand-check tallies give the stated bounds;
- that the model, the prompts and the normalization rules match the frozen versions (section 6).

A new WVS or EVS release, or a new document, gives a new version, with a CHANGELOG note on what changed.

## 5. Use

### 5.1 The country pages

Each page gets a section "How the question was asked", as [country_pages.md](country_pages.md) section 6 left room for. It has one row per survey:
- the scale, the mode, the show card and the DK handling;
- the wording, in the fieldwork language, with the English labelled as the publisher's or as a model gloss;
- a link to the document, with its citation.

Surveys whose record differs from the master on a key field are marked.

**Decision (2026-12-14): no quotes on public pages until the pilot passes.** Until a program's pilot passes, its surveys show no quoted text on the pages. Then the section shows only records whose key fields passed.

### 5.2 The estimates' documented flags

[survey_flags.csv](../estimates/tables/survey_flags.csv) holds documented and model flags apart. The record would become the source for these documented flags:

| Flag | Rule (derived) | Relation to what exists |
|---|---|---|
| wording_variant | The item names a different concept from the master, such as behaviour in place of orientation. Only with basis derived, never gloss_assisted | India 2001 and 2006 asked about physical relations between people of the same sex (pdt-wvs's note on F118); they are already excluded as odd_scale. By the same note, India's four used surveys asked "Homosexuality" on 1–10; the record would quote them and confirm or not |
| scale_variant | Fewer or more than ten points, or labels that differ from the master | Today's odd_scale flags (ODD_SCALE in ivs/explore.py; issues.md #4) rest on the code distribution and pdt-wvs's notes. The record adds the quotes for India. Korea 1990 stays not_found, flagged from the data alone. Venezuela 2021 is outside the 55 |
| mode_documented | The documented mode, where it differs from the data's mode variable or is self-administered | The 15 self_administered flags come from the data's mode variable ([mode_note.md](mode_note.md)). The record adds the documented mode; a disagreement is an issue, not a silent change |
| no_show_card, dk_offered | As named | New |
| date_documented | The documented fieldwork dates | The date_conflict flags already cite the EVS Method Overview for France and the UK 1990 |

Rules:
- Flags from the record name it as their source, with its version and the field.
- Model flags stay separate.
- No flag changes which surveys the estimates use. A change to ODD_SCALE or any exclusion is a separate decision, with a planning doc.
- **Covariates.** A survey-level covariate from the record (scale variant, mode, show card, DK offered) enters the time model only if a fit with it beats one without. The rule is fixed in advance in that later planning doc, for example PSIS-LOO by more than twice the standard error of the difference. That would be new. mode_note.md weighed the EVS 2017 parallel samples and a placebo check, and made no fit comparison.

### 5.3 Survey Data Recycling

Survey Data Recycling (SDR) documents harmonization and source-item properties across 23 projects, including WVS and EVS, at the level of the source variable. The record goes one level down: the quoted national text, the card and the mode of each survey. It cites SDR in its README, and links to SDR's entry for a survey where one exists. It doesn't copy SDR's codes. Comparing our derived scale values with SDR's would be a useful outside check. It needs SDR's terms recorded first, so it is left for after the pilot.

## 6. Order of work, effort and stopping rules

### 6.1 Phases

The WVS runs now. The EVS runs the same phases once GESIS is cleared, with Allen doing its listing and fetching.

| Phase | Work | Who |
|---|---|---|
| 0. Terms | Save the WVS and EVS terms pages with hashes into `measurement/terms.yaml`. Confirm whether a WVS document download brings up the registration form (if so, stop). Record GESIS's terms once Allen has saved them | Worker; Allen for GESIS |
| 1. Tools | Schema, `check_measurement.py`, the fetch log, the scan detector, OCR, the hyphen and NFKC tests, both agent prompts (two authors), and the blind hand-check form | Agents |
| 2. Inventory | For each survey, list the documents the publisher posts: title, language, scan or digital. Listing pages only, nothing opened. This sets the strata and shows which surveys have no questionnaire | Agents (WVS); Allen for GESIS |
| 3. Known-answer set and timed trial | Records for section 3.4's surveys. The checker hand-checks them, timed. All hour figures in 6.2 are then restated from the trial | Agents; the checker |
| 4. Freeze and draw | Freeze the model, prompts and normalization. Commit the sorted frame and seed, and draw the 60 and the supplement | Agent |
| 5. Build | Records for the sample and supplement: fetch, quote or transcribe, derive, gloss, machine check, right-document check | Agents |
| 6. Hand check | The 60, the supplement, and the queue from 3.1, 3.2 and 3.4 | Allen or a delegate |
| 7. Bilingual spot-check | Three to five languages | Readers Allen names |
| 8. Report | Errors per key field, bounds, the found share per field, error classes and hours spent; extend or not | Worker, then Allen |

### 6.2 Effort (estimates, to be restated after the timed trial)

| Item | WVS | EVS (after clearance) |
|---|---|---|
| Hand check, sample of 60, at 20–40 minutes a survey | 20–40 h | 20–40 h |
| Hand check, supplement (9 WVS, 7 EVS; mostly non-Latin, slower) | 5–6 h | 4–5 h |
| Extra language versions (perhaps a fifth of surveys, 10–20 minutes each) | 2–4 h | 2–4 h |
| Queue: agent disagreements, scan mismatches, not_found confirmations | 3–6 h | 2–4 h |
| Hand check, round 1, total | about 30–55 h | about 30–50 h |
| Hand check, round 2 if needed (72 surveys plus queue) | about 30–60 h | about 30–60 h |
| Allen: GESIS terms, listing and fetching (terms 1 h; listing about 3–5 h; about 80–100 documents for the sample, supplement, masters and method reports at 3–5 minutes each, 4–8 h) | none | about 8–14 h |
| Bilingual readers | 30–60 minutes per language | the same |
| Agent build: tools and prompts about 2–3 worker-days; inventory about a day; records at 15–30 minutes of agent time a survey, in parallel | about 4–6 worker-days | about 3–5 worker-days |
| Calendar time, if the checker gives about 10 hours a week | about 6–9 weeks to the WVS result | about the same, after GESIS is cleared and the documents are fetched |

### 6.3 Stopping rules (method decisions, 2026-12-14)

- **Terms.** Stop on a clear prohibition in any source's terms, record it here and drop that source. Stop the WVS fetch if a document download needs the registration form.
- **A failed field.** A key field fails if it has any error in the 60. Then the errors are classified and the process fixed: prompt, model, OCR, normalization or form. All records are rebuilt. A fresh 72 is drawn from surveys not yet hand-checked, to meet the 97.5% bound.
- **Rounds.** At most two rounds per program. If a field still fails after round two, that program's record is not extended or published. The report then describes the hand-checked surveys only.
- **Early stop.** If five errors in one field turn up before the 60 are done, stop the round: the process is broken.
- **Agent disagreement.** If the two agents disagree on more than one survey in ten in phase 5, stop before the hand check and fix the inventory.
- **The checker's time.** If a round runs past 60 hours, stop and report.
- **Extension.** A program's record is extended to all its surveys only if all three key fields pass. The extension uses the frozen model, prompts and normalization. Any change to them after the pass needs a fresh hand-checked sample of 60 before more records are added. The extension's records get the machine and right-document checks, and a hand check of any record whose agents disagree.

## 7. Options and recommendations

| # | Choice | Options | Decision or recommendation |
|---|---|---|---|
| 7.1 | Frame | (a) the 55 countries' surveys, less the known-answer set; (b) every IVS survey with F118 | (a): it matches the estimates and the pages |
| 7.2 | Sampling unit | (a) one sample of surveys, with all key fields checked in each; (b) a separate sample per field | (a): the same 60 serve all three fields and the right-document gate |
| 7.3 | Allocation | (a) proportional to script within each program, with a non-Latin supplement that isn't counted; (b) oversampled | Decided (a): (b) weakens the frame-weighted bound to about 7% (finding 1) |
| 7.4 | Bound | (a) one-sided 95% exact, unweighted, no correction: 59; (b) finite-population correction: 51 at N = 323; (c) two-sided: 72 | Decided (a); round 2 at one-sided 97.5% (72) |
| 7.5 | After a failure | (a) fix, rebuild, draw 72 fresh, at most two rounds; (b) extend the same sample to 93 or 124 | Decided (a): an error found should change the process, and a sample built before the change doesn't measure the new one |
| 7.6 | Archived copies | (a) local only, publish hashes; (b) ask the WVS whether copies may be deposited | (a) now; (b) is judgment call 3 |
| 7.7 | Neighbouring items | (a) by number and master code, quoted only where they differ from the master; (b) quoted in full | (a): it keeps the quotes short |
| 7.8 | Where | (a) `measurement/` in this repo; (b) a table in `estimates/`; (c) the dataset repos | (a): its own version and notice; (c) isn't ours to change |
| 7.9 | Format | (a) JSONL tables, with a derived CSV; (b) one YAML file per survey | (a): it matches the toolkit's metadata, and checks run row by row |
| 7.10 | Key fields | (a) wording, scale and mode, with the right document as a gate; (b) add show card and DK | (a): as acceptance_report.md sets; the others are machine-checked and reported |
| 7.11 | Other hosts | (a) publisher sources only in the pilot; (b) per-host terms, then use | (a): a survey whose publisher posts no questionnaire is recorded as not_found |
| 7.12 | Programs | (a) a WVS sample now and an EVS sample when cleared, each with its own bound; (b) one sample across both | Decided (a): the terms gate falls by program (finding 14) |
| 7.13 | Public quotes | (a) none on public pages or the public remote until the pilot passes; (b) show checked quotes during the pilot | Decided (a) (finding 18) |

## 8. Risks

| Risk | What could happen | Handling |
|---|---|---|
| Silent re-issue | The publisher replaces a document under the same name, so a published hash no longer matches what users download | Hash comparisons with pdt-wvs at fetch; the check script reports a mismatch as a re-issue, not a quote error; depositing copies would remove it (judgment call 3) |
| A checker who isn't blind | Knowing which process made a record, or the agent's verdict, makes errors easier to miss | Neutral ids and hidden build metadata; the checker finds the document first, alone (3.3) |
| Master wording from memory | An agent "knows" the master's wording and writes it in place of the national text, or compares against a remembered master | The master is quoted from the wave's master questionnaire like any document; the check script rejects a comparison without the master's quote ids |
| Quotes public too early | Quotes on the pages or the public remote before the pilot passes would spread unverified text | No quotes on public pages, and the quote tables kept out of the committed tree, until a pass (5.1, 4.1) |
| Wrong-language documents | A back-translation or a translation for another country passes for the national questionnaire | The language gate in 3.4 |
| Correlated agent errors | Two agents share a blind spot | Different prompt authors and models; only the hand check counts |

## 9. Judgment calls for Allen

1. **GESIS's terms.** GESIS blocks our scripts, so its terms can only be read by you. Would you open its Terms of Use page and its 2023 usage regulations in your browser and save both to `~/pdt-private/gesis_terms/`? We'll record them and say whether they allow agents to read the EVS questionnaires. We also need to know whether they allow us to quote from documents in GESIS's category A ("released for academic research and teaching") in a public record. If they do, the EVS documents also have to be listed and downloaded by you while logged in: about 8–14 hours, once.
2. **Who checks by hand.** Someone has to compare each sampled record with the original document. The WVS sample of 60, with its supplement and queue, is about 30–55 hours. The EVS sample, later, is about the same. A second round, if needed, is about as much again. These are estimates, and a timed trial on ten surveys will firm them up first. Will you do it, or name someone? And should we find bilingual readers, about an hour each? If so, which languages? The ones with the most surveys we can't read are Russian, Japanese, Korean, Chinese and Hindi. Which languages do you or your checker read?
3. **Asking the WVS about copies.** Should we ask the WVS whether we may deposit our archived copies of their questionnaires alongside the record? That would protect the record if they quietly replace a file. The alternative is to keep copies local and publish only hashes, which is the plan now.

## 10. Review and triage (2026-12-14)

A cold review returned 18 findings; the coordinator accepted all of them.

| # | Finding | Decision | Where fixed |
|---|---|---|---|
| 1 | Blocking: the 10/24/13/13 oversampled allocation gives a frame-weighted worst-case bound of about 7% at zero errors in 60 (Kish design effect 1.18, effective n about 51) | Proportional allocation for the 60 that count; non-Latin oversampling becomes a supplement, reported but not counted. A method decision, before the draw | 3.3, 7.3 |
| 2 | "37 countries" in the Latin, other languages stratum should be 32 | Fixed | 3.3 |
| 3 | The two-sided zero-error n is 72, not 73. The finite-population figure and the threshold needed stating | 72 stated; the threshold is defined as at most 16 surveys in error out of 323. I computed the corrected n as 51 (with 17 errors, P(none in 51) = 0.0496); the review gave 54. It isn't used either way | 3.3, 7.4 |
| 4 | Hand-check effort was too low; Allen's GESIS hours, agent time and calendar time were missing | 20–40 minutes a survey; all figures in one table, to be restated after a timed trial on the known-answer set | 6.2, phase 3 |
| 5 | The right-document check was weak: back-translations, dates, hash-only comparison, shared prompt authorship, a non-independent hand check | Language gate from the method report or the interview-language variable; dates against S022/S023 and the cover year, with the wave given; comparison by document identity; different author and model; the checker locates the document independently | 3.4, 3.3 |
| 6 | Quotes need anchors and uniqueness | Page plus offset or item-number anchor; the item quote includes its number and is unique on its page; the scale quote is on the same page or card | 3.1 |
| 7 | Scan handling | Transcription published with basis "transcribed", made blind to the OCR; the OCR is check evidence only; a broken text layer counts as a scan, tested in phase 1; NFKC; hyphen-joining tested; a budget for the non-Latin scan queue | 3.2, 4.2, 6.2 |
| 8 | Schema | wording_original, wording_en_publisher and wording_gloss split; OCR strings and transcriptions typed apart; fields.jsonl references quote ids; summary.csv has a basis column per value | 2, 4.2 |
| 9 | Comparisons in languages nobody here reads | "unassessed", and a separate "gloss_assisted" basis that is never evidence; the surveys that can get a real comparison are named | 2, 4.3, 5.2 |
| 10 | A pass with few values found says little | Found share reported per field beside the bound; a rule and time for confirming not_found | 2, 6.2 |
| 11 | Licence | Glosses treated like quotes in NOTICE; rights stay with authors and publishers; the category-A quoting question added to the GESIS reading; silent re-issue named; asking the WVS about deposit is an option | 4.4, 1.2, 8, 9 |
| 12 | Terms | intconduse labelled as the conditions for the IVS 1981–2014 file; clause (d) added; WVS status "proceed on a dated basis (terms silent)"; phase 0 checks for a registration form on document downloads, and stops if there is one | 1.1, 1.2, 6.1 |
| 13 | Known-answer set | Sweden 1996 and Hungary relabelled as open questions; the India answers noted as earlier agent reading; the set is removed from the frame before the draw | 0, 3.4 |
| 14 | Program | A WVS sample of 60, proportional by script within the WVS, with its own bound; the EVS its own 60 when cleared. The WVS-only fallback and the old judgment call 3 are dropped; effort restated for two samples | 0, 3.3, 6.2, 7.12 |
| 15 | A second look needs a stricter bound | Round 2 at one-sided 97.5% (72); the joint claim for three fields stated as below 95%; model, prompts and normalization frozen for the extension, with a fresh check after any change | 3.3, 6.3, 4.5 |
| 16 | The mode_note.md sentence was wrong | Corrected: mode_note weighed parallel-sample and placebo evidence and made no fit comparison | 5.2 |
| 17 | Multilingual surveys | An error in any version is an error for the survey; the cost counted; the script allocation is provisional until the inventory | 2, 3.3, 6.2 |
| 18 | Unnamed risks | Silent re-issue; a checker who isn't blind (now blind to the build process); master wording from memory; quotes public before a pass. Decision: no quotes on public pages until the pilot passes | 8, 5.1, 4.1 |

Earlier, a13be6d (main, 2026-12-14) marked the EVS and GESIS as blocked until GESIS's terms are read. Section 1 keeps that decision.
