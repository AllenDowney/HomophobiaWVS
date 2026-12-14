"""Draw the WVS calibration set for the measurement record (Task 11).

planning/measurement_record.md, section 3.3, as approved by main on 2026-12-14: about 20 WVS
surveys from the 177-survey frame, outside the known-answer set, proportional to the four
script strata from the phase 2 inventory, drawn systematically within each stratum after
sorting by region, era and survey, from a committed seed.

    python scripts/draw_calibration.py frame   # write measurement/calibration_frame.csv
    python scripts/draw_calibration.py draw    # write measurement/calibration_sample.csv

`frame` needs the gitignored inventory (measurement/work/inventory_wvs_surveys.csv) and
estimates/tables/countries.csv. `draw` reads only the committed frame, so anyone can redraw.

Two surveys are left out of the frame before the draw: Chile 1996 and Georgia 1996, whose
listings file another country's method report (Croatia 1996, Estonia 1996). They are kept for
a separate right-document test rather than mixed into the planted-error trials, where a
mis-filed document would confound the plants.
"""
import csv
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, 'measurement', 'work', 'inventory_wvs_surveys.csv')
FRAME = os.path.join(ROOT, 'measurement', 'calibration_frame.csv')
SAMPLE = os.path.join(ROOT, 'measurement', 'calibration_sample.csv')

SEED = 20261214
N = 20
STRATA = ['Latin, English', 'Latin, other languages', 'Cyrillic', 'Other scripts']
MISFILED = {'WVS:1521996': 'Chile 1996: method report titled Croatia 1996',
            'WVS:2681996': 'Georgia 1996: method report titled Estonia 1996'}


def era(year):
    y = int(year)
    return '1981-1999' if y < 2000 else '2000-2009' if y < 2010 else '2010-2023'


def make_frame():
    region = {r['iso3']: r['region'] for r in csv.DictReader(open(os.path.join(ROOT, 'estimates', 'tables', 'countries.csv')))}
    rows = []
    for r in csv.DictReader(open(INV)):
        if r['known_answer'] == '1' or r['survey'] in MISFILED:
            continue
        rows.append(dict(survey=r['survey'], iso3=r['iso3'], country=r['country'], year=r['year'],
                         wave=r['wave'], region=region[r['iso3']], era=era(r['year']),
                         stratum=r['stratum'], stratum_basis=r['language_basis'],
                         questionnaire_status=r['questionnaire_status']))
    rows.sort(key=lambda r: (STRATA.index(r['stratum']), r['region'], r['era'], r['survey']))
    for i, r in enumerate(rows):
        r['order'] = i
    with open(FRAME, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'surveys in the frame')


def allocate(counts, n):
    """Largest-remainder proportional allocation."""
    total = sum(counts.values())
    quota = {s: n * c / total for s, c in counts.items()}
    alloc = {s: int(q) for s, q in quota.items()}
    for s in sorted(quota, key=lambda s: quota[s] - alloc[s], reverse=True)[:n - sum(alloc.values())]:
        alloc[s] += 1
    return alloc


def draw():
    frame = list(csv.DictReader(open(FRAME)))
    frame.sort(key=lambda r: int(r['order']))
    counts = {s: sum(r['stratum'] == s for r in frame) for s in STRATA}
    alloc = allocate(counts, N)
    rng = random.Random(SEED)
    out = []
    for s in STRATA:
        units = [r for r in frame if r['stratum'] == s]
        step = len(units) / alloc[s]
        start = rng.uniform(0, step)
        for i in range(alloc[s]):
            r = dict(units[int(start + i * step)])
            r.update(set='calibration', seed=SEED, stratum_size=len(units), stratum_n=alloc[s],
                     step=round(step, 4), start=round(start, 4))
            out.append(r)
    with open(SAMPLE, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(counts, alloc)
    for r in out:
        print(r['stratum'], '|', r['country'], r['year'], '| wave', r['wave'], '|', r['questionnaire_status'])


if __name__ == '__main__':
    {'frame': make_frame, 'draw': draw}[sys.argv[1]]()
