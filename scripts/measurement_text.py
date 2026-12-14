"""Text normalization and quote matching for the measurement record (Task 11, phase 1).

planning/measurement_record.md, section 3.1. Versioned: change NORMALIZATION_VERSION with any
change to the rules, since the frozen version is checked (section 4.5).

Rules, in order:
1. Unicode NFKC.
2. Line-end hyphens: a hyphen (ASCII or U+2010/U+00AD) followed by a line break, between two
   letters, becomes a marker (U+00AD). The marker matches either a hyphen or nothing in a
   quote, so a word split across lines ("nation-/ality") and a real hyphenated word split at
   its hyphen ("face-/to-face") both match their quotes. No dictionary is used.
3. Whitespace collapsed to one space; leading and trailing space removed.

Quotes are normalized the same way (with no line ends, rule 2 does nothing to them).
"""
import re
import unicodedata

NORMALIZATION_VERSION = '1.0.0'
MARK = '­'
_LINE_HYPHEN = re.compile(r'(?<=\w)[-‐­][ \t]*\r?\n\s*(?=\w)')


def normalize(text):
    text = unicodedata.normalize('NFKC', text)
    # NFKC leaves U+00AD alone; turn line-end hyphens into the marker, drop other soft hyphens.
    text = _LINE_HYPHEN.sub(MARK, text)
    text = re.sub(r'­(?!\w)', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def _pattern(quote):
    q = normalize(quote).replace(MARK, '')
    parts = []
    for ch in q:
        if ch == '-':
            parts.append('(?:-|' + MARK + ')')
        elif ch == ' ':
            parts.append(' ')
        else:
            parts.append(re.escape(ch))
    # A marker may sit between any two characters of the quote.
    return re.compile((MARK + '?').join(parts))


def find(quote, page_text):
    """All (start, end) spans in the normalized page text where the quote matches."""
    page = normalize(page_text)
    return [(m.start(), m.end()) for m in _pattern(quote).finditer(page)]


def match_at(quote, page_text, anchor=None, slack=0):
    """Check a quote against a page: returns (ok, spans, reason).

    ok only if the quote occurs exactly once; with an anchor (a character offset in the
    normalized page), that occurrence must start within `slack` characters of it.
    """
    spans = find(quote, page_text)
    if not spans:
        return False, spans, 'not found'
    if len(spans) > 1:
        return False, spans, f'not unique ({len(spans)} matches)'
    if anchor is not None and abs(spans[0][0] - anchor) > slack:
        return False, spans, f'found at {spans[0][0]}, anchor {anchor}'
    return True, spans, 'ok'


def edit_distance(a, b):
    """Levenshtein distance between two normalized strings (markers dropped)."""
    a = normalize(a).replace(MARK, '')
    b = normalize(b).replace(MARK, '')
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def relative_distance(a, b):
    """Edit distance over the longer length, 0 for two empty strings."""
    n = max(len(normalize(a)), len(normalize(b)))
    return edit_distance(a, b) / n if n else 0.0


SCRIPT_RANGES = {
    'Latin': [(0x0041, 0x024F)],
    'Cyrillic': [(0x0400, 0x052F)],
    'Greek': [(0x0370, 0x03FF)],
    'Armenian': [(0x0530, 0x058F)],
    'Georgian': [(0x10A0, 0x10FF), (0x1C90, 0x1CBF)],
    'Arabic': [(0x0600, 0x06FF), (0x0750, 0x077F)],
    'Devanagari': [(0x0900, 0x097F)],
    'Bengali': [(0x0980, 0x09FF)],
    'Gurmukhi': [(0x0A00, 0x0A7F)],
    'Gujarati': [(0x0A80, 0x0AFF)],
    'Telugu': [(0x0C00, 0x0C7F)],
    'Kannada': [(0x0C80, 0x0CFF)],
    'Malayalam': [(0x0D00, 0x0D7F)],
    'Hangul': [(0xAC00, 0xD7AF), (0x1100, 0x11FF), (0x3130, 0x318F)],
    'Han': [(0x4E00, 0x9FFF), (0x3400, 0x4DBF)],
    'Japanese': [(0x3040, 0x30FF), (0x4E00, 0x9FFF)],
}


def script_of(ch):
    cp = ord(ch)
    for name, ranges in SCRIPT_RANGES.items():
        if any(lo <= cp <= hi for lo, hi in ranges):
            return name
    return None


def is_latin_text(text):
    """True if every letter in the text is Latin script (used by the routing rule)."""
    letters = [c for c in normalize(text) if c.isalpha()]
    return all(script_of(c) == 'Latin' for c in letters)
