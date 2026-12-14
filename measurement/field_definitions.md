# Field definitions for the measurement record (draft)

Task 11, phase 1. Draft of 2026-12-14 by purple, for review before any prompt is written. One author writes these definitions; the extractor's and the checker's prompts are then written by different authors, and both reads work to this document ([plan](../planning/measurement_record.md), section 3.2). It defines what each field is, where it is looked for, what values it takes and what counts as an error. It doesn't say how a reader should go about the work, which is for the prompts.

Nothing here is taken from a questionnaire. No document was read to write it.

## 1. What a record is

One record per survey, as [surveys.csv](../estimates/tables/surveys.csv) identifies it: program and S025 (for example WVS:81998, Albania 1998). The item is F118, "Justifiable: Homosexuality", which the master questionnaires ask on a scale from 1 to 10.

The item has a different source variable in each wave. pdt-wvs's record for F118 gives them, from the Common EVS/WVS Dictionary:

| Wave | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Source variable | V197 | V307 | V197 | V208 | V202 | V203 | Q182 |

These are the master's variable names, not necessarily the numbers printed in a national questionnaire. A reader finds the item in the national questionnaire by its place and content, and records the number as printed there (section 4.5).

A survey fielded in several languages has one record, with one entry per language version for the fields marked "per version" below.

## 2. Conventions for every field

### 2.1 Documents

A read uses only documents the phase 2 inventory lists for the survey and the master questionnaires listed for its wave, as archived in `data/questionnaires/wvs/` with their sha256 in `measurement/work/sources.jsonl`. A document is named by its WVS document id.

| Role | What it is |
|---|---|
| national questionnaire | The questionnaire used in the field, in a fieldwork language of the survey |
| master | The wave's master questionnaire, posted on the wave's own listing |
| method report | Any document in the listing's "Sampling & Methodology" section: methodology questionnaire, study description, technical report, sample design, field report, country report |
| show cards | Cards posted as a separate document |
| back-translation | A translation of the national questionnaire back into English. Never a source for the wording or the scale; it may help a reader find the item |

### 2.2 Bases

Every value has exactly one basis ([plan](../planning/measurement_record.md), section 4.3).

| Basis | Use it for |
|---|---|
| quoted | Text copied character for character from a document's text layer |
| transcribed | Text read from the page image of a scanned page, or of a page whose text layer is broken |
| derived | A value obtained from quoted or transcribed text by a rule in this document |
| agent_reading | An English rendering, or a judgment of meaning |
| corrected | A value that departs from the documents because they conflict or are wrong, with the reason |
| not_found | The value was searched for by the rule in 2.5 and isn't in the documents |

### 2.3 Quotes

Each quote records the document id, the page (1-based, as the PDF numbers it), the kind (text_layer or transcribed), and an anchor.

- For a text-layer quote, the anchor is the start and end character offsets in the page's normalized text: `pdftotext -raw`, then `scripts/measurement_text.py` version 1.0.0 (NFKC, the line-end hyphen rule, whitespace collapsed). The quote must occur exactly once on its page.
- For a transcribed quote, the anchor is the item number as printed, or for a quote without one, the nearest item number above it on the page.
- The item quote includes the item's number or code as printed.
- The scale quote is on the same page as the item, or on the show card the item names.
- A quote is at most 300 characters. Quote only what a field needs: the item and its stem, the scale and card labels, the DK instruction, and one sentence each on mode and dates. Neighbouring items are recorded by number and master code, never quoted.

A transcription copies what the page shows, in its own script, without correcting spelling, expanding abbreviations or translating. Characters that can't be read are written as `[?]`, one per character.

### 2.4 Statuses

Each field has a status in each read:

| Status | Meaning |
|---|---|
| found | The field's value was found, with its quotes |
| not_found | Searched for by the rule in 2.5 and absent |
| cannot_read | The reader can't reliably read the script, the scan or the page |

A reader who isn't sure of a reading in a script it reads poorly reports cannot_read. A guess presented as found is an error; cannot_read is not.

### 2.5 Searching before not_found

A key field is not_found only after this search: every document listed for the survey (national questionnaires, method reports, show cards) is searched for the item's number as printed if known, for the wave's master variable name, and for the battery the item sits in. For mode and dates, every method report and the first pages of each national questionnaire are searched.

### 2.6 What counts as an error in a key field

- A quote that isn't the item, scale or mode statement it claims to be: a neighbouring item, the master in place of the national text, or a back-translation.
- A derived value that the quotes don't support.
- not_found when the documents do state the value.
- A value from the wrong survey, year or language version.
- For a survey with several language versions, an error in any version. Each error counts once for the survey.

A field correctly recorded as not_found, or reported as cannot_read, is not an error.

## 3. The right document

The national questionnaire chosen for the wording and the scale must meet all of these:

- It is listed for this survey, and is not the master.
- Its language is a fieldwork language of the survey, as the method report or the interview-language variable gives it. A document in another language is rejected, since it may be a back-translation.
- Its cover year, wave and any stated fieldwork dates agree with the data: the wave, S020, and S022 to S023. `scripts/data_checks.py` applies the tolerances: a cover year from two years before the start of fieldwork to its end, and fieldwork dates within a month of S022 to S023.

Where the survey posts several national questionnaires, each is classified:

| Kind | Treatment |
|---|---|
| Language versions | One entry per version, for the fields marked "per version" |
| Split ballots or versions A and B | The item's entry comes from each ballot that asks it; a ballot that doesn't ask it is recorded as such |
| Annotated or coded copies | Usable if they are the national text; the annotation itself is not quoted |

A read records the document it chose for each field, and why it set aside any other national questionnaire listed.

If no national questionnaire is listed, the wording and the scale are not_found for the national text. The master's text is never put in their place.

## 4. Key fields

### 4.1 Wording (per version)

**What it is.** The item as asked: its stem (the question or instruction that introduces the battery) and the item's own text.

| Sub-field | Basis | Holds |
|---|---|---|
| wording_original | quoted or transcribed | The stem and the item, in the fieldwork language, with the item number as printed |
| wording_en_publisher | quoted | The publisher's own English for this survey, only where the survey's documents print one (an English-language questionnaire, or an English version beside the national one). Not the master |
| wording_en_agent | agent_reading | The reader's English rendering of wording_original, labelled as such |
| wording_class | derived | How the national item compares with the master's item, from the two texts (below) |

The stem and the item may be on different pages; each is a separate quote with its own anchor.

**wording_class**, judged against the master's item for the same wave, quoted from the master (never from memory):

| Value | When |
|---|---|
| same_as_master | The item names the same thing as the master's item, in a direct rendering |
| same_concept_different_words | Different words, the same concept: a synonym, a more formal or colloquial term, or a change in grammar |
| different_concept | The item names a different concept, such as a behaviour in place of an orientation, or a broader or narrower group |

The judgment is made in the fieldwork language, reading the national text against the master. The English renderings are aids and are not compared between reads.

**Errors.** A neighbouring item's text; the stem of another battery; the master's text or a back-translation given as wording_original; an item from a ballot or version the survey didn't use for this respondent group.

### 4.2 Scale (per version)

**What it is.** The response scale the item uses, as printed with the item or on its show card.

| Sub-field | Basis | Holds |
|---|---|---|
| scale_quote | quoted or transcribed | The scale as printed: its codes and the labels attached to them |
| scale_points | derived | The number of substantive response points (codes for don't know, refusal or no answer excluded) |
| scale_codes | derived | The codes printed, in order |
| scale_labels | quoted or transcribed | The labels as printed, each with the code it is attached to (usually the two ends) |
| scale_direction | derived | low_is_never (the lowest code carries the "never justifiable" end), low_is_always, or other |
| scale_labels_match_master | derived | true if the labels and their direction mean the same as the master's, false if not |

**Cross-check with the data.** scale_points is compared with the distinct F118 codes observed in the survey (`scripts/data_checks.py`). A code left unused between well-used codes, or a code above scale_points, is a disagreement. It is logged in [issues.md](../planning/issues.md), and doesn't change the record.

**Errors.** A scale from a neighbouring battery; the master's scale where the national card differs; a count that includes the DK code; a direction read the wrong way round.

### 4.3 Mode

**What it is.** How the interviews were done, for the survey as a whole.

| Sub-field | Basis | Holds |
|---|---|---|
| mode_quote | quoted or transcribed | One sentence stating the mode, from the method report, a technical sheet or the questionnaire's header |
| mode_class | derived | One of the values below |
| mode_shares | derived | Shares by mode where the documents state them, as printed |

| mode_class | When |
|---|---|
| face_to_face_paper | Interviewer present, paper questionnaire (PAPI) |
| face_to_face_computer | Interviewer present, computer (CAPI, tablet) |
| face_to_face_unspecified | Interviewer present, medium not stated |
| telephone | Interviewer by telephone (CATI) |
| self_completion | Respondent completes alone: mail, web, or paper left with the respondent |
| mixed | More than one of the above for different respondents; mode_shares gives them where stated |

**Order of sources.** A method report of the same survey first, then a technical sheet, then the national questionnaire's header or instructions. A document of another survey or wave of the same country is never a source.

**Cross-check with the data.** mode_class is compared with mode_code and selfadm in surveys.csv. A disagreement is logged in issues.md.

**Errors.** A mode from another wave's or another country's report; a planned mode stated in a proposal where the report says what was done; mixed when the report gives one mode.

## 5. Other fields

These get the same two reads, but aren't part of the reported bound.

| Field | Sub-fields and values | Source | Notes |
|---|---|---|---|
| Show card (per version) | show_card: yes, no, not_stated; card_label as printed; card_text_given: yes or no | National questionnaire | yes only if the questionnaire names a card for this item or its battery |
| Position (per version) | item_number as printed; battery (its number or label as printed); place_in_battery (1-based); before and after: the master variable names of the neighbouring items | National questionnaire, with the master | Neighbours are recorded by name, not quoted |
| Fieldwork dates | start and end, as precise as the document gives them (year, month or day); quote of one sentence | Method report | Compared with S022 to S023; a disagreement goes to issues.md |
| Language versions | each language the survey was fielded in, with its source; each version the publisher posts, by document id | Method report; the inventory | The inventory's languages come only from titles, so the method report decides |
| Don't know (per version) | dk_handling: on_card, read_out, volunteered_only, not_stated; dk_code as printed | National questionnaire | Compared with dk_pct in surveys.csv |
| Differences from the master | for each of wording, scale, labels, card, order and instructions: same, differs, or not_assessed, with the quotes behind it | National questionnaire and master, both quoted | Derived; the master is quoted from the wave's master document |
| Documents | each document used, with its id, sha256 and role | Fetch log | Part of the gate |

## 6. The master

The master for a wave is a document on the wave's own listing. Where a wave posts several (wave 5: a root version, a non-OECD split version and OECD ballots A and B), the master for a survey is the one its national questionnaire follows, judged from the order and numbering of the battery; if that can't be told, the root version. A read records which master it used.

## 7. What is not compared between reads

The English renderings (wording_en_agent) are kept with each read, but aren't compared. Only the quotes, their anchors and documents, and the derived values are.

## 8. Open points for the review

1. Whether wording_class needs a fourth value for an item asked with a different stem but the same item text.
2. Whether mode should record the mode of the item's battery where a survey mixed modes by section. The plan treats mode as a survey-level field.
3. The transcription tolerance in `scripts/compare_reads.py` (5% relative edit distance) is provisional until it is tested on the known-answer set.
4. Whether a stem shared by the whole battery should be quoted for every survey, or only where it differs from the master. Quoting it every time adds characters but makes the wording check complete.
