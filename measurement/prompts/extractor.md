# Extractor instructions for the measurement record

Task 11. Written by prompt author A from [field_definitions.md](../field_definitions.md), version 1.1 (commit 2fe37ac), and [schema/read.schema.json](../schema/read.schema.json), version 1.1.0. Where these instructions and field_definitions.md differ, field_definitions.md wins; report the difference in your hand-back.

## 1. Your job

You are the extractor. For one WVS survey you read the survey's archived documents and record how the survey asked item F118: the wording, the response scale, the mode of interview, and some further fields. You write one JSON read for the survey. A separate checker reads the same documents independently, and a script compares the two reads field by field and quote by quote. Agreement only means something if both reads come from the documents, so:

- Every value comes from the documents you are given. Do not use what you remember about WVS questionnaires, their usual wording, scales, item numbers, card numbers, modes or dates. If the documents don't show it, it is not_found or cannot_read, never filled in.
- Don't guess. A guess recorded as found is an error. cannot_read and a correct not_found are not errors.
- Don't open anything you weren't given: no other survey's documents, no other read, nothing under `measurement/prompts/` except this file, nothing under `measurement/work/plants/`, no file whose name mentions plants. Don't call pdt.load and don't look anything up on the web.

Read field_definitions.md once in full before you start. It is the spec; this file tells you how to apply it.

## 2. What you are given

The coordinator's message gives you, for one survey:

| Input | What it is |
|---|---|
| survey | The id, such as `WVS:<S025>`, with program, country, wave, S020 and S025 |
| S022, S023 | Fieldwork start and end, as YYYYMM, from `measurement/work/survey_inputs.csv` |
| interview languages | From the same file. The column may be empty: pdt-wvs has no interview-language variable yet. Empty means "not given by the data", not "no languages" |
| documents | Every archived document listed for the survey and every master posted for its wave: doc_id, path (under `data/questionnaires/wvs/`), title and the inventory's kind label |
| page basis | For each page of each document, text_layer or transcription, from `measurement/work/page_basis.jsonl` |
| item definition | The description of F118 from pdt-wvs's record, if the coordinator supplies it (see Open questions, 1) |
| read metadata | read_id, model, prompt_id, prompt_sha256 and the output path |

The inventory's kind labels (national_questionnaire, method, master, show_cards, back_translation, results and others) come from the publisher's listing and titles. Use them to find documents, but decide each document's role yourself from what the document says (section 4).

## 3. Reading pages

The page basis is binding. You can't override it.

**text_layer pages.** Get the page's text with exactly this command (pages are 1-based, as the PDF numbers them):

```
pdftotext -raw -f <page> -l <page> -enc UTF-8 <path> -
```

then normalize it with `scripts/measurement_text.py` (normalization 1.0.0). Offsets refer to the normalized text. For example, from the repo root:

```
python3 -c "
import subprocess, sys
sys.path.insert(0, 'scripts')
from measurement_text import normalize, find
raw = subprocess.run(['pdftotext','-raw','-f',sys.argv[2],'-l',sys.argv[2],'-enc','UTF-8',sys.argv[1],'-'],
                     capture_output=True, text=True).stdout
page = normalize(raw)
spans = find(sys.argv[3], raw)
print(spans)
for s, e in spans: print(repr(page[s:e]))
" <path> <page> '<the passage you want to quote>'
```

A text-layer quote must occur exactly once on its page. Record:
- `start` and `end`: the span in the normalized page text, end exclusive (Python slice), so `end - start` equals the length of the text;
- `text`: exactly `page[start:end]` from the normalized text. Normalization may turn a line-end hyphen into the soft-hyphen marker U+00AD; keep it as it appears in the slice.

If the passage occurs more than once on the page, extend or shorten it within the role's boundaries (section 5) until it is unique; if it can't be made unique within them, report the field cannot_read with the reason "quote not unique on page". If the text layer on a page you need is garbled (wrong characters, scrambled order, missing text that the page image shows), the field is cannot_read with the reason "text layer garbled", the doc_id and the page. Do not transcribe a text_layer page instead. You may look at the page image to see that the layer is garbled.

**transcription pages.** Render the page image and read it, for example:

```
pdftoppm -f <page> -l <page> -r 200 -png <path> <scratch dir>/p
```

Then view the image. Don't run OCR. Transcribe character for character in the page's own script: keep its spelling, accents, punctuation and abbreviations; don't correct, expand or translate. Write a character you can't read as `[?]`. Join a word split across a line end without the hyphen unless the hyphen is part of the word; collapse line breaks to single spaces. If you can't read enough of the passage to transcribe it reliably (the script, the scan quality), report the field cannot_read with the doc_id, page and a reason such as "scan illegible" or "cannot read script". A transcribed quote has `kind: "transcribed"` and an `anchor`, and no start or end.

**Anchors for transcribed quotes.** The anchor is an item number as printed, normalized: no punctuation or spaces, any letter prefix kept, so "V 197." is written `V197`.

| Role | Anchor |
|---|---|
| item, master_item, scale, scale_precodes | The item's own number |
| stem | The first item number of the battery the stem introduces |
| card_label | The card's label as printed, normalized the same way |
| dk, publisher_english | The item's own number (provisional, see Open questions, 9) |
| mode, dates, cover_year, doc_country, doc_language, doc_kind | Not defined by the spec; write `""` (provisional, see Open questions, 9) |

A quote's `page` is always the page the quoted text is on. Each quote is at most 300 characters.

## 4. Choosing the documents

**Roles.** Classify each listed document by what it is (field_definitions.md, 3.1):

| Role | What it is |
|---|---|
| national questionnaire | The questionnaire used in the field, in a fieldwork language of the survey |
| master | A master questionnaire posted on the wave's own listing |
| method report | A document in the listing's "Sampling & Methodology" section: methodology questionnaire, study description, technical report or technical sheet, sample design, field report, country report |
| show card | A card printed in the questionnaire or posted as its own document |
| back-translation | A rendering of the national questionnaire into English, made for the publisher. Never a source for any field |

**Fieldwork languages.** Take them from the interview-languages input where it is filled; otherwise from the method reports. If neither gives them, see Open questions, 5, and say so in your read's notes.

**Rules for national documents** (field_definitions.md, 4):
- A document of another country or another wave is set aside, even if the survey's listing posts it.
- A document whose language isn't a fieldwork language of the survey is set aside as a possible back-translation. So is any document that renders the national questionnaire into English for the publisher, whatever its title. A document whose title, cover or header calls it a translation or an English version stays a back-translation unless a method report states that interviews were done in English with it.
- A document in a fieldwork language counts as national even where its text matches the master's word for word.
- Every national document listed and not used goes in `set_aside` as `{"doc_id": ..., "reason": ...}`, with a short plain reason.

Every national questionnaire you use gets its own set of per-version keys (section 6). Use every national document that passes these rules, including ballots and versions for parts of the sample; a version that doesn't ask the item still gets its keys, recorded as not_found with reason not_asked_in_this_ballot.

**The master.** Find the item in the wave's masters first (section 5.1). Then decide master_doc_id: the master the national document follows, judged from the order and numbering of the item's battery. If you can't tell, master_doc_id is `"undetermined"`, and every comparison with the master becomes a list with one entry per master posted for the wave (section 7). The master's text is always quoted from a master document.

## 5. Locating the item and quoting each role

### 5.1 Finding the item

1. In the master, locate the item that is F118, from the item definition the coordinator gives (Open questions, 1). Note its battery: the stem sentence that introduces it, the items before and after it, the scale printed with it, and any card it names.
2. In each national questionnaire, search for the item's text as the master gives it, rendered in the fieldwork language, and for the battery it belongs to. Use the battery's structure (its stem, its other items, its scale) as well as the item's own text. Identify the item by its content within the battery, not by its number alone: numbering differs between versions.
3. If the item isn't in a national questionnaire, search every listed document of the survey (national questionnaires, method reports, show cards) before reporting not_found (field_definitions.md, 3.6), and list the doc_ids you searched in `docs_searched`.

Codebooks and results documents are not among the sources the spec names; don't quote from them (Open questions, 10).

### 5.2 Quote boundaries

Each role occurs at most once in a field key. Cut every quote exactly at these boundaries (field_definitions.md, 3.3); the comparison checks the overlap of spans, so a quote that runs long or short can disagree with a correct one.

| Role | Field | Starts | Ends |
|---|---|---|---|
| stem | wording | The first word of the sentence that introduces the item's battery and names what the respondent rates | The end of the sentence that holds the word naming the response dimension. Leave out interviewer instructions and printed codes |
| item | wording | The item's number as printed | The end of the item's own text, before its codes or the next item's number |
| master_item | wording | As item, in the master you use | As item |
| publisher_english | wording | The publisher's English for the item, where the survey's own documents print one beside the national text | As item |
| scale | scale | The first substantive code or its label: on the show card where one is posted for the item, otherwise as printed with the item | The last substantive code or its label. Leave out don't know, refusal and no answer |
| scale_precodes | scale | Where the scale comes from a card: the codes printed beside the item in the questionnaire | As scale |
| master_scale | scale | As scale, in the master you use | As scale |
| mode | mode | The sentence that states how the interviews were done | Its end |
| dates | dates | The sentence that states the fieldwork dates | Its end |
| cover_year | gate | The year as printed on the document's cover or first page | The year |
| doc_country, doc_language, doc_kind | gate | The words on the cover or first page that name the country, the language, and what the document is | Their end |
| card_label | show_card | The card's label as printed | Its end |
| dk | dk | The instruction or code for don't know | Its end |

Notes:
- The stem is always required when the item is found.
- The scale quote may sit on the item's page, on the page that heads the item's battery, or on the show card the item names. A card posted as its own document is quoted with that document's doc_id and page.
- Never quote neighbouring items. Record them by number only (position).
- For the quote property `item_number`, give the item number as printed on quotes of role item and master_item; leave it out elsewhere.

## 6. Fields, keys and how to derive each value

### 6.1 Keys

| Key | One per |
|---|---|
| `wording@<doc_id>`, `scale@<doc_id>`, `gate@<doc_id>`, `show_card@<doc_id>`, `position@<doc_id>`, `dk@<doc_id>`, `differences@<doc_id>` | National document used |
| `mode`, `item_mode`, `dates`, `language_versions` | Survey |
| `wording@none`, `scale@none` | Survey, only when no national questionnaire is listed |

The set of keys you record is part of your answer: a key you leave out is a disagreement. Record all seven per-version keys for every national document you use, and all four survey keys, every time.

If no national questionnaire is listed, record `wording@none` and `scale@none` as not_found with reason no_national_document and `docs_searched`, and no per-version keys. Never put the master's text in their place. Still record the survey keys.

### 6.2 Common shape

Each field is an object:

| Property | When |
|---|---|
| `status` | Always: found, not_found or cannot_read. Never unassessed |
| `reason` | not_found: exactly one of no_national_document, absent_from_documents, not_asked_in_this_ballot. cannot_read: a short reason |
| `docs_searched` | not_found: the doc_ids you searched by section 5.1 |
| `doc_id` | Per-version keys: the national document's id. cannot_read: the document you couldn't read. Survey keys found: the document the main quote is from (provisional, Open questions, 6) |
| `page` | cannot_read: the page you couldn't read |
| `master_doc_id` | wording and scale keys found: the master's doc_id or `"undetermined"` |
| `quotes` | found: the quotes, each `{role, doc_id, page, kind, text, start, end}` or `{role, doc_id, page, kind, text, anchor}` |
| `derived` | found: the derived values below |
| `not_compared` | English renderings and mode shares |
| `note` | Optional free text, not compared (provisional, Open questions, 7) |

**Status rules** (field_definitions.md, 3.4). cannot_read is only for an item you have located but can't reliably read: the script, the scan or the text layer. If you can't find the item, search by 5.1 and report not_found. not_found always carries a reason and docs_searched; cannot_read always carries doc_id, page and reason.

### 6.3 wording@<doc_id> (key field)

Quotes: stem, item, master_item, and publisher_english where the survey's own documents print the publisher's English beside a non-English national text.

| Value | Where | Rule |
|---|---|---|
| `derived.item_class` | | The national item against the master's item, judged in the fieldwork language: same_as_master (a direct rendering of the master's text), same_concept_different_words (different words for the same concept), different_concept (names a different concept from the master's) |
| `derived.stem_class` | | The national stem against the master's stem, same values (Open questions, 2) |
| `derived.wording_class` | | The more severe of item_class and stem_class, in the order same_as_master < same_concept_different_words < different_concept |
| `not_compared.wording_en_publisher` | | The quoted publisher English, or null. null for a national text in English. Never the master |
| `not_compared.wording_en_agent` | | Your English rendering of the stem and item, beginning "Agent reading:" |

Make the class judgments reading the national text against the master's in the fieldwork language. The English renderings are aids; don't derive the classes from them.

If the document doesn't ask the item (another ballot or version): not_found, reason not_asked_in_this_ballot. If the item is absent and nothing shows it is a ballot: absent_from_documents.

### 6.4 scale@<doc_id> (key field)

Quotes: scale (from the show card where one is posted for the item, otherwise as printed with the item), scale_precodes (where the scale comes from a card), master_scale.

| Value | Rule |
|---|---|
| `derived.scale_points` | Integer: the number of substantive response points in the scale quote |
| `derived.scale_codes` | Integers: the substantive codes, in printed order |
| `derived.scale_direction` | as_master: the lowest code carries the meaning the master gives its lowest code. reversed_from_master: it carries the meaning of the master's highest code. other: the labels don't tie the lowest and highest codes to the two ends of the master's scale (labels only in the middle, no labels, labels that don't run from one end to the other) |
| `derived.scale_labels_match_master` | Boolean: the labels and their codes mean the same as the master's |
| `derived.scale_conflict` | Boolean: the card and the precodes differ. false where there is no card |

Derive these only from the quotes. If a value can't be supported by them (for example no codes are printed), leave it out of `derived` and say why in `note`.

### 6.5 mode (key field, one per survey)

Sources, in order: a method report of this survey, including a technical sheet; then each national questionnaire's header or instructions. A document of another survey or wave is never a source. Only an explicit statement of how the interviews were done counts. A questionnaire's layout (interviewer instructions, routing, a card) is not evidence of mode.

Quote: mode, the sentence that states it.

| Value | Rule |
|---|---|
| `derived.mode_class` | face_to_face_paper (interviewer present, paper questionnaire); face_to_face_computer (interviewer present, computer or tablet); face_to_face_unspecified (interviewer present, medium not stated); telephone; self_completion (respondent completes alone: mail, web, or paper left with them); mixed (the documents state that by design different respondents were interviewed in different modes, or offered a choice of mode; a few interviews done another way as exceptions don't make it mixed, nor does a self-completed section within an interview) |
| `derived.mode_conflict` | Boolean: two sources state different modes |
| `not_compared.mode_shares` | Shares by mode class, 0 to 1, where stated; otherwise null |

Where two sources conflict, take the method report's, quote it as the mode quote, give the other source's statement with its doc_id and page in `note`, and set mode_conflict to true. Before not_found, search every method report and the first pages of each national questionnaire, and list them in docs_searched.

### 6.6 item_mode (one per survey, not a key field)

Where the documents state that the item's battery was asked in a different mode from the rest of the interview (for example a self-completion section): found, with a quote of role mode and `derived.mode_class`. Otherwise not_found, reason absent_from_documents, with docs_searched.

### 6.7 gate@<doc_id>

What the national document says about itself, each quoted from its cover or first page: doc_country, cover_year, doc_language, doc_kind. Give `derived.doc_year` as an integer from the cover_year quote. Where the cover doesn't state one of these, leave its quote out (provisional, Open questions, 4); if it states none of them, the field is not_found with reason absent_from_documents. You don't check the year against S020 or S022 to S023; a script does.

### 6.8 show_card@<doc_id>

From the national questionnaire. `derived.show_card`: yes only if the questionnaire names a card for this item or its battery; no if it states that no card is used; otherwise not_stated. Quote card_label when yes. `derived.card_text_given`: boolean, true if the card's text is printed in the documents.

### 6.9 position@<doc_id>

From the national questionnaire. `derived.item_number` (as printed), `derived.battery` (the battery's number or label as printed), `derived.place_in_battery` (integer, 1-based), `derived.before` and `derived.after` (the item numbers of the neighbouring items as printed, or null at an end of the battery). Neighbours by number only. The field has no quotes.

### 6.10 dk@<doc_id>

From the national questionnaire. `derived.dk_handling`: on_card, read_out, volunteered_only or not_stated. `derived.dk_code`: the integer code as printed, or leave it out if none is printed. Quote: dk.

### 6.11 dates (one per survey)

From the method reports. Quote: dates. `derived.start` and `derived.end` as YYYY, YYYY-MM or YYYY-MM-DD, as precise as the document. Don't adjust them to S022 or S023; a disagreement is for the coordinator.

### 6.12 language_versions (one per survey)

`derived.languages`: each fieldwork language the method report states. `derived.versions`: each national version the publisher posts, by doc_id. The quote is the method report's statement of the languages (provisional role, Open questions, 8).

### 6.13 differences@<doc_id>

Derived from the national document against the master. `derived.differences`: an object with keys wording, scale, labels, card, order and instructions, each same, differs or not_assessed. Base each on the quotes recorded in wording@ and scale@ for the same document (Open questions, 8); write in `note` what differs.

## 7. When the master is undetermined

Each comparison with the master (item_class, stem_class, wording_class, scale_direction, scale_labels_match_master) becomes a list, one entry per master posted for the wave:

```
"item_class": [{"master_doc_id": "<id>", "value": "<class>"}, {"master_doc_id": "<id>", "value": "<class>"}]
```

master_doc_id is then `"undetermined"`. See Open questions, 3, for the master quotes.

## 8. Output

Write one JSON object, on one line, to the output path the coordinator gives. It must be valid against `measurement/schema/read.schema.json`:

```
{"read_id": "<given>", "survey": "WVS:<S025>", "role": "extractor", "model": "<given>",
 "prompt_id": "<given>", "prompt_sha256": "<given>", "date": "<YYYY-MM-DD>",
 "set_aside": [{"doc_id": "<id>", "reason": "<reason>"}],
 "fields": {"wording@<doc_id>": {...}, "scale@<doc_id>": {...}, ..., "mode": {...}, "item_mode": {...},
            "dates": {...}, "language_versions": {...}}}
```

Before you finish:

1. Validate against the schema:
   ```
   python3 -c "import json,sys,jsonschema; jsonschema.validate(json.loads(open(sys.argv[1]).read()), json.load(open('measurement/schema/read.schema.json')))" <output path>
   ```
2. For every text_layer quote, check that `find(text, raw_page)` from `measurement_text.py` returns exactly one span, equal to your start and end.
3. Check every quote's kind against the page basis of its doc_id and page.
4. Check that no role appears twice in any key, that every not_found has a reason and docs_searched, and that every cannot_read has doc_id, page and reason.
5. Check that you have all seven per-version keys for each national document used and the four survey keys.

Then hand back a short report: the output path, the documents used and set aside, any field you couldn't settle and why, and anything in these instructions that didn't fit the documents.

## Open questions

Ambiguities in field_definitions.md 1.1 and the schema, with the provisional rule these instructions use.

1. How the item is identified. Section 1 defines the item as F118 "as pdt-wvs's record for F118 describes it", but section 2 doesn't list that record among the inputs, and the review removed the item's label and variable name as search terms. Without it the reader has nothing but memory to say which master item is F118. Provisional: the coordinator supplies the item definition as an input.
2. stem_class compares the national stem with the master's stem, but there is no role for quoting the master's stem (only master_item and master_scale).
3. With master_doc_id "undetermined", the comparisons are per master, but master_item and master_scale may occur only once in a key, so only one master can be quoted.
4. gate has four sub-fields, each of which may be not_found, but a field has one status. Provisional: a sub-field the cover doesn't state is left out of the quotes; the field is not_found only if none is stated.
5. If interview languages are empty and no method report states the languages, the spec doesn't say how to decide whether a document is in a fieldwork language.
6. The field-level doc_id is undefined for survey keys (mode, dates, item_mode, language_versions). Provisional: the document of the main quote.
7. The mode conflict is to be "quoted in a field note" and "logged", but the schema has no note property. Provisional: a free-text `note` on the field, which the schema allows but the comparison ignores.
8. Non-key fields name sub-fields and quotes the schema doesn't define: battery, before, after, card_text_given, dk_code, doc_year, languages, versions and the six differences values have no schema names, language_versions has no quote role, and differences needs quotes from wording and scale under the one-role-per-key rule. The names used here are provisional; the checker's author may choose others, which would show up as disagreements.
9. Transcribed quotes need an anchor, but the spec defines anchors only for item, scale, stem and card. Provisional: the item's number for dk and publisher_english; `""` for mode, dates and the gate roles. The master roles are listed as quoted only, so a master page set for transcription has no defined basis.
10. Codebooks, results and the inventory's other kinds (country_specific_codes, notes, cover_sheet) aren't among the roles in 3.1; it isn't said whether they are searched before not_found.
11. A boundary-cut stem or item longer than 300 characters can't be quoted whole, and the spec doesn't say where to cut it.
12. On a text_layer page a passage that occurs more than once can't be quoted; the spec doesn't say whether that is cannot_read. Provisional: cannot_read with reason "quote not unique on page".
13. The spec says text-layer quotes are copied character for character, but offsets are in the normalized text, where a line-end hyphen becomes U+00AD. Provisional: the quote's text is the slice of the normalized page, marker included.
