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
    check('a short page with an image is no_text', tl.classify_text('12', has_image=True)['class'] == 'no_text')
    check('a short page without an image is blank', tl.classify_text('12', has_image=False)['class'] == 'blank')


# ---------------------------------------------------------------- comparison and routing

PAGE = normalize('V197. Homosexuality 1 2 3 4 5 6 7 8 9 10 Never justifiable Always justifiable')


def q(text, item='V197', role='item', start=None, doc='2310', page=12, kind='text_layer'):
    t = normalize(text)
    s = PAGE.find(t) if start is None else start
    return dict(role=role, doc_id=doc, page=page, start=s, end=s + len(t), item_number=item, kind=kind, text=t)


def read(rid, role, wording=None, scale=None, mode=None):
    base = dict(
        wording=dict(status='found', document=dict(doc_id='2310', sha256='a' * 64),
                     quotes=[q('V197. Homosexuality')], derived=dict(wording_class='as_master')),
        scale=dict(status='found', document=dict(doc_id='2310', sha256='a' * 64),
                   quotes=[q('1 2 3 4 5 6 7 8 9 10', role='scale')], derived=dict(scale_points=10, scale_labels_match_master=True)),
        mode=dict(status='found', document=dict(doc_id='2311', sha256='b' * 64),
                  quotes=[dict(role='mode', doc_id='2311', page=3, start=100, end=140, item_number=None, kind='text_layer',
                               text='x' * 40)], derived=dict(mode_class='face_to_face_paper')))
    if wording:
        base['wording'] = wording
    if scale:
        base['scale'] = scale
    if mode:
        base['mode'] = mode
    return dict(read_id=rid, survey='WVS:81998', role=role, fields=base)


def result(reads, field):
    return next(r for r in cr.compare(reads) if r['field'] == field)


def test_compare():
    e, c = read('e', 'extractor'), read('c', 'checker')
    check('identical reads agree on all three fields', all(r['result'] == 'agent-checked' for r in cr.compare([e, c])))
    c2 = copy.deepcopy(c)
    c2['fields']['wording']['quotes'] = [q('Homosexuality')]
    c2['fields']['wording']['quotes'][0]['item_number'] = 'V197'
    check('overlapping spans agree', result([e, c2], 'wording')['result'] == 'agent-checked')

    plants = {
        'gross: master text in place of national': ('wording', lambda f: f.update(
            document=dict(doc_id='1317', sha256='c' * 64), quotes=[q('V197. Homosexuality', doc='1317', page=40)])),
        'gross: 5-point scale written as 10': ('scale', lambda f: f['derived'].update(scale_points=5)),
        'gross: document from the wrong year': ('wording', lambda f: f.update(
            document=dict(doc_id='169', sha256='d' * 64), quotes=[q('V197. Homosexuality', doc='169', page=9)])),
        'subtle: near-synonym in the stem': ('wording', lambda f: f['quotes'][0].update(
            text=f['quotes'][0]['text'].replace('Homosexuality', 'Homosexualism')[:f['quotes'][0]['end'] - f['quotes'][0]['start']])),
        'subtle: neighbouring item sharing the scale': ('wording', lambda f: f.update(
            quotes=[dict(q('V197. Homosexuality'), item_number='V198', start=400, end=419)])),
        'subtle: mode from another wave\'s report': ('mode', lambda f: f.update(
            document=dict(doc_id='1375', sha256='e' * 64),
            quotes=[dict(f['quotes'][0], doc_id='1375')])),
    }
    for name, (field, plant) in plants.items():
        ep = copy.deepcopy(e)
        plant(ep['fields'][field])
        r = result([ep, c], field)
        check(f'plant caught ({name})', r['result'] == 'needs_tiebreak')

    # Tie-break: two of three agree.
    ep = copy.deepcopy(e)
    ep['fields']['scale']['derived']['scale_points'] = 5
    t = read('t', 'tie-break')
    r = result([ep, c, t], 'scale')
    check('two of three agree after the tie-break', r['result'] == 'agent-checked' and set(r['reads']) == {'c', 't'})
    # Three-way split on a numeral is unassessed.
    t3 = copy.deepcopy(t)
    t3['fields']['scale']['derived']['scale_points'] = 7
    check('three-way split is unassessed', result([ep, c, t3], 'scale')['result'] == 'unassessed')
    # Open with two values on a numeral (tie-break differs only in an unrelated derived value): to Allen.
    t4 = copy.deepcopy(c)
    t4['read_id'] = 't'
    t4['fields']['scale']['derived']['scale_labels_match_master'] = False
    r = result([ep, c, t4], 'scale')
    check('open numeral with two values goes to Allen', r['result'] == 'allen')
    # Non-Latin quote dispute: unassessed.
    cy = lambda rid, role, word: read(rid, role, wording=dict(  # noqa: E731
        status='found', document=dict(doc_id='560', sha256='f' * 64),
        quotes=[dict(role='item', doc_id='560', page=5, start=0, end=len(word), item_number='V203', kind='transcribed', text=word)],
        derived=dict(wording_class='as_master')))
    a, b, t5 = cy('e', 'extractor', 'V203 Гомосексуализм'), cy('c', 'checker', 'V203 Гомосексуальность'), cy('t', 'tie-break', 'V203 Гомосексуализм')
    b['fields']['wording']['derived']['wording_class'] = 'differs'
    t5['fields']['wording']['derived']['wording_class'] = 'differs'
    r = result([a, b, t5], 'wording')
    check('Cyrillic dispute not settled is unassessed', r['result'] == 'unassessed')
    # Latin-script quote dispute with two values: to Allen.
    la, lb = copy.deepcopy(e), copy.deepcopy(c)
    lb['fields']['wording']['quotes'] = [dict(q('V197. Homosexuality'), start=0, end=19, kind='transcribed', text='V197. Homosexualite')]
    la['fields']['wording']['quotes'] = [dict(q('V197. Homosexuality'), kind='transcribed')]
    lt = copy.deepcopy(lb)
    lt['read_id'] = 't'
    lt['fields']['wording']['derived']['wording_class'] = 'differs'
    r = result([la, lb, lt], 'wording')
    check('Latin-script quote dispute goes to Allen', r['result'] == 'allen')
    # Transcriptions within tolerance agree; beyond it they don't.
    ta, tb = copy.deepcopy(la), copy.deepcopy(la)
    for x in (ta, tb):
        x['fields']['wording']['quotes'][0]['text'] = 'V197. Homosexuality, on a ten-point card'
    tb['fields']['wording']['quotes'][0]['text'] = 'V197. Homosexualty, on a ten-point card'
    check('transcriptions one character in 40 apart agree (tolerance 5%)', result([ta, tb], 'wording')['result'] == 'agent-checked')
    tb['fields']['wording']['quotes'][0]['text'] = 'V197. Homosex'
    check('transcriptions far apart disagree', result([ta, tb], 'wording')['result'] == 'needs_tiebreak')
    # A reader who can't read the script.
    cn = copy.deepcopy(c)
    cn['fields']['mode'] = dict(status='cannot_read')
    check('cannot_read makes the field unassessed', result([e, cn], 'mode')['result'] == 'unassessed')
    # not_found on both sides agrees.
    nf = dict(status='not_found')
    check('not_found on both reads agrees', result([read('e', 'extractor', mode=nf), read('c', 'checker', mode=nf)], 'mode')['result'] == 'agent-checked')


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


if __name__ == '__main__':
    test_normalization()
    test_detector()
    test_compare()
    test_data_checks()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} passed')
    sys.exit(1 if bad else 0)
