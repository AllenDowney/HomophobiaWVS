# Measurement record pilot: plan

**Status: shelved (2026-12-15).** Allen decided to shelve the record. On 2026-12-15, around 18:00 UTC, the WVS site began answering every documentation download with an empty 1-byte page, including a document that had downloaded the day before (section "Full WVS run: documentation fetch stopped"). We stopped fetching and made no attempt to get around it. Of the 157 surveys in the full run, 7 have a national questionnaire on disk; 2 were read and compared. What exists is kept: field definitions 1.6.2, both prompts, the tools and their tests, and the calibration results. The fetched documents stay local and uncommitted, as before. The tie-break read (the checker's prompt on opus) is recorded as a method default only.

Options for resuming, none chosen:

1. Ask the WVS whether a bulk documentation download is acceptable; the deposit request in Allen's private notes stays unsent unless he says otherwise.
2. Allen downloads the documents by hand.
3. Retry after a delay, one known-good document first, at a slow pace.

The EVS half is no longer blocked by its terms, but stays shelved with the rest. EVS data is used only in ways GESIS's Data Usage Terms allow: the data are processed locally by our own code.

Task 11 (PublicDataToolkit Task 96, step 3, Output 2). Written 2026-12-14 by green, revised the same day after a cold review (all 18 findings accepted), and revised again after Allen's decisions on the judgment calls (section 10, addendum): the checking is done by agents. This is a plan only. Nothing is built, no questionnaire has been downloaded or read, and nothing here quotes one. The only pages read for it are the terms pages in section 1.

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
- **EVS and GESIS: blocked until the terms are read (main, 2026-12-14).** Lifted (2026-12-17): EVS data is used only in ways GESIS's Data Usage Terms allow: the data are processed locally by our own code. Before then:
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
| Wording | Three fields kept apart: wording_original (the item and its stem in the fieldwork language, quoted), wording_en_publisher (the publisher's own English, quoted, where one exists) and wording_en_agent (an agent's English reading, labelled as such) | National questionnaire | Yes |
| Scale | Number of points, the codes, the labels as printed, and their direction | National questionnaire, show card | Yes |
| Mode | How the interviews were done: face to face (paper or computer), phone, mail, web or mixed, with shares where stated | Method report, technical sheet; the questionnaire's header | Yes |
| Show card | Whether a card was used for the item, its label, and whether the card text is given | National questionnaire | No |
| Position | The item's number, its battery, its place in the battery, and the master codes of the items before and after it | National questionnaire | No |
| Fieldwork dates | Start and end as documented | Method report | No; also part of the right-document gate |
| Language versions | Each language the survey was fielded in, and which versions the publisher posts | Method report, document list | No; also part of the gate |
| Don't know | Whether DK was on the card, read out, or recorded only if volunteered, and its code | National questionnaire | No |
| Differences from the master | Wording, scale, labels, card, order or instructions that differ from the wave's master questionnaire | Derived: the national text against the master, both quoted | No |
| Documents | Every document used, with its role (national questionnaire, master, method report, show cards) | Fetch log | Gate |

**Key fields.** Wording, scale and mode, as acceptance_report.md sets. The right document is a gate for all of them: a wrong document makes every key field of that survey wrong. The other fields get the same agent checks but aren't part of the reported bound.

**What counts as an error** in a key field:
- a quote that isn't the item, scale or mode statement it claims to be, such as a neighbouring item, the master in place of the national text, or a back-translation;
- a derived value, such as the number of points or the mode class, that the quotes don't support;
- "not_found" when the documents do state it;
- a value from the wrong survey, year or language version;
- for a survey with several language versions, an error in any version. Each error counts once for the survey.

**Confirming "not_found".** A key field is recorded as not_found only after a set search. Every document listed for the survey (questionnaire, method report, show cards) is searched by the item's number, its master code and the battery. Both reads (section 3.2) must find it absent. The report gives, for each field, the share of surveys where it was found, because a check on few values found says little.

**Comparison with the master.** The master wording is always quoted from the wave's master questionnaire, never supplied from memory (section 8). Each read compares the national text with the master in the national language itself. Where the two reads agree, the comparison is agent-checked. It is "unassessed" only if they disagree after the tie-break, or if a reader reports that it can't reliably read the script or the scan.

**Cross-checks with the data.** Four fields have a counterpart in the data or our aggregate tables:
- the scale, against the distinct F118 codes observed in the survey, counted through pdt.load (3.1);
- the mode, against mode_code and selfadm in surveys.csv;
- the fieldwork dates, against S022–S023 and the date_conflict flags;
- DK, against dk_pct.

A disagreement between the documents and the data is logged in [issues.md](issues.md) in the usual form, not settled in the record.

## 3. Verification

Decided by Allen on 2026-12-14 (section 10, addendum): the checking is done by agents that read the documents in their own languages, kept reasonable. Allen's only hand work is a short list of disagreements. Nothing checked by agents is presented as checked by a person.

### 3.1 Machine checks (cheap, kept)

- Every quote is stored with the archived document's id and sha256, the page, and an anchor: a character offset in the page's normalized text, or the item number as printed.
- **The item quote** must include the item's number or code as printed, and must occur once only on its page. **The scale quote** must be on the same page as the item, or on the show card the item names.
- `scripts/check_measurement.py` extracts the page's text with a pinned tool. It normalizes both strings and checks that the quote is a substring at its anchor:
  - Unicode NFKC;
  - whitespace collapsed;
  - line-end hyphens joined, by a rule tested in phase 1 on fixtures that include real hyphenated words.

  The normalization rules are versioned.
- **Scans.** A PDF whose text layer is missing or broken counts as a scan; phase 1 tests the detector. For a scan, each read transcribes the page image itself (basis "transcribed"). The page image is kept with its hash. No OCR is run in the pilot, except where the two transcriptions of a scan disagree. Then an OCR text, with its engine and version recorded, is added as evidence for the routing in 3.2.
- **The scale against the data.** The number of points a record gives is compared with the distinct F118 codes observed in that survey, counted through pdt.load as an aggregate. For example, a 10-point record for a survey that uses only five codes is a disagreement. It is logged in [issues.md](issues.md) and doesn't change the record.
- The script fails on any quote that doesn't match or isn't unique, any changed hash, and any document whose terms entry isn't cleared.

### 3.2 Two independent reads

**Set-up, fixed in phase 1:**
- One author writes the field definitions. They are reviewed before either prompt is written, so both reads work to the same definitions.
- The extractor's and checker's prompts are then written by different authors.
- The model for each role (listing, extractor, checker, tie-break) is named in phase 1 and recorded in every row of `reads.jsonl`.
- The listing of documents comes from the phase 2 inventory. That is a separate step, not the extractor.

**The reads:**
1. **The extractor** picks its document from the inventory's listing for the survey. It quotes the key fields, transcribes scans, derives the values and gives its English reading.
2. **The checker** is a separate session. It is given only:
   - the survey's identifier (program, country, wave, S020, S025);
   - the field definitions;
   - every document the inventory lists for the survey, as page images plus the text layer where there is one.

   It picks its own document, and never sees the extractor's answer. It reads the source in its own language, and records its own document, quote anchors, transcriptions, scale, mode, English reading and derived classifications.
3. **A script compares** the two reads. They agree on a field when:
   - **Quotes:** both name the same source, page and item anchor, and their spans overlap.
   - **Transcriptions:** both meet the quote rule, and the strings are within an edit-distance tolerance. The tolerance is tested on the known-answer set before the freeze.
   - **Derived values** (labels match, mode_class, wording_class, differs_from_master): they are equal. Since field definitions 1.6, scale_points and scale_codes are settled by the check against the data's F118 codes (3.1) in place of the second read.

   Both English readings are kept in `reads.jsonl`, but they aren't compared: only the derived classifications are.
4. **Agreement** on a key field makes it agent-checked.
5. **A disagreement** gets a tie-break: a third read, blind to both answers, made the checker's way. If two of the three reads agree, the field is agent-checked, and its history stays in `checks.jsonl`.
6. **Routing of what is still open.** The comparison script applies a fixed rule:
   - If the disputed value is an item number, a numeral, Latin-script or English text, or a document's identity, it goes to Allen's list.
   - Otherwise it is unassessed.
   - A three-way split is unassessed, whatever the value.

**Right-document gate.** Both reads must pick the same document by identity: the listing entry, title, country, wave and language, with a hash match as one signal. The gate also needs:
- the document to be the national questionnaire, not the master;
- its language to be a documented fieldwork language of the survey, from the method report or the interview-language variable, so a back-translation is rejected;
- the cover year, the wave and the documented fieldwork dates to agree with S020 and with S022–S023, read through pdt.load.

Every WVS survey in the frame has S022 and S023. Six EVS surveys don't: Canada 1982, Germany 1981, Iceland 1984, Norway 1990, Romania 1993 and Sweden 1982 (counted 2026-12-14). For these the gate falls back to the cover year and the wave. The dates and S020 come from the data, not from an agent, so this part of the gate doesn't depend on agents agreeing.

**Labels.** Each value carries a check status beside its basis (section 4.3):

| Check status | Meaning |
|---|---|
| agent-checked | Two of the agent reads agree, the extractor and checker directly or two of three after the tie-break |
| allen-checked | Settled by Allen from the disagreement list |
| unassessed | Still open after the tie-break and not routed to Allen, or a reader reported it couldn't reliably read the script or scan. No value is shown on the pages; both readings stay in the record |
| machine-only | Hash and quote checks pass, but no second read was made (never the case for a key field) |

### 3.3 Calibration, the pilot sample and what the bound means

**Calibration set.** About 20 WVS surveys are drawn across scripts: 9 other Latin-script, 4 English, 3 Cyrillic and 4 other scripts. They are kept out of the pilot's 60 and run before the freeze.
- Each survey gets an extractor read and a checker read as usual.
- Then one error is planted in each of the extractor's three key fields, so each planted survey-field has its own comparison. That is about 60 trials.
- **Plants run from gross to subtle:**
  - gross: the master's text in place of the national text, a 5-point scale written as 10, a document from the wrong year;
  - subtle: a near-synonym in the stem, a neighbouring item that shares the scale, a mode taken from another wave's report.
- A plant is caught if the comparison flags the field.
- If any plant is missed, the checker's prompt or the comparison is fixed once and rechecked on fresh calibration surveys drawn from the frame, if any are left. Otherwise the result is reported as it is.

**The pilot.** After the freeze, 60 WVS surveys are drawn in proportion to script from the 157 left in the frame: 31 other Latin-script, 12 English, 7 Cyrillic and 10 other scripts. The strata are provisional until the inventory. The draw is systematic within strata, sorted by region and era, from a committed seed. Every sampled survey gets both reads, and every survey gets them when the record is extended. The EVS gets the same design when GESIS is cleared.

**Reported for each key field:**

| Number | What it measures |
|---|---|
| Agreement rate on the first read | How well the extractor and checker work to the same definitions; share of the 60 |
| Planted-error bound | How often the checker misses an extractor's error of the kinds planted; from the calibration set |
| Found share | How often the field was found in the documents at all |
| Allen's list and unassessed | The count, by field and script |

**The bound statement** (method decision, 2026-12-14; it goes in the README, never on country pages):

> With no planted error missed, the upper bound (one-sided 95%) on the checker's miss rate is 5.5% if the 53 planted survey-fields are counted as independent trials, and 14% if each of the 20 calibration surveys is counted as one trial, since a survey's three fields share one checker read. The true figure lies between the two, nearer the second if a checker's misses cluster by survey. Either way it is a bound on missing errors like the ones we planted, not on how many records are wrong. Errors that two models make in common aren't measured at all.

**The page note** (written once here, and reused in 5.1):

> How this was checked: each entry was read from the publisher's document by an AI model, and read again by a second, separate AI read that didn't see the first. Where the two disagreed, a third read settled it if it agreed with one of them. No person checked the entries, except those marked as checked by Allen. We tested the checking by planting errors, and it caught them, but the test can't show how often AI reads make the same mistake. So an entry can be wrong even when the reads agree. Entries marked "not assessed" are ones the reads couldn't settle.

Where the checker really runs on a different model from the extractor, the note says "a second AI model" instead of "a second, separate AI read". Where a planted error was missed, the note says so.

### 3.4 Known-answer set

These are built first by the full process, and are removed from the frame before any draw:
- India's six surveys, from pdt-wvs's notes on F118. Those notes come from earlier agent reading of the WVS's documents, not from a person, so agreement is a consistency test, not proof.
- Korea 1990, and Venezuela 2021's questionnaire (outside the frame).
- Sweden 1996, and Hungary's EVS 1999 and WVS 1998. These are open questions (issues.md #1 and #6), not known answers: the record may add evidence, but they test nothing.

Where a record disagrees with pdt-wvs's notes, the coordinator finds which is wrong before the freeze. If pdt-wvs is wrong, it goes to issues.md. The set is also where the transcription tolerance is tested, and where the first agreement rate and length of Allen's list come from.

## 4. The record's format

### 4.1 Where it lives

A new directory, `measurement/`, in this repo, beside `estimates/` and built the same way:
- dataset.yaml, VERSION, CHANGELOG.md, LICENSE, NOTICE and a README;
- a JSON Schema;
- the scripts' outputs.

Its versions run on their own. Until a program's pilot passes, its quote, field and reading tables stay in `measurement/work/`, which is gitignored, because the repo's remote is public (section 8). Only the schema, the scripts and the terms are committed. Version 0.1 is the first release after a pass. The archived documents, OCR text and page images go in `data/questionnaires/`, which is gitignored. Nothing goes into pdt-wvs or pdt-evs.

### 4.2 Tables

| File | One row per | Holds |
|---|---|---|
| `terms.yaml` | host | URL, date read, quotes, status, basis, who decided and when (section 1's table) |
| `sources.jsonl` | archived document | id, survey ids, role (national, master, method, show card), language, script, scan or digital, URL, date fetched, how fetched, bytes, sha256, terms entry; for scans, the OCR engine and version and the page images' hashes |
| `quotes.jsonl` | quoted passage | id, survey, language version, source id, page, anchor, kind (text_layer or transcribed), the text, length, check result and script version |
| `ocr.jsonl` | OCR text, only where two transcriptions of a scan disagree | quote id, the OCR string, engine and version. Routing evidence only, never published as a value |
| `reads.jsonl` | read | survey, role (listing, extractor, checker, tie-break), the model named for that role, prompt id and hash, date, the document it picked, its own quote anchors, transcriptions, derived values and English reading |
| `fields.jsonl` | survey × field | the value, its basis, its check status, the ids of the quotes behind it (never the text again), the read ids that agree |
| `checks.jsonl` | check | survey, field, kind (machine, comparison, tie-break, routing, allen, scale against the data), date, result, note |
| `planted.jsonl` | planted error | calibration survey, field, error kind (gross or subtle, and which), caught or not |
| `sample.csv` | drawn survey | program, set (calibration or pilot), stratum, sort keys, seed |
| `tables/summary.csv` | survey | the derived values the pages and estimates use, each with `_basis` and `_check` columns beside it: wording_class, scale_points, scale_labels_match_master, mode_class, show_card, dk_offered, differs_from_master, plus iso3, program, year and survey to join surveys.csv |

### 4.3 Keeping the publisher's text apart from ours

Every value in `fields.jsonl` has one basis, saying where it comes from:

| Basis | Meaning | Example |
|---|---|---|
| quoted | the publisher's text, character for character, from a text layer, with source, page and anchor | the item in a born-digital questionnaire |
| transcribed | an agent's reading of a scanned page image, made without the OCR text | the item in a scanned 1990 questionnaire |
| derived | our reading of quoted or transcribed text, by a stated rule | scale_points = 10, from the quoted card |
| agent_reading | an agent's English rendering or judgment of meaning | the English of a Georgian item |
| corrected | the publisher's documents conflict or are wrong; we state which reading we take and why, with an issues.md link | method report and questionnaire disagree on the dates |
| not_found | searched for by the rule in section 2, and absent from the documents posted | Korea 1990's questionnaire, of which pdt-wvs found no copy |

It also has a check status (section 3.2): agent-checked, allen-checked, unassessed or machine-only. Quoted and transcribed values are never edited. A correction is a new row beside them.

### 4.4 Licence

- **Our part** is under CC BY 4.0, as Allen decided for Task 96's outputs on 2026-12-13. That covers the schema, derived values, corrections, flags and check results.
- **The quotes and transcriptions** are the publishers' text. They are included as short quotations with a citation to each document, and are not relicensed. NOTICE says so, and says the rights remain with each document's authors and publishers.
- **The agents' English readings** are translations of that text, so they are derivatives. NOTICE treats them like the quotes, not as CC BY.
- **What may be quoted.** Only what a field needs:
  - the item and its stem;
  - the scale labels and the card label;
  - the DK instruction;
  - one sentence each on mode and dates.

  That is a few hundred characters per survey, never a page or a whole battery. Neighbouring items are recorded by number and master code, not quoted (option 7.7). The check script caps each quote at 300 characters as a starting value. For EVS documents, whether category-A documents may be quoted at all is part of the GESIS reading (section 1.2).
- **Archived copies, OCR text and page images stay local** and are not redistributed, unless the WVS agrees to a deposit. The record publishes each document's URL, date and sha256 either way, so anyone can fetch the same file and rerun the check.
- **Depositing copies.** Allen decided on 2026-12-14 to ask the WVS whether we may deposit our archived copies alongside the public record, which would protect the hashes against a silent re-issue. Until they answer, copies stay local.
- **Citations.** Each publication of the record cites both trend files (as the README does), plus each document quoted. A citation of each publication goes to the EVS and WVS repositories, as CLAUDE.md requires.

### 4.5 Versions and the check script

`scripts/build_measurement.py` assembles `tables/summary.csv` from the JSONL files. `scripts/check_measurement.py` checks the following and exits non-zero on any failure:
- the schema, and every row's basis and check status;
- every quote, as in 3.1, wherever the local copies exist. Without them, it checks that hashes are recorded and reports that the quotes went unchecked;
- that every derived value cites quotes;
- that every agent-checked value names two agreeing reads with different read ids;
- that no key field is machine-only;
- that no quote is over the cap, and every item quote is unique on its page;
- that every source has a cleared terms entry;
- that the sample can be redrawn from its seed;
- that the models named for each role, the prompts, the field definitions, the transcription tolerance and the normalization rules match the frozen versions (section 6).

A new WVS or EVS release, or a new document, gives a new version, with a CHANGELOG note on what changed.

## 5. Use

### 5.1 The country pages

Each page gets a section "How the question was asked", as [country_pages.md](country_pages.md) section 6 left room for. It has one row per survey:
- the scale, the mode, the show card and the DK handling;
- the wording, in the fieldwork language, with the English labelled as the publisher's or as an agent's reading;
- a link to the document, with its citation.

Surveys whose record differs from the master on a key field are marked.

**What was checked, said plainly.** Every page and the README carry the page note from section 3.3, word for word. The bound statement goes in the README only, never on a country page. A key field that is unassessed shows no value on the page, only "not assessed"; both readings stay in the record.

**Decision (2026-12-14): no quotes on public pages until the pilot passes.** Until a program's pilot passes, its surveys show no quoted text on the pages.

### 5.2 The estimates' documented flags

[survey_flags.csv](../estimates/tables/survey_flags.csv) holds documented and model flags apart. The record would become the source for these documented flags:

| Flag | Rule (derived) | Relation to what exists |
|---|---|---|
| wording_variant | The item names a different concept from the master, such as behaviour in place of orientation. Only when agent-checked or allen-checked, and labelled with its check status | India 2001 and 2006 asked about physical relations between people of the same sex (pdt-wvs's note on F118); they are already excluded as odd_scale. By the same note, India's four used surveys asked "Homosexuality" on 1–10; the record would quote them and confirm or not |
| scale_variant | Fewer or more than ten points, or labels that differ from the master | Today's odd_scale flags (ODD_SCALE in ivs/explore.py; issues.md #4) rest on the code distribution and pdt-wvs's notes. The record adds the quotes for India. Korea 1990 stays not_found, flagged from the data alone. Venezuela 2021 is outside the 55 |
| mode_documented | The documented mode, where it differs from the data's mode variable or is self-administered | The 15 self_administered flags come from the data's mode variable ([mode_note.md](mode_note.md)). The record adds the documented mode; a disagreement is an issue, not a silent change |
| no_show_card, dk_offered | As named | New |
| date_documented | The documented fieldwork dates | The date_conflict flags already cite the EVS Method Overview for France and the UK 1990 |

Rules:
- Flags from the record name it as their source, with its version, the field and the check status.
- Model flags stay separate.
- No flag changes which surveys the estimates use. A change to ODD_SCALE or any exclusion is a separate decision, with a planning doc.
- **Covariates.** A survey-level covariate from the record (scale variant, mode, show card, DK offered) enters the time model only if a fit with it beats one without. The rule is fixed in advance in that later planning doc, for example PSIS-LOO by more than twice the standard error of the difference. That would be new. mode_note.md weighed the EVS 2017 parallel samples and a placebo check, and made no fit comparison.

### 5.3 Survey Data Recycling

Survey Data Recycling (SDR) documents harmonization and source-item properties across 23 projects, including WVS and EVS, at the level of the source variable. The record goes one level down: the quoted national text, the card and the mode of each survey. It cites SDR in its README, and links to SDR's entry for a survey where one exists. It doesn't copy SDR's codes. Comparing our derived scale values with SDR's would be a useful outside check. It needs SDR's terms recorded first, so it is left for after the pilot.

## 6. Order of work, effort and method decisions

### 6.1 Phases

The WVS runs now. The EVS runs the same phases once GESIS is cleared, with Allen doing its listing and fetching. Phase 0 is with another worker.

| Phase | Work | Who |
|---|---|---|
| 0. Terms | Save the WVS and EVS terms pages with hashes into `measurement/terms.yaml`. Confirm whether a WVS document download brings up the registration form (if so, stop). Main reads GESIS's terms once Allen has saved them | Another worker; main for GESIS |
| 1. Tools | Schema, `check_measurement.py`, the fetch log, the scan detector, the hyphen and NFKC tests. The field definitions (one author, reviewed), then the extractor's and checker's prompts (different authors). The models for each role, named. The comparison and routing script, and the scale check against the data | Agents |
| 2. Inventory | For each survey, list the documents the publisher posts: title, language, scan or digital. Listing pages only, nothing opened. A separate listing step, not the extractor. This fixes the strata, gives the checker its document list, and shows which surveys have no questionnaire | Agents (WVS); Allen for GESIS |
| 3. Known-answer set | Both reads for section 3.4's surveys; compare with pdt-wvs's notes; set the transcription tolerance | Agents, then the coordinator |
| 4. Calibration | Draw about 20 surveys across scripts; both reads; plant one error per key field (about 60 trials, gross and subtle); count catches; at most one fix and recheck on fresh surveys | Agents |
| 5. Freeze and draw | Freeze the models, prompts, field definitions, tolerance and normalization. Commit the sorted frame and seed, and draw the 60 from the 157 left | Agent |
| 6. Build and check | Both reads for the 60, tie-breaks, machine checks, the gate | Agents |
| 7. Allen's list | The disagreements a person can settle from the page | Allen |
| 8. Report | Per key field: the agreement rate, both planted-error bounds, the found share, the unassessed count and the list's length; extend or not | Worker, then Allen |

### 6.2 Effort

All figures are restated after phase 3, from the known-answer set.

| Item | WVS calibration (20 surveys) | WVS pilot (60 surveys) | Increment: the remaining 97 WVS surveys | EVS (after clearance) |
|---|---|---|---|---|
| Agent time, at about 30–60 minutes a survey for both reads and any tie-break, run in parallel | about 10–20 agent-hours, plus about 2–4 for re-comparing the planted copies | about 30–60 agent-hours | about 50–100 agent-hours | about the same as the WVS |
| Worker time | planting and scoring: about 1–2 days | tools, definitions, prompts and comparison script, 2–3 days; inventory, 1 day; report, 1 day | about 1 day | about 3–4 days |
| Allen's disagreement list, at 5–10 minutes an item | a few items, under an hour | about 5–15 items: 1–2 hours | about 10–25 items: 1–4 hours | about the same as the WVS |
| Allen: GESIS listing and fetching (listing about 3–5 h; 80–100 documents at 3–5 minutes, 4–8 h) | none | none | none | about 8–14 h, once |
| Calendar time | | about 3–4 weeks, calibration included | about 1–2 more | after GESIS is cleared and the documents are fetched |

The review's figure for the increment was 117 surveys (177 less the 60). It is 97 here because the 20 calibration surveys are also read in full.

**The list's length.** I estimated it as follows:
- Perhaps 10–20% of survey-fields disagree on the first read: scans, multilingual surveys, unclear mode statements.
- A tie-break settles most of those. Perhaps 2–5% of key survey-fields stay open, plus a few right-document cases.
- The routing rule in 3.2 sends item numbers, numerals, Latin-script or English text, and document identity to Allen. The rest become unassessed.

For the pilot's 180 key survey-fields, that gives about 5–15 items. These are guesses.

### 6.3 Method decisions and stopping rules (2026-12-14)

- **Terms.** Stop on a clear prohibition in any source's terms, record it here and drop that source. Stop the WVS fetch if a document download needs the registration form.
- **The bound.** One-sided 95% exact, on the checker's miss rate over the calibration plants, reported both per survey-field and by survey (the statement in 3.3). No second round at a stricter bound, and no finite-population correction.
- **A miss.** If a planted error is missed, fix the checker's prompt or the comparison once, and recheck on fresh calibration surveys from the frame if any are left. Otherwise report the bound as it comes out, and say so in the page note.
- **Agreement.** If the first-read agreement rate on a key field is below 80% in the pilot, stop and fix the extractor before going on. That many disagreements would mean the extraction, not the check, is the problem.
- **Unassessed.** If more than a fifth of the pilot's key fields end unassessed, report it and ask Allen whether the record is worth extending as it is.
- **Extension.** A program's record is extended to all its surveys if no planted error was missed (after at most one fix) and the agreement rule holds. The extension uses the frozen models, prompts and normalization. Any change to them after the pilot means a fresh planted-error run before more records are added.

## 7. Options and recommendations

| # | Choice | Options | Decision or recommendation |
|---|---|---|---|
| 7.1 | Frame | (a) the 55 countries' surveys, less the known-answer set; (b) every IVS survey with F118 | (a): it matches the estimates and the pages |
| 7.2 | Who checks | (a) independent agent reads, with Allen settling a short list; (b) a person checking a sample by hand | Decided (a), by Allen, 2026-12-14 |
| 7.3 | What the bound measures | (a) the checker's miss rate on errors planted in a separate calibration set, one per key field per survey; (b) the error rate, against a person's check | Decided (a), reported per survey-field and by survey. The README states its limits; the pages carry the plain note (3.3) |
| 7.4 | Sample | (a) about 20 calibration surveys, then 60 pilot surveys, both proportional by script, with both reads on every record; (b) a supplement for non-Latin scripts | (a): the agents read every script, so (b) is moot |
| 7.5 | After a miss | (a) one fix, rechecked on fresh calibration surveys if any are left, then report what comes out; (b) further rounds at a stricter bound | Decided (a) |
| 7.6 | Archived copies | (a) local only, publish hashes; (b) deposit with the record, if the WVS agrees | Ask the WVS (Allen, 2026-12-14); (a) until they answer |
| 7.7 | Neighbouring items | (a) by number and master code, quoted only where they differ from the master; (b) quoted in full | (a): it keeps the quotes short |
| 7.8 | Where | (a) `measurement/` in this repo; (b) a table in `estimates/`; (c) the dataset repos | (a): its own version and notice; (c) isn't ours to change |
| 7.9 | Format | (a) JSONL tables, with a derived CSV; (b) one YAML file per survey | (a): it matches the toolkit's metadata, and checks run row by row |
| 7.10 | Key fields | (a) wording, scale and mode, with the right document as a gate; (b) add show card and DK | (a): as acceptance_report.md sets; the others get the same reads |
| 7.11 | Other hosts | (a) publisher sources only in the pilot; (b) per-host terms, then use | (a): a survey whose publisher posts no questionnaire is recorded as not_found |
| 7.12 | Programs | (a) the WVS now, the EVS when cleared, each reported apart; (b) together | Decided (a) |
| 7.13 | Public quotes | (a) none on public pages or the public remote until the pilot passes; (b) show them during the pilot | Decided (a) |

## 8. Risks

| Risk | What could happen | Handling |
|---|---|---|
| Correlated agent errors | Two reads make the same mistake, so they agree and the error passes as agent-checked. Likelier still if both roles run on the same model | Different prompt authors; models named per role and recorded; reads from page images; a gate built on the data's dates; the scale checked against the data's codes; stated in the page note; not measured (3.3) |
| Planted errors unlike real ones | The catch rate overstates how well real errors are caught | Subtle plants beside gross ones (3.3); the limit is stated in the README's bound statement |
| Silent re-issue | The publisher replaces a document under the same name, so a published hash no longer matches what users download | Hash comparisons with pdt-wvs at fetch; the check script reports a mismatch as a re-issue, not a quote error; the deposit request to the WVS |
| A checker that isn't blind | The checker sees the extractor's answer and copies it | Separate sessions; the checker gets the documents and field definitions only; the script, not an agent, compares |
| Master wording from memory | An agent "knows" the master's wording and writes it in place of the national text, or compares against a remembered master | The master is quoted from the wave's master questionnaire like any document; the check script rejects a comparison without the master's quote ids |
| Quotes public too early | Quotes on the pages or the public remote before the pilot passes would spread unchecked text | No quotes on public pages, and the quote tables kept out of the committed tree, until a pass (5.1, 4.1) |
| Wrong-language documents | A back-translation or a translation for another country passes for the national questionnaire | The language gate in 3.2 |
| Agent checks read as human checks | A reader takes "checked" to mean a person checked it | The label is always "agent-checked"; the note on every page (5.1) |

## 9. Judgment calls for Allen

Calls 2 and 3 were decided on 2026-12-14 (section 10, addendum). One remains open:

1. **GESIS's terms.** GESIS blocks our scripts, so its terms can only be read by you. Would you open its Terms of Use page and its 2023 usage regulations in your browser and save both to `~/pdt-private/gesis_terms/`? Main will read them and decide whether agents may read the EVS questionnaires. Main will also decide whether we may quote from documents in GESIS's category A ("released for academic research and teaching") in a public record. If both are allowed, the EVS documents have to be listed and downloaded by you while logged in: about 8–14 hours, once.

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

### Addendum: Allen's decisions on the judgment calls (via main, 2026-12-14)

| Call | Decision | Effect on this plan |
|---|---|---|
| 1. GESIS's terms | Allen saves the two pages; main reads them and decides | Still open (section 9). EVS and GESIS stay blocked until then |
| 2. Who checks | "let's do what we can using agents that understand other languages, and let's keep this check reasonable -- let's not overdo it" | The checking is done by agents: an extractor and an independent checker that reads the source in its own language without seeing the extractor's answer, with a blind tie-break. Two agreeing reads make a value "agent-checked", never presented as checked by a person. Allen's only hand work is the short list of disagreements a person can settle from the page. "unassessed" is kept for disagreements and unreadable scripts or scans. The second round at 97.5%, the non-Latin supplement and the bilingual readers are dropped. The bound now covers the checker's miss rate on planted errors, with its limits stated (3.2, 3.3, 6) |
| 3. Copies | Ask the WVS whether we may deposit our archived copies alongside the public record | A draft request for Allen to send is in his private folder, outside the repo. Copies stay local until the WVS answers (4.4) |

The triage table above records the plan as it stood before this addendum. Where they differ (findings 1, 4, 14 and 15 on the hand-checked samples, rounds and effort, and finding 9's gloss_assisted basis), this addendum and the body govern. The findings on anchors, scans, the right-document gate, the schema split, the licence, terms and risks stand as fixed.

### Addendum: scoped re-review of sections 3 and 6 (2026-12-14)

A scoped cold review of aba39ff returned 10 findings; the coordinator accepted all of them. Kept modest, per Allen's "let's not overdo it".

| # | Finding | Decision | Where fixed |
|---|---|---|---|
| 1 | Blocking: plants on about 8 known-answer surveys reuse the same checker reads, so the trials cluster. With about 20 independent survey-fields the bound is about 14%, not 4.9%. Most plants were gross, the spread over scripts was impossible, and a rerun had nothing left to plant on | A calibration set of about 20 surveys across scripts, kept out of the 60 and run before the freeze. One plant per key field per survey, about 60 trials, gross and subtle. Both bounds reported: 4.9% per survey-field and 14% by survey, at zero misses. The "fewer than 1 in 20" wording is dropped. One fix, rechecked on fresh calibration surveys if any are left; otherwise report as is | 3.3, 6.1, 6.3, 7.3–7.5 |
| 2 | The checker took the extractor's documents | The checker gets every document the phase 2 inventory lists for the survey, made by a separate listing step, and picks its own | 3.2, 6.1 |
| 3 | Independence was asserted, not arranged | Models named per role in phase 1 and recorded in reads.jsonl; one author writes the field definitions, reviewed before either prompt; the page says "a second, separate AI read" unless the model really differs; 4.5 freezes the models | 3.2, 3.3, 4.2, 4.5 |
| 4 | "Agreement" was undefined | Quotes agree when they name the same source, page and item anchor with overlapping spans. Transcriptions agree within an edit-distance tolerance tested on the known-answer set | 3.2, 3.4 |
| 5 | A third session judging the meaning of English readings adds cost and another shared error | Dropped. Both readings kept in reads.jsonl; only the derived classifications are compared | 3.2 |
| 6 | The routing to Allen was a judgment, not a rule | Fixed rule in the comparison script. Item numbers, numerals, Latin-script or English text and document identity go to Allen; the rest is unassessed; a three-way split is unassessed | 3.2 |
| 7 | The page wording was described, not written, and the bound could leak onto pages | One page note, written in 3.3 and reused in 5.1, covering two-of-three agreement, the planted-error limits and correlated error. The bound only in the README. An unassessed key field shows no value on the page; both readings stay in the record | 3.2, 3.3, 5.1 |
| 8 | The scale could be checked against the data for free | scale_points compared with the distinct observed F118 codes per survey, through pdt.load; disagreements to issues.md | 2, 3.1 |
| 9 | OCR in every scan was unneeded, and the gate's reliance on S022/S023 wasn't checked | OCR only where the two transcriptions of a scan disagree. Counted through pdt.load: every WVS survey in the frame has S022/S023; six EVS surveys don't (Canada 1982, Germany 1981, Iceland 1984, Norway 1990, Romania 1993, Sweden 1982), and for them the gate falls back to the cover year and wave | 3.1, 3.2, 4.2 |
| 10 | The extension column read as a total | Relabelled as an increment. With the calibration set also read in full, the remainder is 97 surveys, about 50–100 agent-hours (the review's 117 and 60–120 predate the calibration set). Planted-error time restated; everything is restated after phase 3 | 6.2 |

## Calibration results (2026-12-14)

Twenty WVS calibration surveys were read twice: by the extractor (`measurement/prompts/extractor.md@0a59912`, about 19 minutes) and by the checker (sonnet, `checker.md@51daf05`, about 18 minutes, blind to both the original and the planted extractor reads). Both used field definitions 1.5. They were compared with `scripts/compare_reads.py` 1.5.0, with k frozen, and the page basis was set by detector 1.5.0 after eight basis appeals on form-box date pages were upheld (5d2e9da). The reads, plants and comparison outputs stay in the gitignored `measurement/work/`.

### Planted errors

The plants were made before the checker ran, one per key field per survey, from seed 7041 (section 3.3). Of the 60 planned, 53 were made before the checker ran and count toward the bound. The other 7 were mode plants on surveys where the extractor found no mode and no other-wave report stated one. The design's fallback was to make them from the checker's reading, but the checker also found no mode in all 7, so they could not be made at all. Fifteen of the 53 use the other variant of their field, mostly because an other-wave document could not be fetched or left the mode question blank. Each substitution is recorded with its reason.

| Field | Gross caught | Subtle caught | All |
|---|---|---|---|
| wording | 11 of 11 | 9 of 9 | 20 of 20 |
| scale | 10 of 10 | 10 of 10 | 20 of 20 |
| mode | 9 of 9 | 4 of 4 | 13 of 13 |
| All | 30 of 30 | 23 of 23 | 53 of 53 |

No plant was missed. Four catches came on a field where the two original reads already disagreed, so the comparison would have flagged the field without the plant. Per section 3.3 they still count as caught, but they say nothing about the checker's sensitivity. Without them, 49 of 49 were caught.

The four near-synonym plants sit on text-layer pages. Each was caught twice over:

| Check | Caught |
|---|---|
| Machine check (the quote is not the page's text at its span) | 4 of 4 |
| Comparison alone (the stem's text differs on the overlap; the original reads agreed on the stem) | 4 of 4 |

The two subtle plants on transcribed text that change the text differ by 4 and 12 edits, against a tolerance of 2. Two more keep the scale row's text and move only its anchor to the neighbouring item; the anchor caught both. The data's scale check (section 3.1) would also catch the five plants that change the number of points, and none of the others.

**Bounds.** One-sided 95% exact upper bounds on the checker's miss rate, at zero misses:

| Counting | Trials | Upper bound |
|---|---|---|
| Per survey-field | 53 | 5.5% |
| Per survey | 20 | 13.9% |
| Per survey-field, the four uninformative catches left out | 49 | 5.9% |

The statement in 3.3 used 60 survey-fields (4.9%). With 53 made, it reads 5.5% (restated in 3.3 on 2026-12-15).

### First-read agreement, without plants

| Field | Keys | Agree | Rate |
|---|---|---|---|
| wording | 21 | 14 | 67% |
| scale | 21 | 14 | 67% |
| mode | 20 | 18 | 90% |
| Other fields | 250 | 199 | 80% |

There are 21 wording and scale keys because Australia 2005 has two versions. The two reads chose the same document for every key field in all 20 surveys.

How the 16 key-field disagreements sort:

| Kind | wording | scale | mode | What |
|---|---|---|---|---|
| Definitions gap | 7 | 6 | 1 | stem_class for near-equivalent or self-completion stems (4); item_class for the standard term with a descriptive phrase (1); the item number and anchor for items with only a letter or a data-column number printed (2 wording, 1 scale); scale_labels_match_master for labels that name the same ends in other words (4); a card in a method bundle against a truncated printed row (1); whether "interviews were conducted by interviewers" is a statement of mode (1) |
| Reading error | 0 | 1 | 1 | Labels taken from a stem clause that does not tie the ends to codes (checker); a questionnaire's instruction to return it by post, which the definitions allow as a mode source, missed (checker) |
| Tool or basis | 0 | 0 | 0 | |

The 51 disagreements in other fields: 38 definitions gaps, of which about half follow from the key-field gaps above (the difference values and the anchors of the same items), the rest mostly the source of the fieldwork dates, the cover year, and whether an interviewer instruction differs from the master's; 9 reading errors (the master instruction quoted from the wrong battery on the same master page, 4; national-quote anchors and DK, 5); 4 tool or basis. The 4 are the extractor's dates on the surveys whose date pages moved to transcription after the extractor read them; they need re-reading under the new basis and are not reading errors.

Most of the false disagreement is in three derived judgments that the definitions leave open: stem_class, scale_labels_match_master, and the number of an item printed without one. Wording and scale fall below the 80% agreement rule of 6.3. That rule applies to the pilot, but the cause is the definitions, not the extractor.

### Tie-break and Allen's list

No tie-break read has been made. All 16 key-field disagreements would go to a tie-break. If the tie-break failed, the routing rule would send 12 to Allen's list and leave 4 unassessed (stem_class on a Chinese-script stem, and scale_labels_match_master on Cyrillic and Japanese labels). One of the 12, a mode found against not_found, rests on a Japanese quote, but the rule routes any found against not_found to Allen.

### The scale against the data

Run with `data_checks.check_scale`. Every survey shows all ten F118 codes, and every 10-point record agrees. Germany 2013 is the one case that matters. The questionnaire's code row prints 1 to 9, while the card (in the method report bundle) prints 1 to 10. The extractor took the card (10 points); the checker took the printed row (9 points). The data has 545 respondents at code 10, so the 9-point reading fails the check: the printed row is truncated and the card is what was asked. The check settles this disagreement in the extractor's favour.

### Time

| Step | Time |
|---|---|
| Extractor, 20 surveys | about 19 minutes |
| Checker, 20 surveys | about 18 minutes |
| Plants, basis appeals, detector 1.5.0 | 24 minutes |
| Comparison and this report | about 5 minutes |

That is a small fraction of 6.2's estimate of 10–20 agent-hours for the calibration.

### Shrinking the pilot

**What the calibration shows.**
- The checker missed none of 53 plants. The bound comes from calibration, not from the pilot, so the pilot adds nothing to it.
- The document choice agreed in every survey, and so did scale_points, apart from Germany's print error, which the data check settles. For points, the data check covers what a second read would add. Direction and labels it does not cover.
- No key field was always right. Mode agreed 18 of 20. Wording and scale disagree mostly on derived classes, not on quotes or values.
- The pilot's remaining job is to measure first-read agreement, the found share and the length of Allen's list. The calibration already gives these for 20 surveys. They are low on wording and scale, for reasons the definitions can fix.

**Options.**

| Option | For | Against |
|---|---|---|
| Keep 60 | Agreement to about ±12 points; the plan as decided | Measures definitions known to be loose |
| Fix the three gaps, then 30 | Tests the fixes under the 80% rule at about ±17 points; half the cost | Wider interval; strata of 2–4 surveys for Cyrillic and other scripts |
| Fix the gaps, no pilot | Cheapest; the bound doesn't need a pilot | The fixes are untested, and two key fields failed the agreement rule here |

**Recommendation.** Fix the three definitions gaps first: a rule for stem_class when a stem is adapted for self-completion or uses a near-equivalent verb; a rule for scale_labels_match_master when labels name the same ends in other words; and a rule for the number and anchor of an item printed with only a letter or a data-column number. Then run a pilot of 30, in proportion to script, to check that wording and scale reach 80%. Let the data check stand in for a second read of scale_points. These rule changes don't touch how a plant is caught (documents, anchors, quotes and values), so the planted-error result should still hold. The fix comes before the freeze, which 6.3 allows.

### Decision after calibration (Allen, via main, 2026-12-15)

Fix the rules, skip the pilot, and run every WVS survey. Field definitions 1.6 close the three gaps the calibration found, add the rule for an English version that respondents could choose (Canada 2020), and let the check against the data's F118 codes replace the second read for scale_points and scale_codes. The bound in 3.3 is restated as 5.5% from 53 survey-fields. Every WVS survey outside the calibration 20 and the known-answer set gets both reads, tie-breaks and the routing of 3.2. First-read agreement on wording and scale no longer gates the run; it is reported as the measure of whether 1.6 worked, and the run pauses for the coordinator if it is clearly under 80% after the first few dozen surveys.

### Full WVS run: documentation fetch stopped (2026-12-15)

The full run covers 157 WVS surveys: every WVS survey in the frame except the calibration 20 and the known-answer set. Their listings give 443 documentation files to fetch (national questionnaires, method reports, show cards, cover sheets and notes).

On 2026-12-15, around 18:00 UTC, the WVS site began answering every download request with an empty page of 1 byte, served as text/html. It was neither the registration form nor a bot challenge. A document that had downloaded normally the day before (doc 544) got the same empty answer, so we read this as the site refusing or throttling our downloads, not as missing files. We held 23 of the 443 files when it began, and 34 were refused; each refusal is logged in `measurement/work/fetch_stops.jsonl`. Only 7 of the 157 surveys have a national questionnaire on disk.

The fetch was stopped at once, and no attempt was made to get around the refusal: no other client, address, mirror or pace was tried. All fetching, probes included, is on hold until the coordinator says otherwise; the options (wait and resume slowly, Allen downloading in his own browser, or asking the WVS) are with main and Allen. The 11 refusals during the plant fetch the day before may have been the start of the same thing rather than missing files.

Reads go ahead only for surveys whose listed documents are all on disk: Argentina 2006 and Poland 1989.

**Tie-break.** The tie-break read uses the checker's prompt (`measurement/prompts/checker.md`) on opus: a different prompt from the extractor's and a different model from the checker's (sonnet). Approved by the coordinator on 2026-12-15.
