# Field definitions for the measurement record

Task 11, phase 1. Draft of 2026-12-14 by purple, revised the same day after a cold review: all 12 findings accepted (section 11). The extractor's and the checker's prompts are written from this document by different authors, and both reads work to it ([plan](../planning/measurement_record.md), section 3.2). It says what each field is, where it is looked for, what values it takes and what counts as an error. It doesn't say how a reader should go about the work, which is for the prompts.

Nothing here is taken from a questionnaire. No document was read to write it. The formats are in [schema/read.schema.json](schema/read.schema.json); `scripts/compare_reads.py` applies the comparison rules of section 8.

## 1. What a record is

One record per survey, as [surveys.csv](../estimates/tables/surveys.csv) identifies it: program and S025 (for example WVS:81998, Albania 1998). The item is F118 of the WVS trend file, as pdt-wvs's record for F118 describes it. Each read finds the item in the wave's master questionnaire and in the survey's national questionnaires, and quotes it from both.

A survey can post several national questionnaires: language versions, ballots, or versions for parts of the sample. Fields that can differ between them are recorded once per national document, keyed by its document id (section 2.1).

## 2. What both reads receive

The coordinator gives both reads the same inputs, and nothing else:

| Input | Source |
|---|---|
| The survey's identifier: program, country, wave, S020 and S025 | surveys.csv and pdt.load |
| S022 and S023 (fieldwork start and end, year and month), and the interview languages | `measurement/work/survey_inputs.csv`, aggregates per survey read through pdt.load. pdt-wvs has no interview-language variable yet ([issues.md](../planning/issues.md), 9), so that column is empty for now |
| Every document the phase 2 inventory lists for the survey, and the masters posted for its wave | `data/questionnaires/wvs/`, with id and sha256 in `measurement/work/sources.jsonl` |
| For each page of each document, its basis: text_layer or transcription | `measurement/work/page_basis.jsonl`, set by the scan detector (`scripts/pdf_textlayer.py`). A read can't override it (section 3.3) |
| This document | |

### 2.1 Field keys

| Key | One per |
|---|---|
| wording@<doc_id>, scale@<doc_id>, gate@<doc_id>, show_card@<doc_id>, position@<doc_id>, dk@<doc_id>, differences@<doc_id> | National document used |
| mode, item_mode, dates, language_versions | Survey |
| wording@none, scale@none | Survey, only when no national document is listed (status not_found, reason no_national_document) |

The set of keys a read records is part of its answer. A version that one read records and the other doesn't is a disagreement on that key.

## 3. Conventions for every field

### 3.1 Documents

| Role | What it is |
|---|---|
| national questionnaire | The questionnaire used in the field, in a fieldwork language of the survey |
| master | A master questionnaire posted on the wave's own listing |
| method report | A document in the listing's "Sampling & Methodology" section: methodology questionnaire, study description, technical report or technical sheet, sample design, field report, country report |
| show card | A card printed in the questionnaire or posted as its own document |
| back-translation | A rendering of the national questionnaire into English, made for the publisher. Never a source for any field |

### 3.2 Bases

Every value has exactly one basis ([plan](../planning/measurement_record.md), section 4.3).

| Basis | Use it for |
|---|---|
| quoted | Text copied character for character from a page whose basis is text_layer |
| transcribed | Text read from the image of a page whose basis is transcription |
| derived | A value obtained from quoted or transcribed text by a rule in this document |
| agent_reading | An English rendering, or a judgment of meaning |
| corrected | A value that departs from the documents because they conflict or are wrong, with the reason |
| not_found | Searched for by the rule in 3.6 and not in the documents |

### 3.3 Quotes and their roles

Each quote has a role, a document id, a page (1-based, as the PDF numbers it), a kind, the text and an anchor. Each role occurs at most once in a field key.

| Role | Field | Starts | Ends |
|---|---|---|---|
| stem | wording | The first word of the sentence that introduces the item's battery and names what the respondent rates | The end of the sentence that holds the word naming the response dimension. Interviewer instructions and printed codes are left out |
| item | wording | The item's number as printed | The end of the item's own text, before its codes or the next item's number |
| master_item | wording | As item, in the master the read uses | As item |
| scale | scale | The first substantive code or its label, on the show card where one is posted, otherwise as printed with the item | The last substantive code or its label. Codes for don't know, refusal and no answer are left out |
| scale_precodes | scale | The codes printed beside the item in the questionnaire, where a card is the scale's source | As scale |
| master_scale | scale | As scale, in the master the read uses | As scale |
| mode | mode | The sentence that states how the interviews were done | Its end |
| dates | dates | The sentence that states the fieldwork dates | Its end |
| cover_year | gate | The year as printed on the document's cover or first page | The year |
| doc_country, doc_language, doc_kind | gate | The words on the cover or first page that name the country, the language, and what the document is | Their end |
| card_label | show_card | The card's label as printed | Its end |
| dk | dk | The instruction or code for don't know | Its end |
| publisher_english | wording | The publisher's English for the item, where the survey's own documents print one beside the national text | As item |

Quotes copy what the page shows, in its own script, without correcting spelling, expanding abbreviations or translating. In a transcription, a character that can't be read is written `[?]`. A quote is at most 300 characters. Neighbouring items are recorded by number, never quoted.

**Anchors.**
- A quote of kind text_layer is anchored by its start and end offsets in the page's normalized text: `pdftotext -raw`, then `scripts/measurement_text.py` (version 1.0.0). It must occur exactly once on its page.
- A transcribed quote is anchored by an item number: the item's own for item and scale; for a stem, the first item number of the battery; for a show card, its label.
- An item number is recorded as printed, then compared without punctuation or spaces, keeping any letter prefix: "V 197." and "V197" are the same anchor.
- The scale quote may sit on the item's page, on the page that heads the item's battery, or on the show card the item names.

**Page basis.** Each page's basis is set before either read and is binding. A page set to text_layer is quoted from its text layer. If that layer turns out garbled on the page the read needs, the field is reported as cannot_read with the reason "text layer garbled". It is not transcribed instead.

### 3.4 Statuses

| Status | Meaning | Must carry |
|---|---|---|
| found | The value was found, with its quotes | The quotes |
| not_found | Searched for by the rule in 3.6 and absent | A reason: no_national_document, absent_from_documents or not_asked_in_this_ballot; the ids of the documents searched |
| cannot_read | The item was located, but the reader can't reliably read the script, the scan or the text layer there | The document id, the page and the reason |

cannot_read is used only after the item is located: a reader who can't find the item searches by 3.6 and reports not_found. A guess presented as found is an error; cannot_read is not. unassessed is never a read's status: it is what the comparison assigns to a field it can't settle (section 8). The calibration report gives the rate of cannot_read by script.

### 3.5 Formats

Integers for counts and codes, JSON booleans for yes-or-no values, dates as YYYY, YYYY-MM or YYYY-MM-DD, as precise as the document. Mode shares are numbers from 0 to 1, or null where not stated. The schema gives every format.

### 3.6 Searching before not_found

A key field is not_found only after this search: every document listed for the survey (national questionnaires, method reports, show cards) is searched for the item's text as the master gives it, rendered in the fieldwork language, and for the battery the item belongs to. For mode and dates, every method report and the first pages of each national questionnaire are searched. The read lists the documents it searched.

### 3.7 What counts as an error in a key field

- A quote that isn't the item, scale or mode statement it claims to be: a neighbouring item, the master's text given as national, or a back-translation.
- A derived value that the quotes don't support.
- not_found when the documents do state the value, or not_found with the wrong reason.
- A value from the wrong survey, year or language version.
- An item recorded as found in a ballot or version that doesn't ask it, or as not asked in one that does.
- For a survey with several versions, an error in any version. Each error counts once for the survey.

A field correctly recorded as not_found, or reported as cannot_read, is not an error.

## 4. The right document (gate@<doc_id>)

For each national document a read uses, it records what the document says about itself, each quoted from the cover or first page:

| Sub-field | Role | Compared with |
|---|---|---|
| doc_country | doc_country | The survey's country |
| doc_year | cover_year | S020, and S022 to S023 |
| doc_language | doc_language | The interview languages, where the data give them; otherwise the method report |
| doc_kind | doc_kind | National questionnaire, not master, not back-translation |

Where the cover doesn't state one of these, the sub-field is not_found with reason absent_from_documents. `scripts/data_checks.py` applies the data side: a cover year from two years before the start of fieldwork to its end, and documented fieldwork dates within a month of S022 to S023.

Rules for choosing:
- A document of another country or another wave is set aside, even when the survey's listing posts it, and logged in set_aside with the reason.
- A document whose language isn't a fieldwork language of the survey is set aside as a possible back-translation. So is any document that renders the national questionnaire into English for the publisher, whatever its title. A document whose title, cover or header calls it a translation or an English version stays a back-translation unless the method report states that interviews were done in English with it.
- A document in a fieldwork language counts as national even where its text matches the master's word for word.
- Every national document listed and not used goes in set_aside, as `{doc_id, reason}`.

If no national questionnaire is listed, wording@none and scale@none are not_found with reason no_national_document. The master's text is never recorded in their place.

## 5. Key fields

### 5.1 Wording (wording@<doc_id>)

| Sub-field | Basis | Holds |
|---|---|---|
| stem (quote) | quoted or transcribed | Always required, bounded as in 3.3 |
| item (quote) | quoted or transcribed | The item, with its number as printed |
| master_item (quote) | quoted | The same item in the master the read uses (section 7) |
| item_class | derived | The national item against the master's item |
| stem_class | derived | The national stem against the master's stem |
| wording_class | derived | The more severe of item_class and stem_class |
| wording_en_publisher | quoted | The publisher's English for this survey's item, where the survey's documents print one beside a non-English national text. null for a national text in English. Not the master |
| wording_en_agent | agent_reading | The reader's English rendering of the stem and item, labelled as such |

item_class and stem_class take these values, from least to most severe:

| Value | When |
|---|---|
| same_as_master | A direct rendering of the master's text |
| same_concept_different_words | Different words for the same concept |
| different_concept | The national text names a different concept from the master's |

The judgment is made in the fieldwork language, reading the national text against the master's. The English renderings are aids, and are not compared between reads.

### 5.2 Scale (scale@<doc_id>)

| Sub-field | Basis | Holds |
|---|---|---|
| scale (quote) | quoted or transcribed | From the show card where one is posted for the item, otherwise as printed with the item |
| scale_precodes (quote) | quoted or transcribed | Where the scale comes from a card: the codes printed with the item in the questionnaire |
| master_scale (quote) | quoted | The scale in the master the read uses |
| scale_points | derived | Integer: the number of substantive response points |
| scale_codes | derived | Integers: the substantive codes, in printed order |
| scale_direction | derived | as_master: the lowest code carries the meaning the master gives its lowest code. reversed_from_master: it carries the meaning of the master's highest code. other: the labels don't tie the lowest and highest codes to the two ends of the master's scale, for example labels only in the middle, no labels, or labels that don't run from one end to the other |
| scale_labels_match_master | derived | Boolean: the labels and their codes mean the same as the master's |
| scale_conflict | derived | Boolean: the card and the precodes differ |

The scale's points are later compared with the F118 codes observed in the survey (`scripts/data_checks.py`). That comparison is the script's, not the reads'.

### 5.3 Mode (mode)

One key per survey.

| Sub-field | Basis | Holds |
|---|---|---|
| mode (quote) | quoted or transcribed | An explicit statement of how the interviews were done |
| mode_class | derived | One of the classes below |
| mode_conflict | derived | Boolean: two sources state different modes |
| mode_shares | derived | Shares by class, 0 to 1, where stated; null otherwise. Not compared |

| mode_class | When |
|---|---|
| face_to_face_paper | Interviewer present, paper questionnaire |
| face_to_face_computer | Interviewer present, computer or tablet |
| face_to_face_unspecified | Interviewer present, medium not stated |
| telephone | Interviewer by telephone |
| self_completion | The respondent completes the questionnaire alone: by mail, on the web, or on paper left with them |
| mixed | The documents state that, by design, different respondents were interviewed in different modes, such as a face-to-face sample and a web sample, or a choice of mode offered to respondents. A few interviews completed another way and given as exceptions don't make a survey mixed. Nor does self-completion of a section within an interview; that is recorded in item_mode |

**Evidence.** Only an explicit statement of the mode counts. A questionnaire's layout or format (interviewer instructions, routing, a card) is not evidence of the mode.

**Sources.** A method report of the same survey, including a technical sheet, then the national questionnaire's header or instructions. A document of another survey or wave is never a source. Where two sources state different modes, the method report's is taken; both are quoted (the second in a field note), mode_conflict is true, and the conflict is logged.

**item_mode** (not a key field): where the documents state that the item's battery was asked in a different mode from the rest of the interview (for example a self-completion section), its class, quoted. Otherwise not_found with reason absent_from_documents.

## 6. Other fields

These get the same two reads and comparison, but aren't part of the reported bound.

| Key | Sub-fields | Source | Notes |
|---|---|---|---|
| show_card@<doc_id> | show_card: yes, no or not_stated; card_label (quote); card_text_given: boolean | National questionnaire | yes only if the questionnaire names a card for this item or its battery |
| position@<doc_id> | item_number as printed; battery as printed; place_in_battery (integer, 1-based); before and after: the item numbers of the neighbouring items | National questionnaire | Neighbours by number, not quoted |
| dates | start and end (formats in 3.5); the dates quote | Method report | Compared with S022 to S023; a disagreement goes to issues.md |
| language_versions | each fieldwork language, with its quote; each version the publisher posts, by document id | Method report; the inventory | The inventory's languages come only from document titles |
| dk@<doc_id> | dk_handling: on_card, read_out, volunteered_only or not_stated; dk_code (integer, as printed); the dk quote | National questionnaire | Compared with dk_pct in surveys.csv |
| differences@<doc_id> | for each of wording, scale, labels, card, order and instructions: same, differs or not_assessed, with the quotes behind it | National questionnaire and master | Derived |

## 7. The master

A read records master_doc_id: the master its national document follows, judged from the order and numbering of the item's battery, or "undetermined" where it can't tell. Where it is undetermined, every comparison with the master (item_class, stem_class, wording_class, scale_direction, scale_labels_match_master) is a list with one entry per master posted for the wave, each giving the master's document id and the value. The master's text is always quoted from a master document, never supplied from memory.

## 8. How two reads are compared

`scripts/compare_reads.py`, version 1.1.0:
- The set of field keys is compared; a key one read lacks is a disagreement on it.
- Within a key: the status, and for not_found the reason; the document; the set of quote roles; each quote; master_doc_id; the derived values.
- Text-layer quotes agree when they are on the same document and page, their spans overlap by at least 80% of the shorter span, and their text on the overlap is the same.
- Transcribed quotes agree when they are on the same document and page with the same anchor, and differ by at most max(2 characters, k × length) edits, with k set per role.
- English renderings and mode shares are kept, never compared.
- A read that breaks a rule here (a role twice, a quote kind against the page basis, a not_found without its reason or documents, a cannot_read without its document, page and reason) disagrees with every other read on that key.

k is set per role on the known-answer set's transcriptions and frozen before the calibration reads. Until then the script marks its values provisional.

## 9. Open points

None left from the review (section 11, finding 12). New ones go here.

## 10. Versions

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-14 | First draft |
| 1.1 | 2026-12-14 | After the cold review (section 11) |

## 11. Review and triage (2026-12-14)

A cold review of the first draft (6bad4ff) returned 12 findings; the coordinator accepted all of them.

| # | Finding | Decision | Where |
|---|---|---|---|
| 1 | Blocking: per-version fields had no key, and the comparison collapsed quotes by role | Per-version keys wording@<doc_id> and scale@<doc_id> (and the other per-version fields); the set of keys is compared; mode stays one key per survey; quotes are matched role by role, never collapsed | 2.1, 8; compare_reads.py |
| 2 | Blocking: quote roles had no boundaries | A role table with start and end for each role; each role at most once per key; text-layer overlap at least 80% of the shorter span | 3.3, 8; compare_reads.py |
| 3 | Blocking: the reads could see different data, and the gate had no field | Both reads get the same data-side inputs (S020, S022, S023, interview languages) from survey_inputs.csv; gate@<doc_id> with doc_country, doc_year, doc_language and doc_kind, each quoted; the three rules on another country or wave, back-translations, and a fieldwork-language document that matches the master | 2, 4; data_checks.py; issues.md 9 |
| 4 | The page basis was the reader's choice | The scan detector sets text_layer or transcription per page; both reads get it and can't override it; a garbled layer is cannot_read with reason "text layer garbled" | 2, 3.3; pdf_textlayer.py writes page_basis.jsonl |
| 5 | Anchors were loose | Item numbers as printed, compared without punctuation or spaces, letter prefix kept; a stem's anchor is its battery's first item number; the scale may sit on the item's page, the battery head's page or the named card | 3.3; compare_reads.py |
| 6 | The scale's source was unclear | The card first, where one is posted; scale_precodes as a second quote; scale_conflict where they differ; "other" direction defined; "usually the two ends" dropped | 5.2 |
| 7 | Master roles and formats were missing | master_item and master_scale roles, master_doc_id; integers, JSON booleans, mode_shares 0 to 1 or null and not compared; formats in the schema | 3.3, 3.5, 5, 7; schema/read.schema.json |
| 8 | The draft gave hints toward particular answers | Removed: the scale's range, the item's label as a search string, a worked example of a different concept, the default to one master version, and the master variable name as a search term. The master is "undetermined" where it can't be told, with comparisons against each posted master | 1, 3.6, 5.1, 7 |
| 9 | Statuses were underspecified | cannot_read needs document, page and reason, and only after the item is located; not_found carries a reason and the documents searched, and the reason is compared; unassessed is never a read's status; cannot_read rates by script are reported | 3.4; compare_reads.py |
| 10 | Mode evidence and conflicts | Only explicit statements count; a questionnaire's format isn't evidence; the method report wins a conflict, both are quoted, mode_conflict is set and the conflict logged; "mixed" defined; source roles fixed | 5.3. The definition of mixed was written from the coordinator's summary of the review |
| 11 | English and set-aside documents | wording_en_publisher is null for a national text in English; set_aside lists each unused national document with its reason; the ballot error reworded | 3.7, 4, 5.1 |
| 12 | Open points | Settled as the review recommended: item_class and stem_class, with wording_class the more severe; mode_class at survey level plus a non-key item_mode; tolerance max(2 characters, k × length) per role, with k set on the known-answer set and frozen before calibration; the stem always required, cut at a sentence boundary that keeps the response-dimension word | 3.3, 5.1, 5.3, 8, 9 |
