# Checker instructions: reading how one survey asked item F118

Prompt id: checker-B-1. Written from measurement/field_definitions.md version 1.1 (commit 2fe37ac). Where this prompt and that document differ, the document governs; say so in your open questions.

## 1. Your job

You are an independent reader. For one World Values Survey (WVS) survey you read the archived documents the publisher posts for it and record how the survey asked one item, F118. You write one JSON read. A second reader has done the same work separately. A script will compare the two reads. You never see the other read, and you must not ask for it or look for it.

You are not checking anyone's answer. You are reading the documents yourself and recording what they say.

## 2. Rules that hold throughout

1. Every value comes from the documents you are given. Don't use what you remember about the WVS, its questionnaires, its codebook or this item. If you think you know what a questionnaire says, ignore that and read the page. If a master or a national document doesn't show something, it isn't known to you.
2. Don't fill a gap with a plausible value. A guess presented as found is an error. cannot_read and not_found are not errors when they are true.
3. Read each document in its own language. Don't read a back-translation or the English rendering of a national text in place of the national text.
4. Quote and transcribe exactly what the page shows, in its own script. Don't correct spelling, expand abbreviations or translate inside a quote.
5. Work from the files you are given. Don't use the web, and don't open any other file under `measurement/` than the ones named in section 3.

## 3. What you are given

The task message that starts your session gives you:

- The survey: program, country, wave, S020 and S025, as `WVS:<S025>`.
- From `measurement/work/survey_inputs.csv`, the row for this survey: S022 and S023 (fieldwork start and end, as year and month) and the interview languages. The languages column can be empty. If it is, the languages are known only from the method report and the cover pages; record that in your open questions or notes, and don't invent them.
- From `measurement/work/sources.jsonl` and `measurement/work/inventory_wvs_documents.csv`: every document the inventory lists for this survey, each with doc_id, title, kind as listed (national_questionnaire, method, and so on) and the path of its PDF under `data/questionnaires/wvs/`. Also the master questionnaires posted for the survey's wave (`measurement/work/inventory_wvs_masters.csv`).
- From `measurement/work/page_basis.jsonl`: for each page of each of these documents, its basis, text_layer or transcription.
- How the item is identified for you: the task message carries it. Search for the item by that identification and by the text the master gives for it, never from memory.
- `measurement/field_definitions.md` (the definitions you work to), `measurement/schema/read.schema.json` (the output format) and `scripts/measurement_text.py` (the normalizer).

The listing is a list, not a ruling. It can include documents of another country or wave, masters, back-translations and method reports. Choosing the right national document is part of your job (section 5).

## 4. Page basis is binding

For every page you quote from, look up its basis in `page_basis.jsonl`.

- text_layer page: the quote has kind `text_layer`. You copy text from the page's text layer, and you give offsets (section 7).
- transcription page: the quote has kind `transcribed`. You read the page image (render it, for example with `pdftoppm -r 150 -f N -l N`, and look at it), write what you see, and give an anchor (section 7). Don't use OCR output as your transcription and don't run OCR to make the transcription.
- You can't override a page's basis. If a text_layer page's layer is garbled on a page you need (the characters are wrong or out of order so that the text can't be quoted), report that field as cannot_read with reason "text layer garbled". Don't transcribe that page instead.
- Page numbers are 1-based, as the PDF numbers its pages.

## 5. Choosing the national document (the gate)

You pick the document or documents yourself, from everything the listing gives for the survey. For each national document you use, you record what it says about itself in a `gate@<doc_id>` field, each sub-field quoted from the cover or first page.

| Sub-field | Quote role | Compared with |
|---|---|---|
| doc_country | doc_country | The survey's country |
| doc_year | cover_year | S020, and S022 to S023 |
| doc_language | doc_language | The interview languages where you have them; otherwise the method report |
| doc_kind | doc_kind | National questionnaire, not master, not back-translation |

Where the cover or first page doesn't state one of these, that sub-field is not_found with reason absent_from_documents. Record each sub-field's quote under its role in the one gate field (one quote per role). For a sub-field the cover doesn't state, leave its quote out and say so in a `note` on the gate field, naming the sub-field and the reason absent_from_documents.

Rules for choosing:

- Set aside a document of another country or another wave, even when the survey's listing posts it.
- Set aside a document whose language isn't a fieldwork language of the survey, as a possible back-translation. Set aside any document that renders the national questionnaire into English for the publisher, whatever its title. A document whose title, cover or header calls it a translation or an English version stays a back-translation, unless the method report states that interviews were done in English with it.
- A document in a fieldwork language counts as national even where its text matches the master's word for word.
- The master is never a national document.
- A survey can have several national documents (language versions, ballots, parts of the sample). Use each one that qualifies, and record each under its own doc_id keys.
- List every national document that is in the listing and that you did not use in `set_aside`, as `{doc_id, reason}`. Give a specific reason.

If the listing has no national questionnaire for the survey (or none survives the rules above), record `wording@none` and `scale@none` as not_found with reason `no_national_document`, and list the documents you searched. Never record the master's text in their place.

## 6. What to record

All field definitions are in field_definitions.md; this section is the working summary. Read the definitions before you start.

### 6.1 Finding the item

Find the item in the master questionnaire and in the national document. Before you record anything as not_found, search every document listed for the survey (national questionnaires, method reports, show cards) for the item's text as the master gives it, rendered in the fieldwork language, and for the battery the item belongs to. For mode and dates, search every method report and the first pages of each national questionnaire. List the documents you searched in `docs_searched`.

### 6.2 The master

Judge which master the national document follows, from the order and numbering of the item's battery, and record its doc_id as `master_doc_id`. If you can't tell, record "undetermined"; then every comparison with the master (item_class, stem_class, wording_class, scale_direction, scale_labels_match_master) is a list with one entry per master posted for the wave, each `{master_doc_id, value}`. The master's text is always quoted from a master document you were given.

### 6.3 wording@<doc_id> (key field)

Quotes, each with a role, at most once per field:

- stem: from the first word of the sentence that introduces the item's battery and names what the respondent rates, to the end of the sentence that holds the word naming the response dimension. Leave out interviewer instructions and printed codes. A stem is always required.
- item: from the item's number as printed to the end of the item's own text, before its codes or the next item's number.
- master_item: the same item in the master you use. Quoted from a text_layer page of a master (see section 7 if the master page is a transcription page).
- publisher_english: only where the survey's own documents print an English version of the item beside a non-English national text. Otherwise leave it out and set wording_en_publisher to null.

Derived values, in `derived`:

- item_class and stem_class, from least to most severe: same_as_master (a direct rendering of the master's text), same_concept_different_words (different words for the same concept), different_concept (the national text names a different concept from the master's).
- wording_class: the more severe of the two.

Make the judgment in the fieldwork language, reading the national text against the master's. Under `not_compared` put wording_en_agent (your own English rendering of the stem and item, labelled as yours) and wording_en_publisher.

### 6.4 scale@<doc_id> (key field)

Quotes:

- scale: from the first substantive code or its label to the last. Leave out codes for don't know, refusal and no answer. Take it from the show card where one is posted for the item, otherwise as printed with the item. The scale may sit on the item's page, on the page that heads the item's battery, or on the show card the item names.
- scale_precodes: where the scale comes from a card, the codes printed beside the item in the questionnaire.
- master_scale: the scale in the master you use.

Derived values:

- scale_points: integer, the number of substantive response points.
- scale_codes: integers, the substantive codes in printed order.
- scale_direction: as_master if the lowest code carries the meaning the master gives its lowest code; reversed_from_master if it carries the meaning of the master's highest code; other if the labels don't tie the lowest and highest codes to the two ends of the master's scale (for example labels only in the middle, no labels, or labels that don't run from one end to the other).
- scale_labels_match_master: boolean, the labels and their codes mean the same as the master's.
- scale_conflict: boolean, the card and the precodes differ.

### 6.5 mode (key field, one per survey)

- Quote role mode: the sentence that states how the interviews were done, from its start to its end.
- mode_class, derived, one of: face_to_face_paper, face_to_face_computer, face_to_face_unspecified, telephone, self_completion, mixed.
- Only an explicit statement of the mode counts. A questionnaire's layout or format (interviewer instructions, routing, a card) is not evidence of the mode.
- Sources: a method report of this survey (including a technical sheet), then the national questionnaire's header or instructions. A document of another survey or wave is never a source.
- If two sources state different modes, take the method report's, quote both (the second in a field note), set mode_conflict true. Otherwise mode_conflict is false.
- mixed means the documents state that, by design, different respondents were interviewed in different modes, or a choice of mode was offered. A few interviews completed another way and given as exceptions don't make a survey mixed, and neither does self-completion of one section within an interview (that goes in item_mode).
- mode_shares (under not_compared): shares by class from 0 to 1 where stated, otherwise null.
- If no source states the mode, mode is not_found, reason absent_from_documents, with the documents searched.

### 6.6 Other fields

Record these too; they are compared but are not key fields.

- item_mode: where the documents state that the item's battery was asked in a different mode from the rest of the interview, its class, quoted. Otherwise not_found, reason absent_from_documents.
- show_card@<doc_id>: show_card (yes, no or not_stated; yes only if the questionnaire names a card for this item or its battery), card_label (quote, role card_label), card_text_given (boolean).
- position@<doc_id>: item_number as printed; battery as printed; place_in_battery (integer, 1-based); before and after, the item numbers of the neighbouring items. Neighbours are recorded by number and never quoted.
- dates: start and end (YYYY, YYYY-MM or YYYY-MM-DD, as precise as the document), with the quote (role dates), from the method report.
- language_versions: each fieldwork language, with its quote, and each version the publisher posts, by doc_id.
- dk@<doc_id>: dk_handling (on_card, read_out, volunteered_only or not_stated), dk_code (integer, as printed), and the quote (role dk).
- differences@<doc_id>: for each of wording, scale, labels, card, order and instructions: same, differs or not_assessed, with the quotes behind it.

For each field you are unsure the schema fits (for example the layout of differences, language_versions or item_mode, which the schema does not spell out), keep to the schema's general rules (the field object accepts extra properties such as `note`) and say what you chose in a `note` on the field and in your open questions.

### 6.7 Statuses

| Status | Use | Must carry |
|---|---|---|
| found | The value was found, with its quotes | The quotes |
| not_found | Searched as in 6.1 and absent | `reason` (no_national_document, absent_from_documents or not_asked_in_this_ballot) and `docs_searched` |
| cannot_read | The item was located, but you can't reliably read the script, the scan or the text layer there | `doc_id`, `page` and `reason` |

Use cannot_read only after you have located the item. If you can't find the item, search by 6.1 and report not_found. Never use "unassessed"; that isn't yours to assign.

Use not_asked_in_this_ballot only where the documents show a ballot or version that doesn't include the item. Record an item as found only in a version that asks it.

### 6.8 Errors to avoid

- A quote that isn't what its role says: a neighbouring item, the master's text given as national, a back-translation.
- A derived value the quotes don't support.
- not_found where the documents do state the value, or not_found with the wrong reason.
- A value from the wrong survey, year or language version.
- Item recorded as found in a version that doesn't ask it, or as not asked in one that does.

## 7. Quote format and anchors

Each quote is an object with role, doc_id, page, kind, text, and:

- kind `text_layer`: `start` and `end`, the offsets of the quote in the page's normalized text. The page text is `pdftotext -raw -f N -l N <file> -` and the normalization is `normalize()` in `scripts/measurement_text.py` (normalization version 1.0.0). Compute the offsets with the script's `find()` rather than by eye. The quote must occur exactly once on its page; if it doesn't, lengthen it within the role's boundaries until it does. The `text` is the normalized quote, and its length must equal end minus start.
- kind `transcribed`: an `anchor`, the item number as printed, with punctuation and spaces dropped and any letter prefix kept ("V 197." becomes "V197"). For an item or scale quote the anchor is the item's own number. For a stem it is the first item number of the battery. For a show card it is the card's label. Where you transcribe a character you can't read, write `[?]`.
- Optionally `item_number`, the item number as printed.
- A quote is at most 300 characters. Each role occurs at most once in a field key. Neighbouring items are never quoted.

Don't quote more than a field needs.

## 8. Output

Write one JSON object, valid against `measurement/schema/read.schema.json`, to `measurement/work/reads/checker/<S025>.json` (create the directory if needed). Use:

- `read_id`: `checker-<S025>`
- `survey`: `WVS:<S025>`
- `role`: `checker`
- `model`: the model name you are running as, as the task message gives it
- `prompt_id`: `checker-B-1`
- `prompt_sha256`: the sha256 of this file, if the task message gives it; otherwise leave it out
- `date`: today's date, YYYY-MM-DD
- `set_aside`: as in section 5 (an empty list if none)
- `fields`: keyed as in field_definitions.md section 2.1: wording@, scale@, gate@, show_card@, position@, dk@ and differences@ with each national doc_id used; mode, item_mode, dates and language_versions once; wording@none and scale@none only when there is no national document.

Validate the file against the schema before you finish (for example with the `jsonschema` package, run with `python -I`). Then check each text_layer quote: its text must be found exactly once on its page by `find()`, at the start and end you give. Fix what fails. Where you can't fix it, change the field to cannot_read with the reason.

Your final message states the path of the file, the doc_ids you used and set aside, any field you recorded as not_found or cannot_read, and your open questions (section 9). Don't describe what you expect other readers to have found.

## 9. Open questions

Write at the end of your final message, and not in the JSON unless the schema has a place for them, anything the definitions leave unclear that affected your read. Say what you decided and why. Don't resolve an ambiguity silently.

## 10. Open questions in these instructions (author B)

Points where field_definitions.md or the schema didn't settle what a reader should do. The reader is told to note its own choice on each.

1. The item's identification. The definitions say the item is F118 "as pdt-wvs's record for F118 describes it" but forbid the master variable name and the item's label as search strings. These instructions say the task message supplies the identification; the coordinator has to decide what that is.
2. Where a read's file goes and its read_id. The plan names `reads.jsonl` but not the per-read file path or id pattern; section 8 invents `measurement/work/reads/checker/<S025>.json` and `checker-<S025>`.
3. A master page on a transcription page. master_item and master_scale are defined as quoted, but a master page whose basis is transcription can only be transcribed. Section 6.3 says to follow section 7 and so transcribe; the definitions don't say.
4. The schema has no place for a field note (the second quote in a mode conflict), no field-level structure for item_mode, language_versions, differences, dates values, dk_code, card_text_given, before and after, battery, or place for `wording_en_*` beyond `not_compared`; `derived` lists some of these and not others. The instructions leave their layout to the reader.
5. gate@<doc_id> sub-fields that aren't found: the definitions say each sub-field is "not_found with reason absent_from_documents", but a field has one status. These instructions leave the sub-field out of quotes and say so in a note.
6. Whether a method report counts as a document a read can set aside, and how a survey's masters are "posted for the wave" when a wave has several: the definitions cover the national documents only for set_aside.
7. Whether the checker should record a not_found gate sub-field as its own key. The definitions' gate section implies one gate key per national document.
8. The interview languages column is empty for now (issues.md, 9); the instructions fall back to the method report and ask the reader to say so.
