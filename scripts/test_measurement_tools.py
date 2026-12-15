"""Tests of the measurement record's phase 1 tools (Task 11). Plain asserts; run with

    python scripts/test_measurement_tools.py

The PDF fixtures are made at run time with headless Chrome (--print-to-pdf) from short neutral
sentences written for the test, never from a questionnaire, and a scan is made by rasterizing
one of them. The data checks read measurement/work/survey_aggregates.csv (from
scripts/data_checks.py aggregate) and are skipped if it isn't there.
"""
import copy
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_reads as cr  # noqa: E402
import data_checks as dc  # noqa: E402
import pdf_textlayer as tl  # noqa: E402
from measurement_text import edit_distance, find, match_at, normalize  # noqa: E402

RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print(('ok   ' if cond else 'FAIL ') + name)


# ---------------------------------------------------------------- normalization

def test_normalization():
    check('NFKC folds a ligature and full-width digits', normalize('ﬁeld １０') == 'field 10')
    check('whitespace collapses', normalize(' a \t\n b  ') == 'a b')
    page = 'The nation-\nality of the respondent\nand a face-\nto-face interview, self-\nadministered.'
    check('split word matches without its hyphen', match_at('nationality of the respondent', page)[0])
    check('split word matches with a hyphen too (ambiguous by design)', match_at('nation-ality', page)[0])
    check('real hyphenated word split at its hyphen matches', match_at('face-to-face interview', page)[0])
    check('real hyphenated word, self-administered', match_at('self-administered', page)[0])
    check('split word as two words does not match', not match_at('nation ality', page)[0])
    check('mid-line hyphen is kept', match_at('to-face', page)[0] and not find('toface', page))
    ok, spans, why = match_at('the', 'the cat and the dog')
    check('a non-unique quote fails', not ok and 'not unique' in why)
    ok, spans, _ = match_at('respondent', page)
    check('anchor within slack passes', match_at('respondent', page, anchor=spans[0][0])[0])
    check('anchor off by 20 fails', not match_at('respondent', page, anchor=spans[0][0] + 20)[0])
    check('Cyrillic NFKC and hyphen join', match_at('ответственность', 'ответ-\nственность и')[0])
    check('edit distance', edit_distance('kitten', 'sitting') == 3)


# ---------------------------------------------------------------- PDF fixtures and detector

TEXTS = {
    'Latin': 'Fixture page for the detector. The weather in the valley was mild this spring, and the '
             'river ran high after the rains. Item 12. Please answer on a scale from 1 to 10. '
             'A second paragraph follows with ordinary words, numbers such as 3, 7 and 2026, and an '
             'interview that was carried out face-to-face in the evening. ',
    'Cyrillic': 'Тестовая страница для проверки. Погода в долине была мягкой этой весной, и река '
                'поднялась после дождей. Вопрос 12. Ответьте по шкале от 1 до 10. Второй абзац с '
                'обычными словами и числами 3, 7 и 2026. ',
    'Japanese': 'これは検出器のための試験ページです。今年の春、谷の天気は穏やかで、雨の後に川の水位が上がりました。'
                '質問12。1から10の尺度でお答えください。数字3、7、2026を含む二番目の段落です。',
    'Devanagari': 'यह जाँच के लिए एक परीक्षण पृष्ठ है। इस वसंत घाटी में मौसम सुहावना था, और बारिश के बाद नदी ऊँची बहने लगी। '
                  'प्रश्न 12। कृपया 1 से 10 के पैमाने पर उत्तर दें। ',
}


def make_pdf(tmp, name, body):
    html = os.path.join(tmp, name + '.html')
    pdf = os.path.join(tmp, name + '.pdf')
    with open(html, 'w', encoding='utf-8') as fh:
        fh.write('<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{font-size:14pt;width:16cm}</style>'
                 '</head><body>' + body + '</body></html>')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    f'--user-data-dir={os.path.join(tmp, "prof")}', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf}', 'file://' + html],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    return pdf


def make_scan(tmp, pdf):
    from PIL import Image
    prefix = os.path.join(tmp, 'scanpage')
    subprocess.run(['pdftoppm', '-r', '100', '-png', pdf, prefix], check=True)
    pages = sorted(p for p in os.listdir(tmp) if p.startswith('scanpage'))
    imgs = [Image.open(os.path.join(tmp, p)).convert('RGB') for p in pages]
    out = os.path.join(tmp, 'scan.pdf')
    imgs[0].save(out, save_all=True, append_images=imgs[1:])
    return out


def test_detector():
    with tempfile.TemporaryDirectory() as tmp:
        pdfs = {}
        for script, text in TEXTS.items():
            pdfs[script] = make_pdf(tmp, script, ('<p>' + text * 4 + '</p>') * 3)
            d = tl.detect(pdfs[script], script)
            check(f'digital {script} PDF is digital', d['kind'] == 'digital')
        d = tl.detect(pdfs['Latin'], 'Cyrillic')
        check('Latin text where Cyrillic is expected is broken', d['kind'] == 'scan' and d['classes']['broken'] > 0)
        scan = make_scan(tmp, pdfs['Latin'])
        d = tl.detect(scan, 'Latin')
        check('rasterized PDF is a scan (no text layer)', d['kind'] == 'scan' and d['classes']['no_text'] > 0)
        hyph = make_pdf(tmp, 'hyphen', '<p>The interview was about nation-<br>ality and was held face-<br>to-face, '
                                       'partly self-<br>administered.</p>')
        text = tl.page_text(hyph, 1)
        check('pdftotext -raw keeps the line-end hyphen', 'face-\n' in text)
        check('hyphen rule on real pdftotext output: nationality', match_at('about nationality', text)[0])
        check('hyphen rule on real pdftotext output: face-to-face', match_at('face-to-face', text)[0])
        check('hyphen rule on real pdftotext output: self-administered', match_at('self-administered', text)[0])
    pua = ''.join(chr(0xE000 + i % 200) for i in range(300))
    check('private-use glyphs are broken', tl.classify_text(pua)['class'] == 'broken')
    garbage = ' '.join(['xqzt', 'brrkl', 'fgh', 'tsklm', 'pqrst'] * 30)
    check('vowel-less Latin is broken', tl.classify_text(garbage, 'Latin')['class'] == 'broken')
    check('ordinary Latin is text', tl.classify_text(TEXTS['Latin'] * 2, 'Latin')['class'] == 'text')
    guru = 'ਇਹ ਜਾਂਚ ਲਈ ਇੱਕ ਪਰੀਖਣ ਪੰਨਾ ਹੈ। ਕਿਰਪਾ ਕਰਕੇ ਜਵਾਬ ਦਿਓ। ' * 6
    check('Gurmukhi with vowel signs is text (combining marks count as letters)', tl.classify_text(guru, 'Gurmukhi')['class'] == 'text')
    check('a bilingual page with the expected script in the minority is text',
          tl.classify_text(TEXTS['Latin'] * 3 + TEXTS['Devanagari'], 'Devanagari')['class'] == 'text')
    check('Latin glyphs from a legacy font where Devanagari is expected are broken',
          tl.classify_text(TEXTS['Latin'] * 3, 'Devanagari')['class'] == 'broken')
    # Indic text layers from shaped glyphs (detector 1.3.0). The texts are invented test sentences.
    indic = {'Marathi': 'आजकाल कोणते नैतिक नियम पाळायचे आहेत हे ठरवण्यात अनेकदा अडचणी येतात. तुम्ही किती सहमत किंवा असहमत आहात? ',
             'Bengali': 'আপনি বলুন এখন যে বিষয়ে আমি বলছি সে গুলির কোনটা কতটা ঠিক বা ঠিক নয়। ',
             'Telugu': 'ఈ క్రింది అంశాలపై మీ అభిప్రాయాలను చెప్పండి. వాటిని మీరు పూర్తిగా సమర్ధిస్తారా? ',
             'Gujarati': 'નીચેની બાબતો વિશે જણાવો કે શું તમે માનો છો કે તે હંમેશા યોગ્ય છે. '}
    script = {'Marathi': 'Devanagari', 'Bengali': 'Bengali', 'Telugu': 'Telugu', 'Gujarati': 'Gujarati'}
    for lang, text in indic.items():
        check(f'correct {lang} text has no Indic signs out of order', tl.indic_marks(text * 4)[1] == 0
              and tl.classify_text(text * 4, script[lang])['class'] == 'text')
    garbled = 'जहाां उत्तर नह ां मिला, वहााँ क\nे मलए सािान्य कोडडांग इस प्रकार है क\nे वल तभी कोड करें। ' * 4
    check('Devanagari with vowel signs after a break and doubled is broken', tl.classify_text(garbled, 'Devanagari')['class'] == 'broken')
    check('a virama followed by a vowel sign counts as out of order', tl.indic_marks('స్ేలింగ')[1] == 1)
    with tempfile.TemporaryDirectory() as tmp:
        for lang, text in indic.items():
            d = tl.detect(make_pdf(tmp, lang, ('<p>' + text * 4 + '</p>') * 3), script[lang])
            check(f'digital {lang} PDF is digital', d['kind'] == 'digital' and d['indic_bad'] == 0)
        light = indic['Marathi'] * 10 + 'क े'
        pdf = make_pdf(tmp, 'mixed', '<p>' + garbled * 2 + '</p><p style="page-break-before:always">' + light + '</p>')
        d = tl.detect(pdf, 'Devanagari')
        p2 = d['page_detail'][1]
        check('a page under the page threshold is broken when its document is garbled',
              p2['indic_bad'] / p2['indic_marks'] <= tl.MAX_INDIC_BAD and p2['class'] == 'broken')
    # Symbol lines from an unmapped font (detector 1.4.0). Invented text.
    form = 'Q27. If interviews were not face-to-face, please specify the way of interviewing:\n'
    check('a line of symbol tokens is a symbol line', tl.symbol_line('! " # !$ #% #% !$'))
    for ok_line in ('45 %', '18-24 11,4% 11,9% 13,0%', '2 * - 0.1 - 0.2 - - -', '1 2 3 4 5 6 7 8 9 10', '( ) ( ) ( )', '% % %'):
        check(f'an ordinary line is not a symbol line: {ok_line}', not tl.symbol_line(ok_line))
    garbled_form = (form + '! % & ( *\n$ % & ! ")\n') * 3 + TEXTS['Latin']
    check('a page with symbol lines is broken', tl.classify_text(garbled_form, 'Latin')['class'] == 'broken')
    check('a page of tables with percentages is text', tl.classify_text((TEXTS['Latin'] + '\n18-24 11,4% 11,9%\n45 %\n') * 3, 'Latin')['class'] == 'text')
    q29 = 'Q29. Please write in the approximate start and end dates of fieldwork. D D M M Y Y\n'
    check('form-box dates missing from the layer are broken', tl.classify_text(TEXTS['Latin'] + q29 + 'Start date\nEnd date\n', 'Latin')['class'] == 'broken')
    check('form-box dates out of order are broken', tl.classify_text(TEXTS['Latin'] + q29 + 'Start date 1\n1 6\n0\nEnd date 2\n1 6\n0\n', 'Latin')['class'] == 'broken')
    check('form-box dates in order are text', tl.classify_text(TEXTS['Latin'] + q29 + 'Start date 3 0 0 1 0 6\nEnd date 2 4 0 2 0 6\n', 'Latin')['class'] == 'text')
    check('a short page with an image is no_text', tl.classify_text('12', has_image=True)['class'] == 'no_text')
    check('a short page without an image is blank', tl.classify_text('12', has_image=False)['class'] == 'blank')


# ---------------------------------------------------------------- comparison and routing
# Fixtures use an invented item ("Q12. Pineapple on pizza"), not a survey's text.

PAGE = normalize('How acceptable is each of these? Q12. Pineapple on pizza 1 2 3 4 5 6 7 8 9 10 '
                 'Not at all Completely Q13. Cold coffee 1 2 3 4 5 6 7 8 9 10')


def q(text, role='item', item='Q12', doc='2310', page=12, kind='text_layer', start=None, anchor='Q12'):
    t = normalize(text)
    if kind == 'text_layer':
        s = PAGE.find(t) if start is None else start
        return dict(role=role, doc_id=doc, page=page, kind=kind, start=s, end=s + len(t), item_number=item, text=t)
    return dict(role=role, doc_id=doc, page=page, kind=kind, anchor=anchor, item_number=item, text=t)


def wording(doc='2310', **kw):
    f = dict(status='found', doc_id=doc, master_doc_id='1317',
             quotes=[q('How acceptable is each of these?', role='stem', doc=doc), q('Q12. Pineapple on pizza', doc=doc),
                     q('How acceptable is each of these?', role='master_stem@1317', doc='1317', page=40),
                     q('Q12. Pineapple on pizza', role='master_item@1317', doc='1317', page=40)],
             derived=dict(item_class='same_as_master', stem_class='same_as_master', wording_class='same_as_master'),
             not_compared=dict(wording_en_agent='an English reading', wording_en_publisher=None))
    f.update(kw)
    return f


def scale(doc='2310', **kw):
    f = dict(status='found', doc_id=doc, master_doc_id='1317',
             quotes=[q('1 2 3 4 5 6 7 8 9 10 Not at all Completely', role='scale', doc=doc)],
             derived=dict(scale_points=10, scale_codes=list(range(1, 11)), scale_direction='as_master',
                          scale_labels_match_master=True, scale_conflict=False))
    f.update(kw)
    return f


def mode(**kw):
    f = dict(status='found', doc_id='2311',
             quotes=[dict(role='mode', doc_id='2311', page=3, kind='text_layer', start=100, end=140, text='x' * 40)],
             derived=dict(mode_class='face_to_face_paper', mode_conflict=False),
             not_compared=dict(mode_shares=None))
    f.update(kw)
    return f


def read(rid, role, **fields):
    base = {'wording@2310': wording(), 'scale@2310': scale(), 'mode': mode()}
    for k, v in fields.items():
        k = k.replace('__', '@')
        if v is None:
            base.pop(k, None)
        else:
            base[k] = v
    return dict(read_id=f'{role}-81998', survey='WVS:81998', role=role, model='m', prompt_id='p', date='2026-12-14',
                set_aside=[], fields=base)


def result(reads, key, basis=None):
    return next(r for r in cr.compare(reads, basis) if r['key'] == key)


def test_compare():
    import json
    import jsonschema
    schema = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                         'measurement', 'schema', 'read.schema.json')))
    e, c = read('e', 'extractor'), read('c', 'checker')
    check('fixture reads are valid against the schema', not list(jsonschema.Draft202012Validator(schema).iter_errors(e)))
    check('identical reads agree on every key', all(r['result'] == 'agent-checked' for r in cr.compare([e, c])))
    check('key fields marked', {r['key'] for r in cr.compare([e, c]) if r['key_field']} == {'wording@2310', 'scale@2310', 'mode'})

    # Per-version keys: a version one read records and the other doesn't.
    e2 = read('e', 'extractor', wording__2999=wording('2999'))
    check('a version only one read records is a disagreement', result([e2, c], 'wording@2999')['result'] == 'needs_tiebreak')
    # Roles are not collapsed: an extra role in one read disagrees.
    w = wording()
    w['quotes'] = w['quotes'] + [q('1 2 3 4 5 6 7 8 9 10', role='scale_precodes')]
    check('a role only one read gives is a disagreement', result([read('e', 'extractor', wording__2310=w), c], 'wording@2310')['result'] == 'needs_tiebreak')
    w = wording()
    w['quotes'] = w['quotes'] + [q('Q12. Pineapple', role='item')]
    check('a role given twice makes the read invalid', 'invalid' in result([read('e', 'extractor', wording__2310=w), c], 'wording@2310').get('disputed', []))

    # Overlap: at least 80% of the shorter span, with the same text.
    w = wording()
    w['quotes'][1] = q('Q12. Pineapple on pizza 1')
    check('overlap covering the shorter span agrees', result([read('e', 'extractor', wording__2310=w), c], 'wording@2310')['result'] == 'agent-checked')
    w = wording()
    w['quotes'][1] = q('pizza 1 2 3 4 5 6 7', item='Q12')
    check('overlap under 80% of the shorter span disagrees', result([read('e', 'extractor', wording__2310=w), c], 'wording@2310')['result'] == 'needs_tiebreak')

    # Disagreements of several kinds are all flagged.
    cases = {
        'a different document': ('wording@2310', lambda f: f.update(doc_id='1317')),
        'another document for the item quote': ('wording@2310', lambda f: f['quotes'].__setitem__(1, q('Q12. Pineapple on pizza', doc='169', page=9))),
        'a different count of points': ('scale@2310', lambda f: f['derived'].update(scale_points=5, scale_codes=[1, 2, 3, 4, 5])),
        'altered text at the right anchor': ('wording@2310', lambda f: f['quotes'][0].update(text=f['quotes'][0]['text'].replace('acceptable', 'acceptible'))),
        'another item number on the same page': ('wording@2310', lambda f: f['quotes'].__setitem__(1, q('Q13. Cold coffee', item='Q13'))),
        'the direction': ('scale@2310', lambda f: f['derived'].update(scale_direction='reversed_from_master')),
        'the mode document': ('mode', lambda f: f.update(doc_id='1375') or f['quotes'][0].update(doc_id='1375')),
        'the mode class': ('mode', lambda f: f['derived'].update(mode_class='face_to_face_computer')),
        'the master used': ('wording@2310', lambda f: f.update(master_doc_id='1316')),
    }
    for name, (key, change) in cases.items():
        ep = copy.deepcopy(e)
        change(ep['fields'][key])
        check(f'flagged: {name}', result([ep, c], key)['result'] == 'needs_tiebreak')

    # Not compared: English renderings and mode shares.
    ep = copy.deepcopy(e)
    ep['fields']['wording@2310']['not_compared']['wording_en_agent'] = 'another English reading'
    ep['fields']['mode']['not_compared']['mode_shares'] = {'face_to_face_paper': 1.0}
    check('English readings and mode shares are not compared', all(r['result'] == 'agent-checked' for r in cr.compare([ep, c])))

    # Statuses.
    nf = lambda reason: dict(status='not_found', reason=reason, docs_searched=['2310', '2311'])  # noqa: E731
    check('not_found with the same reason agrees',
          result([read('e', 'extractor', mode=nf('absent_from_documents')), read('c', 'checker', mode=nf('absent_from_documents'))], 'mode')['result'] == 'agent-checked')
    check('not_found with different reasons disagrees',
          result([read('e', 'extractor', mode=nf('absent_from_documents')), read('c', 'checker', mode=nf('no_national_document'))], 'mode')['result'] == 'needs_tiebreak')
    check('not_found without documents searched is invalid',
          'invalid' in result([read('e', 'extractor', mode=dict(status='not_found', reason='absent_from_documents')), c], 'mode')['disputed'])
    cr_ok = dict(status='cannot_read', doc_id='2311', page=3, reason='text_layer_garbled')
    r = result([e, read('c', 'checker', mode=cr_ok)], 'mode')
    check('cannot_read makes the field unassessed, with its reason', r['result'] == 'unassessed' and 'text_layer_garbled' in r['reason'])

    # Page basis is binding.
    basis = {('2310', 12): 'transcription'}
    check('a text-layer quote on a transcription page is invalid',
          'invalid' in result([e, c], 'wording@2310', basis).get('disputed', []))

    # Transcriptions: tolerance max(2 chars, k x length).
    tw = lambda text: wording(quotes=[q('How acceptable is each of these?', role='stem', kind='transcribed'),  # noqa: E731
                                      q(text, kind='transcribed'),
                                      q('Q12. Pineapple on pizza', role='master_item@1317', doc='1317', page=40)])
    a, b = read('e', 'extractor', wording__2310=tw('Q12. Pineapple on pizza')), read('c', 'checker', wording__2310=tw('Q12. Pinapple on pizza'))
    check('transcriptions one character apart agree (2-character floor)', result([a, b], 'wording@2310')['result'] == 'agent-checked')
    b = read('c', 'checker', wording__2310=tw('Q12. Pineapple on pasta'))
    check('transcriptions one word apart disagree', result([a, b], 'wording@2310')['result'] == 'needs_tiebreak')
    moved = tw('Q12. Pineapple on pizza')
    moved['quotes'][1]['anchor'] = 'Q13'
    b = read('c', 'checker', wording__2310=moved)
    check('transcriptions at different anchors disagree', result([a, b], 'wording@2310')['result'] == 'needs_tiebreak')
    check('item numbers compared without punctuation or spaces', cr.norm_item('V 197.') == 'V197' and cr.norm_item('q-12a') == 'Q12A')

    # Tie-break and routing.
    ep = copy.deepcopy(e)
    ep['fields']['scale@2310']['derived']['scale_points'] = 5
    t = read('t', 'tie-break')
    r = result([ep, c, t], 'scale@2310')
    check('two of three agree after the tie-break', r['result'] == 'agent-checked' and set(r['reads']) == {'checker-81998', 'tie-break-81998'})
    t3 = copy.deepcopy(t)
    t3['fields']['scale@2310']['derived']['scale_points'] = 7
    check('three different values on the disputed part: unassessed', result([ep, c, t3], 'scale@2310')['result'] == 'unassessed')
    t4 = copy.deepcopy(c)
    t4['read_id'] = 't'
    t4['fields']['scale@2310']['derived']['scale_conflict'] = True
    check('open, two values on a numeral: Allen', result([ep, c, t4], 'scale@2310')['result'] == 'allen')
    cyr = lambda rid, role, text, cls: read(rid, role, wording__2310=dict(  # noqa: E731
        wording(), quotes=[q('Вопрос', role='stem', kind='transcribed'), q(text, kind='transcribed')],
        derived=dict(item_class=cls, stem_class='same_as_master', wording_class=cls)))
    r = result([cyr('e', 'extractor', 'Q12 Ананас на пицце', 'same_as_master'), cyr('c', 'checker', 'Q12 Ананасы и пицца', 'different_concept'),
                cyr('t', 'tie-break', 'Q12 Ананас на пицце', 'different_concept')], 'wording@2310')
    check('open Cyrillic dispute: unassessed', r['result'] == 'unassessed')
    la = read('e', 'extractor', wording__2310=tw('Q12. Pineapple on pizza'))
    lb = read('c', 'checker', wording__2310=dict(tw('Q12. Pineapple on pasta'), derived=dict(item_class='different_concept', stem_class='same_as_master', wording_class='different_concept')))
    lt = read('t', 'tie-break', wording__2310=dict(tw('Q12. Pineapple on pasta')))
    check('open Latin-script dispute: Allen', result([la, lb, lt], 'wording@2310')['result'] == 'allen')


    # Version 1.2 rules.
    import tempfile as _tf
    g = lambda **d: dict(status='found', doc_id='2310', quotes=[q(v, role=r, kind='transcribed', anchor='') for r, v in  # noqa: E731
                         [('doc_country', 'Albania'), ('cover_year', '1998')] if (r == 'doc_country' and d.get('doc_country')) or (r == 'cover_year' and d.get('doc_year'))],
                         derived=dict(dict(doc_country=None, doc_year=None, doc_language=None, doc_kind=None), **d))
    ok_gate = g(doc_country='Albania', doc_year=1998)
    gc = read('c', 'checker', gate__2310=ok_gate)
    check('gate with two stated sub-fields agrees', result([read('e', 'extractor', gate__2310=copy.deepcopy(ok_gate)), gc], 'gate@2310')['result'] == 'agent-checked')
    bad = copy.deepcopy(ok_gate)
    bad['quotes'] = bad['quotes'][:1]
    check('gate value without its quote is invalid', 'invalid' in result([read('e', 'extractor', gate__2310=bad), gc], 'gate@2310')['disputed'])
    none = g()
    check('gate found with nothing stated is invalid', 'invalid' in result([read('e', 'extractor', gate__2310=none), gc], 'gate@2310')['disputed'])
    check('gate fixture valid against the schema', not list(jsonschema.Draft202012Validator(schema).iter_errors(read('e', 'extractor', gate__2310=ok_gate))))
    check('schema rejects a gate with nothing stated', list(jsonschema.Draft202012Validator(schema).iter_errors(read('e', 'extractor', gate__2310=none))))
    m = mode(doc_id='9999')
    check('survey-level doc_id must be its main quote\'s document', 'invalid' in result([read('e', 'extractor', mode=m), c], 'mode')['disputed'])
    ep = copy.deepcopy(e)
    ep['fields']['mode']['note'] = 'a remark'
    check('notes are ignored', result([ep, c], 'mode')['result'] == 'agent-checked')
    und = lambda order: wording(master_doc_id='undetermined',  # noqa: E731
                                quotes=wording()['quotes'][:2] + [q('Q12. Pineapple on pizza', role=f'master_item@{m}', doc=m, page=40) for m in ('1310', '1311')]
                                + [q('How acceptable is each of these?', role=f'master_stem@{m}', doc=m, page=40) for m in ('1310', '1311')],
                                derived=dict(item_class=[dict(master_doc_id=m, value='same_as_master') for m in order],
                                             stem_class=[dict(master_doc_id=m, value='same_as_master') for m in order],
                                             wording_class=[dict(master_doc_id=m, value='same_as_master') for m in order]))
    a, b = read('e', 'extractor', wording__2310=und(['1310', '1311'])), read('c', 'checker', wording__2310=und(['1311', '1310']))
    check('undetermined master: per-master roles and lists agree in any order', result([a, b], 'wording@2310')['result'] == 'agent-checked')
    check('undetermined master read valid against the schema', not list(jsonschema.Draft202012Validator(schema).iter_errors(a)))
    b2 = copy.deepcopy(b)
    b2['fields']['wording@2310']['quotes'] = [x for x in b2['fields']['wording@2310']['quotes'] if x['role'] != 'master_item@1311']
    check('a master quoted by one read only is a disagreement', result([a, b2], 'wording@2310')['result'] == 'needs_tiebreak')
    check('tolerance by base role', cr.tolerance('master_item@1317', 'x' * 100, 'x' * 100) == cr.tolerance('master_item', 'x' * 100, 'x' * 100))
    full = read('e', 'extractor',
                show_card__2310=dict(status='found', doc_id='2310', quotes=[q('Q12', role='card_label', kind='transcribed')], derived=dict(show_card='yes', card_text_given=True)),
                position__2310=dict(status='found', doc_id='2310', quotes=[q('Q12. Pineapple on pizza')], derived=dict(item_number='Q12', battery=None, place_in_battery=1, before=None, after='Q13')),
                dk__2310=dict(status='not_found', reason='absent_from_documents', docs_searched=['2310']),
                difference_order__2310=dict(status='found', doc_id='2310', quotes=[q('Q12. Pineapple on pizza', role='national'), q('Q12. Pineapple on pizza', role='master@1317', doc='1317', page=40)], derived=dict(value='same')),
                difference_wording__2310=dict(status='found', doc_id='2310', quotes=[q('Q12. Pineapple on pizza', role='national'), q('Q12. Pineapple on pizza', role='master@1317', doc='1317', page=40)], derived=dict(value='same')),
                dates=dict(status='found', doc_id='2311', quotes=[dict(role='dates', doc_id='2311', page=2, kind='transcribed', anchor='', text='x')], derived=dict(start='1998-12', end='1998-12')),
                language_versions=dict(status='found', doc_id='2310', quotes=[], derived=dict(languages=['Albanian'], versions=['2310']), note='from posted documents'))
    errs = list(jsonschema.Draft202012Validator(schema).iter_errors(full))
    check('a read with every field kind is valid against the schema', not errs)
    with _tf.TemporaryDirectory() as d:
        for r in (e, c):
            os.makedirs(os.path.join(d, r['role']), exist_ok=True)
            json.dump(r, open(os.path.join(d, r['role'], '81998.json'), 'w'))
        check('reads load from measurement/work/reads/<role>/<S025>.json', len(cr.load_reads(d)) == 2)


    # Version 1.3 rules.
    V = jsonschema.Draft202012Validator(schema)
    nf = lambda reason='absent_from_documents', docs=('2310',): dict(status='not_found', reason=reason, docs_searched=list(docs))  # noqa: E731
    na = nf('not_asked_in_this_ballot')
    ballot = dict(wording__2310=na, scale__2310=na, position__2310=na, dk__2310=na, show_card__2310=na,
                  **{f'difference_{d}__2310': na for d in cr.DIFF_SOURCE})
    ra, rb = read('e', 'extractor', **ballot), read('c', 'checker', **copy.deepcopy(ballot))
    check('1.3: a ballot that does not ask the item: every per-version key agrees', all(x['result'] == 'agent-checked' for x in cr.compare([ra, rb])))
    check('1.3: the ballot read is valid against the schema', not list(V.iter_errors(ra)))
    rbad = read('e', 'extractor', **dict(ballot, dk__2310=nf()))
    check('1.3: a per-version key of an unasked ballot with another reason is invalid', 'invalid' in result([rbad, rb], 'dk@2310')['disputed'])
    stray = read('e', 'extractor', dk__2310=na)
    check('1.3: not_asked_in_this_ballot where wording is asked is invalid', cr.validate_read(stray).get('dk@2310'))
    cr_scale = dict(status='cannot_read', doc_id='2310', page=12, reason='scan_quality')
    dsrc = dict(scale__2310=cr_scale, difference_scale__2310=dict(status='not_found', reason='scan_quality', docs_searched=['2310']))
    check('1.3: difference with a cannot_read source takes its reason', not cr.validate_read(read('e', 'extractor', **dsrc)))
    check('1.3: that read is valid against the schema', not list(V.iter_errors(read('e', 'extractor', **dsrc))))
    dwrong = dict(dsrc, difference_scale__2310=nf())
    check('1.3: difference with another reason than its source is invalid', cr.validate_read(read('e', 'extractor', **dwrong)).get('difference_scale@2310'))
    diff_noq = dict(status='found', doc_id='2310', quotes=[q('Q12. Pineapple on pizza', role='national')], derived=dict(value='same'))
    check('1.3: a found difference needs a master quote', any('master quotes' in x for x in cr.validate(diff_noq, key='difference_card@2310')))
    check('1.3: the schema rejects it too', list(V.iter_errors(read('e', 'extractor', difference_card__2310=diff_noq))))
    sc_noq = dict(status='found', doc_id='2310', quotes=[], derived=dict(show_card='yes', card_text_given=False))
    check('1.3: show_card found without card_label is invalid', cr.validate(sc_noq, key='show_card@2310') and list(V.iter_errors(read('e', 'extractor', show_card__2310=sc_noq))))
    dk_ns = dict(status='found', doc_id='2310', quotes=[q('Q12', role='dk')], derived=dict(dk_handling='not_stated', dk_code=None))
    check('1.3: dk_handling not_stated is gone from the schema', list(V.iter_errors(read('e', 'extractor', dk__2310=dk_ns))))
    lv = dict(status='found', doc_id='2311', quotes=[], derived=dict(languages=['Albanian'], versions=['2310', '2311']), note='from posted documents')
    check('1.3: language_versions without quotes: doc_id is the first version', any('first of versions' in x for x in cr.validate(lv, key='language_versions')))
    lv2 = dict(lv, doc_id='2310', note='posted')
    check('1.3: language_versions without quotes needs the exact note', cr.validate(lv2, key='language_versions') and list(V.iter_errors(read('e', 'extractor', language_versions=lv2))))
    nim_w = wording(quotes=wording()['quotes'][:2], docs_searched=['1317'],
                    derived=dict(item_class='not_in_master', stem_class='not_in_master', wording_class='not_in_master'))
    nim_s = scale(docs_searched=['1317'], derived=dict(scale_points=10, scale_codes=list(range(1, 11)), scale_direction='not_in_master',
                                                       scale_labels_match_master='not_in_master', scale_conflict=False))
    nim = dict(wording__2310=nim_w, scale__2310=nim_s, **{f'difference_{d}__2310': nf(docs=('2310', '1317')) for d in cr.DIFF_SOURCE})
    rn = read('e', 'extractor', **nim)
    check('1.3: item in no posted master: valid, and the comparison agrees', not cr.validate_read(rn) and not cr.validate(nim_w, key='wording@2310')
          and result([rn, read('c', 'checker', **copy.deepcopy(nim))], 'wording@2310')['result'] == 'agent-checked')
    check('1.3: not_in_master read is valid against the schema', not list(V.iter_errors(rn)))
    nim_q = copy.deepcopy(nim_w)
    nim_q['quotes'] = wording()['quotes']
    check('1.3: a master quote with not_in_master is invalid', any('not_in_master' in x for x in cr.validate(nim_q, key='wording@2310')))
    rnd = read('e', 'extractor', wording__2310=nim_w, difference_wording__2310=dict(diff_noq, quotes=diff_noq['quotes'] + [q('Q12. Pineapple on pizza', role='master@1317', doc='1317', page=40)]))
    check('1.3: with the item in no master, a found difference is invalid', cr.validate_read(rnd).get('difference_wording@2310'))
    tq = q('Q12. P[?][?]e[?]pple', kind='transcribed')
    check('1.3: illegible share counts [?] as one character', abs(cr.illegible_share(tq['text']) - 3 / 14) < 1e-9)
    check('1.3: over 20% [?] is invalid (cannot_read, scan quality)', any('[?]' in x for x in cr.validate(wording(quotes=[tq]), key='wording@2310')))
    check('1.3: 20% or less [?] is fine', not any('[?]' in x for x in cr.validate(wording(quotes=[q('Q12. Pineapple [?]n pizza', kind='transcribed')]), key='wording@2310')))
    gate_other = dict(status='found', doc_id='2310', quotes=[q('Method report', role='doc_kind', kind='transcribed', anchor='')],
                      derived=dict(doc_country=None, doc_year=None, doc_language=None, doc_kind='other'))
    check('1.3: doc_kind other is valid', not list(V.iter_errors(read('e', 'extractor', gate__2310=gate_other))))


    # Version 1.4 rules.
    pos = lambda n, b, bef, aft: dict(status='found', doc_id='2310', quotes=[q('Q12. Pineapple on pizza')],  # noqa: E731
                                      derived=dict(item_number=n, battery=b, place_in_battery=5, before=bef, after=aft))
    pa, pb = read('e', 'extractor', position__2310=pos('5.', 'Q71.', '4.', '6.')), read('c', 'checker', position__2310=pos('5', 'Q71', '4', '6'))
    check('1.4: position item numbers agree without punctuation', result([pa, pb], 'position@2310')['result'] == 'agent-checked')
    pc = read('t', 'tie-break', position__2310=pos('5', 'Q72', '4', '6'))
    pb2 = read('c', 'checker', position__2310=pos('5', None, '4', '6'))
    r = result([pa, pb2, pc], 'position@2310')
    check('1.4: a three-way split on battery is unassessed', r['result'] == 'unassessed')
    pa2 = read('e', 'extractor', position__2310=dict(pos('5', 'Q71', '4', '6'), quotes=[q('Q12. समलैंगिकता')]))
    check('1.4: item-number disputes route to Allen whatever the script', cr._routable('derived:battery', [pa2['fields']['position@2310']]))
    check('1.4: cannot_read reason outside the list is invalid', any('list' in x for x in cr.validate(dict(status='cannot_read', doc_id='2310', page=3, reason='text layer garbled'))))
    check('1.4: the schema rejects it too', list(V.iter_errors(read('e', 'extractor', mode=dict(status='cannot_read', doc_id='2311', page=3, reason='garbled')))))
    for reason in sorted(cr.CANNOT_READ_REASONS):
        check(f'1.4: cannot_read reason {reason} is valid', not cr.validate(dict(status='cannot_read', doc_id='2310', page=3, reason=reason))
              and not list(V.iter_errors(read('e', 'extractor', mode=dict(status='cannot_read', doc_id='2311', page=3, reason=reason)))))
    dk_cp = dict(status='found', doc_id='2310', quotes=[q('Q12', role='dk')], derived=dict(dk_handling='code_printed', dk_code=99))
    check('1.4: dk_handling code_printed is valid', not list(V.iter_errors(read('e', 'extractor', dk__2310=dk_cp))))
    g_range = dict(status='found', doc_id='2310', quotes=[q('1995-96', role='cover_year', kind='transcribed', anchor='')],
                   derived=dict(doc_country=None, doc_year=[1995, 1996], doc_language=None, doc_kind=None))
    check('1.4: a year range is a valid doc_year', not list(V.iter_errors(read('e', 'extractor', gate__2310=g_range))) and not cr.validate(g_range, key='gate@2310'))
    lv_cont = dict(status='found', doc_id='2311', derived=dict(languages=['A', 'B'], versions=['2310']),
                   quotes=[dict(role='languages', doc_id='2311', page=4, kind='transcribed', anchor='', text='in two languages, A'),
                           dict(role='languages_cont', doc_id='2311', page=5, kind='transcribed', anchor='', text='and B.')])
    check('1.4: a quote continued across a page break (role_cont) is valid', not list(V.iter_errors(read('e', 'extractor', language_versions=lv_cont)))
          and not cr.validate(lv_cont, key='language_versions'))
    check('1.4: _cont takes its role\'s k', cr.tolerance('languages_cont', 'x' * 100, 'x' * 100) == cr.tolerance('languages', 'x' * 100, 'x' * 100))
    ra = read('e', 'extractor')
    ra['basis_appeals'] = [dict(doc_id='2311', page=3, reason='values in form boxes are missing from the text layer')]
    check('1.4: basis_appeals are valid in a read', not list(V.iter_errors(ra)))
    check('1.4: an upheld appeal sets the page basis', tl.page_basis('2311', 3, 'text', {('2311', 3): 'transcription'}) == ('transcription', True)
          and tl.page_basis('2311', 4, 'text', {('2311', 3): 'transcription'}) == ('text_layer', False))
    check('1.4: the recorded appeal is loaded', tl.load_appeals().get(('11798', 11)) == 'transcription')


    # Version 1.5 comparison: values, documents and anchors; text only for the item and the stem.
    def agree(fa, fb, key):
        return result([read('e', 'extractor', **{key.replace('@', '__'): fa}), read('c', 'checker', **{key.replace('@', '__'): fb})], key)['result'] == 'agent-checked'

    def tq(text, role, anchor, doc='2310', page=12):
        return dict(role=role, doc_id=doc, page=page, kind='transcribed', anchor=anchor, text=text)

    stem_a = 'Please look at this card and tell me how acceptable you find each of the following things.'
    stem_b = 'Now I will read some things. Please look at this card and tell me how acceptable you find each of the following'
    w_t = lambda stem, item='Q12. Pineapple on pizza', anchor='Q12', doc='2310': wording(  # noqa: E731
        quotes=[tq(stem, 'stem', 'Q10', doc), tq(item, 'item', anchor, doc)] + wording()['quotes'][2:])
    check('1.5: transcribed stems that start and end differently agree on their overlap', agree(w_t(stem_a), w_t(stem_b), 'wording@2310'))
    check('1.5: a stem with one word changed disagrees', not agree(w_t(stem_a), w_t(stem_a.replace('acceptable', 'tolerable')), 'wording@2310'))
    check('1.5: stems that share little disagree', not agree(w_t(stem_a), w_t('Which of these would you not like to have as neighbours? Please name them.'), 'wording@2310'))
    s1 = q('How acceptable is each of these?', role='stem')
    s2 = dict(s1, start=s1['start'] + 4, text=PAGE[s1['start'] + 4:s1['end']])
    check('1.5: text-layer stems that start differently agree', agree(wording(quotes=[s1] + wording()['quotes'][1:]), wording(quotes=[s2] + wording()['quotes'][1:]), 'wording@2310'))
    check('1.5: an item at another anchor disagrees', not agree(w_t(stem_a), w_t(stem_a, 'Q13. Cold coffee', 'Q13'), 'wording@2310'))
    check('1.5: the item from another document disagrees', not agree(wording(), wording(quotes=[q('Q12. Pineapple on pizza', doc='1317', page=40)] + wording()['quotes'][:1] + wording()['quotes'][2:]), 'wording@2310'))
    check('1.5: an item with a few characters changed is held to k', not agree(w_t(stem_a), w_t(stem_a, 'Q12. Pineapple on pasta'), 'wording@2310'))
    row12 = q('1 2 3 4 5 6 7 8 9 10', role='scale')
    row13 = q('1 2 3 4 5 6 7 8 9 10', role='scale', start=PAGE.rfind('1 2 3 4 5 6 7 8 9 10'))
    lab = lambda s: dict(role='scale_labels', doc_id='2310', page=12, kind='transcribed', anchor='Q10', text=s)  # noqa: E731
    sc = lambda *qs, **kw: scale(quotes=list(qs), **kw)  # noqa: E731
    check('1.5: scale codes and labels agree whatever the labels\' extent', agree(sc(row12, lab('Not at all Completely')), sc(row12, lab('Not at all acceptable Completely acceptable')), 'scale@2310'))
    check('1.5: a scale row of another item on the same page disagrees', not agree(sc(row12), sc(row13), 'scale@2310'))
    check('1.5: a scale from another document disagrees', not agree(sc(row12), sc(dict(row12, doc_id='1317', page=40)), 'scale@2310'))
    check('1.5: scale_end in one read only is not a disagreement', agree(sc(row12), sc(row12, dict(row12, role='scale_end')), 'scale@2310'))
    check('1.5: scale_labels in one read only is a disagreement', not agree(sc(row12), sc(row12, lab('Not at all Completely')), 'scale@2310'))
    d5 = scale(derived=dict(scale_points=5, scale_codes=[1, 2, 3, 4, 5], scale_direction='as_master', scale_labels_match_master=False, scale_conflict=False))
    check('1.5: a different number of points disagrees', not agree(scale(), d5, 'scale@2310'))
    rev = scale(derived=dict(scale(derived=None)['derived'] or {}, scale_points=10, scale_codes=list(range(1, 11)), scale_direction='reversed_from_master', scale_labels_match_master=False, scale_conflict=False))
    check('1.5: a different direction disagrees', not agree(scale(), rev, 'scale@2310'))
    m_other_extent = mode(quotes=[dict(role='mode', doc_id='2311', page=3, kind='text_layer', start=90, end=150, text='y' * 60)])
    check('1.5: mode quotes of different extent on the same page agree', agree(mode(), m_other_extent, 'mode'))
    check('1.5: a mode quote from another document disagrees', not agree(mode(), mode(doc_id='9001', quotes=[dict(mode()['quotes'][0], doc_id='9001')]), 'mode'))
    for cls in ('face_to_face_computer', 'telephone'):
        check(f'1.5: mode_class {cls} against face_to_face_paper disagrees', not agree(mode(), mode(derived=dict(mode_class=cls, mode_conflict=False)), 'mode'))
    dkq = lambda s: dict(status='found', doc_id='2310', quotes=[tq(s, 'dk', 'Q12')], derived=dict(dk_handling='code_printed', dk_code=11))  # noqa: E731
    check('1.5: dk quotes of different extent agree', agree(dkq("Don't know"), dkq("Don't know 11"), 'dk@2310'))
    g = lambda s, y: dict(status='found', doc_id='2310', quotes=[tq(s, 'cover_year', '', page=1)], derived=dict(doc_country=None, doc_year=y, doc_language=None, doc_kind=None))  # noqa: E731
    check('1.5: gate quotes of different extent agree on equal values', agree(g('2017-2020', [2017, 2020]), g('WVS 2017-2020', [2017, 2020]), 'gate@2310'))
    check('1.5: gate values still decide', not agree(g('1998', 1998), g('1998', 1996), 'gate@2310'))
    check('1.5: overlap distance ignores where stems start and end', cr.overlap_distance(stem_a, stem_b)[0] == 0)

    # cannot_read rates by script.
    res = cr.compare([e, read('c', 'checker', mode=cr_ok)])
    rates = cr.cannot_read_rates(res, {'WVS:81998': 'Latin, other languages'})
    check('cannot_read rate by script', rates['Latin, other languages']['cannot_read'] == 1)


# ---------------------------------------------------------------- data checks

def test_data_checks():
    if not os.path.exists(dc.AGG):
        print('skip data checks: run scripts/data_checks.py aggregate first')
        return
    agg = dc.aggregates()
    expect = [('WVS:3562006', 10, 'disagree'), ('WVS:4101990', 10, 'disagree'), ('WVS:3562001', 10, 'disagree'),
              ('WVS:1561990', 10, 'agree'), ('WVS:2682009', 10, 'agree'), ('WVS:7521996', 10, 'agree'),
              ('WVS:81998', 10, 'agree'), ('WVS:81998', 5, 'disagree')]
    for s, k, want in expect:
        got, why = dc.check_scale(agg[s], k)
        check(f'scale check {s} at {k} points: {want} ({why})', got == want)
    a = agg['WVS:81998']
    check('gate passes Albania 1998 on its own wave, year and dates', dc.gate(a, wave=3, cover_year=1998, start=199812, end=199812)[0])
    check('gate fails the wrong wave', not dc.gate(a, wave=4)[0])
    check('gate fails a cover year from another wave', not dc.gate(a, cover_year=2002)[0])
    check('gate allows a cover year two years early', dc.gate(a, cover_year=1996)[0])
    check('gate fails fieldwork dates a year off', not dc.gate(a, start=199912, end=199912)[0])
    check('gate passes a cover range overlapping the fieldwork', dc.gate(a, cover_year=[1995, 1998])[0])
    check('gate fails a cover range before the fieldwork', not dc.gate(a, cover_year=[1990, 1994])[0])
    ok, why = dc.gate(a, cover_year=[2017, 2020], wave_ranges=[[2017, 2020]])
    check('gate passes a wave label and flags it', ok and any(w.startswith('flag:') for w in why))


def test_scale_against_data():
    """1.6: scale_points and scale_codes settled by the data in place of the second read."""
    import copy
    agg10 = dict(codes=';'.join(f'{c}:{50}' for c in range(1, 11)))
    aggs = {'WVS:81998': agg10}
    e, c = read('e', 'extractor'), read('c', 'checker')
    c9 = copy.deepcopy(c)
    c9['fields']['scale@2310']['derived'].update(scale_points=9, scale_codes=list(range(1, 10)))
    r = next(x for x in cr.compare([e, c9], None, aggs) if x['key'] == 'scale@2310')
    check('points differ, only one passes the data: agree', r['result'] == 'agent-checked')
    r = next(x for x in cr.compare([e, c9], None) if x['key'] == 'scale@2310')
    check('points differ, no aggregates: disagree', r['result'] == 'needs_tiebreak')
    c11 = copy.deepcopy(c)
    c11['fields']['scale@2310']['derived'].update(scale_codes=list(range(10, 0, -1)))
    r = next(x for x in cr.compare([e, c11], None, aggs) if x['key'] == 'scale@2310')
    check('codes differ, both pass the data: disagree', r['result'] == 'needs_tiebreak')
    e5 = copy.deepcopy(e)
    e5['fields']['scale@2310']['derived'].update(scale_points=5, scale_codes=[1, 2, 3, 4, 5])
    c5 = copy.deepcopy(c)
    c5['fields']['scale@2310']['derived'].update(scale_points=5, scale_codes=[1, 2, 3, 4, 5])
    r = next(x for x in cr.compare([e5, c5], None, aggs) if x['key'] == 'scale@2310')
    check('equal points that the data rejects: agree (logged by the data check)', r['result'] == 'agent-checked')
    c9['fields']['scale@2310']['derived']['scale_direction'] = 'reversed_from_master'
    r = next(x for x in cr.compare([e, c9], None, aggs) if x['key'] == 'scale@2310')
    check('the data settles points only, not direction', r['result'] == 'needs_tiebreak' and r['disputed'] == ['derived:scale_direction'])


if __name__ == '__main__':
    test_normalization()
    test_detector()
    test_compare()
    test_data_checks()
    test_scale_against_data()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} passed')
    sys.exit(1 if bad else 0)
