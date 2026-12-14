# Measurement record pilot: plan

Task 11 (PublicDataToolkit Task 96, step 3, Output 2). Written 2026-12-14 by green. This is a plan only: nothing is built, no questionnaire has been downloaded or read, and nothing here quotes one. The only pages read for it are the terms pages in section 1. A cold review and its triage come next.

The record says, for each survey that asks F118 ("Justifiable: Homosexuality", 1–10), how that survey asked it, quoted from the publisher's documents. PublicDataToolkit's [acceptance_report.md](../../PublicDataToolkit/planning/acceptance_report.md) ("Output 2: the measurement record") sets its aim and its verification rules. This plan works them out against our survey list.

## 0. Scope and frame

The frame is the surveys in [../estimates/tables/surveys.csv](../estimates/tables/surveys.csv) that asked F118.

| | WVS | EVS | All |
|---|---|---|---|
| Surveys in surveys.csv | 189 | 138 | 327 |
| Not asked (Italy 2009 EVS; Peru 2006, Turkey 1996 and 2001 WVS) | 3 | 1 | 4 |
| In the frame | 186 | 137 | 323 |
| of which used in the estimates | 183 | 137 | 320 |
| of which odd_scale, not used (India 2001 and 2006, South Korea 1990) | 3 | 0 | 3 |

The frame covers 55 countries, 1981–2023. The unit of the record is one survey, as surveys.csv's `survey` column identifies it (program and S025). A WVS and an EVS survey of the same country and year are two records. A survey fielded in several languages has one record with one entry per language version.

Out of the frame: IVS surveys of the countries outside the 55 (Venezuela 2021, the fourth ODD_SCALE survey, is one), other items, and A124_09. The pilot's error bound speaks for this frame only.

## 1. Step zero: the terms of each source

The rule is Allen's standing one: comply with what the terms require; where they are silent, proceed on a dated basis; stop on a clear prohibition. Terms that couldn't be read are not silence.

### 1.1 What the terms say

Read 2026-12-14. The WVS and EVS pages were fetched with curl and saved to a scratch directory, not the repo. Each quote below was checked as a string against the saved page's text. Phase 0 (section 6) saves them again under the record's own sources, with hashes.

| Source | Page read | What it says | Status |
|---|---|---|---|
| WVS documentation (worldvaluessurvey.org) | [AJDownloadLicense.jsp](https://www.worldvaluessurvey.org/AJDownloadLicense.jsp), the conditions shown with each download (sha256 85d1b204…) | "These data files are available without restrictions, provided: a) that they are used for non-profit purposes; b) correct citations are provided and sent to the World Values Survey Association for each publication of results based in part or entirely on these data files; c) the data files themselves are not redistributed". Nothing on documentation, questionnaires, quotation or automated access | Cleared, on a dated basis |
| WVS, as above | [WVSContents.jsp?CMSID=intconduse](https://www.worldvaluessurvey.org/WVSContents.jsp?CMSID=intconduse), the only terms page in the [site map](https://worldvaluessurvey.org/WVSSiteMap.jsp) (sha256 d353d2b9…) | "The data are available without restrictions, provided that 1. They are used for non-profit purposes 2. Data files are not redistributed 3. Correct citations are provided wherever results based on the data are published." Footer: "Copyright @2020 World Values Survey Association". robots.txt allows every user agent | As above |
| EVS documentation (europeanvaluesstudy.eu) | [surveys/data-access/](https://europeanvaluesstudy.eu/surveys/data-access/) (sha256 1e5a74c0…) | "Data and documentation of EVS are customized according to the Data Usage Terms of GESIS." "Publications based on EVS data should acknowledge this by means of a bibliographic citation." Footer: "Copyright © 2026 European Values Study". The site has no terms page of its own; the EVS's documents are served by GESIS | Blocked on GESIS's terms (main, 2026-12-14) |
| GESIS (search.gesis.org, the EVS's archive) | [gesis.org/en/institute/data-usage-terms](https://www.gesis.org/en/institute/data-usage-terms) and the [usage regulations of 2023-06-30](https://www.gesis.org/fileadmin/upload/Datenservices/Nutzungsbedingungen/2023-06-30_Usage_regulations.pdf) | Not read. Both answered curl, a fetch tool and headless Chrome with a Cloudflare block on 2026-12-14, as the terms page did for pdt-evs on 2026-12-09. What is known: the ZA7503 page Allen saved on 2026-12-09 (pdt-evs dataset.yaml) gives access category "A - Data and documents are released for academic research and teaching", with a login, a stated purpose and agreement to GESIS's Terms of Use. Search-engine summaries of GESIS's announcement of new terms (also blocked) say the 2023 revision concerns, among other things, cloud and AI services. That is hearsay until a person reads the terms | Blocked until read (main, 2026-12-14) |
| GESIS ZACAT | [re3data r3d100010371](https://www.re3data.org/repository/r3d100010371) (record updated 2026-08-17) | "The ZACAT server is EOL and has been taken offline", offline since 2023-01-24; it points to the variable search on search.gesis.org | Not a source. GESIS search is covered by the GESIS row |
| National questionnaires hosted elsewhere (national teams, universities, other archives) | None read | Each host has its own terms. A host is added to this table, with its terms read and quoted, before anything is fetched from it | Not cleared; one decision per host |

### 1.2 What follows for each source

- **WVS: cleared.** The conditions bind the data files and are silent on documentation. Basis (2026-12-14): reading, archiving locally and quoting short passages with citation, for non-profit research, is allowed. This is main's reading for pdt-wvs on 2026-12-09, which also allowed a hosted model to read the documentation. The copyright notice means we quote and don't republish the documents (section 4.4).
- **EVS and GESIS: blocked until the terms are read (main, 2026-12-14).** No EVS or GESIS downloads, and no quoting from EVS documentation, until then. The Cloudflare page is a bot challenge, so no further way around it is tried, archive mirrors included. Allen is asked to save the two pages in his browser to `~/pdt-private/gesis_terms/`; main then re-decides pdt-evs's "llm_processing" and records the dated basis. Nothing seen prohibits the use, but the terms are unread, and they reportedly address AI services, which is exactly how agents would read the documents. Allen opens the Terms of Use and the 2023 regulations in his browser and saves them. A worker records them here and classifies them. pdt-evs's "llm_processing: allowed" (2026-12-09) was decided without reading them, so the reading should go to main as well.
- **Blocked: none so far.** No clear prohibition was found.
- **Other hosts:** outside the pilot, unless a survey's only questionnaire is there (option 7.11).

### 1.3 How documents are fetched, later

1. Plain HTTP where the page allows it: the WVS terms pages answered curl.
2. A headless browser next. The WVS's documentation pages serve documents through a page script (pdt-wvs sources.yaml), so they need one.
3. By hand last, by Allen, with the exact clicks recorded. GESIS blocks scripts with Cloudflare and needs Allen's login, so EVS documents come this way. A worker never logs in as Allen.

Each fetch records the URL, the date, the bytes, the sha256 and the terms entry it relies on. The WVS's documents already fetched for pdt-wvs (India, Venezuela, the Korea and Finland result files) are fetched again for the record. Their hashes are then compared with pdt-wvs's sources.yaml, as a free consistency check.

## 2. What the record holds for each survey

| Field | What it holds | Typical source | Key field |
|---|---|---|---|
| Wording | The item and its stem, in the fieldwork language, quoted; an English version, quoted if the publisher gives one, otherwise a model gloss marked as an aid | National questionnaire | Yes |
| Scale | Number of points, the codes, the labels as printed, and their direction | National questionnaire, show card | Yes |
| Mode | How the interviews were done: face to face (paper or computer), phone, mail, web, mixed, with shares if stated | Method report, technical sheet, EVS Method Information; the questionnaire's header | Yes |
| Show card | Whether a card was used for the item, its label, and whether the card text is given | National questionnaire | No |
| Position | The item's number, its battery, its place in the battery, and the master codes of the items before and after it | National questionnaire | No |
| Fieldwork dates | Start and end as documented | Method report | No |
| Language versions | Each language the survey was fielded in, and which versions the publisher posts | Method report, document list | No |
| Don't know | Whether DK was on the card, read out, or recorded only if volunteered, and its code | National questionnaire | No |
| Differences from the master | Wording, scale, labels, card, order or instructions that differ from the wave's master questionnaire | Derived: the national against the master | No |
| Documents | Every document used, with its role (national questionnaire, master, method report, show cards) | Fetch log | Gate |

**Key fields.** Wording, scale and mode, as acceptance_report.md sets. The right document is a gate for all of them: a wrong document makes every key field of that survey wrong. Other fields are machine-checked like the key fields, but carry no error-rate threshold (option 7.10).

**What counts as an error** in a key field, judged by the hand checker against the archived document:
- a quote that isn't the item, scale or mode statement it claims to be, such as a neighbouring item, the master in place of the national text, or a back-translation;
- a derived value (such as the number of points or the mode class) that the quotes don't support;
- "not found" when the document does state it;
- a value from the wrong survey, year or language version.

A field recorded as "not found" that truly isn't in the documents is correct. Model glosses are aids, so a poor gloss is logged but isn't an error.

**Cross-checks with the data.** Three fields have a counterpart in our aggregate tables: the mode (mode_code and selfadm in surveys.csv), the fieldwork dates (S022–S023, and the date_conflict flags), and DK (dk_pct). A disagreement between the documents and the data is logged in [issues.md](issues.md) in the usual form, not settled in the record.

## 3. Verification

### 3.1 Machine-checked quotes

- Every quote is stored with the id of the archived document, the page, and the document's sha256.
- `scripts/check_measurement.py` extracts the page's text with a pinned tool. It normalizes both strings (Unicode NFC, whitespace collapsed, line-end hyphens joined) and checks that the quote is a substring. The normalization rules are versioned.
- **Scans.** The check runs against OCR text, with the OCR engine, its version and its language pack recorded, and the page image is kept with its own hash. OCR can be wrong where the image is right. So a scanned quote holds two strings: the OCR match, which the script checks, and the reading of the image. Where they differ the field is marked for the hand check, whether or not it falls in the sample.
- The script fails on any quote that doesn't match, any changed hash, and any document without a terms entry that is cleared.

### 3.2 Right-document check

A second agent gets only the survey's identifier (country, year, program, S025) and a prompt written separately from the first agent's. It finds the national questionnaire in the publisher's listing on its own. Then it reports whether the hash matches the first agent's document. It also reads the cover and first pages for country, year, language and national rather than master. The two prompts are stored, with their hashes, and each record names the prompt that made it.

A disagreement goes to the hand-check queue, whether or not the survey is in the sample. Agreement between the agents is not counted as verification: only the hand check feeds the error rate.

### 3.3 The hand-checked sample

**The bound.** The pilot passes a key field if the one-sided 95% exact (Clopper–Pearson) upper bound on its error rate is below 5%.

| Errors found in the field | Surveys needed |
|---|---|
| 0 | 59 |
| 1 | 93 |
| 2 | 124 |
| 3 | 153 |

So the sample is 60 surveys, each checked for all three key fields. With zero errors the bound is 4.9%. One error at 60 fails the field (bound 7.7%). A finite-population correction for 323 surveys would allow 53 (option 7.4). We don't use it, because the record is meant to extend to new surveys.

**Strata.** Errors cluster by language and script, and by scanned against born-digital documents. The strata come from the document inventory (phase 2), which records each survey's primary language, script and whether the document is a scan. Before the inventory, the country's main fieldwork language is a proxy:

| Stratum (proxy) | Countries | WVS | EVS | Frame | Proportional share of 60 | Allocated |
|---|---|---|---|---|---|---|
| Latin script, English | AUS, CAN, GBR, IRL, NGA, NZL, PHL, USA, ZAF | 35 | 13 | 48 | 9 | 10 |
| Latin script, other languages | 37 countries | 93 | 101 | 194 | 36 | 24 |
| Cyrillic | BGR, BIH, BLR, MKD, RUS, SRB, UKR | 22 | 19 | 41 | 8 | 13 |
| Other scripts | ARM, CHN, GEO, IND, JPN, KOR, TWN | 36 | 4 | 40 | 7 | 13 |
| All | 55 | 186 | 137 | 323 | 60 | 60 |

- Non-Latin scripts are oversampled, because errors are likeliest there. The unweighted bound is conservative for the frame if the oversampled strata are the error-prone ones. The report gives both the unweighted bound and the stratum-weighted error estimate.
- Within each stratum the draw is systematic, after sorting by region, then era (1981–1999: 139 surveys; 2000–2009: 90; 2010–2023: 94), then program. That spreads the sample over the four regions, the decades and both programs without more cells. Scans fall mostly in the early era, so the era sort spreads them too.
- The seed and the sorted frame are committed before any record is built, so the draw can't be tuned.
- Countries with versions in several languages (Belgium, Switzerland, Canada, the Baltic states with Russian versions, India, South Africa, Nigeria) are checked for every version posted. Each survey counts once toward the 60.

**The known-answer set.** These surveys are chosen, not drawn, and are not counted in the 60:
- India's six surveys, Korea 1990 and Venezuela 2021's questionnaire, which pdt-wvs's notes on F118 already describe from the WVS's documents;
- Sweden 1996, Hungary EVS 1999 and WVS 1998, from issues.md #1 and #6.

The agents build them first. If a record disagrees with what pdt-wvs already found, the process is fixed before the sample is built.

**Who checks, and how long.**
- The checker opens the record beside the archived document at the cited page and confirms the right document, the wording, the scale and the mode, using a fixed form.
- For a script the checker can't read, the check is of identity and place: the same glyph string, at the item's number and position in the battery, with the scale's numerals and the right cover. What the words mean rests on the bilingual spot-check (3.4).

| Stratum | Minutes per survey | Surveys | Hours |
|---|---|---|---|
| English | 8 | 10 | 1.3 |
| Latin, other languages | 12 | 24 | 4.8 |
| Cyrillic | 15 | 13 | 3.3 |
| Other scripts | 20 | 13 | 4.3 |
| Total | | 60 | about 14, plus an hour of setup |

A second round (section 6) costs the same again. Allen or a delegate does it (judgment call 2). An agent can't: the point is a check that doesn't share the agents' errors.

### 3.4 Translations

- English text is evidence only where the publisher printed it: an English questionnaire, or an English version the publisher posts.
- A model's translation is stored in a separate field, labelled "aid: model gloss" with the model's name and the date. It is never used to derive a value, and never shown without that label.
- A wording-variant flag (section 5) never rests on a gloss alone.
- **Bilingual spot-check.** Where a reader is available, three to five languages, about five surveys each, preferring languages from the sample and those with a variant flag. The reader confirms that the quoted text is the item, judges whether it carries the master's meaning, and grades the gloss. This is about 30 minutes per language. It isn't part of the bound; its findings are reported beside it.

## 4. The record's format

### 4.1 Where it lives

A new directory, `measurement/`, in this repo, beside `estimates/` and built the same way:
- dataset.yaml, VERSION, CHANGELOG.md, LICENSE, NOTICE and a README;
- a JSON Schema;
- the tables.

Its version runs on its own, starting at 0.1 for the pilot. The archived documents, OCR text and page images go in `data/questionnaires/`, which is gitignored. The analysis repo isn't the dataset repos, so nothing goes into pdt-wvs or pdt-evs. If main later wants the record there, that is main's call.

### 4.2 Tables

| File | One row per | Holds |
|---|---|---|
| `sources.jsonl` | archived document | id, survey ids, role (national, master, method, show card), language, script, scan or digital, URL, date fetched, how fetched, bytes, sha256, terms entry; for scans, the OCR engine and version and the page images' hashes |
| `terms.yaml` | host | URL, date read, quotes, status (cleared, decision, blocked), basis, who decided and when (section 1's table) |
| `quotes.jsonl` | quoted passage | id, survey, language version, field, source id, page, quote, for scans the image reading, length, check result and script version |
| `fields.jsonl` | survey × field | the value, its basis, the ids of the quotes behind it, who or what made it, the date |
| `glosses.jsonl` | gloss | quote id, English text, model, date, label "aid" |
| `checks.jsonl` | check | survey, field, kind (machine, right_document, hand, bilingual), who (agent and prompt id, or person), date, result, note |
| `sample.csv` | sampled survey | stratum, sort keys, seed, round |
| `tables/summary.csv` | survey | the derived values the pages and estimates use: wording_class, scale_points, scale_labels_match_master, mode_class, show_card, dk_offered, differs_from_master, documents_found, verified, plus iso3, program, year and survey, so it joins surveys.csv |

### 4.3 Keeping the publisher's text apart from ours

Every value in `fields.jsonl` has one basis:

| Basis | Meaning | Example |
|---|---|---|
| quoted | the publisher's text, character for character, with source and page | the item in the fieldwork language |
| derived | our reading of quoted text, by a stated rule | scale_points = 10, read from the quoted card |
| corrected | the publisher's documents conflict or are wrong, and we state which reading we take and why, with an issues.md link | method report and questionnaire disagree on the dates |
| aid | a model gloss; never evidence | the English gloss of a Georgian item |
| not_found | searched for and absent from the documents posted | Korea 1990's questionnaire, which pdt-wvs found no copy of |

Quoted values are never edited. A correction is a new row with basis "corrected" beside the quote, never a change to the quote.

### 4.4 Licence

- Our part: CC BY 4.0, as Allen decided for Task 96's outputs on 2026-12-13. That covers the schema, derived values, corrections, flags, glosses and check results.
- **The quotes** are the publishers' text. They are included as short quotations with a citation to the document, and they are not relicensed. NOTICE says so, and names the WVS Association's and the EVS's copyright.
- **What may be quoted.** Only what a field needs: the item, its stem, the scale labels, the card label, the DK instruction and one sentence on mode or dates. That is a few hundred characters per survey, never a page or a whole battery. Neighbouring items are recorded by number and master code, not quoted (option 7.7). The check script enforces a length cap per quote, 300 characters as a starting value.
- **Archived copies, OCR text and page images stay local** and are not redistributed, even where the WVS's silence would allow it (option 7.6). The record publishes each document's URL, date and sha256, so anyone can fetch the same file and run the check.
- **Citations.** Each publication of the record cites both trend files (as the README does), plus each document quoted. A citation of each publication goes to the EVS and WVS repositories, as CLAUDE.md requires.

### 4.5 Versions and the check script

`scripts/build_measurement.py` assembles `tables/summary.csv` from the JSONL files. `scripts/check_measurement.py` checks the following and exits non-zero on any failure:
- the schema, and every row's basis;
- every quote, as in 3.1, wherever the local copies exist. Without them it checks the hashes are recorded and says that quotes were not checked;
- that every derived value cites quotes, every gloss is labelled an aid, and no quote is over the cap;
- that every source has a cleared terms entry;
- that the sample can be redrawn from its seed;
- that the hand-check tallies give the stated bounds.

A new WVS or EVS release, or a new document, gives a new version with a CHANGELOG note on what changed.

## 5. Use

### 5.1 The country pages

Each page gets a section "How the question was asked", as [country_pages.md](country_pages.md) section 6 left room for. One row per survey shows:
- the wording in the fieldwork language, with the English labelled as the publisher's or as a model gloss;
- the scale, the mode, the show card and the DK handling;
- a link to the document, with its citation.

Surveys whose record differs from the master on a key field are marked. Until the pilot passes, the section is labelled a pilot and shows only surveys whose record has been checked by hand.

### 5.2 The estimates' documented flags

[survey_flags.csv](../estimates/tables/survey_flags.csv) holds documented and model flags apart. The record would become the source for documented flags of a new kind:

| Flag | Rule (derived) | Relation to what exists |
|---|---|---|
| wording_variant | The item names a different concept from the master, such as behaviour in place of orientation | India 2001 and 2006 asked about physical relations between people of the same sex (pdt-wvs's note on F118); they are already excluded as odd_scale. India's four used surveys asked "Homosexuality" on 1–10 per the same note; the record would quote them and confirm or not |
| scale_variant | Fewer or more than ten points, or labels that differ from the master | Today's odd_scale flags (ODD_SCALE in ivs/explore.py; issues.md #4) rest on the code distribution and pdt-wvs's notes. The record adds the quotes for India; Korea 1990 stays "not_found", flagged from the data alone. Venezuela 2021 is outside the 55 |
| mode_documented | The documented mode, where it differs from the data's mode variable or is self-administered | The 15 self_administered flags come from the data's mode variable ([mode_note.md](mode_note.md)). The record adds the documented mode; a disagreement is an issue, not a silent change |
| no_show_card, dk_offered | As named | New |
| date_documented | The documented fieldwork dates | The date_conflict flags already cite the EVS Method Overview for France and the UK 1990; the record would hold those quotes |

Rules for this:
- Flags from the record name it as their source, with its version and the field. Model flags stay separate.
- No flag changes which surveys the estimates use. A change to ODD_SCALE or any exclusion is a separate decision, with a planning doc.
- **Covariates.** A survey-level covariate from the record (scale variant, mode, show card, DK offered) enters the time model only if a fit with it beats one without, by a rule fixed in advance in that later planning doc (for example PSIS-LOO, by more than twice the standard error of the difference). mode_note.md did this for self-administered mode.

### 5.3 Survey Data Recycling

Survey Data Recycling (SDR) documents harmonization and source-item properties across 23 projects, including WVS and EVS, at the level of the source variable. The record goes one level down: the quoted national text, the card and the mode of each survey. It cites SDR in its README, and links to SDR's entry for a survey where one exists. It doesn't copy SDR's codes. Comparing our derived scale values with SDR's is a useful outside check, but it needs SDR's terms recorded first, so it is left for after the pilot.

## 6. Pilot scope, order of work and stopping rules

| Phase | Work | Who |
|---|---|---|
| 0. Terms | Save the WVS and EVS terms pages with hashes into `measurement/terms.yaml`. Allen saves GESIS's Terms of Use and 2023 regulations from his browser; a worker records and classifies them | Worker; Allen for GESIS |
| 1. Build the tools | Schema, `check_measurement.py`, the fetch log, the OCR pipeline, both agent prompts, the hand-check form | Agents |
| 2. Inventory | For all 323 surveys, list the documents each publisher posts: title, language, scan or digital. Listing pages only, nothing opened. This sets the strata and shows which surveys have no questionnaire | Agents (WVS); Allen's browser for GESIS listings |
| 3. Known-answer set | Records for the surveys in 3.3, compared with pdt-wvs's notes and issues.md. Fix the process until they agree | Agents, then the coordinator |
| 4. Draw | Commit the sorted frame and the seed; draw 60 | Agent |
| 5. Build | Records for the 60: fetch, quote, derive, gloss, machine check, right-document check | Agents; Allen fetches the GESIS documents by hand |
| 6. Hand check | The 60, on the form; disagreements from 3.1 and 3.2 too | Allen or a delegate |
| 7. Bilingual spot-check | Three to five languages | Readers Allen finds |
| 8. Report | Errors per key field, bounds, error classes, time spent; extend or not | Worker, then Allen |

**Order of surveys.** WVS surveys are cleared now; EVS surveys wait for GESIS.
- The draw is over all 323, and the WVS part is built first.
- If GESIS isn't cleared by the time the WVS part is done, the pilot reports a WVS-only frame (186 surveys), with its own 60-survey draw made in phase 4 alongside, and the claim limited to the WVS. The EVS waits.

**Stopping rules.**
- Stop on a clear prohibition in any source's terms. Record it here and drop that source.
- **A key field fails** if it has any error in the 60. Then the errors are classified and the process fixed (prompt, OCR, normalization or form). All records are rebuilt, and a fresh 60 is drawn from surveys not yet checked by hand.
- At most two rounds. If a field still fails after round two, the record is published as a pilot for the hand-checked surveys only, and not extended.
- If five errors in one field turn up before the 60 are done, stop the round early: the process is broken, and checking further wastes the checker's time.
- If the right-document agent and the builder disagree on more than one survey in ten in phase 5, stop before the hand check and fix the inventory.
- **The checker's time** is capped at about 35 hours over both rounds. If the cap is reached first, stop and report.
- The record is extended to all 323 surveys only if all three key fields pass. The extension's records get the machine and right-document checks, plus hand checks of any record whose two agents disagree.

## 7. Options and recommendations

| # | Choice | Options | Recommendation |
|---|---|---|---|
| 7.1 | Frame | (a) the 323 surveys in the 55 countries; (b) every IVS survey with F118; (c) WVS only | (a): it matches the estimates and the pages. (c) is the fallback if GESIS isn't cleared |
| 7.2 | Sampling unit | (a) one sample of surveys, all key fields checked in each; (b) a separate sample per field | (a): the same 60 serve all three fields and the right-document gate, at a third of the cost |
| 7.3 | Allocation | (a) oversample non-Latin and Cyrillic; (b) proportional | (a), with the weighted estimate reported beside the bound |
| 7.4 | Bound | (a) one-sided 95% exact, no correction: 59; (b) with the finite-population correction: 53; (c) two-sided 95%: 73 | (a): it is what acceptance_report.md meant by "about 60", and it holds as the record grows |
| 7.5 | After a failure | (a) fix, rebuild, draw a fresh 60, at most two rounds; (b) extend the same sample to 93 or 124 | (a): an error found should change the process, and a sample built before the change doesn't measure the new one |
| 7.6 | Archived copies | (a) local only, publish hashes; (b) ship the WVS documents, whose terms are silent | (a): nothing is lost, since anyone can fetch and check, and it is the same rule for both publishers |
| 7.7 | Neighbouring items | (a) by number and master code, quoted only where they differ from the master; (b) quoted in full | (a): it keeps the quotes short |
| 7.8 | Where | (a) `measurement/` in this repo; (b) a table inside `estimates/`; (c) the dataset repos | (a): its own version and licence notice; (c) isn't ours to change |
| 7.9 | Format | (a) JSONL tables plus a derived CSV; (b) one YAML file per survey | (a): it matches the toolkit's metadata, and checks run row by row; the summary CSV is for users |
| 7.10 | Key fields | (a) wording, scale, mode, with the right document as a gate; (b) add show card and DK | (a): as set in acceptance_report.md; the others are machine-checked and reported |
| 7.11 | Other hosts | (a) publisher sources only in the pilot; (b) per-host terms, then use | (a): a survey with no questionnaire from its publisher is recorded as "not_found"; other hosts come after the pilot |
| 7.12 | Hand checker | (a) Allen; (b) a delegate; (c) bilingual delegates per script | Allen's call (judgment call 2) |

## 8. Judgment calls for Allen

1. **GESIS's terms.** Will you open GESIS's Terms of Use and its 2023 usage regulations in your browser and save them? Scripts are blocked. They reportedly cover AI services, and the EVS documents can't be read by agents until they are read. If they clear it, the EVS questionnaires also have to be downloaded by you, logged in. How many is known after the inventory.
2. **Who checks by hand.** About 15 hours for 60 surveys, and as much again if a second round is needed. Will you do it, or name someone? And should we find bilingual readers for a few languages, and which?
3. **A WVS-only pilot.** If GESIS can't be cleared soon, is a pilot of the WVS surveys alone worth running, with the EVS later?
4. **The threshold.** Does the rule in section 6 stand: 60 surveys, zero errors per key field, at most two rounds, then stop?
