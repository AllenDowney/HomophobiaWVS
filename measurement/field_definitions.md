# Field definitions for the measurement record

Task 11, phase 1. Version 1.6.2, 2026-12-15, by purple:
- the first draft was revised after a cold review, with all 12 findings accepted (section 12);
- versions 1.2 and 1.3 settle the open questions the two prompt authors raised (section 11);
- versions 1.4 and 1.5 follow the known-answer reads and the check round (sections 11.3 and 11.4);
- version 1.6 closes the gaps the calibration found, and is the version for the full WVS run (section 11.5); 1.6.1 settles the prompt authors' questions on it (section 11.6), and 1.6.2 the first full-run reads' (section 11.7). Allen decided on 2026-12-15 to skip the pilot and run every WVS survey under it.

The extractor's and the checker's prompts are written from this document by different authors, and both reads work to it ([plan](../planning/measurement_record.md), section 3.2). It says what each field is, where it is looked for, what values it takes and what counts as an error. It doesn't say how a reader should go about the work, which is for the prompts.

Nothing here is taken from a questionnaire. No document was read to write it. The formats are in [schema/read.schema.json](schema/read.schema.json); `scripts/compare_reads.py` applies the comparison rules of section 9.

## 1. What a record is

One record per survey, as [surveys.csv](../estimates/tables/surveys.csv) identifies it: program and S025 (for example WVS:81998, Albania 1998). Each read finds the item in the survey's national questionnaires and in the wave's master questionnaire, and quotes it from both.

**The item description.** The coordinator gives both reads this text, word for word, and nothing else about which item to find:

> The item to find asks for the respondent's own view of homosexuality, in whatever words the document uses. It is one item in a battery in which the respondent answers each item in the same way, in turn. It is not an item that the respondent picks or names from a list, and not one that asks what others, such as churches, should say or do about it.

A survey can post several national questionnaires: language versions, ballots, or versions for parts of the sample. Fields that can differ between them are recorded once per national document, keyed by its document id (section 2.1).

## 2. What both reads receive

The coordinator gives both reads the same inputs, and nothing else:

| Input | Source |
|---|---|
| The survey's identifier: program, country, wave, S020 and S025 | surveys.csv and pdt.load |
| The item description (section 1) | This document |
| S022 and S023 (fieldwork start and end, year and month), and the interview languages | `measurement/work/survey_inputs.csv`, aggregates per survey read through pdt.load. pdt-wvs has no interview-language variable yet ([issues.md](../planning/issues.md), 9), so that column is empty for now |
| Every document the phase 2 inventory lists for the survey, and the masters posted for its wave | `data/questionnaires/wvs/`, with id and sha256 in `measurement/work/sources.jsonl` |
| For each page of each document, its basis: text_layer or transcription | `measurement/work/page_basis.jsonl`, set by the scan detector (`scripts/pdf_textlayer.py`). A read can't override it (section 3.3) |
| This document and the schema | |

Each read writes one JSON object, valid against the schema, to `measurement/work/reads/<role>/<S025>.json`, with read_id `<role>-<S025>` (for example `checker-81998`). The roles are extractor, checker and tie-break.

### 2.1 Field keys

| Key | One per |
|---|---|
| wording@<doc_id>, scale@<doc_id>, gate@<doc_id>, show_card@<doc_id>, position@<doc_id>, dk@<doc_id> | National document used |
| difference_wording@<doc_id>, difference_scale@<doc_id>, difference_labels@<doc_id>, difference_card@<doc_id>, difference_order@<doc_id>, difference_instructions@<doc_id> | National document used |
| mode, item_mode, dates, language_versions | Survey |
| wording@none, scale@none | Survey, only when no national document is listed (status not_found, reason no_national_document) |

The set of keys a read records is part of its answer. A version that one read records and the other doesn't is a disagreement on that key.

Every key has a doc_id at field level when its status is found:
- for a per-version key, the national document's id (the one in the key);
- for a survey-level key, the document of its main quote: the mode quote for mode and item_mode, the dates quote for dates, and the languages quote for language_versions. Where language_versions has no quote (section 6), its doc_id is the first of its versions.

### 2.2 Notes

Every field may carry a note: free text, kept with the read and ignored by the comparison. Use it to say why a value was chosen where the definitions leave a choice, to record something the reader saw that no field holds, or to flag a doubt. A note is never evidence for a value, and never holds a quote that a role should hold.

## 3. Conventions for every field

### 3.1 Documents and what each is a source for

| Document kind (inventory) | What it is | Source for | Searched before not_found for |
|---|---|---|---|
| national questionnaire | The questionnaire used in the field, in a fieldwork language of the survey | Wording, scale, show card, position, DK, differences, gate; mode only from its header or instructions | Every per-version field; mode and dates |
| master | A master questionnaire posted on the wave's own listing | The master roles only | The master roles |
| method report | A document in the listing's "Sampling & Methodology" section: methodology questionnaire, study description, technical report or technical sheet, sample design, field report, country report | Mode, item_mode, dates, language versions | Mode, item_mode, dates, language versions |
| show cards | Cards printed in the questionnaire or posted as their own document | Scale, show card | Scale, show card |
| cover sheet, notes | Listed with the questionnaire, or for the wave | The gate; mode, dates and language versions where they state them explicitly. A cover sheet listed for the wave is a source for mode only if it names this survey's country | Mode, dates, language versions |
| country-specific codes | Code lists for national variables | Nothing | Nothing |
| codebook, results | The publisher's documentation of the data | Nothing | Nothing |
| back-translation | A rendering of the national questionnaire into English, made for the publisher | Nothing | Nothing |

### 3.2 Bases

Every value has exactly one basis ([plan](../planning/measurement_record.md), section 4.3).

| Basis | Use it for |
|---|---|
| quoted | Text copied from a page whose basis is text_layer |
| transcribed | Text read from the image of a page whose basis is transcription |
| derived | A value obtained from quoted or transcribed text by a rule in this document |
| agent_reading | An English rendering, or a judgment of meaning |
| corrected | A value that departs from the documents because they conflict or are wrong, with the reason |
| not_found | Searched for by the rule in 3.6 and not in the documents |

### 3.3 Quotes and their roles

Each quote has a role, a document id, a page (1-based, as the PDF numbers it), a kind, the text and an anchor. Each role occurs at most once in a field key. Master roles carry the master's document id in the role name (`master_item@1317`), so a key can hold one of each per master (section 8).

| Role | Key | Starts | Ends | Anchor when transcribed | If over 300 characters |
|---|---|---|---|---|---|
| stem | wording | The first word of the battery's question | The last word before the battery's first item. Interviewer instructions and printed codes are left out | The battery's number where one is printed, otherwise its first item's number (both as defined under "Item numbers" below) | Keep the last 300 characters, starting at a word boundary |
| item | wording | The item's number as printed (see "Item numbers" below) | The end of the item's own text, before its codes, the next item's number, or an English gloss printed with it (the gloss is publisher_english) | The item's number | Cut at the last word boundary before 300 |
| master_stem@<m>, master_item@<m> | wording | As stem and item, in master m | As stem and item | As stem and item, in master m | As stem and item |
| publisher_english | wording | The publisher's English for the item, where the survey's own documents print one beside or after a non-English national text, including a gloss on the item's line | As item | The item's number | As item |
| scale | scale | The first substantive code of the item's own row of codes, or of the card's row where the scale comes from a card and the card prints codes | The last substantive code. Codes for don't know, refusal and no answer are left out | The item's number ("" on a card) | Cut at the last word boundary before 300, and quote the rest as scale_end |
| scale_labels | scale | The end labels as printed: on the card where one is posted, otherwise at the battery head or with the item, otherwise in a clause of the stem that defines the end codes. Labels printed over several lines are transcribed one label at a time, left to right, each label's lines joined | The last end label | As stem ("" on a card) | As mode |
| scale_end | scale | Only for a code row over 300 characters: the rest of the row | As scale | As scale | Not applicable |
| scale_precodes | scale | Where the scale's source is a card: the codes printed beside the item in the questionnaire | As scale | The item's number | As item |
| master_scale@<m>, master_scale_labels@<m> | scale | As scale and scale_labels, in master m | As scale and scale_labels | As scale and scale_labels, in master m | As scale (master_scale_end@<m> for the rest) |
| mode | mode, item_mode | The sentence that states how the interviews were done | Its end | "" | Keep the clause that states the mode, cut at word boundaries |
| mode_conflicting | mode | Where two sources state different modes: the other source's sentence | Its end | "" | As mode |
| dates | dates | The sentence that states the fieldwork dates | Its end | "" | As mode |
| languages | language_versions | The sentence that states the languages of the interviews | Its end | "" | As mode |
| cover_year, doc_country, doc_language, doc_kind | gate | The words on the questionnaire's cover or first page that give the year or years, name the country, the language, and what kind of document it is | Their end | "" | Cut at the last word boundary before 300 |
| card_label | show_card | For yes, the card's label or number as printed where a document names it for the item or its battery; for no, the statement that no card was used | Its end | The item's number | As item |
| dk | dk | The instruction or code for don't know printed with the item or its battery | Its end | The item's number | As item |
| national | difference_* (all six) | The national text compared: the item for difference_wording and difference_order, the codes (as scale) for difference_scale, the end labels (as scale_labels) for difference_labels, the card's label for difference_card, the battery's interviewer instruction for difference_instructions | Its end | The item's number | As item |
| master@<m> | difference_* (all six) | The corresponding text in master m | Its end | The master item's number | As item |

Any role or case the last column doesn't settle is cut at the last word boundary before 300 characters.

A `<role>_cont` quote takes the anchor its role would take.

**Choosing among passages.**
- A row of a table (a label and its value): the quote holds the row label with its value, since the label is what makes the statement explicit.
- A sentence that runs across a page break: the part before the break is the role's quote, and the part after it is quoted in role `<role>_cont` (for example `languages_cont`), starting at the top of the next page. Both are needed where the values are split between them.
- Several passages that state the same thing (two sentences that state the mode, say): the first in document order, taking the documents in the order of sources the field gives (for mode, section 5.3).
- A general instruction printed on many pages (a note on missing codes at the top of each page): the occurrence on the item's page, otherwise the first.

**Text.** Quotes copy what the page shows, in its own script, without correcting spelling, expanding abbreviations or translating. A quote starts and ends on a character that isn't a space. In a transcription, a character that can't be read is written `[?]`, one `[?]` per character. If more than 20% of a role's characters are `[?]` (each `[?]` counting as one character), the field is cannot_read with the reason scan_quality. Neighbouring items are recorded by number, never quoted.

**Text-layer quotes.**
- The page's text is extracted with `pdftotext -raw` and normalized with `scripts/measurement_text.py` (version 1.0.0): NFKC, a line-end hyphen becomes the marker U+00AD, and whitespace is collapsed.
- A quote's start and end are offsets in that normalized text, and its text is exactly the slice from start to end, including any U+00AD marker inside it.
- The item quote, which begins with the item's number, must occur once only on its page. If its text occurs more than once, the field is cannot_read with the reason quote_not_unique.
- For every other role, the offsets say which occurrence is meant. Where the same text occurs more than once on the page (a scale row repeated under each item, say), the quote is the occurrence that belongs to the item: for stem, the nearest before the item quote; for every other role, the nearest after it.

**Transcribed quotes.**
- A page whose basis is transcription is transcribed, master pages included, with kind transcribed.
- Its anchor is given in the table above: an item number, or "" for roles that sit outside the battery.
- An item number is recorded as printed, then compared without punctuation or spaces, keeping any letter prefix. "V 197." and "V197" are the same anchor.

**Item numbers.** An item's number is the label printed for the item within its battery: a variable number (V197), a question number, a number (5.) or a letter (e., L)). Data-column or card-column numbers (the column positions printed beside an item for keying, often in boxes or as a pair such as 622-623 or 622/623) are not item numbers, and a pair of column numbers printed with a battery is not a battery number.
- Where an item has its own label and also column numbers, the label is its number: the item quote starts at the label, and the column numbers are left out of it.
- Where an item has only column numbers, they are its number: the item quote starts at them, and they are its anchor.
- The same rule gives position's item_number, before and after, and every anchor that is "the item's number". A battery labelled only by column numbers has no battery number (null), so the stem's anchor is its first item's number.

**Where the scale sits.** The scale quote may sit on the item's page, on the page that heads the item's battery, or on the show card the item names.

**Page basis.** Each page's basis is set before either read and is binding. A page set to text_layer is quoted from its text layer. If that layer turns out garbled on the page the read needs, or lacks what the read needs (values in form boxes that don't extract, say), the field is cannot_read with the reason text_layer_garbled. It is not transcribed instead.

**Basis appeal.** A read that reports text_layer_garbled also lists the page in its basis_appeals, as `{doc_id, page, reason}`. The coordinator looks at the page. If the appeal is upheld, the page's basis becomes transcription, the appeal is recorded in [basis_appeals.csv](basis_appeals.csv) (applied by `scripts/pdf_textlayer.py` whenever page_basis.jsonl is rebuilt), and the fields that need the page are read again by both reads. A read never changes a basis itself.

### 3.4 Statuses

| Status | Meaning | Must carry |
|---|---|---|
| found | The value was found, with its quotes | doc_id; the quotes |
| not_found | Searched for by the rule in 3.6 and absent | A reason: no_national_document, absent_from_documents or not_asked_in_this_ballot; the ids of the documents searched |
| cannot_read | The item was located, but the reader can't reliably read the script, the scan or the text layer there, or the item quote isn't unique on its page | The document id, the page and one reason: text_layer_garbled (a text_layer page whose layer is garbled or lacks what is needed), quote_not_unique, scan_quality (a transcription page too poor to read, or more than 20% `[?]`) or font_unreadable (the page image shows glyphs that aren't the document's script, as from a legacy font) |

A difference_* key whose source field is not_found or cannot_read takes that field's reason instead (section 6).

cannot_read is used only after the item is located: a reader who can't find the item searches by 3.6 and reports not_found. A guess presented as found is an error; cannot_read is not. unassessed is never a read's status: it is what the comparison assigns to a field it can't settle (section 9). The calibration report gives the rate of cannot_read by script.

### 3.5 Formats

Integers for counts, codes and places; JSON booleans for yes-or-no values; dates as YYYY, YYYY-MM or YYYY-MM-DD, as precise as the document. Languages are given by their English names. Mode shares are numbers from 0 to 1, or null where not stated. The schema gives every format and every value.

### 3.6 Searching before not_found

A field is not_found only after every document that is searched for it (section 3.1) has been searched. For the item, that means looking for the item described in section 1 and for the battery it belongs to. For mode, dates and languages, it means every method report, cover sheet and note, and the first pages of each national questionnaire. The read lists the documents it searched.

### 3.7 What counts as an error in a key field

- A quote that isn't the item, scale or mode statement it claims to be: a neighbouring item, the master's text given as national, or a back-translation.
- A derived value that the quotes don't support.
- not_found when the documents do state the value, or not_found with the wrong reason.
- A value from the wrong survey, year or language version.
- An item recorded as found in a ballot or version that doesn't ask it, or as not asked in one that does.
- For a survey with several versions, an error in any version. Each error counts once for the survey.

A field correctly recorded as not_found, or reported as cannot_read, is not an error.

## 4. The right document (gate@<doc_id>)

For each national document a read uses, it records what the document says about itself on its cover or first page. That is the first page of the questionnaire itself: where the PDF binds other documents in front of it (a technical report sheet, say), the first page of the questionnaire part.

| Sub-field | Value | Quote role | Compared with |
|---|---|---|---|
| doc_country | The country, by its English name, from any words on the first page that name it, an introduction read to the respondent included (a list of country codes doesn't name it) | doc_country | The survey's country |
| doc_year | Integer: the year printed; or [first, last] where a range is printed, as two integers (a two-digit last year is expanded) | cover_year | S020, and S022 to S023: a range passes if it overlaps the fieldwork years |
| doc_language | The language, by its English name | doc_language | The fieldwork languages (section 4.1) |
| doc_kind | national_questionnaire, master, back_translation or other | doc_kind | National questionnaire |

doc_kind records the kind the cover states, in words that name a kind of document: questionnaire, schedule, master, translation, report and the like, in any language. A survey's title alone (the name of the survey and a year) doesn't state it, and doc_kind is then null. doc_kind is other for anything that isn't a national questionnaire, a master or a back-translation, including cover sheets and method reports. A cover in a fieldwork language that calls the document a master questionnaire is recorded as doc_kind master; the document passes the gate and is used as national, since masters are the documents posted on the wave's listing (section 8).

A cover year or range that equals the range printed on the cover of a master posted for the wave is the wave's label, not the document's year. It is recorded as printed, passes the gate, and is flagged by `scripts/data_checks.py`.

A sub-field the cover doesn't state is null and has no quote. Every sub-field that has a value has its quote, and every quote has its value. The gate is found if at least one sub-field is stated. It is not_found, with reason absent_from_documents, only if none is. `scripts/data_checks.py` applies the data side: a cover year from two years before the start of fieldwork to its end, and documented fieldwork dates within a month of S022 to S023.

### 4.1 Fieldwork languages

The fieldwork languages are taken from the first of these that gives them:
1. the interview languages in survey_inputs.csv;
2. a method report, cover sheet or note that states the languages of the interviews, or a national questionnaire of the survey that offers the respondent a choice of interview language;
3. the languages of the national questionnaires posted for the survey, except any whose title, cover or header calls it a translation or an English version.

### 4.2 Rules for choosing

- A document of another country or another wave is set aside, even when the survey's listing posts it, and logged in set_aside with the reason.
- A document whose language isn't a fieldwork language of the survey is set aside as a possible back-translation. So is any document that renders the national questionnaire into English for the publisher, whatever its title. A document whose title, cover or header calls it a translation or an English version stays a back-translation unless a method report states that interviews were done in English with it. A listing title that names English as the document's language ("Questionnaire ... English") calls it an English version.
- An English version is national, not a back-translation, where the survey's own documents show that respondents could take the interview in English: a method report, cover sheet or note of the survey that says so, or a national questionnaire of the survey that offers the respondent a choice of language that includes English (a language question at the start, say). A back-translation, codebook or results document is not such evidence. This holds even where its title or cover calls it an English version. It is then used like any other national version, with its own keys, and English is a fieldwork language of the survey (section 4.1).
- A document in a fieldwork language counts as national even where its text matches the master's word for word.
- Every national document listed and not used goes in set_aside, as `{doc_id, reason}`. set_aside lists national documents only. Masters are never listed there: the master a read follows is recorded as master_doc_id (section 8).

If no national questionnaire is listed, wording@none and scale@none are not_found with reason no_national_document. The master's text is never recorded in their place.

## 5. Key fields

### 5.1 Wording (wording@<doc_id>)

| Sub-field | Basis | Holds |
|---|---|---|
| stem (quote) | quoted or transcribed | Always required, bounded as in 3.3 |
| item (quote) | quoted or transcribed | The item, with its number as printed |
| master_stem@<m>, master_item@<m> (quotes) | quoted or transcribed | The same stem and item in each master m the read compares with (section 8) |
| item_class | derived | The national item against the master's item |
| stem_class | derived | The national stem against the master's stem |
| wording_class | derived | The more severe of item_class and stem_class |
| wording_en_publisher | quoted | The publisher's English for this survey's item, where the survey's documents print one beside a non-English national text (role publisher_english). null for a national text in English. Not the master |
| wording_en_agent | agent_reading | The reader's English rendering of the stem and item, labelled as such |

item_class and stem_class take these values, from least to most severe:

| Value | When |
|---|---|
| same_as_master | A direct rendering of the master's text |
| same_concept_different_words | Different words for the same concept. This includes a word for the people (homosexuals) where the master names the thing, and a descriptive phrase about same-sex relations |
| different_concept | The national text names a different concept from the master's |
| not_in_master | Not a severity: the item is in no posted master (section 8). All three classes take it together |

The judgment is made in the fieldwork language, reading the national text against the master's, by the ordinary meaning of the national words: the language's standard term for homosexuality is same_as_master, whatever its parts mean literally. Words added to the item that repeat the stem's question ("to what extent can that be justified?") are left out of item_class and noted. An item that gives the standard term and adds a descriptive phrase about same-sex relations (in brackets, say) is same_concept_different_words, since the phrase is part of what the respondent is asked about. The English renderings are aids, and are not compared between reads.

**stem_class.** The stem is judged by the dimension it asks the respondent to place each item on, and by that alone.
- The dimension word is the word or phrase the stem uses for the master's "justified". If it is the language's ordinary word for justified (the word a translator would normally choose for "can be justified"), the stem is same_as_master. "Ordinary" is a fact about the fieldwork language, not about a master's text: where the language has several common renderings of "justified" in this sense, each of them is ordinary. Where it has no single word for it, a word or phrase whose ordinary meaning is "can be justified, defended or excused" counts as the ordinary word. If it is another word, even a close one (right or wrong, acceptable, admissible, reasonable, permissible, in order), the stem is same_concept_different_words.
- Everything else in the stem leaves stem_class alone: who speaks to whom (tell me, please indicate, mark), how the answer is given (using this card, on this scale, in the box, a self-completion layout), politeness, word order, and an explanation of what the end codes mean, provided that explanation uses the dimension word too. A stem adapted for self-completion is same_as_master if its dimension word is.
- A stem that offers two dimension words (justified or acceptable, say) takes the less severe class only if one of them is the ordinary word for justified.
- different_concept stays for a stem that asks about a different dimension altogether (how often, how much one approves of people, and so on).

### 5.2 Scale (scale@<doc_id>)

| Sub-field | Basis | Holds |
|---|---|---|
| scale (quote) | quoted or transcribed | The codes: the item's own row, or the card's row where the scale comes from a card |
| scale_labels (quote) | quoted or transcribed | The end labels: from the card where one is posted, otherwise at the battery head or with the item, otherwise from the stem. scale_direction and scale_labels_match_master rest on scale and scale_labels together |
| scale_precodes (quote) | quoted or transcribed | Where the scale comes from a card: the codes printed with the item in the questionnaire |
| master_scale@<m>, master_scale_labels@<m> (quotes) | quoted or transcribed | The codes and end labels in each master m the read compares with |
| scale_points | derived | Integer: the number of substantive response points |
| scale_codes | derived | Integers: the substantive codes, in printed order |
| scale_direction | derived | not_in_master where the item is in no posted master. Otherwise judged by the order in which the end labels are printed, from the first printed code to the last, against the master's ends. as_master: the first printed code carries the meaning of the master's lowest code and the last printed code that of its highest. reversed_from_master: the other way round. other: anything else, for example labels only in the middle, no labels, or labels that don't run from one end to the other. A 0 printed after 9, or last in a row of one-digit codes, stands for 10, where the row is otherwise in ascending order. scale_codes stay as printed |
| scale_labels_match_master | derived | Boolean: the labels and their codes mean the same as the master's (rule below); not_in_master where the item is in no posted master |
| scale_conflict | derived | Boolean: the card and the precodes differ. false where there is no card |

**scale_labels_match_master.** true when both end labels use the dimension word that would make the stem same_as_master (the language's ordinary word for justified, or its negation), and they sit on the same ends as the master's. An intensifier dropped or changed doesn't matter: "cannot be justified" matches "never justifiable", and "can be justified" matches "always justifiable". A label that names the dimension by another word (right or wrong, acceptable, reasonable) makes it false, even where the ordinary word is added beside it. Labels that sit on the other ends are a matter for scale_direction, not for this value; scale_labels_match_master then compares each label with the master's label on the same printed end. Where only one end is labelled, or the labels are taken from a stem clause, the same test applies to what is printed. Where the master's own end labels carry no dimension word (Never and Always alone, say), the test is whether the national labels render the master's: labels that are the ordinary words for never and always on the same ends match, and labels that add a dimension word match only if it is the ordinary word for justified.

**scale_points and scale_codes against the data.** The scale's points and codes are checked against the F118 codes observed in the survey (`scripts/data_checks.py`), and that check takes the place of the second read for them (section 9). Each read still records both values from the documents.

### 5.3 Mode (mode)

One key per survey.

| Sub-field | Basis | Holds |
|---|---|---|
| mode (quote) | quoted or transcribed | An explicit statement of how the interviews were done |
| mode_conflicting (quote) | quoted or transcribed | Where two sources state different modes, the other source's statement |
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

**Sources.** A method report of the same survey, including a technical sheet, then a cover sheet or note (one listed for the wave only if it names this survey's country; it need not also name the year, since it is listed for the wave), then the national questionnaire's header or instructions. A document of another survey or wave is never a source. Where two sources state different modes, the method report's is taken as mode, the other is quoted as mode_conflicting, mode_conflict is true, and the conflict is logged.

**item_mode** (not a key field): where the documents state that the item's battery was asked in a different mode from the rest of the interview (for example a self-completion section), its class (item_mode_class, same values), with the statement quoted in role mode. Otherwise not_found with reason absent_from_documents.

## 6. Other fields

These get the same two reads and comparison, but aren't part of the reported bound.

| Key | Values | Quote roles | Notes |
|---|---|---|---|
| show_card@<doc_id> | show_card: yes or no; card_text_given: boolean, true only where the card itself is printed as a card in the documents (a scale printed at the battery head doesn't count); always false where show_card is no | card_label, required when found | Found only when a document states it. yes when a card is named for the item or its battery; no only when a document states that no card was used. Otherwise not_found, reason absent_from_documents |
| position@<doc_id> | item_number: string, as printed; battery: string, the battery's own number or label as printed, or null where it has none (a card's label is not a battery label); place_in_battery: integer, 1-based; before, after: strings, the item numbers printed for the neighbouring items, or null at a battery's end | item | Neighbours by number, not quoted. item_number, battery, before and after are compared without punctuation or spaces, as anchors are (3.3) |
| dates | start, end: dates (formats in 3.5) | dates | Compared with S022 to S023; a disagreement goes to issues.md |
| language_versions | languages: the fieldwork languages (section 4.1), English names, sorted; versions: the ids of the posted national documents not set aside, in numeric order | languages (where a document states them) | Where the languages come from the posted national questionnaires alone (rule 3 of 4.1), quotes may be empty, doc_id is the first id in versions, and the note is exactly "from posted documents" |
| dk@<doc_id> | dk_handling: on_card, read_out, volunteered_only or code_printed; dk_code: integer as printed, or null | dk, required when found | Found when a document states how DK is handled, or when a DK code or column is printed with the item or its battery. code_printed: a code or column is printed and nothing says how DK is handled. volunteered_only: only where a document says DK is not read out or shown. Otherwise not_found, reason absent_from_documents. Compared with dk_pct in surveys.csv |
| difference_wording@<doc_id>, difference_scale@<doc_id>, difference_labels@<doc_id> | value: same, differs or not_assessed | national and master@<m>, both required when found | differs where item_class or stem_class isn't same_as_master (wording), scale_points or scale_codes differ from the master's (scale), or scale_labels_match_master is false (labels) |
| difference_card@<doc_id>, difference_order@<doc_id>, difference_instructions@<doc_id> | value: same, differs or not_assessed | national and master@<m>, both required when found | Card: whether the item uses a card where the master does, or not. Order: the item's place in its battery; the national quote is the item quote, and the value comes from position's before and after against the master's neighbours. Instructions: the interviewer instruction printed for the battery |

**A ballot or version that doesn't ask the item.** wording@<doc_id> is not_found with reason not_asked_in_this_ballot, and so is every other per-version key of that document: scale, position, dk, show_card and the six difference keys. The gate is still recorded.

**Differences that can't be made.** Each difference key derives from one field: difference_wording and difference_instructions from wording, difference_scale and difference_labels from scale, difference_card from show_card, difference_order from position. Where that field is not_found or cannot_read, the difference key is not_found with the same reason, and docs_searched lists that field's documents (for cannot_read, its document). Where the item is in no posted master, every difference key is not_found with reason absent_from_documents, since there is no master text to quote.

**Difference keys with nothing to quote on one side (1.6.1).**
- difference_card: the national quote is show_card's card_label quote (for show_card no, the statement that no card was used); the master quote is the master's card label for the battery. Where either side prints nothing that can be quoted for the card, difference_card is not_found, reason absent_from_documents.
- difference_instructions: the same. Where the national document or the master prints no interviewer instruction for the battery, the key is not_found, reason absent_from_documents.
- difference_order: before and after are compared with the master's after normalizing (section 9). A null (the item at an end of its battery) matches only a null on the same side in the master.

## 7. Formats summary

The schema names every value. In short: classes and statuses are fixed strings; counts, codes, places and years are integers; yes-or-no values are booleans; mode shares are numbers from 0 to 1 or null; lists of languages and document ids are sorted.

## 8. The master

A read records master_doc_id at field level, in every key that compares with a master: the master its national document follows, judged from the order and numbering of the item's battery, or "undetermined" where it can't tell. Where the item is in no posted master, master_doc_id is "undetermined".
- Where it names one master, the master roles carry that master's id, and each comparison with the master is a single value.
- Where it is "undetermined", the read quotes the master roles from every master posted for the wave, each under its own role name (`master_item@1310`, `master_item@1311`, ...). Every comparison with the master (item_class, stem_class, wording_class, scale_direction, scale_labels_match_master, and the difference values) is then a list with one entry per master, each giving the master's document id and the value.

Where the item is in none of the masters posted for the wave, the master roles are not_found with reason absent_from_documents: wording and scale carry no master quotes, their docs_searched lists the masters searched, and item_class, stem_class, wording_class, scale_direction and scale_labels_match_master are not_in_master. With master "undetermined", a per-master entry is not_in_master where the item is missing from that master only, and that master has no quotes.

The master's text is always quoted from a master document, never supplied from memory.

## 9. How two reads are compared

`scripts/compare_reads.py`, version 1.6.0. Agreement rests on values, documents and anchors, not on where a quote starts or stops.
- The set of field keys is compared; a key one read lacks is a disagreement on it.
- Within a key: the status, and for not_found the reason; the field-level doc_id; master_doc_id; the derived values; and, for each quote role both reads give, where the quote is.
- Where a quote is: the same document and page; for a transcribed quote, the same anchor; for a text-layer quote of a role tied to the item (item, scale, scale_precodes, card_label, national, master_item, master_scale, master), spans that overlap, so that the same occurrence is meant. Roles outside the battery (mode, mode_conflicting, dates, languages, the gate roles, scale_labels, dk, stem) need only the same document, page and anchor.
- The set of roles is compared, except roles that only carry extent: scale_end, master_scale_end, `<role>_cont` and publisher_english. A value-bearing role (item, stem, scale, scale_labels, scale_precodes, mode_conflicting, card_label, dk, national and the master roles) that one read gives and the other doesn't is a disagreement.
- Quote text is compared only where the text is the value: the item and the stem.
  - Item: text-layer spans overlap by at least 80% of the shorter span, with the same text on the overlap; transcribed, at most max(2 characters, k × length) edits.
  - Stem: only the part both quotes cover is compared, and a difference in where either starts or ends doesn't count. Text-layer: the same text on the overlap of the spans. Transcribed: the best overlap of the two texts, covering at least half of the shorter, within max(2, k × overlap length) edits.
- Every other quote is checked by the machine checks of each read on its own (a text-layer quote is the slice of its page at its offsets; kinds follow the page basis), not against the other read's quote.
- Notes, English renderings and mode shares are kept, never compared.
- scale_points and scale_codes are not compared between the reads where the survey's F118 codes are known; the check against the data replaces that comparison. If both reads give the same values, they agree on them. If they differ and exactly one read's values pass the check (`data_checks.check_scale`: the observed codes lie within the read's codes and points), the passing values stand and the reads agree on them. If both pass, or neither does, they disagree as before. Values that both reads give and the data rejects are logged in [issues.md](../planning/issues.md) by the data check, not routed as a disagreement between the reads.
- A read that breaks a rule here disagrees with every other read on that key. The rules: a role twice; a quote kind against the page basis; a text-layer quote whose text isn't its slice; a not_found without its reason or documents; a cannot_read without its document, page and reason; a found field without a doc_id; a survey-level doc_id that isn't its main quote's document; a gate sub-field without its quote, or a quote without its value; show_card or dk found without its quote; a found difference key without both its national and master quotes; language_versions without quotes whose doc_id or note breaks section 6; a transcribed quote more than 20% `[?]`; a master quote for a master whose class is not_in_master; a cannot_read reason not in the list of 3.4.
- Rules across the keys of one read, which make the offending key invalid: the per-version keys of a document whose wording is not_asked_in_this_ballot are not_found with that reason; a difference key whose source field is not_found or cannot_read is not_found with that field's reason; with the item in no posted master, every difference key is not_found with reason absent_from_documents.

k was set on the known-answer set's transcriptions and frozen on 2026-12-14: 0.03 for every text role, 0 for dates and cover_year (so only the floor of 2 edits applies). Of 119 pairs of the same text, 115 were identical; the largest difference was 4 edits in 171 characters (0.023). `<role>_cont` takes its role's k. Changing k needs a new version of this document.

position's item_number, battery, before and after are compared without punctuation or spaces, and a dispute on them is routed as an item number is, whatever the script of the quotes.

## 10. Versions

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-14 | First draft |
| 1.1 | 2026-12-14 | After the cold review (section 12) |
| 1.1.1 | 2026-12-14 | Two clauses from the review restored by the coordinator (2fe37ac): a self-completed section isn't mixed mode; an English version stays a back-translation unless the method report says interviews used it |
| 1.2 | 2026-12-14 | The prompt authors' open questions settled (section 11): the item description; master_stem and master roles keyed per master; the gate's sub-field rule; fieldwork languages; field-level doc_id; notes; every value of the other fields named; anchors and length cuts per role; repeated passages; the quote as a slice of the normalized page; output path and read_id; set_aside and masters |
| 1.3 | 2026-12-14 | The authors' remaining questions after 1.2, decided by the coordinator (section 11.2): ballots that don't ask the item; differences that can't be made; show_card and dk found only when stated; language_versions from posted documents; not_in_master; quotes for all six difference keys; doc_kind other; wave cover sheets as mode sources; the default cut; illegible transcription |
| 1.4 | 2026-12-14 | After the known-answer reads (section 11.3): the final item description; quote rules for scales, stems, table rows, page breaks, repeated and several passages; the gate's questionnaire page, year ranges and doc_kind; item_class for words for people; scale_direction by printed order; dk code_printed; card_text_given and battery; a fixed list of cannot_read reasons; basis appeals; position compared without punctuation; k frozen |
| 1.5 | 2026-12-14 | After the check round (section 11.4), the last version before calibration: scale_labels split from scale; the stem to the first item; the item without an English gloss; item_class by ordinary meaning; doc_kind as stated; cover-year wave labels; doc_country from the first page; listing titles naming English; agreement by values, documents and anchors, with quote text compared only for the item and the stem |
| 1.6 | 2026-12-15 | After calibration (section 11.5), for the full WVS run: stem_class by the dimension word; scale_labels_match_master by the same test; item numbers and column numbers; an item with a descriptive phrase; English versions respondents could choose; scale_points and scale_codes checked against the data in place of the second read |
| 1.6.1 | 2026-12-15 | The prompt authors' questions on 1.6 (section 11.6): the ordinary word for justified; evidence of an English version from any method document of the survey; card_text_given for no card; difference keys with nothing to quote; null neighbours; a wave cover sheet's year; master_doc_id with the item in no master; the anchor of a continuation |
| 1.6.2 | 2026-12-15 | scale_labels_match_master where the master's labels carry no dimension word (section 11.7) |

## 11. The prompt authors' questions

### 11.1 Settled in version 1.2 (2026-12-14)

Raised by the authors of the extractor's and the checker's prompts, merged by the coordinator, and settled from the specification without reading either prompt.

| # | Question | Settled | Where |
|---|---|---|---|
| 1 | How a read knows which item to find | A neutral item description, given to both reads word for word: the topic only, as one item in a battery; no scale, stem wording or item number | 1, 2 |
| 2 | stem_class had nothing to compare against | Role master_stem | 3.3, 5.1 |
| 3 | Quoting several masters | Master roles carry the master's id (master_item@<m>); with master "undetermined", one of each per posted master, and comparisons as lists | 3.3, 8 |
| 4 | Gate sub-fields the cover doesn't state | Null with no quote; the gate is not_found only if no sub-field is stated; enforced in the schema and the comparison | 4 |
| 5 | Fieldwork language with no data and no statement | Interview languages, then a stated document, then the posted national questionnaires not labelled as translations | 4.1 |
| 6 | doc_id for survey-level keys | The document of the main quote | 2.1 |
| 7 | Where to put remarks | A note on every field, ignored by the comparison; mode conflicts get their own role, mode_conflicting | 2.2, 5.3 |
| 8 | Unnamed values of the other fields | All named, with formats; language_versions has role languages; differences split into six keys, three of them with roles national and master@<m> | 6; schema |
| 9 | Anchors for every transcribed role, and masters on scanned pages | Per role in the table; "" for roles outside the battery; master pages set to transcription are transcribed | 3.3 |
| 10 | Which other documents count | Table of document kinds: what each is a source for and when it is searched; codebooks, results, code lists and back-translations are neither | 3.1, 3.6 |
| 11 | Quotes over 300 characters | A cut per role; the scale continues in scale_end | 3.3 |
| 12 | A passage that occurs more than once on a page | The item quote must be unique (else cannot_read, "quote not unique on page"); other roles take the occurrence that belongs to the item, which the offsets record | 3.3 |
| 13 | What the quote text is | The slice of the normalized page from start to end, including any U+00AD marker | 3.3 |
| 14 | Output path and read_id | measurement/work/reads/<role>/<S025>.json; read_id <role>-<S025> | 2 |
| 15 | set_aside when a wave has several masters | set_aside lists national documents only; the master followed is master_doc_id | 4.2, 8 |

### 11.2 Decided for version 1.3 (2026-12-14)

The questions both authors still had after updating their prompts to 1.2 (extractor b9dd476, checker 85e6971), decided by the coordinator. Questions that arise after this are noted in the reads and settled later.

| # | Question | Decided | Where |
|---|---|---|---|
| 16 | A ballot or version that doesn't ask the item | All its per-version keys (scale, position, dk, show_card, difference_*) are not_found with reason not_asked_in_this_ballot | 6 |
| 17 | difference_* when its source field is not_found or cannot_read | not_found with that field's reason | 3.4, 6 |
| 18 | show_card and dk with nothing stated | Found only when a document states it, with a quote; otherwise not_found, reason absent_from_documents. show_card is yes when a card is named for the item or its battery, no only when a document states that no card was used; not_stated is gone from both | 6 |
| 19 | language_versions from the posted national questionnaires alone | Quotes may be empty; doc_id is the first national doc_id in numeric order; the note is "from posted documents"; versions lists the posted national documents not set aside | 2.1, 6 |
| 20 | The item in no posted master | Master roles not_found (absent_from_documents); item_class, stem_class and wording_class take the new value not_in_master (so do scale_direction and scale_labels_match_master); the difference keys are then not_found, absent_from_documents | 5.1, 5.2, 6, 8 |
| 21 | Quotes for the difference keys | All six carry national and master@<m>, both required when found. For difference_order the national quote is the item quote, and the value comes from position's before and after | 3.3, 6 |
| 22 | What doc_kind other covers | Anything that isn't a national questionnaire, master or back-translation, including cover sheets and method reports | 4 |
| 23 | A cover sheet listed for the wave | A source for mode only if it names this survey's country | 3.1, 5.3 |
| 24 | Cut for a role the table doesn't cover | The last word boundary before 300 characters | 3.3 |
| 25 | Partly legible transcription | `[?]` per unreadable character; more than 20% `[?]` in a role makes the field cannot_read, reason "scan quality" | 3.3 |

### 11.3 Version 1.4: after the known-answer reads (2026-12-14)

The extractor's and checker's reads of the 10 known-answer surveys disagreed on 63 keys. Each was sorted as a gap in these definitions, a reading error or a tool problem. These rules close the gaps and tool problems; the coordinator accepted them as proposed.

| # | Disagreement | Rule | Where |
|---|---|---|---|
| 26 | Item numbers, batteries and neighbours compared as raw strings ("5." against "5") | Compared without punctuation or spaces; disputes routed as item numbers | 6, 9 |
| 27 | A DK code or column printed, with nothing on how DK is handled | Found, dk_handling code_printed; volunteered_only only where a document says DK isn't read out or shown | 6 |
| 28 | A year range printed on the cover | doc_year [first, last]; passes if it overlaps the fieldwork years | 4 |
| 29 | A survey title taken as doc_kind | doc_kind only from words naming the kind of document; a title alone gives null; a cover calling a fieldwork-language document a master doesn't make it one | 4 |
| 30 | Other documents bound in front of the questionnaire | The gate reads the questionnaire's own first page | 4 |
| 31 | Scale quoted as codes only, or with labels | One quote of codes and end labels together; codes alone don't support direction or labels | 3.3 |
| 32 | Table rows quoted with or without the row label | With the label | 3.3 |
| 33 | A sentence across a page break | `<role>_cont` for the part after the break | 3.3 |
| 34 | Several passages stating the same thing | The first in document order, in the field's order of sources | 3.3 |
| 35 | A general instruction printed on many pages | The occurrence on the item's page, otherwise the first | 3.3 |
| 36 | Where a two-sentence stem ends | The last sentence before the items that names either end of the response dimension | 3.3 |
| 37 | Free-text cannot_read reasons | A fixed list: text_layer_garbled, quote_not_unique, scan_quality, font_unreadable | 3.4 |
| 38 | card_text_given for a scale at the battery head | true only where the card is printed as a card | 6 |
| 39 | A battery with no label of its own | null; a card label is not a battery label | 6 |
| 40 | scale_direction where 0 stands for 10, or codes aren't in ascending order | Judged by the printed order of the end labels; a 0 printed after 9, or last in a row of one-digit codes, stands for 10 where the row is otherwise ascending | 5.2 |
| 41 | A word for the people where the master names the thing | same_concept_different_words, as is any phrase about same-sex relations | 5.1 |
| 42 | A text-layer page that lacks what the read needs | Basis appeal: the read lists the page, the coordinator decides, and an upheld appeal is recorded and applied | 3.3 |
| 43 | k | Frozen | 9 |
| 44 | The item description also fitted two other items | The final text in section 1 | 1 |

### 11.4 Version 1.5: after the check round (2026-12-14)

The check round re-read the known-answer set under 1.4. Most remaining disagreements were about quote extent while the values agreed. The coordinator accepted these changes and made 1.5 the last version before calibration; non-key gaps stay in notes.

| # | Disagreement | Rule | Where |
|---|---|---|---|
| 45 | One scale quote for codes and labels that sit apart | scale (the codes) and scale_labels (the end labels), quoted separately; masters likewise | 3.3, 5.2 |
| 46 | Where the stem ends, and its anchor | From the battery's question to the first item; anchor the battery's number, otherwise its first item's | 3.3 |
| 47 | An English gloss on the item's line | Not part of the item; it is publisher_english | 3.3 |
| 48 | A standard term whose parts mean something narrower; a clause repeating the stem | item_class by the ordinary meaning; repeated clauses left out and noted | 5.1 |
| 49 | doc_kind on a master-titled cover in a fieldwork language | Recorded as stated (master); passes the gate; used as national | 4 |
| 50 | A cover printing the wave's range | A range equal to a posted master's is the wave label: recorded, passes, flagged | 4; data_checks.py |
| 51 | doc_country from an introduction | Any words on the first page that name the country | 4 |
| 52 | A listing title naming English | It calls the document an English version | 4.2 |
| 53 | Quote extent counted as disagreement | Agreement by values, documents and anchors; text compared only for item and stem, the stem on its overlap | 9 |

### 11.5 Version 1.6: after calibration (2026-12-15)

In the calibration, wording and scale agreed on 14 of 21 keys each, mostly because of three judgments these definitions left open ([plan](../planning/measurement_record.md), "Calibration results"). Allen decided, through main, to close the gaps, skip the pilot and run every WVS survey under 1.6.

| # | Disagreement | Rule | Where |
|---|---|---|---|
| 54 | stem_class for a stem adapted for self-completion, or naming the dimension by a near word | Judged by the dimension word alone: the ordinary word for justified is same_as_master, any other word same_concept_different_words; address, medium and layout don't count | 5.1 |
| 55 | scale_labels_match_master for labels that name the same ends in other words | The same dimension-word test on both end labels; intensifiers don't matter | 5.2 |
| 56 | The number of an item printed with only a letter or with data-column numbers | The item's own label is its number; column numbers only where nothing else is printed; column numbers are never a battery number | 3.3 |
| 57 | The standard term with a descriptive phrase | same_concept_different_words | 5.1 |
| 58 | An English version that respondents could choose (Canada 2020) | National, not set aside, where a method report or a national questionnaire of the survey shows the respondent could take the interview in English | 4.1, 4.2 |
| 59 | scale_points against a truncated printed row (Germany 2013) | scale_points and scale_codes checked against the data's F118 codes in place of the second read | 5.2, 9 |

### 11.6 Version 1.6.1: the authors' questions on 1.6 (2026-12-15)

The two authors raised 12 questions after updating their prompts to 1.6 (checker 4f90daf, extractor 4d9889a). Gaps on key fields are closed here rather than left to each read; so are the cheap non-key ones.

| # | Question | Decided | Where |
|---|---|---|---|
| 60 | "Ordinary word for justified" when the language has several, or none | A fact about the fieldwork language, not a master's text: each common rendering is ordinary; with none, a word whose ordinary meaning is "can be justified, defended or excused" | 5.1 (key: wording, scale) |
| 61 | Evidence of an English version only in a document that isn't national | A method report, cover sheet or note of the survey counts; a back-translation, codebook or results document doesn't | 4.2 (key: which versions) |
| 62 | A wave cover sheet that names the country but not the year, as a mode source | It counts; the wave listing places it | 5.3 (key: mode) |
| 63 | card_text_given where show_card is no | false | 6 |
| 64 | difference_card and difference_instructions with nothing to quote on one side; the national quote for show_card no | The no-card statement is the national quote; with nothing quotable on either side, not_found, absent_from_documents | 6 |
| 65 | A null before or after in difference_order | Matches only a null on the same side in the master | 6 |
| 66 | master_doc_id with the item in no posted master | "undetermined" | 8 |
| 67 | The anchor of a transcribed `<role>_cont` | Its role's anchor | 3.3 |
| 68 | A read with a basis appeal: is the field also cannot_read? | Already settled: yes, cannot_read with reason text_layer_garbled, and the page listed in basis_appeals | 3.3 |
| 69 | The scale_labels anchor when the labels come from a stem whose anchor is a battery number | Already settled: "as stem", so the battery's number | 3.3 |

### 11.7 Version 1.6.2: the first full-run reads (2026-12-15)

| # | Disagreement | Rule | Where |
|---|---|---|---|
| 70 | scale_labels_match_master where the master's labels are Never and Always with no dimension word, and the national labels render them (Poland 1989) | The national labels match if they render the master's labels on the same ends; an added dimension word must be the ordinary word for justified | 5.2 (key: scale) |

## 12. Review and triage (2026-12-14)

A cold review of the first draft (6bad4ff) returned 12 findings; the coordinator accepted all of them.

| # | Finding | Decision | Where (1.1 numbering) |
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
| 10 | Mode evidence and conflicts | Only explicit statements count; a questionnaire's format isn't evidence; the method report wins a conflict, both are quoted, mode_conflict is set and the conflict logged; "mixed" defined; source roles fixed | 5.3. The definition of mixed was written from the coordinator's summary of the review, and completed by the coordinator in 2fe37ac |
| 11 | English and set-aside documents | wording_en_publisher is null for a national text in English; set_aside lists each unused national document with its reason; the ballot error reworded | 3.7, 4, 5.1 |
| 12 | Open points | Settled as the review recommended: item_class and stem_class, with wording_class the more severe; mode_class at survey level plus a non-key item_mode; tolerance max(2 characters, k × length) per role, with k set on the known-answer set and frozen before calibration; the stem always required, cut at a sentence boundary that keeps the response-dimension word | 3.3, 5.1, 5.3, 8, 9 |
