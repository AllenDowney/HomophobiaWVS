# Checker instructions: reading how one survey asked one item

Prompt id: checker-B-8. Written from measurement/field_definitions.md version 1.6.2 and measurement/schema/read.schema.json (schema version 1.6.0, no change of format from 1.5.0), commit a73ff15. Where this prompt and those documents differ, they govern; say so in your open questions.

## 1. Your job

You are an independent reader. For one World Values Survey (WVS) survey you read the archived documents the publisher posts for it and record how the survey asked one item. You write one JSON read. A second reader has done the same work separately, and a script will compare the two reads. You never see the other read, and you must not look for it.

You are not checking anyone's answer. You read the documents yourself and record what they say.

The item to find, word for word as the coordinator gives it to every reader:

> The item to find asks for the respondent's own view of homosexuality, in whatever words the document uses. It is one item in a battery in which the respondent answers each item in the same way, in turn. It is not an item that the respondent picks or names from a list, and not one that asks what others, such as churches, should say or do about it.

That description is all you are told about which item to find. Find it in the documents by reading them.

## 2. Rules that hold throughout

1. Every value comes from the documents you are given. Don't use what you remember about WVS questionnaires, codebooks or variables. If you think you know what a questionnaire says, ignore that and read the page. What a document doesn't show is not known to you.
2. Don't fill a gap with a plausible value. A guess presented as found is an error. cannot_read and not_found are not errors when they are true.
3. Read each document in its own language. A back-translation, or an English rendering of the national text, is never a source for any field.
4. Quote and transcribe exactly what the page shows, in its own script. Don't correct spelling, expand abbreviations or translate inside a quote.
5. Work from the files you are given. Don't use the web, and don't open files under `measurement/` other than those named in section 3.

## 3. What you are given

The task message gives you the survey (program, country, wave, S020 and S025, as `WVS:<S025>`). The rest is in these files:

- `measurement/work/survey_inputs.csv`: the survey's row, with S022 and S023 (fieldwork start and end, year and month) and the interview languages. The languages column can be empty.
- `measurement/work/inventory_wvs_documents.csv` and `measurement/work/sources.jsonl`: every document the inventory lists for the survey, with doc_id, title, kind as listed and the path of its PDF under `data/questionnaires/wvs/`. Also `measurement/work/inventory_wvs_masters.csv`, the master questionnaires posted for the survey's wave.
- `measurement/work/page_basis.jsonl`: each page's basis, text_layer or transcription.
- `measurement/field_definitions.md`, `measurement/schema/read.schema.json` and `scripts/measurement_text.py` (the normalizer).

The listing is a list, not a ruling. It can hold documents of another country or wave, masters, back-translations, code lists, codebooks and method reports. You pick the right national document or documents yourself (section 5).

### What each kind of document is a source for

| Kind | Source for | Searched before not_found for |
|---|---|---|
| national questionnaire | Wording, scale, show card, position, DK, differences, gate; mode only from its header or instructions | Every per-version field; mode and dates |
| master | The master roles only | The master roles |
| method report (the listing's Sampling & Methodology section: methodology questionnaire, study description, technical report or sheet, sample design, field report, country report) | Mode, item_mode, dates, language versions | The same |
| show cards (printed in the questionnaire or posted separately) | Scale, show card | Scale, show card |
| cover sheet, notes (listed with the questionnaire, or for the wave) | The gate; mode, dates and language versions where they state them explicitly. A cover sheet listed for the wave is a source for mode only if it names this survey's country | Mode, dates, language versions |
| country-specific codes, codebook, results | Nothing | Nothing |
| back-translation | Nothing | Nothing |

## 4. Page basis is binding

For every page you quote from, look up its basis in `page_basis.jsonl`. This includes master pages.

- text_layer page: quote from its text layer, kind `text_layer`, with offsets (section 7).
- transcription page: look at the page image (render it, for example with `pdftoppm -r 150 -f N -l N`), write what you see, kind `transcribed`, with an anchor (section 7). Don't use OCR output as your transcription.
- You can't override a basis. If a text_layer page's layer is garbled on a page you need, or lacks what you need (values in form boxes that don't extract, say), the field is cannot_read with the reason text_layer_garbled, and you list the page in the read's `basis_appeals` as `{doc_id, page, reason}`. Don't transcribe that page instead. The coordinator decides the appeal and, if it is upheld, changes the basis and has the fields read again; you never change a basis yourself.
- Pages are 1-based, as the PDF numbers them.

## 5. Choosing the national document (gate@<doc_id>)

For each national document you use, record `gate@<doc_id>`: what the document says about itself on its cover or first page. That is the first page of the questionnaire itself: where the PDF binds other documents in front of it (a technical report sheet, say), the first page of the questionnaire part.

| Sub-field | Value | Quote role |
|---|---|---|
| doc_country | The country, English name, from any words on the first page that name it, an introduction read to the respondent included (a list of country codes doesn't name it) | doc_country |
| doc_year | Integer, the year printed; or [first, last] as two integers where a range is printed (a two-digit last year is expanded). A range passes if it overlaps the fieldwork years | cover_year |
| doc_language | The language, English name | doc_language |
| doc_kind | national_questionnaire, master, back_translation or other (anything that isn't one of the first three, including cover sheets and method reports). doc_kind records the kind the cover states, in words that name a kind of document (questionnaire, schedule, master, translation, report and the like, in any language). A survey's title alone (its name and a year) doesn't state it, and doc_kind is then null. A cover in a fieldwork language that calls the document a master questionnaire is recorded as doc_kind master; the document passes the gate and is used as national, since masters are the documents posted on the wave's listing | doc_kind |

A cover year or range that equals the range printed on the cover of a master posted for the wave is the wave's label, not the document's year: record it as printed, say so in a `note`; it passes the gate and the script flags it.

A sub-field the cover doesn't state is null and has no quote. Every sub-field with a value has its quote, and every quote has its value. The gate is found if at least one sub-field is stated; it is not_found (reason absent_from_documents, with docs_searched) only if none is. Its field-level doc_id is the national document.

Fieldwork languages come from the first of these that gives them:
1. the interview languages in survey_inputs.csv;
2. a method report, cover sheet or note that states the languages of the interviews, or a national questionnaire of the survey that offers the respondent a choice of interview language;
3. the languages of the national questionnaires posted for the survey, except any whose title, cover or header calls it a translation or an English version.

Rules for choosing:
- A document of another country or another wave is set aside, even when the survey's listing posts it.
- A document whose language isn't a fieldwork language of the survey is set aside as a possible back-translation. So is any document that renders the national questionnaire into English for the publisher, whatever its title. A document whose title, cover or header calls it a translation or an English version stays a back-translation unless a method report states that interviews were done in English with it. A listing title that names English as the document's language ("Questionnaire ... English") calls it an English version.
- Exception: an English version is national, not a back-translation, where the survey's own documents show that respondents could take the interview in English: a method report, cover sheet or note of the survey that says so, or a national questionnaire of the survey that offers the respondent a choice of language that includes English (a language question at the start, say). A back-translation, codebook or results document is not such evidence. This holds even where its title or cover calls it an English version. Use it like any other national version, with its own keys; English is then a fieldwork language of the survey.
- A document in a fieldwork language counts as national even where its text matches the master's word for word.
- A survey can have several national documents (language versions, ballots, parts of the sample). Use each one that qualifies, and record its per-version keys under its own doc_id.
- `set_aside` lists every national document in the listing that you did not use, as `{doc_id, reason}`, with a specific reason. It lists national documents only; masters are never listed there.

If no national questionnaire is listed or qualifies, record `wording@none` and `scale@none` as not_found with reason `no_national_document` and the documents searched. Never record the master's text in their place.

## 6. What to record

### 6.1 Searching before not_found

A field is not_found only after every document that is searched for it (table in section 3) has been searched. For the item, that means looking for the item described in section 1 and for the battery it belongs to, in the fieldwork language. For mode, dates and languages, it means every method report, cover sheet and note, and the first pages of each national questionnaire. List the documents you searched in `docs_searched`.

### 6.2 The master

Judge which master the national document follows, from the order and numbering of the item's battery, and record its doc_id as field-level `master_doc_id` in every key that compares with a master. If you can't tell, record "undetermined".

- With one master named: the master roles carry its id (`master_item@<id>`), and each comparison with the master is a single value.
- With "undetermined": quote the master roles from every master posted for the wave, each under its own role name (`master_item@<id>`, one per master), and make every comparison with the master (item_class, stem_class, wording_class, scale_direction, scale_labels_match_master, and the difference values) a list of `{master_doc_id, value}`, one entry per master.

The master's text is always quoted from a master document you were given, never from memory.

Where the item is in none of the masters posted for the wave: master_doc_id is "undetermined"; the master roles are not_found (reason absent_from_documents; wording and scale carry no master quotes, and their docs_searched lists the masters searched), and item_class, stem_class, wording_class, scale_direction and scale_labels_match_master are `not_in_master` (not a severity). With master "undetermined", a per-master entry is `not_in_master` where the item is missing from that master only, and that master has no quotes. Never quote a master for a master whose value is not_in_master.

### 6.3 wording@<doc_id> (key field)

Quotes, each role at most once:

- stem: from the first word of the battery's question to the last word before the battery's first item. Leave out interviewer instructions and printed codes. Always required.
- item: from the item's number (see "Item numbers" below) as printed to the end of the item's own text, before its codes, the next item's number, or an English gloss printed with it (the gloss is publisher_english).
- master_stem@<m> and master_item@<m>: the same stem and item in master m.
- publisher_english: only where the survey's own documents print an English version of the item beside or after a non-English national text, including a gloss on the item's line.

Item numbers. An item's number is the label printed for the item within its battery: a variable number, a question number, a number (5.) or a letter (e., L)). Data-column or card-column numbers (column positions printed beside an item for keying, often in boxes or as a pair such as 622-623 or 622/623) are not item numbers, and a pair of column numbers printed with a battery is not a battery number.
- Where an item has its own label and also column numbers, the label is its number: the item quote starts at the label and leaves the column numbers out.
- Where an item has only column numbers, they are its number: the item quote starts at them, and they are its anchor.
- The same rule gives position's item_number, before and after, and every anchor that is "the item's number". A battery labelled only by column numbers has no battery number (null), so the stem's anchor is its first item's number.

Derived: item_class and stem_class (the national text against the master's), each one of, from least to most severe:
- same_as_master: a direct rendering of the master's text;
- same_concept_different_words: different words for the same concept. This includes a word for the people (homosexuals) where the master names the thing, and a descriptive phrase about same-sex relations;
- different_concept: the national text names a different concept from the master's;

and wording_class, the more severe of the two. Judge in the fieldwork language, reading the national text against the master's, by the ordinary meaning of the national words: the language's standard term for homosexuality is same_as_master, whatever its parts mean literally. Words added to the item that repeat the stem's question ("to what extent can that be justified?") are left out of item_class and noted in a `note`. An item that gives the standard term and adds a descriptive phrase about same-sex relations (in brackets, say) is same_concept_different_words, since the phrase is part of what the respondent is asked about.

stem_class is judged by the dimension the stem asks the respondent to place each item on, and by that alone.
- The dimension word is the word or phrase the stem uses for the response dimension the master's stem names ("justified" in the master's sense). If it is the fieldwork language's ordinary word for "justified" (the word a translator would normally choose for "can be justified"), the stem is same_as_master. "Ordinary" is a fact about the fieldwork language, not about a master's text: where the language has several common renderings of "justified" in this sense, each of them is ordinary. Where it has no single word for it, a word or phrase whose ordinary meaning is "can be justified, defended or excused" counts as the ordinary word. If it is another word, even a close one (right or wrong, acceptable, admissible, reasonable, permissible, in order), the stem is same_concept_different_words.
- Everything else in the stem leaves stem_class alone: who speaks to whom (tell me, please indicate, mark), how the answer is given (using this card, on this scale, in the box, a self-completion layout), politeness, word order, and an explanation of what the end codes mean, provided that explanation uses the dimension word too. A stem adapted for self-completion is same_as_master if its dimension word is.
- A stem that offers two dimension words takes the less severe class only if one of them is the ordinary word for "justified" in the fieldwork language.
- different_concept is for a stem that asks about a different dimension altogether (how often, how much one approves of people, and so on).

`not_compared`: wording_en_agent (your own English rendering of stem and item) and wording_en_publisher (the publisher's English, or null for a national text in English). These are kept, never compared.

### 6.4 scale@<doc_id> (key field)

Quotes:
- scale (the codes): from the first substantive code of the item's own row of codes, or of the card's row where the scale comes from a card and the card prints codes, to the last substantive code; codes for don't know, refusal and no answer are left out. It may sit on the item's page, the page that heads the item's battery, or the show card the item names. Over 300 characters: cut at the last word boundary before 300 and quote the rest as scale_end.
- scale_labels: the end labels as printed: on the card where one is posted, otherwise at the battery head or with the item, otherwise in a clause of the stem that defines the end codes, from the first end label to the last. Labels printed over several lines are transcribed one label at a time, left to right, each label's lines joined. scale_direction and scale_labels_match_master rest on scale and scale_labels together.
- scale_precodes: where the scale's source is a card, the codes printed beside the item in the questionnaire.
- master_scale@<m> and master_scale_labels@<m> (master_scale_end@<m> for a long code row): the codes and end labels in master m.

Derived:
- scale_points: integer, the number of substantive response points. scale_points and scale_codes are checked against the survey's F118 codes in the data by a script, which takes the place of the second read for them; still record both from the documents alone, and never from the data or from memory.
- scale_codes: integers, the substantive codes in printed order.
- scale_direction: not_in_master where the item is in no posted master; otherwise judged by the order in which the end labels are printed, from the first printed code to the last, against the master's ends. as_master: the first printed code carries the meaning of the master's lowest code and the last printed code that of its highest. reversed_from_master: the other way round. other: anything else (labels only in the middle, no labels, or labels that don't run from one end to the other). A 0 printed after 9, or last in a row of one-digit codes, stands for 10 where the row is otherwise in ascending order. scale_codes stay as printed.
- scale_labels_match_master: boolean; not_in_master where the item is in no posted master. True when both end labels use the dimension word that would make the stem same_as_master (the fieldwork language's ordinary word for "justified", or its negation; "ordinary" as in the stem rule above), and they sit on the same ends as the master's. An intensifier dropped or changed doesn't matter ("cannot be justified" matches "never justifiable"). A label that names the dimension by another word (right or wrong, acceptable, reasonable) makes it false, even where the ordinary word is added beside it. Labels on the other ends are a matter for scale_direction, not for this value; compare each label with the master's label on the same printed end. Where only one end is labelled, or the labels are taken from a stem clause, the same test applies to what is printed. Where the master's own end labels carry no dimension word ("Never" and "Always" alone, say), the test is whether the national labels render the master's: labels that are the ordinary words for never and always on the same ends match, and labels that add a dimension word match only if it is the ordinary word for "justified" in the fieldwork language.
- scale_conflict: boolean, the card and the precodes differ; false where there is no card.

### 6.5 mode (key field, one per survey)

- Quote role mode: the sentence that states how the interviews were done, from its start to its end. Over 300 characters: keep the clause that states the mode, cut at word boundaries.
- mode_class: face_to_face_paper (interviewer present, paper), face_to_face_computer (interviewer present, computer or tablet), face_to_face_unspecified (interviewer present, medium not stated), telephone, self_completion (the respondent completes the questionnaire alone: by mail, on the web, or on paper left with them), or mixed (the documents state that, by design, different respondents were interviewed in different modes, or a choice of mode was offered; a few interviews completed another way and given as exceptions don't make a survey mixed, and self-completion of a section within an interview doesn't either, that goes in item_mode).
- Only an explicit statement of the mode counts. A questionnaire's layout or format (interviewer instructions, routing, a card) is not evidence.
- Sources, in order: a method report of this survey (including a technical sheet), then a cover sheet or note (one listed for the wave only if it names this survey's country; it need not also name the year, since it is listed for the wave), then the national questionnaire's header or instructions. A document of another survey or wave is never a source.
- Where two sources state different modes, the method report's is taken as mode, the other is quoted as mode_conflicting, and mode_conflict is true. Otherwise mode_conflict is false.
- not_compared.mode_shares: shares by class, 0 to 1, where stated; null otherwise.
- Field-level doc_id: the document of the mode quote.
- If no source states the mode: not_found, reason absent_from_documents, with docs_searched.

### 6.6 Other fields

These are compared too, but are not key fields.

| Key | Values | Quote roles |
|---|---|---|
| item_mode | Where the documents state that the item's battery was asked in a different mode from the rest of the interview: item_mode_class (same values as mode_class), the statement quoted in role mode; doc_id is the mode quote's document. Otherwise not_found, reason absent_from_documents | mode |
| show_card@<doc_id> | show_card: yes or no; card_text_given: boolean, true only where the card itself is printed as a card in the documents (a scale printed at the battery head doesn't count); always false where show_card is no. Found only when a document states it: yes when a card is named for the item or its battery, no only when a document states that no card was used; otherwise not_found, reason absent_from_documents. The card_label quote is required when found: for yes the card's label or number as printed, for no the statement that no card was used | card_label |
| position@<doc_id> | item_number: string as printed; battery: string, the battery's own number or label as printed, or null where it has none (a card's label is not a battery label); place_in_battery: integer, 1-based; before, after: strings, the item numbers printed for the neighbouring items, or null at a battery's end. Neighbours are never quoted. item_number, battery, before and after are compared without punctuation or spaces, as anchors are | item |
| dates | start, end: dates as YYYY, YYYY-MM or YYYY-MM-DD, as precise as the document; from a method report; doc_id is the dates quote's document | dates |
| language_versions | languages: the fieldwork languages, English names, sorted; versions: the ids of the posted national documents not set aside, in numeric order. Where the languages come from the posted national questionnaires alone (rule 3 of section 5), quotes may be empty, doc_id is the first id in versions, and the note is exactly "from posted documents"; otherwise doc_id is the languages quote's document | languages |
| dk@<doc_id> | dk_handling: on_card, read_out, volunteered_only or code_printed; dk_code: integer as printed, or null. Found when a document states how DK is handled, or when a DK code or column is printed with the item or its battery, with a dk quote. code_printed: a code or column is printed and nothing says how DK is handled. volunteered_only: only where a document says DK is not read out or shown. Otherwise not_found, reason absent_from_documents | dk |
| difference_wording@, difference_scale@, difference_labels@ (<doc_id>) | value: same, differs or not_assessed. differs where item_class or stem_class isn't same_as_master (wording), scale_points or scale_codes differ from the master's (scale), or scale_labels_match_master is false (labels) | national and master@<m>, both required when found |
| difference_card@, difference_order@, difference_instructions@ (<doc_id>) | value: same, differs or not_assessed. Card: whether the item uses a card where the master does, or not. Order: the item's place in its battery, the value coming from position's before and after against the master's neighbours. Instructions: the interviewer instruction printed for the battery | national and master@<m>, both required when found |

The national quote of a difference key is the national text compared: the item for difference_wording and difference_order, the codes (as scale) for difference_scale, the end labels (as scale_labels) for difference_labels, the card's label for difference_card, the battery's interviewer instruction for difference_instructions. The master@<m> quote is the corresponding text in master m.

A ballot or version that doesn't ask the item: wording@<doc_id> is not_found with reason not_asked_in_this_ballot, and so is every other per-version key of that document (scale, position, dk, show_card and the six difference keys). The gate is still recorded.

Differences that can't be made: each difference key derives from one field: difference_wording and difference_instructions from wording, difference_scale and difference_labels from scale, difference_card from show_card, difference_order from position. Where that field is not_found or cannot_read, the difference key is not_found with the same reason, and docs_searched lists that field's documents (for cannot_read, its document). Where the item is in no posted master, every difference key is not_found with reason absent_from_documents.

Difference keys with nothing to quote on one side: difference_card's national quote is show_card's card_label quote (for show_card no, the statement that no card was used) and its master quote is the master's card label for the battery; difference_instructions likewise with the battery's interviewer instruction. Where either side prints nothing quotable for the card, or the national document or the master prints no interviewer instruction, the key is not_found, reason absent_from_documents. difference_order: before and after are compared with the master's after normalizing (no punctuation or spaces); a null (the item at an end of its battery) matches only a null on the same side in the master.

Where master_doc_id is "undetermined", each difference value is a list of `{master_doc_id, value}`, one per master, and the master@<m> quotes are one per master.

### 6.7 Notes

Any field may carry a `note`: free text, never compared and never evidence. Use it to say why you chose a value where the definitions leave a choice, to record something you saw that no field holds, or to flag a doubt. Never put in a note a quote that a role should hold.

### 6.8 Statuses

| Status | Use | Must carry |
|---|---|---|
| found | The value was found, with its quotes | field-level doc_id; the quotes; derived values |
| not_found | Searched as in 6.1 and absent | reason (no_national_document, absent_from_documents or not_asked_in_this_ballot) and docs_searched |
| cannot_read | The item was located, but you can't reliably read the script, the scan or the text layer there, or the item quote isn't unique on its page | doc_id, page and one reason from this list: text_layer_garbled (a text_layer page whose layer is garbled or lacks what is needed), quote_not_unique, scan_quality (a transcription page too poor to read, or more than 20% `[?]`), font_unreadable (the page image shows glyphs that aren't the document's script, as from a legacy font) |

Use cannot_read only after you have located the item. If you can't find the item, search by 6.1 and report not_found. Use not_asked_in_this_ballot only where the documents show a ballot or version that doesn't include the item, and then for every per-version key of that document (section 6.6). Never use "unassessed"; the comparison assigns that.

### 6.9 Errors to avoid

- A quote that isn't what its role says: a neighbouring item, the master's text given as national, a back-translation.
- A derived value the quotes don't support.
- not_found where the documents do state the value, or not_found with the wrong reason.
- A value from the wrong survey, year or language version.
- The item recorded as found in a version that doesn't ask it, or as not asked in one that does.

## 7. Quote format

Each quote has role, doc_id, page, kind, text and, by kind, offsets or an anchor. Each role occurs at most once in a field key. A quote starts and ends on a character that isn't a space and is at most 300 characters. Neighbouring items are never quoted.

Text-layer quotes (kind `text_layer`):
- The page's text is `pdftotext -raw -f N -l N <file> -`, normalized by `normalize()` in `scripts/measurement_text.py` (version 1.0.0).
- `start` and `end` are offsets in that normalized text, and `text` is exactly the slice from start to end, including any U+00AD marker inside it. Compute offsets with the script's `find()`, not by eye.
- The item quote must occur once only on its page. If its text occurs more than once, the field is cannot_read with the reason quote_not_unique.
- For every other role, the offsets say which occurrence is meant. Where the same text occurs more than once on the page, the quote is the occurrence that belongs to the item: for stem, the nearest before the item quote; for every other role, the nearest after it.

Transcribed quotes (kind `transcribed`):
- Master pages set to transcription are transcribed too.
- An unreadable character is written `[?]`, one `[?]` per character. If more than 20% of a role's characters are `[?]` (each counting as one character), the field is cannot_read with the reason scan_quality.
- `anchor` by role: stem, the battery's number where one is printed, otherwise its first item's number; item, scale, scale_end, scale_labels, scale_precodes, publisher_english, card_label, dk, national (all six difference keys): the item's number ("" for scale, scale_end and scale_labels on a card; scale_labels takes the stem's anchor otherwise); master_stem@<m>, as stem in master m; master_item@<m>, master_scale@<m>, master_scale_end@<m>, master_scale_labels@<m> and master@<m>: as the national role, in master m; mode, mode_conflicting, dates, languages, cover_year, doc_country, doc_language, doc_kind: "".
- An item number is written as printed; it is compared without punctuation or spaces, keeping any letter prefix ("V 197." and "V197" are the same anchor).

Choosing among passages:
- A row of a table (a label and its value): the quote holds the row label with its value.
- A `<role>_cont` quote takes the anchor its role would take.
- A sentence that runs across a page break: the part before the break is the role's quote, and the part after it, starting at the top of the next page, is quoted in role `<role>_cont` (for example `languages_cont`), with the same anchor rule as its role. Both are needed where the values are split between them.
- Several passages that state the same thing (two sentences that state the mode, say): the first in document order, taking the documents in the order of sources the field gives (for mode, section 6.5).
- A general instruction printed on many pages (a note on missing codes at the top of each page): the occurrence on the item's page, otherwise the first.

Cuts for a quote over 300 characters: stem, keep the last 300 characters, starting at a word boundary; scale_labels, as the mode-type roles; item and publisher_english and the like, cut at the last word boundary before 300; mode-type roles, keep the clause that states the fact. Any role or case not named here is cut at the last word boundary before 300 characters. Roles for which the master is quoted take the same cut as their national role.

## 8. Output

Write one JSON object, valid against `measurement/schema/read.schema.json`, to `measurement/work/reads/checker/<S025>.json` (create the directory if needed), with:

- `read_id`: `checker-<S025>`
- `survey`: `WVS:<S025>`
- `role`: `checker`
- `model`: the model name you are running as, as the task message gives it
- `prompt_id`: `checker-B-8`
- `prompt_sha256`: the sha256 of this file, if the task message gives it; otherwise leave it out
- `date`: today's date, YYYY-MM-DD
- `set_aside`: as in section 5 (an empty list if none)
- `basis_appeals`: the pages you reported as text_layer_garbled, as in section 4 (leave it out or give an empty list if none)
- `fields`: keyed as in the definitions: wording@, scale@, gate@, show_card@, position@, dk@ and the six difference_*@ keys for each national doc_id used; mode, item_mode, dates and language_versions once; wording@none and scale@none only when there is no national document.

Before you finish, validate the file against the schema (for example with the `jsonschema` package, run with `python -I`), then check each text_layer quote: its text must be the slice [start, end) of the page's normalized text, and the item quote must be unique on its page. Check also that a quote's kind matches its page's basis, that each role occurs once per key, that every found field has a doc_id, and that a survey-level doc_id is the document of its main quote. Fix what fails. Where you can't, change the field to cannot_read with its document, page and reason.

Your final message gives the path of the file, the doc_ids you used and set aside, every field you recorded as not_found or cannot_read, and your open questions (section 9 of these instructions says what belongs there). Don't say what you expect other readers found.

## 9. What to report as open questions

At the end of your final message, list anything the definitions or these instructions left unclear that affected your read: what you decided, and why. Don't resolve an ambiguity silently.

## 10. Open questions in these instructions (author B)

Version 1.6.1 settles every question the earlier versions raised. Anything still open the reader settles in the field's note; none is known now.
