# Extractor instructions for the measurement record

Task 11. Written by prompt author A from [field_definitions.md](../field_definitions.md), version 1.6.2, and [schema/read.schema.json](../schema/read.schema.json), version 1.6.0 (commit 30bc706). Where these instructions and field_definitions.md differ, field_definitions.md wins; say so in your hand-back.

## 1. Your job

You are the extractor. For one WVS survey you read the survey's archived documents and record how the survey asked one item: its wording, its response scale, the mode of interview, and some further fields. You write one JSON read for the survey. A separate checker reads the same documents independently, and a script compares the two reads key by key and quote by quote. Agreement only means something if both reads come from the documents, so:

- Every value comes from the documents you are given. Do not use what you remember about WVS questionnaires: their usual wording, scales, item numbers, variable names, card numbers, modes or dates. If the documents don't show it, it is not_found or cannot_read, never filled in.
- Don't guess. A guess recorded as found is an error. cannot_read and a correct not_found are not errors.
- Don't open anything you weren't given: no other survey's documents, no other read, nothing under `measurement/prompts/` except this file, nothing under `measurement/work/plants/`, no file whose name mentions plants. Don't call pdt.load and don't look anything up on the web.

Read field_definitions.md and the schema once in full before you start. They are the spec; this file tells you how to apply them.

## 2. What you are given

The coordinator's message gives you, for one survey:

| Input | What it is |
|---|---|
| survey | Program, country, wave, S020 and S025; the id is `WVS:<S025>` |
| item description | The text below, word for word |
| S022, S023 | Fieldwork start and end, as YYYYMM, from `measurement/work/survey_inputs.csv` |
| interview languages | From the same file. The column may be empty. Empty means the data don't give them, not that there are none |
| documents | Every archived document the inventory lists for the survey, and every master posted for its wave: doc_id, path (under `data/questionnaires/wvs/`), title and the inventory's kind |
| page basis | For each page of each document, text_layer or transcription, from `measurement/work/page_basis.jsonl` |
| read metadata | model, prompt_id and prompt_sha256 |

The item description, which is all you are told about which item to find:

> The item to find asks for the respondent's own view of homosexuality, in whatever words the document uses. It is one item in a battery in which the respondent answers each item in the same way, in turn. It is not an item that the respondent picks or names from a list, and not one that asks what others, such as churches, should say or do about it.

Your output goes to `measurement/work/reads/extractor/<S025>.json`, with read_id `extractor-<S025>` and role `extractor`.

## 3. Documents and what each is a source for

The inventory's kind is the publisher's section and title. Use it to find documents, then confirm each document's kind from what the document says.

| Kind | Source for | Searched before not_found for |
|---|---|---|
| national questionnaire | Wording, scale, show card, position, DK, differences, gate; mode only from its header or instructions | Every per-version field; mode and dates |
| master | The master roles only | The master roles |
| method report (the listing's "Sampling & Methodology" section) | Mode, item_mode, dates, language versions | Mode, item_mode, dates, language versions |
| show cards (printed in the questionnaire or posted on their own) | Scale, show card | Scale, show card |
| cover sheet, notes (listed with the questionnaire, or for the wave) | The gate; mode, dates and language versions where they state them explicitly. A cover sheet listed for the wave is a source for mode only if it names this survey's country | Mode, dates, language versions |
| country-specific codes | Nothing | Nothing |
| codebook, results | Nothing | Nothing |
| back-translation | Nothing | Nothing |

Never quote or take a value from a document whose row says "Nothing".

## 4. Reading pages

The page basis is binding. You can't override it.

### 4.1 text_layer pages

Get the page's text with exactly this command (pages are 1-based, as the PDF numbers them), and normalize it with `scripts/measurement_text.py` (normalization 1.0.0: NFKC, a line-end hyphen becomes the marker U+00AD, whitespace collapsed):

```
python3 -c "
import subprocess, sys
sys.path.insert(0, 'scripts')
from measurement_text import normalize, find
raw = subprocess.run(['pdftotext','-raw','-f',sys.argv[2],'-l',sys.argv[2],'-enc','UTF-8',sys.argv[1],'-'],
                     capture_output=True, text=True).stdout
page = normalize(raw)
print(page) if len(sys.argv) < 4 else [print(s, e, repr(page[s:e])) for s, e in find(sys.argv[3], raw)]
" <path> <page> ['<passage>']
```

Run it from the repo root. Without a passage it prints the normalized page; with one it prints every span where the passage occurs.

A text-layer quote records:
- `start` and `end`: offsets in the normalized page text, end exclusive;
- `text`: exactly `page[start:end]`, including any U+00AD marker inside it. It starts and ends on a character that isn't a space.

Repeated passages:
- The item quote, which begins with the item's number, must occur once only on its page. If it occurs more than once, the field is cannot_read with the reason `quote_not_unique`.
- For every other role, the offsets say which occurrence you mean. Where the same text occurs more than once on the page, take the occurrence that belongs to the item: for stem, the nearest before the item quote; for every other role, the nearest after it.

If the text layer is garbled on a page you need (wrong characters, scrambled order), or lacks what you need (text the page image shows but the layer lacks, such as values in form boxes that don't extract), the field is cannot_read with the reason `text_layer_garbled`, the doc_id and the page. Do not transcribe it instead. You may look at the page image to see this.

**Basis appeal.** Every time you report text_layer_garbled, also list the page in the read's top-level `basis_appeals` as `{"doc_id": ..., "page": ..., "reason": ...}`, with a short reason saying what is wrong with the layer. The coordinator looks at the page and decides; if the appeal is upheld, the page is reset to transcription and the fields that need it are read again. You never change a page's basis yourself.

### 4.2 transcription pages

Every page whose basis is transcription is transcribed, master pages included. Render the page and view the image, for example:

```
pdftoppm -f <page> -l <page> -r 200 -png <path> <scratch dir>/p
```

Don't run OCR. Transcribe character for character in the page's own script. Keep its spelling, accents, punctuation and abbreviations; don't correct, expand or translate. Write each character you can't read as `[?]`, one `[?]` per character. If more than 20% of a role's characters are `[?]` (each `[?]` counting as one character), the field is cannot_read with the reason `scan_quality`, the doc_id and the page; so is a page too poor to read at all.

A transcribed quote has `kind: "transcribed"`, an `anchor`, and no start or end. The anchor is an item number as printed, written without punctuation or spaces and keeping any letter prefix ("V 197." becomes `V197`), or `""`, as the role table in 5.2 gives it.

## 5. Finding the item and quoting it

### 5.1 Finding the item

1. In each master posted for the wave, find the item the description names and its battery: the stem sentence that introduces the battery, the item's number and text, the scale printed with it, any card it names, the interviewer instruction for the battery.
2. In each national questionnaire, find the same item: look for the item the description names, in the document's language, and for the battery it belongs to. Identify the item by what it asks, within its battery; numbering differs between documents.
3. Before any not_found, search every document that section 3 says is searched for that field, and list their doc_ids in `docs_searched`.

### 5.2 Roles and boundaries

Each role occurs at most once in a key. Master roles carry the master's doc_id in the role name, as `master_item@<m>`. Cut quotes at these boundaries. The comparison rests on values, documents, pages and anchors; it compares quote text only for the item and the stem, and for text-layer quotes of roles tied to the item (item, scale, scale_precodes, card_label, national and the master roles) it checks that the spans overlap, so that the same occurrence is meant. A value-bearing role that you give and the checker doesn't, or the reverse, is a disagreement, so give every role the field needs.

| Role | Key | Starts | Ends | Anchor when transcribed | If over 300 characters |
|---|---|---|---|---|---|
| stem | wording | The first word of the battery's question | The last word before the battery's first item. Leave out interviewer instructions and printed codes | The battery's number where one is printed, otherwise its first item's number (both as defined under "Item numbers" below) | Keep the last 300 characters, starting at a word boundary |
| item | wording, position | The item's number as printed (see "Item numbers" below) | The end of the item's own text, before its codes, the next item's number, or an English gloss printed with it (the gloss is publisher_english) | The item's number | Cut at the last word boundary before 300 |
| master_stem@<m>, master_item@<m> | wording | As stem and item, in master m | As stem and item | As stem and item, in master m | As stem and item |
| publisher_english | wording | The publisher's English for the item, where the survey's own documents print one beside or after a non-English national text, including a gloss on the item's line | As item | The item's number | As item |
| scale | scale | The first substantive code of the item's own row of codes, or of the card's row where the scale comes from a card and the card prints codes | The last substantive code. Leave out codes for don't know, refusal and no answer | The item's number (`""` on a card) | Cut at the last word boundary before 300, and quote the rest as scale_end |
| scale_labels | scale | The end labels as printed: on the card where one is posted, otherwise at the battery head or with the item, otherwise in a clause of the stem that defines the end codes. Labels printed over several lines are transcribed one label at a time, left to right, each label's lines joined | The last end label | As stem (`""` on a card) | Keep the clause that holds the labels, cut at word boundaries |
| scale_end | scale | Only for a code row over 300 characters: the rest of the row | As scale | As scale | Not applicable |
| scale_precodes | scale | Where the scale's source is a card: the codes printed beside the item in the questionnaire | As scale | The item's number | As item |
| master_scale@<m>, master_scale_labels@<m> | scale | As scale and scale_labels, in master m | As scale and scale_labels | As scale and scale_labels, in master m | As scale, with master_scale_end@<m> for the rest |
| mode | mode, item_mode | The sentence that states how the interviews were done | Its end | `""` | Keep the clause that states the mode, cut at word boundaries |
| mode_conflicting | mode | Where two sources state different modes: the other source's sentence | Its end | `""` | As mode |
| dates | dates | The sentence that states the fieldwork dates | Its end | `""` | As mode |
| languages | language_versions | The sentence that states the languages of the interviews | Its end | `""` | As mode |
| cover_year, doc_country, doc_language, doc_kind | gate | The words on the questionnaire's cover or first page that give the year or years, name the country, the language, and what kind of document it is | Their end | `""` | Cut at the last word boundary before 300 |
| card_label | show_card | For yes, the card's label or number as printed where a document names it for the item or its battery; for no, the statement that no card was used | Its end | The item's number | As item |
| dk | dk | The instruction or code for don't know printed with the item or its battery | Its end | The item's number | As item |
| national | difference_* (all six) | The national text compared: the item for difference_wording and difference_order, the codes (as scale) for difference_scale, the end labels (as scale_labels) for difference_labels, the card's label for difference_card, the battery's interviewer instruction for difference_instructions | Its end | The item's number | As item |
| master@<m> | difference_* (all six) | The corresponding text in master m | Its end | The master item's number | As item |

Any role or case the last column doesn't settle is cut at the last word boundary before 300 characters.

**Choosing among passages.**
- A row of a table (a label and its value): the quote holds the row label with its value, since the label is what makes the statement explicit.
- A sentence that runs across a page break: the part before the break is the role's quote, and the part after it is quoted in role `<role>_cont` (for example `languages_cont`; for a master role, `master_item_cont@<m>`), starting at the top of the next page. A `<role>_cont` quote takes the anchor its role would take. Give both where the values are split between them.
- Several passages that state the same thing (two sentences that state the mode, say): the first in document order, taking the documents in the order of sources the field gives (for mode, 7.5).
- A general instruction printed on many pages (a note on missing codes at the top of each page): the occurrence on the item's page, otherwise the first.

**Item numbers.** An item's number is the label printed for the item within its battery: a variable number (V197), a question number, a number (5.) or a letter (e., L)). Data-column or card-column numbers (the column positions printed beside an item for keying, often in boxes or as a pair such as 622-623 or 622/623) are not item numbers, and a pair of column numbers printed with a battery is not a battery number.
- Where an item has its own label and also column numbers, the label is its number: the item quote starts at the label, and the column numbers are left out of it.
- Where an item has only column numbers, they are its number: the item quote starts at them, and they are its anchor.
- The same rule gives position's item_number, before and after, and every anchor that is "the item's number". A battery labelled only by column numbers has no battery number (null), so the stem's anchor is its first item's number.

Further rules:
- The stem is always required when the wording is found.
- The scale and scale_labels quotes may sit on the item's page, on the page that heads the item's battery, or on the show card the item names. A card posted as its own document is quoted with that document's doc_id and page.
- Never quote neighbouring items. Record them by number only.
- On item and master_item quotes, set the quote property `item_number` to the item's number as printed. Leave it out on other roles.
- A quote's `page` is the page its text is on.

## 6. Choosing documents and the master

### 6.1 Fieldwork languages

Take them from the first of these that gives them:
1. the interview languages input;
2. a method report, cover sheet or note that states the languages of the interviews, or a national questionnaire of the survey that offers the respondent a choice of interview language;
3. the languages of the national questionnaires posted for the survey, except any whose title, cover or header calls it a translation or an English version.

Give languages by their English names.

### 6.2 National documents

- A document of another country or another wave is set aside, even when the survey's listing posts it.
- A document whose language isn't a fieldwork language of the survey is set aside as a possible back-translation. So is any document that renders the national questionnaire into English for the publisher, whatever its title. A document whose title, cover or header calls it a translation or an English version stays a back-translation unless a method report states that interviews were done in English with it. A listing title that names English as the document's language ("Questionnaire ... English") calls it an English version.
- An English version is national, not a back-translation, where the survey's own documents show that respondents could take the interview in English: a method report, cover sheet or note of the survey that says so, or a national questionnaire of the survey that offers the respondent a choice of language that includes English (a language question at the start, say). A back-translation, codebook or results document is not such evidence. This holds even where its title or cover calls it an English version. It is then used like any other national version, with its own keys, and English is a fieldwork language of the survey (6.1).
- A document in a fieldwork language counts as national even where its text matches the master's word for word.
- Every national document listed and not used goes in `set_aside` as `{"doc_id": ..., "reason": ...}` with a short plain reason. set_aside lists national documents only, never masters.

Use every national questionnaire that passes these rules, including ballots and versions for parts of the sample. Each gets its full set of per-version keys (section 7.1).

If no national questionnaire is listed, record `wording@none` and `scale@none` as not_found with reason no_national_document and docs_searched, and no per-version keys. Never put the master's text in their place. Record the survey keys as usual.

### 6.3 The master

In every key that compares with a master (wording, scale and the six difference keys), record `master_doc_id`: the master the national document follows, judged from the order and numbering of the item's battery, or `"undetermined"` where you can't tell. Where the item is in no posted master, master_doc_id is `"undetermined"`.
- If it names one master, the master roles carry that master's id, and each comparison with the master is a single value.
- If it is `"undetermined"`, quote the master roles from every master posted for the wave, each under its own role name (`master_item@<m1>`, `master_item@<m2>`, ...). Every comparison with the master (item_class, stem_class, wording_class, scale_direction, scale_labels_match_master, and each difference value) is then a list, one entry per master:

  ```
  "item_class": [{"master_doc_id": "<m1>", "value": "<class>"}, {"master_doc_id": "<m2>", "value": "<class>"}]
  ```

The master's text is always quoted from a master document.

**The item in no posted master.** Where the item is in none of the masters posted for the wave, the master roles are not_found with reason absent_from_documents: wording and scale carry no master quotes, their `docs_searched` lists the masters searched, and item_class, stem_class, wording_class, scale_direction and scale_labels_match_master are all `not_in_master`. Every difference key is then not_found with reason absent_from_documents (7.13). With master `"undetermined"`, a per-master entry is `not_in_master` where the item is missing from that master only, and that master has no quotes.

## 7. Fields

### 7.1 Keys

| Key | One per |
|---|---|
| `wording@<d>`, `scale@<d>`, `gate@<d>`, `show_card@<d>`, `position@<d>`, `dk@<d>` | National document d used |
| `difference_wording@<d>`, `difference_scale@<d>`, `difference_labels@<d>`, `difference_card@<d>`, `difference_order@<d>`, `difference_instructions@<d>` | National document d used |
| `mode`, `item_mode`, `dates`, `language_versions` | Survey |
| `wording@none`, `scale@none` | Survey, only when no national questionnaire is listed |

The set of keys you record is part of your answer: a key you leave out is a disagreement. Record all twelve per-version keys for each national document you use, and all four survey keys.

**A ballot or version that doesn't ask the item.** wording@<d> is not_found with reason not_asked_in_this_ballot, and so is every other per-version key of that document: scale, position, dk, show_card and the six difference keys. The gate is still recorded.

### 7.2 Common shape

| Property | When |
|---|---|
| `status` | found, not_found or cannot_read. Never unassessed |
| `doc_id` | Required when found. Per-version keys: the national document in the key. Survey keys: the document of the main quote (mode for mode and item_mode, dates for dates, languages for language_versions); for language_versions without a quote, the first id in its versions. Also required for cannot_read: the document you couldn't read |
| `quotes` | Required when found (an empty list where the field has no quotes) |
| `derived` | Required when found: exactly the values the schema lists for the key |
| `reason` | not_found: no_national_document, absent_from_documents or not_asked_in_this_ballot (a difference key may instead take its source field's reason, 7.13). cannot_read: one of the four reasons below |
| `docs_searched` | not_found: the doc_ids searched (section 3). Also on wording and scale whose classes are not_in_master: the masters searched (6.3) |
| `page` | cannot_read: the page you couldn't read |
| `master_doc_id` | Keys that compare with a master (6.3) |
| `not_compared` | English renderings (wording) and mode shares (mode) |
| `note` | Optional free text, ignored by the comparison. Use it to say why you chose a value where the definitions leave a choice, to record something no field holds, or to flag a doubt. It is never evidence and never holds a quote a role should hold |

cannot_read is only for an item you have located but can't reliably read, or whose item quote isn't unique on its page. Its reason is exactly one of:

| Reason | When |
|---|---|
| `text_layer_garbled` | A text_layer page whose layer is garbled or lacks what is needed (also list it in basis_appeals, 4.1) |
| `quote_not_unique` | The item quote occurs more than once on its text_layer page |
| `scan_quality` | A transcription page too poor to read, or more than 20% `[?]` in a role |
| `font_unreadable` | The page image shows glyphs that aren't the document's script, as from a legacy font |
 If you can't find the item, search by section 3 and report not_found.

**Anything these instructions and field_definitions.md 1.6.2 don't settle:** make the choice that the definitions most plainly support, record it in the field's note, and go on. Don't stop the read for it.

### 7.3 wording@<d> (key field)

Quotes: stem, item, master_stem@<m>, master_item@<m>, and publisher_english where the survey's own documents print the publisher's English beside a non-English national text.

| Value | Rule |
|---|---|
| `derived.item_class` | The national item against the master's item: same_as_master (a direct rendering of the master's text), same_concept_different_words (different words for the same concept; this includes a word for the people (homosexuals) where the master names the thing, and a descriptive phrase about same-sex relations), different_concept (names a different concept from the master's). not_in_master where the item is in no posted master (6.3); it is not a severity, and all three classes take it together |
| `derived.stem_class` | The national stem against the master's stem, same values, judged by its dimension word alone (below) |
| `derived.wording_class` | The more severe of the two, in the order same_as_master, same_concept_different_words, different_concept; not_in_master with the other two |
| `not_compared.wording_en_publisher` | The publisher_english text, or null. null for a national text in English. Never the master |
| `not_compared.wording_en_agent` | Your English rendering of the stem and item, beginning "Agent reading:" |

Judge the classes in the fieldwork language, reading the national text against the master's, by the ordinary meaning of the national words: the language's standard term for homosexuality is same_as_master, whatever its parts mean literally. Words added to the item that repeat the stem's question ("to what extent can that be justified?") are left out of item_class and noted in the note. An item that gives the standard term and adds a descriptive phrase about same-sex relations (in brackets, say) is same_concept_different_words, since the phrase is part of what the respondent is asked about. The English renderings are aids; don't judge from them.

**stem_class.** The stem is judged by the dimension it asks the respondent to place each item on, and by that alone.
- The dimension word is the word or phrase the stem uses for the master's "justified". If it is the language's ordinary word for justified (the word a translator would normally choose for "can be justified"), the stem is same_as_master. "Ordinary" is a fact about the fieldwork language, not about a master's text: where the language has several common renderings of "justified" in this sense, each of them is ordinary. Where it has no single word for it, a word or phrase whose ordinary meaning is "can be justified, defended or excused" counts as the ordinary word. If it is another word, even a close one (right or wrong, acceptable, admissible, reasonable, permissible, in order), the stem is same_concept_different_words.
- Everything else in the stem leaves stem_class alone: who speaks to whom (tell me, please indicate, mark), how the answer is given (using this card, on this scale, in the box, a self-completion layout), politeness, word order, and an explanation of what the end codes mean, provided that explanation uses the dimension word too. A stem adapted for self-completion is same_as_master if its dimension word is.
- A stem that offers two dimension words (justified or acceptable, say) takes the less severe class only if one of them is the ordinary word for justified.
- different_concept stays for a stem that asks about a different dimension altogether (how often, how much one approves of people, and so on).

If the document is a ballot or version that doesn't ask the item: not_found, reason not_asked_in_this_ballot (and see 7.1). If the item is absent otherwise: absent_from_documents.

### 7.4 scale@<d> (key field)

Quotes: scale (the codes: the item's own row, or the card's row where the scale comes from a card), scale_labels (the end labels: from the card where one is posted, otherwise at the battery head or with the item, otherwise from the stem), scale_end where needed, scale_precodes where the scale comes from a card, master_scale@<m> and master_scale_labels@<m> (and master_scale_end@<m> where needed).

| Value | Rule |
|---|---|
| `derived.scale_points` | Integer: the number of substantive response points |
| `derived.scale_codes` | Integers: the substantive codes, in printed order |
| `derived.scale_direction` | not_in_master where the item is in no posted master. Otherwise judged by the order in which the end labels are printed, from the first printed code to the last, against the master's ends. as_master: the first printed code carries the meaning of the master's lowest code and the last printed code that of its highest. reversed_from_master: the other way round. other: anything else, for example labels only in the middle, no labels, or labels that don't run from one end to the other. A 0 printed after 9, or last in a row of one-digit codes, stands for 10, where the row is otherwise in ascending order; scale_codes stay as printed |
| `derived.scale_labels_match_master` | Boolean: the labels and their codes mean the same as the master's, by the rule below; the string not_in_master where the item is in no posted master |
| `derived.scale_conflict` | Boolean: the card and the precodes differ. false where there is no card |

Derive these only from the quotes. scale_direction and scale_labels_match_master rest on scale and scale_labels together, in the national document and in the master.

**scale_labels_match_master.** true when both end labels use the dimension word that would make the stem same_as_master (the language's ordinary word for justified, or its negation), and they sit on the same ends as the master's. An intensifier dropped or changed doesn't matter: "cannot be justified" matches "never justifiable", and "can be justified" matches "always justifiable". A label that names the dimension by another word (right or wrong, acceptable, reasonable) makes it false, even where the ordinary word is added beside it. Labels that sit on the other ends are a matter for scale_direction, not for this value; scale_labels_match_master then compares each label with the master's label on the same printed end. Where only one end is labelled, or the labels are taken from a stem clause, the same test applies to what is printed. Where the master's own end labels carry no dimension word (Never and Always alone, say), the test is whether the national labels render the master's: labels that are the ordinary words for never and always on the same ends match, and labels that add a dimension word match only if it is the ordinary word for justified.

**scale_points and scale_codes.** Record both from the documents, as printed. A script checks them against the F118 codes observed in the survey, and that check takes the place of the second read for them; you don't see the data and don't adjust the values to it.

### 7.5 mode (key field, one per survey)

Sources, in order: a method report of this survey (including a technical sheet), then a cover sheet or note (one listed for the wave only if it names this survey's country; it need not also name the year), then a national questionnaire's header or instructions. A document of another survey or wave is never a source. Only an explicit statement of how the interviews were done counts; a questionnaire's layout (interviewer instructions, routing, a card) is not evidence.

Quote: mode. Where two sources state different modes, the method report's is the mode quote, the other is quoted as mode_conflicting, and mode_conflict is true.

| Value | Rule |
|---|---|
| `derived.mode_class` | face_to_face_paper: interviewer present, paper questionnaire. face_to_face_computer: interviewer present, computer or tablet. face_to_face_unspecified: interviewer present, medium not stated. telephone: interviewer by telephone. self_completion: the respondent completes the questionnaire alone, by mail, on the web, or on paper left with them. mixed: the documents state that, by design, different respondents were interviewed in different modes, such as a face-to-face sample and a web sample, or a choice of mode offered to respondents. A few interviews done another way as exceptions don't make it mixed, nor does self-completion of a section within an interview (that goes in item_mode) |
| `derived.mode_conflict` | Boolean: two sources state different modes |
| `not_compared.mode_shares` | An object from mode_class to a share between 0 and 1, where stated; otherwise null |

Not found after the search: not_found, reason absent_from_documents.

### 7.6 item_mode (one per survey)

Where the documents state that the item's battery was asked in a different mode from the rest of the interview (for example a self-completion section): found, with the statement quoted in role mode and `derived.item_mode_class` (same values as mode_class). Otherwise not_found, reason absent_from_documents.

### 7.7 gate@<d>

What the national document says about itself on its cover or first page. That is the first page of the questionnaire itself: where the PDF binds other documents in front of it (a technical report sheet, say), the first page of the questionnaire part.

| Value | Quote role |
|---|---|
| `derived.doc_country`: the country, by its English name, from any words on the first page that name it, an introduction read to the respondent included (a list of country codes doesn't name it) | doc_country |
| `derived.doc_year`: integer, the year printed; or `[first, last]` as two integers where a range is printed (expand a two-digit last year) | cover_year |
| `derived.doc_language`: the language, by its English name | doc_language |
| `derived.doc_kind`: national_questionnaire, master, back_translation or other | doc_kind |

doc_kind records the kind the cover states, in words that name a kind of document: questionnaire, schedule, master, translation, report and the like, in any language. A survey's title alone (the name of the survey and a year) doesn't state it, and doc_kind is then null. doc_kind is other for anything that isn't a national questionnaire, a master or a back-translation, including cover sheets and method reports. A cover in a fieldwork language that calls the document a master questionnaire is recorded as doc_kind master; the document passes the gate and is used as national, since masters are the documents posted on the wave's listing.

A cover year or range that equals the range printed on the cover of a master posted for the wave is the wave's label, not the document's year. Record it as printed; it passes the gate, and a script flags it. A sub-field the cover doesn't state is null and has no quote. Every sub-field with a value has its quote, and every quote has its value. The gate is found if at least one sub-field is stated, and not_found (reason absent_from_documents) only if none is. Don't check the year or dates against S020, S022 or S023; a script does.

### 7.8 show_card@<d>

Found only when a document states it, and then the card_label quote is required.
- `derived.show_card`: yes when a document names a card for the item or its battery (quote the card's label or number); no only when a document states that no card was used (quote that statement).
- `derived.card_text_given`: boolean, true only where the card itself is printed as a card in the documents. A scale printed at the battery head doesn't count. Always false where show_card is no.

Otherwise not_found, reason absent_from_documents.

### 7.9 position@<d>

Quote: item. `derived.item_number`: string, as printed. `derived.battery`: string, the battery's own number or label as printed, or null where it has none (a card's label is not a battery label). `derived.place_in_battery`: integer, 1-based. `derived.before` and `derived.after`: strings, the item numbers printed for the neighbouring items, or null at a battery's end. item_number, battery, before and after are compared without punctuation or spaces, so record them as printed.

### 7.10 dk@<d>

Found when a document states how DK is handled, or when a DK code or column is printed with the item or its battery; the dk quote is then required. `derived.dk_handling`: on_card, read_out, volunteered_only or code_printed. code_printed: a code or column is printed and nothing says how DK is handled. volunteered_only: only where a document says DK is not read out or shown. `derived.dk_code`: integer as printed, or null. Otherwise not_found, reason absent_from_documents.

### 7.11 dates (one per survey)

Quote: dates. `derived.start` and `derived.end`: YYYY, YYYY-MM or YYYY-MM-DD, as precise as the document. Don't adjust them to S022 or S023.

### 7.12 language_versions (one per survey)

`derived.languages`: the fieldwork languages (6.1), English names, sorted. `derived.versions`: the doc_ids of the posted national documents not set aside, in numeric order. Quote languages where a document states them. Where the languages come from the posted national questionnaires alone (rule 3 of 6.1), quotes is an empty list, doc_id is the first id in versions, and the note is exactly `from posted documents`.

### 7.13 The six difference keys

Each has `derived.value`: same, differs or not_assessed (a per-master list when master_doc_id is undetermined), and master_doc_id. When found, each carries both a national quote and a master@<m> quote (one master@<m> per master compared).

| Key | Source field | national quote | differs where |
|---|---|---|---|
| difference_wording@<d> | wording@<d> | The item | item_class or stem_class isn't same_as_master |
| difference_scale@<d> | scale@<d> | The codes (as scale) | scale_points or scale_codes differ from the master's |
| difference_labels@<d> | scale@<d> | The end labels (as scale_labels) | scale_labels_match_master is false |
| difference_card@<d> | show_card@<d> | The card's label | The item uses a card where the master doesn't, or the reverse |
| difference_order@<d> | position@<d> | The item | The item's place in its battery differs from the master's: position's before and after against the master's neighbours |
| difference_instructions@<d> | wording@<d> | The battery's interviewer instruction | The interviewer instruction printed for the battery differs from the master's |

The master@<m> quote is the corresponding text in master m. Quote boundaries are in 5.2.

**Differences that can't be made.**
- Where the source field is not_found or cannot_read, the difference key is not_found with the same reason, and docs_searched lists that field's documents (for cannot_read, its document).
- Where the item is in no posted master, every difference key is not_found with reason absent_from_documents.
- For a ballot that doesn't ask the item, see 7.1.

**Nothing to quote on one side.**
- difference_card: the national quote is show_card's card_label quote (for show_card no, the statement that no card was used); the master quote is the master's card label for the battery. Where either side prints nothing that can be quoted for the card, difference_card is not_found, reason absent_from_documents.
- difference_instructions: the same. Where the national document or the master prints no interviewer instruction for the battery, the key is not_found, reason absent_from_documents.
- difference_order: before and after are compared with the master's after normalizing (without punctuation or spaces). A null (the item at an end of its battery) matches only a null on the same side in the master.

## 8. Output

Write one JSON object to `measurement/work/reads/extractor/<S025>.json`:

```
{"read_id": "extractor-<S025>", "survey": "WVS:<S025>", "role": "extractor", "model": "<given>",
 "prompt_id": "<given>", "prompt_sha256": "<given>", "date": "<YYYY-MM-DD>",
 "set_aside": [{"doc_id": "<id>", "reason": "<reason>"}],
 "basis_appeals": [{"doc_id": "<id>", "page": <n>, "reason": "<what is wrong with the layer>"}],
 "fields": {"wording@<d>": {...}, "scale@<d>": {...}, "gate@<d>": {...}, ...,
            "mode": {...}, "item_mode": {...}, "dates": {...}, "language_versions": {...}}}
```

Before you finish:

1. Validate against the schema:
   ```
   python3 -c "import json,sys,jsonschema; jsonschema.validate(json.load(open(sys.argv[1])), json.load(open('measurement/schema/read.schema.json')))" measurement/work/reads/extractor/<S025>.json
   ```
2. Run the comparison's own rule check on your read, which must print nothing:
   ```
   python3 -c "
   import json, sys
   sys.path.insert(0, 'scripts')
   from compare_reads import validate, load_basis
   r = json.load(open(sys.argv[1])); b = load_basis('measurement/work/page_basis.jsonl')
   for k, f in r['fields'].items():
       for p in validate(f, b, k): print(k, p)
   " measurement/work/reads/extractor/<S025>.json
   ```
3. For every text-layer quote, check that its text is exactly the slice `page[start:end]` of the normalized page, and for item quotes that `find` returns one span only.
4. Check that each national document used has all twelve per-version keys and that the four survey keys are there.

Give `basis_appeals` as an empty list when you have none.

Then hand back a short report: the output path, the documents used and set aside, any basis appeals, any field you couldn't settle and why, and anything in these instructions that didn't fit the documents.

## Open questions

None left: field_definitions.md 1.6.2 settles every question this prompt raised. A question that arises during a read is handled as 7.2 says: make the choice, record it in the field's note, and go on.
