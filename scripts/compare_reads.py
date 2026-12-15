"""Compare independent reads of a survey and route what stays open (Task 11, phase 1 tool).

planning/measurement_record.md, section 3.2; measurement/field_definitions.md; the read format
is measurement/schema/read.schema.json.

Field keys. Per-version fields carry the national document's id (wording@<doc_id>,
scale@<doc_id>, gate@<doc_id>, ...); survey-level fields have none (mode, dates, ...). The set
of keys is itself compared: a key one read has and the other hasn't is a disagreement on that
key. Key fields for the bound are wording@*, scale@* and mode.

Agreement on a field key (all must hold):
- valid reads: each role at most once in the key; quote kinds as the page basis sets them;
  cannot_read and not_found carry what the definitions require;
  the rules across one read's keys hold (validate_read: ballots that don't ask the item,
  differences whose source field is missing, the item in no posted master);
- the same status; for not_found, the same reason;
- the same document (doc_id) where both give one;
- the same set of quote roles, and for each role:
  - text-layer quotes on the same document and page, overlapping by at least MIN_OVERLAP of the
    shorter span, with the same text on the overlap;
  - transcribed quotes on the same document and page with the same anchor, within
    max(MIN_CHARS, k[role] x length) edits;
- equal derived values. Values under "not_compared" (English renderings, mode shares) are not
  compared. Notes are never compared.
- scale_points and scale_codes (1.6): where the survey's F118 codes are known (--aggregates), they
  are settled by the data instead of by the second read. Equal values agree; differing values agree
  if exactly one read's values pass data_checks.check_scale; otherwise they disagree.

Routing (confirmed by the coordinator, 2026-12-14). Two agreeing reads make a field
agent-checked. If they disagree, a tie-break read is made; two of three agreeing settle it.
A field still open is routed by a fixed rule:
- a cannot_read from either of the first two reads: unassessed;
- a three-way split, meaning three different values on a disputed component: unassessed;
- otherwise, if every disputed component is a document's identity, an item number, a numeral,
  or Latin-script text (quotes, or a class resting on Latin-script quotes): Allen's list;
- otherwise unassessed.

    python scripts/compare_reads.py READS(.jsonl or measurement/work/reads/) [--basis PAGE_BASIS.jsonl] [--aggregates measurement/work/survey_aggregates.csv] [OUT.jsonl]
    python scripts/compare_reads.py distances READS.jsonl   # per-role distances, to set k
"""
import itertools
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measurement_text import edit_distance, is_latin_text, normalize  # noqa: E402

COMPARE_VERSION = '1.6.0'
MIN_OVERLAP = 0.80
MIN_CHARS = 2
# k per role: FROZEN 2026-12-14 on the known-answer set (10 surveys, extractor and checker reads).
# Transcribed pairs at the same document, page and anchor: 131. Excluded as not the same text: 8 pairs
# that differ in where the quote starts or ends (a row label or enclosing brackets kept by one read and
# not the other) and 4 pairs of one item transcribed in two different scripts. Of the 119 same-text
# pairs, 115 are identical; the other four differ by 4 of 171 characters (0.023, stem, Devanagari),
# 1 of 56 (0.018, national, a line-end hyphen), 2 of 163 (0.012, stem, Devanagari) and 1 of 126
# (0.008, stem, Gurmukhi). k = 0.03 covers the largest with a little room; dates and cover_year are
# numerals and stay at 0, so only the floor of MIN_CHARS edits applies. Roles not listed use DEFAULT_K.
# Changing these values after the freeze needs a new version of the field definitions.
K = {'stem': 0.03, 'item': 0.03, 'publisher_english': 0.03, 'scale': 0.03, 'scale_end': 0.03,
     'scale_precodes': 0.03, 'master_stem': 0.03, 'master_item': 0.03, 'master_scale': 0.03,
     'master_scale_end': 0.03, 'mode': 0.03, 'mode_conflicting': 0.03, 'dates': 0.0, 'languages': 0.03,
     'cover_year': 0.0, 'doc_country': 0.03, 'doc_language': 0.03, 'doc_kind': 0.03, 'card_label': 0.03,
     'dk': 0.03, 'national': 0.03, 'master': 0.03}
DEFAULT_K = 0.03
K_STATUS = 'frozen 2026-12-14'
K_DISTANCES = {'same_text_pairs': 119, 'identical': 115, 'excluded_boundary': 8, 'excluded_script': 4,
               'nonzero': [('stem', 4, 171), ('national', 1, 56), ('stem', 2, 163), ('stem', 1, 126)]}
NOT_FOUND_REASONS = {'no_national_document', 'absent_from_documents', 'not_asked_in_this_ballot'}
CANNOT_READ_REASONS = {'text_layer_garbled', 'quote_not_unique', 'scan_quality', 'font_unreadable'}
# position's sub-fields that are item numbers: compared and routed as anchors are (1.4).
NUMBER_FIELDS = ('item_number', 'battery', 'before', 'after')
# Each difference key derives from one field (field_definitions.md, section 6).
DIFF_SOURCE = {'wording': 'wording', 'scale': 'scale', 'labels': 'scale', 'card': 'show_card',
               'order': 'position', 'instructions': 'wording'}
PER_VERSION = ('scale', 'position', 'dk', 'show_card') + tuple(f'difference_{d}' for d in DIFF_SOURCE)
MASTER_CLASSES = ('item_class', 'stem_class', 'wording_class', 'scale_direction', 'scale_labels_match_master')
MAX_ILLEGIBLE = 0.20
REQUIRED_ROLE = {'show_card': 'card_label', 'dk': 'dk'}
FROM_POSTED = 'from posted documents'
KEY_PREFIXES = ('wording@', 'scale@')
KEY_FIELDS = ('mode',)


def is_key_field(key):
    return key in KEY_FIELDS or key.startswith(KEY_PREFIXES)


def norm_item(s):
    """Item number as printed, without punctuation or spaces; a letter prefix is kept."""
    return re.sub(r'[\W_]+', '', normalize(s or '')).upper()


MAIN_ROLE = {'mode': 'mode', 'item_mode': 'mode', 'dates': 'dates', 'language_versions': 'languages'}
GATE_ROLE = {'doc_country': 'doc_country', 'doc_year': 'cover_year', 'doc_language': 'doc_language', 'doc_kind': 'doc_kind'}


def base_role(role):
    """master_item@1317 -> master_item; languages_cont -> languages."""
    r = (role or '').split('@')[0]
    return r[:-5] if r.endswith('_cont') else r


def tolerance(role, a, b):
    n = max(len(normalize(a)), len(normalize(b)))
    return max(MIN_CHARS, K.get(base_role(role), DEFAULT_K) * n)


def illegible_share(text):
    """Share of a transcribed quote's characters written [?], each [?] counting as one."""
    n = text.count('[?]')
    total = len(text) - 2 * n
    return n / total if total else 0.0


def not_in_master(field):
    """Masters whose comparison value is not_in_master: {'*'} for a single value, else master ids."""
    out = set()
    for k in MASTER_CLASSES:
        v = field.get('derived', {}).get(k)
        if v == 'not_in_master':
            out.add('*')
        elif isinstance(v, list):
            out |= {e.get('master_doc_id') for e in v if isinstance(e, dict) and e.get('value') == 'not_in_master'}
    return out


def validate(field, basis=None, key=''):
    """Problems with one read of one field key (empty list: valid)."""
    out = []
    st = field.get('status')
    name = key.split('@')[0]
    if st == 'found':
        if not field.get('doc_id'):
            out.append('found without a doc_id')
        main = MAIN_ROLE.get(key)
        mq = [q for q in field.get('quotes', []) if q.get('role') == main] if main else []
        if mq and mq[0].get('doc_id') != field.get('doc_id'):
            out.append(f'doc_id is not the {main} quote\'s document')
        roles_found = {q.get('role') for q in field.get('quotes', [])}
        if name in REQUIRED_ROLE and REQUIRED_ROLE[name] not in roles_found:
            out.append(f'{name} found without its {REQUIRED_ROLE[name]} quote')
        if name.startswith('difference_') and not ('national' in roles_found and any(r.startswith('master@') for r in roles_found)):
            out.append('difference found without both its national and master quotes')
        if key == 'language_versions' and not field.get('quotes'):
            versions = field.get('derived', {}).get('versions') or []
            if field.get('note') != FROM_POSTED:
                out.append(f'language_versions without quotes needs the note "{FROM_POSTED}"')
            if not versions or field.get('doc_id') != min(versions, key=int):
                out.append('language_versions without quotes: doc_id is not the first of versions')
        nim = not_in_master(field)
        for r in roles_found:
            if r.startswith('master') and '@' in r and ('*' in nim or r.split('@')[1] in nim):
                out.append(f'{r}: a master quote for a master whose class is not_in_master')
        if '*' in nim and not field.get('docs_searched'):
            out.append('not_in_master without the masters searched')
        if '@' in key and not key.endswith('@none') and field.get('doc_id') != key.split('@')[1]:
            out.append('doc_id is not the key\'s document')
        if key.startswith('gate@'):
            d = field.get('derived', {})
            roles = {q.get('role') for q in field.get('quotes', [])}
            for sub, role in GATE_ROLE.items():
                if (d.get(sub) is not None) != (role in roles):
                    out.append(f'gate {sub}: value and quote must go together')
            if all(d.get(sub) is None for sub in GATE_ROLE):
                out.append('gate found with no sub-field stated')
    if st == 'not_found':
        allowed = NOT_FOUND_REASONS | CANNOT_READ_REASONS if name.startswith('difference_') else NOT_FOUND_REASONS
        if field.get('reason') not in allowed:
            out.append('not_found without a valid reason')
        if not field.get('docs_searched'):
            out.append('not_found without the documents searched')
    if st == 'cannot_read':
        if not (field.get('doc_id') and field.get('page') and field.get('reason')):
            out.append('cannot_read without doc_id, page and reason')
        elif field.get('reason') not in CANNOT_READ_REASONS:
            out.append('cannot_read reason not in the list')
    roles = [q.get('role') for q in field.get('quotes', [])]
    for r in set(roles):
        if roles.count(r) > 1:
            out.append(f'role {r} occurs {roles.count(r)} times')
    for q in field.get('quotes', []):
        if basis is not None:
            want = basis.get((q.get('doc_id'), q.get('page')))
            if want == 'text_layer' and q.get('kind') != 'text_layer':
                out.append(f"{q.get('role')}: transcribed on a text-layer page")
            if want == 'transcription' and q.get('kind') != 'transcribed':
                out.append(f"{q.get('role')}: text_layer on a page set for transcription")
        if q.get('kind') == 'transcribed' and illegible_share(q.get('text', '')) > MAX_ILLEGIBLE:
            out.append(f"{q.get('role')}: over 20% [?]; the field is cannot_read, reason scan quality")
        if q.get('kind') == 'text_layer' and len(normalize(q.get('text', ''))) != q.get('end', 0) - q.get('start', 0):
            out.append(f"{q.get('role')}: text length doesn't match its span")
    return out


def validate_read(read):
    """Rules across the keys of one read: {key: [problems]} (field_definitions.md, section 6)."""
    fields = read.get('fields', {})
    out = {}

    def need(key, reason, why):
        f = fields.get(key)
        if f is not None and not (f.get('status') == 'not_found' and f.get('reason') == reason):
            out.setdefault(key, []).append(why)

    docs = {k.split('@')[1] for k in fields if '@' in k and not k.endswith('@none')}
    for d in sorted(docs):
        w = fields.get(f'wording@{d}')
        if w and w.get('status') == 'not_found' and w.get('reason') == 'not_asked_in_this_ballot':
            for name in PER_VERSION:
                need(f'{name}@{d}', 'not_asked_in_this_ballot', 'the item is not asked in this ballot')
            continue
        for k in PER_VERSION:
            f = fields.get(f'{k}@{d}')
            if f and f.get('reason') == 'not_asked_in_this_ballot':
                out.setdefault(f'{k}@{d}', []).append('not_asked_in_this_ballot where wording is asked')
        if w and w.get('status') == 'found' and '*' in not_in_master(w):
            for diff in DIFF_SOURCE:
                need(f'difference_{diff}@{d}', 'absent_from_documents', 'the item is in no posted master')
            continue
        for diff, src in DIFF_SOURCE.items():
            s = fields.get(f'{src}@{d}')
            if s and s.get('status') in ('not_found', 'cannot_read'):
                need(f'difference_{diff}@{d}', s.get('reason'), f'{src} is {s.get("status")}')
    return out


# Which quotes carry their text as a value, and which roles are tied to the item (1.5).
TEXT_ROLES = ('item', 'master_item')
OVERLAP_ROLES = ('stem', 'master_stem')
ITEM_ROLES = ('item', 'scale', 'scale_precodes', 'card_label', 'national', 'master_item', 'master_scale', 'master')
EXTENT_ROLES = ('scale_end', 'master_scale_end', 'publisher_english')
MIN_STEM_OVERLAP = 0.5


def extent_only(role):
    """Roles that only carry extent: one read giving one and the other not isn't a disagreement."""
    return (role or '').split('@')[0].endswith('_cont') or base_role(role) in EXTENT_ROLES


def overlap_distance(a, b):
    """Edits within the best overlap of two texts, where either may start or end beyond the other.
    Returns (edits, overlap length in characters of the shorter text)."""
    a, b = normalize(a), normalize(b)
    if len(a) > len(b):
        a, b = b, a
    n, m = len(a), len(b)
    # D[i][j]: edits aligning a[s:i] with b[t:j] for the best free start (s or t is 0);
    # L[i][j]: how many characters of a that alignment covers.
    prev_d, prev_l = [0] * (m + 1), [0] * (m + 1)
    best = (n + m, 0)
    for i in range(1, n + 1):
        cur_d, cur_l = [0] * (m + 1), [0] * (m + 1)   # a may start late: a[:i] skipped for free
        for j in range(1, m + 1):
            sub = prev_d[j - 1] + (a[i - 1] != b[j - 1])
            dele = prev_d[j] + 1
            ins = cur_d[j - 1] + 1
            d = min(sub, dele, ins)
            cur_d[j] = d
            cur_l[j] = (prev_l[j - 1] + 1) if d == sub else (prev_l[j] + 1) if d == dele else cur_l[j - 1]
        prev_d, prev_l = cur_d, cur_l
        # a may end early only at its own end or where b ends: take the last column too
        if cur_l[m] and (cur_d[m], -cur_l[m]) < (best[0], -best[1]) and cur_l[m] >= MIN_STEM_OVERLAP * n:
            best = (cur_d[m], cur_l[m])
    for j in range(1, m + 1):   # a ends, b may go on
        if prev_l[j] >= MIN_STEM_OVERLAP * n and (prev_d[j], -prev_l[j]) < (best[0], -best[1]):
            best = (prev_d[j], prev_l[j])
    return best


def quote_agrees(qa, qb):
    """Two reads' quotes of one role: where they are, and for the item and the stem, their text."""
    role = base_role(qa.get('role'))
    if qa.get('kind') != qb.get('kind') or qa.get('doc_id') != qb.get('doc_id') or qa.get('page') != qb.get('page'):
        return False
    if qa.get('item_number') and qb.get('item_number') and norm_item(qa['item_number']) != norm_item(qb['item_number']):
        return False
    if qa['kind'] == 'text_layer':
        lo, hi = max(qa['start'], qb['start']), min(qa['end'], qb['end'])
        ta, tb = normalize(qa['text']), normalize(qb['text'])
        same_text = ta[lo - qa['start']:hi - qa['start']] == tb[lo - qb['start']:hi - qb['start']]
        if role in TEXT_ROLES:
            shorter = min(qa['end'] - qa['start'], qb['end'] - qb['start'])
            return hi > lo and (hi - lo) >= MIN_OVERLAP * shorter and same_text
        if role in OVERLAP_ROLES:
            return hi > lo and same_text
        if role in ITEM_ROLES:
            return hi > lo
        return True
    if norm_item(qa.get('anchor')) != norm_item(qb.get('anchor')):
        return False
    if role in TEXT_ROLES:
        return edit_distance(qa['text'], qb['text']) <= tolerance(qa.get('role'), qa['text'], qb['text'])
    if role in OVERLAP_ROLES:
        edits, length = overlap_distance(qa['text'], qb['text'])
        return length > 0 and edits <= max(MIN_CHARS, K.get(role, DEFAULT_K) * length)
    return True


def _derived(f, key):
    """Derived values as compared: position's item numbers without punctuation or spaces."""
    d = dict(f.get('derived', {}))
    if key.startswith('position@'):
        for k in NUMBER_FIELDS:
            if d.get(k) is not None:
                d[k] = norm_item(d[k])
    return d


def _canon(v):
    if isinstance(v, list) and v and isinstance(v[0], dict) and 'master_doc_id' in v[0]:
        v = sorted(v, key=lambda x: x['master_doc_id'])
    return json.dumps(v, sort_keys=True, ensure_ascii=False)


SCALE_VALUES = ('scale_points', 'scale_codes')


def scale_passes(f, agg):
    """A read's scale_points and scale_codes against the survey's observed F118 codes."""
    from data_checks import check_scale
    d = f.get('derived', {})
    if not isinstance(d.get('scale_points'), int):
        return False
    if check_scale(agg, d['scale_points'])[0] != 'agree':
        return False
    codes = d.get('scale_codes')
    if codes is None:
        return True
    seen = {int(c.split(':')[0]) for c in agg['codes'].split(';')} if agg.get('codes') else set()
    return seen <= set(codes)


def components(a, b, basis=None, key='', cross=False, agg=None):
    """Components on which two reads of one field key disagree (empty list: they agree).
    cross: either read breaks a rule across its keys (validate_read) on this key.
    agg: the survey's row of survey_aggregates.csv; with it, a scale key's points and codes are
    settled against the data (1.6)."""
    if a is None or b is None:
        return ['key_missing']
    out = []
    if cross or validate(a, basis, key) or validate(b, basis, key):
        out.append('invalid')
    if a.get('status') != b.get('status'):
        return out + ['status']
    if a['status'] == 'not_found':
        if a.get('reason') != b.get('reason'):
            out.append('not_found_reason')
        return out
    if a['status'] != 'found':
        return out
    if a.get('doc_id') and b.get('doc_id') and a['doc_id'] != b['doc_id']:
        out.append('document')
    qa = {q.get('role'): q for q in a.get('quotes', [])}
    qb = {q.get('role'): q for q in b.get('quotes', [])}
    for role in sorted(set(qa) | set(qb)):
        if role not in qa or role not in qb:
            if not extent_only(role):
                out.append(f'quote:{role}')
        elif qa[role].get('item_number') and qb[role].get('item_number') and \
                norm_item(qa[role]['item_number']) != norm_item(qb[role]['item_number']):
            out.append('item_number')
        elif not quote_agrees(qa[role], qb[role]):
            out.append(f'quote:{role}')
    if a.get('master_doc_id') != b.get('master_doc_id'):
        out.append('master_doc_id')
    da, db = _derived(a, key), _derived(b, key)
    settle = key.startswith('scale@') and agg is not None and agg.get('codes')
    if settle and any(_canon(da.get(k)) != _canon(db.get(k)) for k in SCALE_VALUES):
        if scale_passes(a, agg) != scale_passes(b, agg):
            for k in SCALE_VALUES:
                da.pop(k, None)
                db.pop(k, None)
    for k in sorted(set(da) | set(db)):
        if _canon(da.get(k)) != _canon(db.get(k)):
            out.append(f'derived:{k}')
    return out


def _value(f, comp, key=''):
    if f is None:
        return None
    if comp == 'status':
        return f.get('status')
    if comp == 'not_found_reason':
        return f.get('reason')
    if comp in ('document', 'master_doc_id'):
        return f.get('doc_id' if comp == 'document' else 'master_doc_id')
    if comp == 'item_number':
        return tuple(sorted(norm_item(q.get('item_number')) for q in f.get('quotes', [])))
    if comp.startswith('quote:'):
        q = next((q for q in f.get('quotes', []) if q.get('role') == comp[6:]), None)
        return None if q is None else (q.get('doc_id'), q.get('page'), normalize(q.get('text', '')))
    if comp.startswith('derived:'):
        return _canon(_derived(f, key).get(comp[8:]))
    return comp


def _routable(comp, fields):
    if comp in ('document', 'master_doc_id', 'item_number', 'not_found_reason', 'key_missing'):
        return True
    if comp.startswith('derived:') and comp[8:] in NUMBER_FIELDS:
        return True   # an item number, whatever the script of the quotes
    if comp == 'status':
        return all(f is not None and f.get('status') in ('found', 'not_found') for f in fields)
    if comp == 'invalid':
        return False
    texts = [q.get('text', '') for f in fields if f for q in f.get('quotes', [])]
    latin = bool(texts) and all(is_latin_text(t) for t in texts)
    if comp.startswith('quote:'):
        return latin
    if comp.startswith('derived:'):
        values = [f.get('derived', {}).get(comp[8:]) for f in fields if f]
        if all(isinstance(v, int) and not isinstance(v, bool) for v in values if v is not None):
            return True
        return latin
    return False


def compare_key(reads, key, basis=None, agg=None):
    fs = [(r['read_id'], r['fields'].get(key)) for r in reads]
    if any(f is not None and f.get('status') == 'cannot_read' for _, f in fs[:2]):
        f = next(f for _, f in fs[:2] if f is not None and f.get('status') == 'cannot_read')
        return dict(key=key, result='unassessed', reason=f"cannot_read: {f.get('reason')}",
                    cannot_read=dict(doc_id=f.get('doc_id'), page=f.get('page')))
    bad = [bool(validate_read(r).get(key)) for r in reads]
    pairs = {(i, j): components(fs[i][1], fs[j][1], basis, key, bad[i] or bad[j], agg)
             for i, j in itertools.combinations(range(len(fs)), 2)}
    agreeing = [(i, j) for (i, j), c in pairs.items() if not c]
    if agreeing:
        i, j = agreeing[0]
        return dict(key=key, result='agent-checked', reads=[fs[i][0], fs[j][0]])
    if len(fs) < 3:
        return dict(key=key, result='needs_tiebreak', disputed=pairs[(0, 1)])
    disputed = sorted(set(itertools.chain.from_iterable(pairs.values())))
    fields = [f for _, f in fs]
    for comp in disputed:
        if len({_value(f, comp, key) for f in fields}) >= 3:
            return dict(key=key, result='unassessed', reason=f'three-way split on {comp}', disputed=disputed)
    if all(_routable(c, fields) for c in disputed):
        return dict(key=key, result='allen', disputed=disputed)
    return dict(key=key, result='unassessed', reason='not settleable from the page by the rule', disputed=disputed)


def compare(reads, basis=None, aggs=None):
    """The reads of one survey: extractor, checker and, if made, the tie-break.
    aggs: {survey: row} from data_checks.aggregates(), to settle scale points and codes (1.6)."""
    order = {'extractor': 0, 'checker': 1, 'tie-break': 2}
    reads = sorted(reads, key=lambda r: order.get(r.get('role'), 9))
    keys = sorted(set().union(*(r['fields'].keys() for r in reads)))
    return [dict(survey=reads[0]['survey'], compare_version=COMPARE_VERSION, k_status=K_STATUS,
                 key_field=is_key_field(k), **compare_key(reads, k, basis, (aggs or {}).get(reads[0]['survey']))) for k in keys]


def load_basis(path):
    """measurement/work/page_basis.jsonl -> {(doc_id, page): 'text_layer' | 'transcription'}."""
    out = {}
    for line in open(path):
        r = json.loads(line)
        out[(r['doc_id'], r['page'])] = r['basis']
    return out


def distances(reads):
    """Per role, the edit distances between transcriptions of agreeing location (same document,
    page and anchor) across reads of one survey: the evidence for setting k."""
    by = {}
    for r in reads:
        by.setdefault(r['survey'], []).append(r)
    out = {}
    for rs in by.values():
        for a, b in itertools.combinations(rs, 2):
            for key in set(a['fields']) & set(b['fields']):
                qa = {q['role']: q for q in a['fields'][key].get('quotes', []) if q.get('kind') == 'transcribed'}
                qb = {q['role']: q for q in b['fields'][key].get('quotes', []) if q.get('kind') == 'transcribed'}
                for role in set(qa) & set(qb):
                    x, y = qa[role], qb[role]
                    if (x['doc_id'], x['page'], norm_item(x.get('anchor'))) == (y['doc_id'], y['page'], norm_item(y.get('anchor'))):
                        n = max(len(normalize(x['text'])), len(normalize(y['text'])), 1)
                        out.setdefault(role, []).append((edit_distance(x['text'], y['text']), n))
    return out


def cannot_read_rates(results, script_of_survey):
    """Share of key-field comparisons ending in cannot_read, by script stratum."""
    tally = {}
    for r in results:
        if not r['key_field']:
            continue
        s = script_of_survey.get(r['survey'], 'unknown')
        n, c = tally.get(s, (0, 0))
        tally[s] = (n + 1, c + int(r.get('reason', '').startswith('cannot_read')))
    return {s: dict(fields=n, cannot_read=c, rate=round(c / n, 4) if n else None) for s, (n, c) in tally.items()}


def load_reads(path):
    """Reads from a JSONL file, or from measurement/work/reads/<role>/<S025>.json under a directory."""
    if os.path.isdir(path):
        import glob
        return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(path, '*', '*.json')))]
    return [json.loads(l) for l in open(path)]


if __name__ == '__main__':
    if sys.argv[1] == 'distances':
        reads = load_reads(sys.argv[2])
        for role, ds in sorted(distances(reads).items()):
            print(role, len(ds), 'pairs; max relative', max(d / n for d, n in ds), '; max chars', max(d for d, _ in ds))
        sys.exit(0)
    args = sys.argv[1:]
    basis = None
    if '--basis' in args:
        i = args.index('--basis')
        basis = load_basis(args[i + 1])
        del args[i:i + 2]
    aggs = None
    if '--aggregates' in args:
        i = args.index('--aggregates')
        aggs = {r['survey']: r for r in __import__('csv').DictReader(open(args[i + 1]))}
        del args[i:i + 2]
    by = {}
    for r in load_reads(args[0]):
        by.setdefault(r['survey'], []).append(r)
    out = open(args[1], 'w') if len(args) > 1 else sys.stdout
    for s in sorted(by):
        for row in compare(by[s], basis, aggs):
            out.write(json.dumps(row, ensure_ascii=False) + '\n')
