"""Checks of the measurement record against the data (Task 11, phase 1 tools).

planning/measurement_record.md, sections 3.1 and 3.2. Two checks, both from aggregates read
through pdt.load; no respondent-level data is written anywhere.

1. The scale: a record's scale_points against the distinct F118 codes observed in the survey.
2. The date gate: a document's cover year, wave and documented fieldwork dates against S020,
   the wave (S002) and S022-S023.

    python scripts/data_checks.py aggregate   # write measurement/work/survey_aggregates.csv
    python scripts/data_checks.py listings    # test the gate on the listings' own fieldwork dates
    python scripts/data_checks.py inputs      # write measurement/work/survey_inputs.csv

survey_inputs.csv is what the coordinator gives both reads, the same for each: per survey, the
wave, S020, S022, S023 and the interview languages. No F118 codes: the scale check is the
script's, not the reads'. pdt-wvs has no interview-language variable (planning/issues.md, 9), so
that column is empty and marked so until it does.

survey_aggregates.csv holds, per survey (S025): the wave, S020, the earliest S022 and latest
S023, and the count of respondents at each valid F118 code. Counts only.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'measurement', 'work')
AGG = os.path.join(WORK, 'survey_aggregates.csv')
PDT_WVS = os.path.expanduser('~/pdt-wvs')
CHECKS_VERSION = '1.0.0'

# Gate tolerances (versioned with CHECKS_VERSION).
COVER_YEARS_BEFORE = 2   # a questionnaire may be dated up to two years before fieldwork starts
DATE_SLACK_MONTHS = 1    # documented and data fieldwork windows may miss each other by a month
MIN_NEIGHBOUR = 10       # scale check: mean count of the nearest used codes that makes a gap suspicious


def aggregate():
    from pdt import load
    r = load(PDT_WVS, ['F118', 'S020', 'S022', 'S023', 'S025'])
    d = r.data
    wave_col = 'S002VS'
    rows = []
    for s025, g in d.groupby('S025'):
        codes = g['F118'].dropna()
        codes = codes[codes.astype(float) >= 1].astype(int)
        counts = codes.value_counts().sort_index()
        rows.append(dict(S025=int(s025), survey=f'WVS:{int(s025)}', wave=int(g[wave_col].mode().iloc[0]),
                         S020=int(g['S020'].mode().iloc[0]),
                         S022=int(g['S022'].dropna().min()) if g['S022'].notna().any() else '',
                         S023=int(g['S023'].dropna().max()) if g['S023'].notna().any() else '',
                         n_valid=int(counts.sum()), n_distinct=len(counts),
                         codes=';'.join(f'{k}:{v}' for k, v in counts.items())))
    os.makedirs(WORK, exist_ok=True)
    with open(AGG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'surveys written to', os.path.relpath(AGG, ROOT))


def aggregates():
    return {r['survey']: r for r in csv.DictReader(open(AGG))}


def check_scale(agg, scale_points):
    """Compare a record's number of points with the codes observed. Returns (result, reason)."""
    if not agg['codes']:
        return 'no_data', 'no valid F118 codes in the survey'
    codes = [int(c.split(':')[0]) for c in agg['codes'].split(';')]
    k = int(scale_points)
    if max(codes) > k or min(codes) < 1:
        return 'disagree', f'codes {min(codes)}-{max(codes)} outside 1-{k}'
    counts = {int(c.split(':')[0]): int(c.split(':')[1]) for c in agg['codes'].split(';')}
    unused = sorted(set(range(1, k + 1)) - set(codes))
    # An unused code says something only if the codes around it are well used: a skewed survey
    # can leave a thin tail empty (China 1990, Georgia 2009) on a true 10-point scale, while
    # India 2006 (1, 4, 6, 8, 10) leaves gaps between full codes.
    suspicious = []
    for c in unused:
        below = [counts[x] for x in range(c - 1, 0, -1) if x in counts][:1]
        above = [counts[x] for x in range(c + 1, k + 1) if x in counts][:1]
        nb = below + above
        if nb and sum(nb) / len(nb) >= MIN_NEIGHBOUR:
            suspicious.append(c)
    if suspicious:
        return 'disagree', f'{len(codes)} distinct codes for {k} points; unused between well-used codes: {suspicious}'
    if unused:
        return 'agree', f'{len(codes)} distinct codes for {k} points; unused only in thin tails: {unused}'
    return 'agree', f'{len(codes)} distinct codes for {k} points'


def _months(yyyymm):
    yyyymm = int(yyyymm)
    return (yyyymm // 100) * 12 + (yyyymm % 100) - 1


def _years(cover_year):
    """A cover year or a printed range [first, last], as (first, last)."""
    if isinstance(cover_year, (list, tuple)):
        return int(cover_year[0]), int(cover_year[1])
    return int(cover_year), int(cover_year)


def gate(agg, wave=None, cover_year=None, start=None, end=None, wave_ranges=()):
    """The data part of the right-document gate. start and end are YYYYMM ints (documented
    fieldwork); any argument may be None. cover_year is a year or a printed range [first, last];
    a range overlapping the allowed years passes. wave_ranges are the ranges printed on the covers
    of the wave's posted masters: a cover range equal to one of them is the wave's label, not a
    cover year, and passes with a flag (field_definitions.md, section 4).
    Returns (passed, reasons); a flag is a reason that starts with "flag:" and doesn't fail."""
    reasons, flags = [], []
    if wave is not None and int(wave) != int(agg['wave']):
        reasons.append(f"wave {wave}, data wave {agg['wave']}")
    if cover_year is not None and isinstance(cover_year, (list, tuple)) and \
            [int(x) for x in cover_year] in [[int(x) for x in r] for r in wave_ranges]:
        flags.append(f'flag: cover range {cover_year[0]}-{cover_year[1]} is the wave label')
        cover_year = None
    if agg['S022'] == '' or agg['S023'] == '':
        if cover_year is not None:
            a, b = _years(cover_year)
            if b < int(agg['S020']) - COVER_YEARS_BEFORE or a > int(agg['S020']):
                reasons.append(f"cover year {cover_year}, S020 {agg['S020']} (no S022/S023)")
        return not reasons, reasons + flags
    s022, s023 = _months(agg['S022']), _months(agg['S023'])
    if cover_year is not None:
        lo, hi = int(agg['S022']) // 100 - COVER_YEARS_BEFORE, int(agg['S023']) // 100
        a, b = _years(cover_year)
        if b < lo or a > hi:
            reasons.append(f'cover year {cover_year} outside {lo}-{hi}')
    if start is not None and end is not None:
        a, b = _months(start), _months(end)
        if b < s022 - DATE_SLACK_MONTHS or a > s023 + DATE_SLACK_MONTHS:
            reasons.append(f"documented fieldwork {start}-{end} misses S022-S023 {agg['S022']}-{agg['S023']}")
    return not reasons, reasons + flags


def parse_listing_dates(text):
    """'01-03-1981 to 31-05-1981' -> (198103, 198105)."""
    m = re.findall(r'(\d{1,2})-(\d{1,2})-(\d{4})', text or '')
    if len(m) < 2:
        return None, None
    (d1, m1, y1), (d2, m2, y2) = m[0], m[-1]
    return int(y1) * 100 + int(m1), int(y2) * 100 + int(m2)


def listings():
    """Tool test: the gate on the inventory's own listing dates, for the 186 surveys."""
    agg = aggregates()
    n = 0
    fails = []
    for r in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_surveys.csv'))):
        a = agg.get(r['survey'])
        if a is None:
            fails.append((r['survey'], 'not in the data'))
            continue
        start, end = parse_listing_dates(r['fieldwork_dates'])
        ok, why = gate(a, wave=r['wave'], start=start, end=end)
        n += 1
        if not ok:
            fails.append((f"{r['country']} {r['year']}", '; '.join(why)))
    print(f'{n} surveys gated on the listings\' dates and wave; {len(fails)} fail')
    for f in fails:
        print('  ', *f)


def inputs():
    rows = [dict(survey=a['survey'], S025=a['S025'], wave=a['wave'], S020=a['S020'], S022=a['S022'], S023=a['S023'],
                 interview_languages='', interview_languages_source='not in pdt-wvs (planning/issues.md, 9)')
            for a in aggregates().values()]
    out = os.path.join(WORK, 'survey_inputs.csv')
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'surveys written to', os.path.relpath(out, ROOT))


if __name__ == '__main__':
    {'aggregate': aggregate, 'listings': listings, 'inputs': inputs}[sys.argv[1]]()
