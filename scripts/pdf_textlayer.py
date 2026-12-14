"""Text-layer and scan detector for archived PDFs (Task 11, phase 1 tool).

planning/measurement_record.md, section 3.1: a PDF whose text layer is missing or broken counts
as a scan. This script reads each page's text layer with pdftotext -raw (poppler, version recorded)
and counts characters; it never prints the text. A page is

- "no_text": fewer than MIN_CHARS non-space characters, while the page carries an image (a scan);
- "blank": fewer than MIN_CHARS and no image;
- "broken": a text layer that can't be the page's words: too many private-use, replacement or
  control characters, too few letters, letters mostly outside the expected script, or (for
  Latin) too few words with a vowel;
- "text": otherwise.

A document is "digital" if at least DIGITAL_SHARE of its non-blank pages are "text", "scan" if
at most 1 - DIGITAL_SHARE are, and "mixed" between. Mixed documents are treated as scans for
the pages that aren't "text".

    python scripts/pdf_textlayer.py FILE.pdf [--script Cyrillic]
    python scripts/pdf_textlayer.py --sources     # every PDF in measurement/work/sources.jsonl
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measurement_text import script_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DETECTOR_VERSION = '1.5.0'
MIN_CHARS = 40
MAX_BAD = 0.05          # private-use, U+FFFD and control characters, share of non-space characters
MIN_LETTERS = 0.60      # letters, share of non-space characters other than digits and punctuation
MIN_SCRIPT = 0.10       # letters in the expected script, share of letters (bilingual pages are normal)
MIN_VOWEL_WORDS = 0.60  # Latin: words of 3+ letters that contain a vowel
DIGITAL_SHARE = 0.80
# Indic scripts (1.3.0). A text layer made from shaped Indic glyphs often maps glyphs back to the
# wrong characters: vowel signs after a space or line break, a vowel sign doubled, two vowel
# signs or a virama and a vowel sign in a row. Correct Unicode text has none of these.
MIN_INDIC_MARKS = 20     # marks on a page before its own rate is judged
MAX_INDIC_BAD = 0.02     # a page whose marks are out of order at more than this rate is broken
MIN_DOC_INDIC_MARKS = 100
MAX_DOC_INDIC_BAD = 0.01  # a document over this rate has every page of Indic text broken: the fault is in its fonts
# Symbol lines (1.4.0). A font with no Unicode map extracts as the low ASCII codes it was given:
# lines of tokens like '! " # !$ #%'. Typed-in answers of completed methodology questionnaires are
# the usual case. A symbol line has 3 or more tokens, all made of ASCII punctuation and digits, and
# 2 or more of them hold one of ! " # $ & ' * + (so '45 %', '18-24 11,4%' and '2 * - 0.1' don't count).
SYMBOL_CHARS = set('!"#$%&\'()*+,-./0123456789')
SYMBOL_MARKS = set('!"#$&\'*+')
MIN_SYMBOL_LINES = 2     # on one page: broken
MIN_DOC_SYMBOL_LINES = 6  # in one document: every page with text is broken
# Form-box dates (1.5.0). The methodology questionnaire's fieldwork-date question prints a DD MM YY
# header and a box per digit; the typed digits are usually missing from the layer or come out
# detached and out of order. A page with that question is broken unless both dates follow their
# labels as six digits in order.
FORM_DATES = re.compile(r'start\s+date.*?end\s+date', re.I | re.S)
FORM_HEADER = re.compile(r'D\s*D\s*M\s*M\s*Y\s*Y')
FORM_GOOD = re.compile(r'start\s+date[ \t:]*(\d[ \t]*){6}.*?end\s+date[ \t:]*(\d[ \t]*){6}', re.I | re.S)
NEUTRAL = set('.,:;!?-–—_()[]{}/\\%+=*…·"\'«»“”‘’„#&|<>~^')
VOWELS = set('aeiouyAEIOUYáéíóúàèìòùâêîôûäëïöüãõåæøœąęėįųūıəÁÉÍÓÚÄÖÜ')


def poppler_version():
    r = subprocess.run(['pdftotext', '-v'], capture_output=True, text=True)
    return (r.stderr or r.stdout).splitlines()[0].strip()


def n_pages(path):
    out = subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout
    m = re.search(r'^Pages:\s+(\d+)', out, re.M)
    return int(m.group(1)) if m else 0


def image_pages(path):
    """Pages that carry at least one image, from pdfimages -list."""
    out = subprocess.run(['pdfimages', '-list', path], capture_output=True, text=True).stdout
    pages = set()
    for line in out.splitlines()[2:]:
        f = line.split()
        if f and f[0].isdigit():
            pages.add(int(f[0]))
    return pages


PDFTOTEXT_MODE = '-raw'


def page_text(path, page):
    """A page's text layer, as pdftotext gives it in content-stream order (-raw). The default
    mode joins line-end hyphens itself, which turns face-/to-face into "faceto-face"; -raw keeps
    the hyphen and the line break, so measurement_text's rule decides (tested)."""
    return subprocess.run(['pdftotext', PDFTOTEXT_MODE, '-f', str(page), '-l', str(page), '-enc', 'UTF-8', path, '-'],
                          capture_output=True, text=True, errors='replace').stdout


def _indic_block(c):
    o = ord(c)
    return o // 0x80 if 0x0900 <= o < 0x0E00 else None


def _indic_kind(c):
    name = unicodedata.name(c, '')
    if 'NUKTA' in name:
        return 'letter'      # part of its consonant
    if 'VIRAMA' in name:
        return 'virama'
    if 'VOWEL SIGN' in name:
        return 'vowel'
    cat = unicodedata.category(c)
    if cat in ('Mn', 'Mc'):
        return 'mod'         # anusvara, candrabindu, visarga and the like
    return 'letter' if cat.startswith('L') else 'other'


def indic_marks(text):
    """(marks, marks out of order) for the Indic dependent signs in a text."""
    n = bad = 0
    prev = ' '
    for c in text:
        b = _indic_block(c)
        k = _indic_kind(c) if b is not None else None
        if k in ('vowel', 'virama', 'mod'):
            n += 1
            kp = _indic_kind(prev) if _indic_block(prev) == b else 'other'
            ok = kp == 'letter' or (kp in ('vowel', 'virama') and k == 'mod') or (kp == 'mod' and k == 'mod' and prev != c)
            bad += not ok
        prev = c
    return n, bad


def symbol_line(line):
    toks = line.split()
    if len(toks) < 3 or not all(set(t) <= SYMBOL_CHARS for t in toks):
        return False
    return sum(1 for t in toks if set(t) & SYMBOL_MARKS) >= 2


def classify_text(text, script=None, has_image=True):
    """Counts and a class for one page's text layer. `script` is the expected script, if known."""
    chars = [c for c in text if not c.isspace()]
    n = len(chars)
    m = dict(chars=n)
    if n < MIN_CHARS:
        m['class'] = 'no_text' if has_image else 'blank'
        return m
    bad = sum(1 for c in chars if 0xE000 <= ord(c) <= 0xF8FF or c == '�' or (ord(c) < 32) or 0x7F <= ord(c) < 0xA0)
    # Letters include combining marks (category M): Indic vowel signs aren't isalpha().
    letters = [c for c in chars if c.isalpha() or unicodedata.category(c).startswith('M')]
    scripts = {}
    for c in letters:
        s = script_of(c) or 'other'
        scripts[s] = scripts.get(s, 0) + 1
    m.update(bad=round(bad / n, 4), letters=round(len(letters) / n, 4), digits=sum(c.isdigit() for c in chars),
             scripts={k: round(v / max(len(letters), 1), 4) for k, v in sorted(scripts.items(), key=lambda kv: -kv[1])})
    reasons = []
    if bad / n > MAX_BAD:
        reasons.append('bad characters')
    # Letters against the other non-space characters, leaving out digits and ordinary
    # punctuation: dot leaders, code grids and numbered lists are normal in questionnaires.
    other = [c for c in chars if not (c.isdigit() or c in NEUTRAL)]
    if other and len(letters) / len(other) < MIN_LETTERS:
        reasons.append('few letters')
    if script and letters:
        share = scripts.get(script, 0) / len(letters)
        if script == 'Japanese':
            share = (scripts.get('Japanese', 0) + scripts.get('Han', 0)) / len(letters)
        if share < MIN_SCRIPT:
            reasons.append(f'expected {script}, found {share:.0%}')
    if (script in (None, 'Latin')) and scripts.get('Latin', 0) > 0.5 * max(len(letters), 1):
        words = [w for w in re.findall(r'[^\W\d_]{3,}', text) if all(script_of(c) == 'Latin' for c in w)]
        if len(words) >= 20:
            share = sum(1 for w in words if set(w) & VOWELS) / len(words)
            m['vowel_words'] = round(share, 4)
            if share < MIN_VOWEL_WORDS:
                reasons.append('Latin words without vowels')
    n_sym = sum(symbol_line(x) for x in text.splitlines())
    if n_sym:
        m['symbol_lines'] = n_sym
        if n_sym >= MIN_SYMBOL_LINES:
            reasons.append('lines of symbols from an unmapped font')
    if FORM_DATES.search(text) and FORM_HEADER.search(text) and not FORM_GOOD.search(text):
        reasons.append('form-box dates not in the layer')
    n_marks, n_bad = indic_marks(text)
    if n_marks:
        m.update(indic_marks=n_marks, indic_bad=n_bad)
        if n_marks >= MIN_INDIC_MARKS and n_bad / n_marks > MAX_INDIC_BAD:
            reasons.append('Indic signs out of order')
    m['class'] = 'broken' if reasons else 'text'
    if reasons:
        m['reasons'] = reasons
    return m


def detect(path, script=None):
    imgs = image_pages(path)
    pages = []
    for p in range(1, n_pages(path) + 1):
        m = classify_text(page_text(path, p), script, has_image=p in imgs)
        m['page'] = p
        pages.append(m)
    marks = sum(p.get('indic_marks', 0) for p in pages)
    bad_marks = sum(p.get('indic_bad', 0) for p in pages)
    if marks >= MIN_DOC_INDIC_MARKS and bad_marks / marks > MAX_DOC_INDIC_BAD:
        for p in pages:
            if p['class'] == 'text' and p.get('indic_marks', 0):
                p['class'] = 'broken'
                p['reasons'] = p.get('reasons', []) + ['the document\'s Indic text layer is garbled']
    sym = sum(p.get('symbol_lines', 0) for p in pages)
    if sym >= MIN_DOC_SYMBOL_LINES:
        for p in pages:
            if p['class'] == 'text':
                p['class'] = 'broken'
                p['reasons'] = p.get('reasons', []) + ['the document has lines of symbols from an unmapped font']
    counted = [p for p in pages if p['class'] != 'blank']
    share = sum(p['class'] == 'text' for p in counted) / len(counted) if counted else 0.0
    kind = 'digital' if share >= DIGITAL_SHARE else 'scan' if share <= 1 - DIGITAL_SHARE else 'mixed'
    note = None
    if pages and not counted:
        # No page has text, and pdfimages lists no image: the pages are drawn some other way
        # (vector outlines, or an image encoding pdfimages doesn't list). Treat as a scan.
        kind, note = 'scan', 'no text layer on any page, and no images listed'
    return dict(file=os.path.relpath(path, ROOT) if path.startswith(ROOT) else path, pages=len(pages),
                text_share=round(share, 4), kind=kind, expected_script=script,
                classes={c: sum(p['class'] == c for p in pages) for c in ('text', 'broken', 'no_text', 'blank')},
                indic_bad=round(bad_marks / marks, 4) if marks else None, symbol_lines=sym,
                note=note, digits=sum(p.get('digits', 0) for p in pages), detector=DETECTOR_VERSION, poppler=poppler_version(), pdftotext_mode=PDFTOTEXT_MODE,
                page_detail=pages)


SCRIPT_OF_LANGUAGE = {'Russian': 'Cyrillic', 'Ukrainian': 'Cyrillic', 'Bulgarian': 'Cyrillic', 'Japanese': 'Japanese',
                      'Mandarin': 'Han', 'Chinese': 'Han', 'Korean': 'Hangul', 'Armenian': 'Armenian', 'Georgian': 'Georgian',
                      'Hindi': 'Devanagari', 'Marathi': 'Devanagari', 'Bengali': 'Bengali', 'Assamese': 'Bengali',
                      'Punjabi': 'Gurmukhi', 'Gujarati': 'Gujarati', 'Telugu': 'Telugu', 'Kannada': 'Kannada',
                      'Malayalam': 'Malayalam', 'Belarusian': 'Cyrillic', 'Macedonian': 'Cyrillic', 'Serbian': None}


APPEALS = os.path.join(ROOT, 'measurement', 'basis_appeals.csv')


def load_appeals(path=APPEALS):
    """Upheld basis appeals (field_definitions.md, 3.3): {(doc_id, page): basis}."""
    import csv
    if not os.path.exists(path):
        return {}
    return {(r['doc_id'], int(r['page'])): r['basis'] for r in csv.DictReader(open(path))}


def page_basis(doc_id, page, page_class, appeals):
    """The binding basis of one page, and whether an appeal set it."""
    if (doc_id, page) in appeals:
        return appeals[(doc_id, page)], True
    return ('text_layer' if page_class == 'text' else 'transcription'), False


def run_sources():
    """Detect every PDF in sources.jsonl; expected script from the calibration sample's stratum
    where the inventory names no language. Writes measurement/work/textlayer.jsonl."""
    import csv
    work = os.path.join(ROOT, 'measurement', 'work')
    inv = {r['survey']: r for r in csv.DictReader(open(os.path.join(work, 'inventory_wvs_surveys.csv')))}
    out = open(os.path.join(work, 'textlayer.jsonl'), 'w')
    # The page basis both reads receive and can't override: text_layer where the page's text
    # layer is good, transcription otherwise (field_definitions.md, section 2.3).
    basis = open(os.path.join(work, 'page_basis.jsonl'), 'w')
    appeals = load_appeals()
    for line in open(os.path.join(work, 'sources.jsonl')):
        s = json.loads(line)
        if not s['file'].lower().endswith('.pdf'):
            continue
        script = None
        if s['kind'] not in ('master',) and s['surveys'] and s['surveys'][0] in inv:
            r = inv[s['surveys'][0]]
            lang = s.get('languages_in_title') or r['primary_language']
            l0 = lang.split(';')[0]
            script = SCRIPT_OF_LANGUAGE[l0] if l0 in SCRIPT_OF_LANGUAGE else 'Latin'
            if s['kind'] != 'national_questionnaire' and not s.get('languages_in_title'):
                script = None   # method reports, cards, back-translations: don't presume a script
        else:
            script = 'Latin'
        d = detect(os.path.join(ROOT, s['file']), script)
        d.update(doc_id=s['doc_id'], sha256=s['sha256'], kind_of_document=s['kind'])
        out.write(json.dumps(d, ensure_ascii=False) + '\n')
        for p in d['page_detail']:
            b, appealed = page_basis(s['doc_id'], p['page'], p['class'], appeals)
            row = dict(doc_id=s['doc_id'], sha256=s['sha256'], page=p['page'], basis=b,
                       page_class=p['class'], detector=DETECTOR_VERSION)
            if appealed:
                row['appeal'] = 'measurement/basis_appeals.csv'
            basis.write(json.dumps(row) + '\n')
        print(s['doc_id'], s['kind'], d['kind'], d['text_share'], d['classes'], script, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == '--sources':
        run_sources()
    else:
        script = sys.argv[sys.argv.index('--script') + 1] if '--script' in sys.argv else None
        d = detect(os.path.abspath(sys.argv[1]), script)
        d.pop('page_detail')
        print(json.dumps(d, ensure_ascii=False, indent=1))
