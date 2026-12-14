"""Compare independent reads of a survey and route what stays open (Task 11, phase 1 tool).

planning/measurement_record.md, section 3.2. A read is a JSON object (one line of
measurement/work/reads.jsonl):

    {"read_id": "...", "survey": "WVS:81998", "role": "extractor|checker|tie-break", "model": "...",
     "prompt_id": "...",
     "fields": {
       "wording": {"status": "found|not_found|cannot_read",
                   "document": {"doc_id": "2310", "sha256": "..."},
                   "quotes": [{"role": "item", "doc_id": "2310", "page": 12, "start": 1040, "end": 1102,
                               "item_number": "V197", "kind": "text_layer|transcribed", "text": "..."}],
                   "derived": {"wording_class": "..."}},
       "scale": {...same shape, "derived": {"scale_points": 10, "scale_labels_match_master": true}},
       "mode":  {...same shape, "derived": {"mode_class": "face_to_face_paper"}}}}

A field's value is its document, quotes and derived values. English readings may be present but
are never compared.

Agreement on a field (all must hold):
- the same status;
- the same document (doc_id; sha256 too where both give it);
- quotes, matched by role: text-layer quotes on the same document and page, with the same item
  number where both give one, overlapping [start, end) spans (offsets in the normalized page
  text of measurement_text.py) and the same text on the overlap; transcribed quotes both
  containing their item number where they give one, and within TOLERANCE relative edit
  distance;
- equal derived values.

With two reads that agree, the field is agent-checked. If they disagree, a tie-break read is
needed. With three reads, two that agree settle it. What is still open is routed by a fixed rule:
- a three-way split (three distinct values of the disputed component) is unassessed;
- a read that reports it can't read the script or scan makes the field unassessed;
- otherwise, if every disputed component is a document's identity, an item number, a numeral,
  or Latin-script text (quotes, or a derived class resting on Latin-script quotes), the field
  goes to Allen's list; else it is unassessed.

    python scripts/compare_reads.py READS.jsonl [OUT.jsonl]
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measurement_text import is_latin_text, normalize, relative_distance  # noqa: E402

COMPARE_VERSION = '1.0.0'
TOLERANCE = 0.05   # provisional; set on the known-answer set before the freeze (section 3.4)
KEY_FIELDS = ('wording', 'scale', 'mode')


def _doc(f):
    d = f.get('document') or {}
    return d.get('doc_id'), d.get('sha256')


def same_document(a, b):
    (ida, sha_a), (idb, sha_b) = _doc(a), _doc(b)
    if ida != idb:
        return False
    return not (sha_a and sha_b and sha_a != sha_b)


def quote_agrees(qa, qb):
    if qa.get('kind') != qb.get('kind'):
        return False
    if qa.get('item_number') and qb.get('item_number') and normalize(qa['item_number']) != normalize(qb['item_number']):
        return False
    if qa['kind'] == 'text_layer':
        if not (qa.get('doc_id') == qb.get('doc_id') and qa.get('page') == qb.get('page')
                and qa['start'] < qb['end'] and qb['start'] < qa['end']):
            return False
        # The spans overlap; the text each read gives for the overlap must be the same, so an
        # altered quote at the right anchor (a near-synonym) is still a disagreement.
        ta, tb = normalize(qa.get('text', '')), normalize(qb.get('text', ''))
        if len(ta) != qa['end'] - qa['start'] or len(tb) != qb['end'] - qb['start']:
            return False
        lo, hi = max(qa['start'], qb['start']), min(qa['end'], qb['end'])
        return ta[lo - qa['start']:hi - qa['start']] == tb[lo - qb['start']:hi - qb['start']]
    # transcribed
    for q in (qa, qb):
        if q.get('role') == 'item' and q.get('item_number') and normalize(q['item_number']) not in normalize(q['text']):
            return False
    return qa.get('doc_id') == qb.get('doc_id') and qa.get('page') == qb.get('page') and \
        relative_distance(qa['text'], qb['text']) <= TOLERANCE


def components(a, b):
    """The components on which two reads of one field disagree (empty list: they agree)."""
    out = []
    if a.get('status') != b.get('status'):
        out.append('status')
        return out
    if a.get('status') != 'found':
        return out
    if not same_document(a, b):
        out.append('document')
    qa = {q.get('role', 'item'): q for q in a.get('quotes', [])}
    qb = {q.get('role', 'item'): q for q in b.get('quotes', [])}
    for role in sorted(set(qa) | set(qb)):
        if role not in qa or role not in qb:
            out.append(f'quote:{role}')
        elif qa[role].get('item_number') and qb[role].get('item_number') and \
                normalize(qa[role]['item_number']) != normalize(qb[role]['item_number']):
            out.append('item_number')
        elif not quote_agrees(qa[role], qb[role]):
            out.append(f'quote:{role}')
    da, db = a.get('derived', {}), b.get('derived', {})
    for k in sorted(set(da) | set(db)):
        if da.get(k) != db.get(k):
            out.append(f'derived:{k}')
    return out


def _value(f, comp):
    if comp == 'status':
        return f.get('status')
    if comp == 'document':
        return _doc(f)[0]
    if comp == 'item_number':
        return tuple(sorted(normalize(q.get('item_number') or '') for q in f.get('quotes', [])))
    if comp.startswith('quote:'):
        q = next((q for q in f.get('quotes', []) if q.get('role', 'item') == comp[6:]), None)
        return None if q is None else (q.get('doc_id'), q.get('page'), normalize(q.get('text', '')))
    if comp.startswith('derived:'):
        v = f.get('derived', {}).get(comp[8:])
        return json.dumps(v, sort_keys=True)
    return None


def _routable(comp, fields):
    """Can a person settle this component from the page (the fixed rule)?"""
    if comp in ('document', 'item_number', 'status'):
        return comp != 'status' or all(f.get('status') in ('found', 'not_found') for f in fields)
    texts = [q.get('text', '') for f in fields for q in f.get('quotes', [])]
    latin = all(is_latin_text(t) for t in texts) if texts else False
    if comp.startswith('quote:'):
        return latin
    if comp.startswith('derived:'):
        values = [f.get('derived', {}).get(comp[8:]) for f in fields]
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values if v is not None):
            return True          # a numeral, such as scale_points
        return latin             # a class resting on Latin-script quotes
    return False


def compare_field(reads, field):
    fs = [(r['read_id'], r['fields'].get(field, {'status': 'not_given'})) for r in reads]
    if any(f.get('status') == 'cannot_read' for _, f in fs[:2]):
        return dict(field=field, result='unassessed', reason='a reader reported it could not read the script or scan')
    pairs = {(i, j): components(fs[i][1], fs[j][1]) for i, j in itertools.combinations(range(len(fs)), 2)}
    agreeing = [(i, j) for (i, j), c in pairs.items() if not c]
    if agreeing:
        i, j = agreeing[0]
        return dict(field=field, result='agent-checked', reads=[fs[i][0], fs[j][0]])
    if len(fs) < 3:
        return dict(field=field, result='needs_tiebreak', disputed=pairs[(0, 1)])
    disputed = sorted(set(itertools.chain.from_iterable(pairs.values())))
    fields = [f for _, f in fs if f.get('status') != 'cannot_read']
    for comp in disputed:
        if len({json.dumps(_value(f, comp), default=str) for f in fields}) >= 3:
            return dict(field=field, result='unassessed', reason=f'three-way split on {comp}', disputed=disputed)
    if all(_routable(c, fields) for c in disputed):
        return dict(field=field, result='allen', disputed=disputed)
    return dict(field=field, result='unassessed', reason='disputed value not settleable from the page by the rule',
                disputed=disputed)


def compare(reads):
    """reads: the reads of one survey, extractor first, checker second, tie-break third."""
    order = {'extractor': 0, 'checker': 1, 'tie-break': 2}
    reads = sorted(reads, key=lambda r: order.get(r.get('role'), 9))
    out = [dict(survey=reads[0]['survey'], compare_version=COMPARE_VERSION, tolerance=TOLERANCE,
                **compare_field(reads, f)) for f in KEY_FIELDS]
    return out


if __name__ == '__main__':
    by = {}
    for line in open(sys.argv[1]):
        r = json.loads(line)
        by.setdefault(r['survey'], []).append(r)
    out = open(sys.argv[2], 'w') if len(sys.argv) > 2 else sys.stdout
    for s in sorted(by):
        for row in compare(by[s]):
            out.write(json.dumps(row, ensure_ascii=False) + '\n')
