"""Archive WVS documents for the measurement record (Task 11, phase 1 tool).

planning/measurement_record.md, sections 1.3 and 4.1. Documentation only: this script refuses
any data file. It drives headless Chrome over the DevTools protocol: it opens the survey's own
listing (AJDocumentationSmpl.jsp), calls the page's own DocDownload(id), and saves what the
server sends. It stops at once, and exits non-zero, if the request goes to AJDownloadLicense.jsp
or the response is an HTML page instead of a file (a registration or conditions form). No form
is ever filled in.

    python scripts/fetch_wvs_docs.py calibration       # the calibration set's documents
    python scripts/fetch_wvs_docs.py ids 2310 2311      # given document ids (must be in the inventory)

Files go to data/questionnaires/wvs/ (gitignored). Each fetch appends a row to
measurement/work/sources.jsonl (gitignored until the pilot passes) with the URL, date, bytes,
sha256, how it was fetched and the terms entry it relies on.
"""
import csv
import datetime
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

import websocket

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'measurement', 'work')
DOCS = os.path.join(ROOT, 'data', 'questionnaires', 'wvs')
SOURCES = os.path.join(WORK, 'sources.jsonl')
BASE = 'https://www.worldvaluessurvey.org/'
TERMS = 'wvs-ajdownloadlicense; wvs-intconduse; wvs-documentation-listing (measurement/terms.yaml)'
# Documentation kinds of the inventory; 'data' is never among them.
ALLOWED_KINDS = {'national_questionnaire', 'method', 'master', 'show_cards', 'back_translation',
                 'country_specific_codes', 'notes', 'cover_sheet', 'codebook', 'results', 'documentation'}
PAUSE = 6          # seconds between documents
TIMEOUT = 90       # seconds to wait for one download


class FormHit(Exception):
    """The site answered with a form instead of a file: stop everything."""


def inventory():
    """doc_id -> row, for documents (never data) in the phase 2 inventory."""
    docs = {}
    for d in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_documents.csv'))):
        docs.setdefault(d['doc_id'], dict(d, surveys=[]))['surveys'].append(d['survey'])
    for m in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_masters.csv'))):
        docs.setdefault(m['doc_id'], dict(m, kind='master', section='Questionnaire', link='DocDownload',
                                          listing_said='0', surveys=[]))
    return docs


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Chrome:
    def __init__(self, download_dir):
        self.profile = tempfile.mkdtemp(prefix='wvsfetch-')
        self.port = free_port()
        self.proc = subprocess.Popen(
            ['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--no-first-run',
             f'--user-data-dir={self.profile}', f'--remote-debugging-port={self.port}', 'about:blank'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            try:
                info = json.load(urllib.request.urlopen(f'http://127.0.0.1:{self.port}/json/version'))
                break
            except OSError:
                time.sleep(0.5)
        self.version = info['Browser']
        self.ws = websocket.create_connection(info['webSocketDebuggerUrl'], timeout=5)
        self.n = 0
        self.events = []
        self.send('Browser.setDownloadBehavior', behavior='allowAndName', downloadPath=download_dir,
                  eventsEnabled=True)
        target = self.send('Target.createTarget', url='about:blank')['targetId']
        self.session = self.send('Target.attachToTarget', targetId=target, flatten=True)['sessionId']
        self.send('Page.enable', session=True)
        self.send('Network.enable', session=True)

    def send(self, method, session=False, **params):
        self.n += 1
        msg = {'id': self.n, 'method': method, 'params': params}
        if session:
            msg['sessionId'] = self.session
        self.ws.send(json.dumps(msg))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.n:
                if 'error' in r:
                    raise RuntimeError(f'{method}: {r["error"]}')
                return r.get('result', {})
            self.events.append(r)

    def wait(self, pred, timeout):
        end = time.time() + timeout
        while time.time() < end:
            for e in self.events:
                if pred(e):
                    return e
            try:
                self.events.append(json.loads(self.ws.recv()))
            except websocket.WebSocketTimeoutException:
                pass
        return None

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.proc.wait(timeout=20)
            shutil.rmtree(self.profile, ignore_errors=True)


def fetch_one(chrome, doc, tmpdir):
    wave, said = doc['wave'], doc['listing_said']
    listing = f'{BASE}AJDocumentationSmpl.jsp?CndWAVE={wave}&SAID={said}'
    chrome.events.clear()
    chrome.send('Page.navigate', session=True, url=listing)
    # The load event can hang on the page's third-party scripts; the DOM is enough.
    if not chrome.wait(lambda e: e.get('method') == 'Page.domContentEventFired', 60):
        raise RuntimeError(f'listing did not load: {listing}')
    # The listing must still offer this id through DocDownload, never DocDownloadLicense.
    html = chrome.send('Runtime.evaluate', session=True, expression='document.documentElement.outerHTML')['result']['value']
    if f"DocDownload('{doc['doc_id']}')" not in html:
        if f"DocDownloadLicense('{doc['doc_id']}')" in html:
            raise FormHit(f"listing now links {doc['doc_id']} through DocDownloadLicense")
        raise RuntimeError(f"document {doc['doc_id']} is no longer on {listing}")
    chrome.events.clear()
    chrome.send('Runtime.evaluate', session=True, expression=f"DocDownload('{doc['doc_id']}')")
    done = chrome.wait(lambda e: e.get('method') == 'Browser.downloadProgress' and e['params']['state'] in ('completed', 'canceled')
                       or (e.get('method') == 'Page.frameNavigated' and e['params']['frame'].get('parentId') is None)
                       or (e.get('method') == 'Network.responseReceived' and 'AJDownload' in e['params']['response']['url']
                           and 'html' in e['params']['response'].get('mimeType', '')), TIMEOUT)
    reqs = [e['params']['request']['url'] for e in chrome.events if e.get('method') == 'Network.requestWillBeSent']
    if any('AJDownloadLicense' in u for u in reqs):
        raise FormHit(f'request went to AJDownloadLicense.jsp: {reqs}')
    if done is None:
        raise RuntimeError(f"no download within {TIMEOUT}s for {doc['doc_id']}; requests {reqs}")
    if done['method'] != 'Browser.downloadProgress':
        # Something other than a download came back. Record what, without touching the page.
        chrome.wait(lambda e: e.get('method') == 'Network.loadingFinished', 15)
        resp = [e['params'] for e in chrome.events if e.get('method') == 'Network.responseReceived'
                and 'AJDownload' in e['params']['response']['url']]
        info = dict(doc_id=doc['doc_id'], event=done['method'], requests=reqs,
                    at=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
        if resp:
            r = resp[-1]['response']
            info.update(status=r.get('status'), mime=r.get('mimeType'), url=r.get('url'),
                        headers={k: v for k, v in r.get('headers', {}).items() if k.lower() in ('content-type', 'content-disposition', 'content-length', 'location')})
            try:
                chrome.ws.settimeout(15)
                body = chrome.send('Network.getResponseBody', session=True, requestId=resp[-1]['requestId'])
                stop_dir = os.path.join(WORK, 'fetch_stops')
                os.makedirs(stop_dir, exist_ok=True)
                path = os.path.join(stop_dir, f"{doc['doc_id']}.body")
                data = body.get('body', '')
                with open(path, 'wb') as fh:
                    fh.write(__import__('base64').b64decode(data) if body.get('base64Encoded') else data.encode('utf-8'))
                info['saved_body'] = os.path.relpath(path, ROOT)
            except Exception as ex:  # noqa: BLE001
                info['body_error'] = repr(ex)
        with open(os.path.join(WORK, 'fetch_stops.jsonl'), 'a') as fh:
            fh.write(json.dumps(info) + '\n')
        raise FormHit(f'not a download: {info}')
    if done['params']['state'] != 'completed':
        raise RuntimeError(f"download canceled for {doc['doc_id']}")
    begin = next(e for e in chrome.events if e.get('method') == 'Browser.downloadWillBegin')
    guid, name = begin['params']['guid'], begin['params']['suggestedFilename']
    post = [e['params'] for e in chrome.events if e.get('method') == 'Network.requestWillBeSent'
            and 'AJDownload' in e['params']['request']['url']]
    return os.path.join(tmpdir, guid), name, begin['params']['url'], post[0]['request']['url'] if post else begin['params']['url']


def main(ids):
    os.makedirs(DOCS, exist_ok=True)
    inv = inventory()
    done = {json.loads(l)['doc_id'] for l in open(SOURCES)} if os.path.exists(SOURCES) else set()
    todo = []
    for i in ids:
        d = inv.get(i)
        if d is None:
            sys.exit(f'{i}: not in the inventory; refusing')
        if d['kind'] not in ALLOWED_KINDS or 'Data' in (d.get('section') or '') or d.get('link') != 'DocDownload':
            sys.exit(f"{i}: {d['kind']} in {d.get('section')}: documentation only; refusing")
        if i not in done:
            todo.append(d)
    tmpdir = tempfile.mkdtemp(prefix='wvsdl-')
    chrome = Chrome(tmpdir)
    try:
        for n, d in enumerate(todo):
            path, name, url, post_url = fetch_one(chrome, d, tmpdir)
            data = open(path, 'rb').read()
            if data[:5].lower().startswith((b'<!doc', b'<html')) or b'registration form' in data[:5000]:
                raise FormHit(f"{d['doc_id']}: the saved file is an HTML page")
            dest = os.path.join(DOCS, name)
            shutil.move(path, dest)
            row = dict(doc_id=d['doc_id'], surveys=d['surveys'], kind=d['kind'], wave=int(d['wave']), title=d['title'],
                       languages_in_title=d.get('languages_in_title', ''), file=os.path.relpath(dest, ROOT),
                       listing_url=f"{BASE}AJDocumentationSmpl.jsp?CndWAVE={d['wave']}&SAID={d['listing_said']}",
                       download_url=post_url, method=f"POST via the listing's DocDownload('{d['doc_id']}')",
                       fetched_at=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                       how_fetched=f'headless {chrome.version}, DevTools protocol', bytes=len(data),
                       sha256=hashlib.sha256(data).hexdigest(), terms=TERMS)
            with open(SOURCES, 'a') as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + '\n')
            print(f"{n + 1}/{len(todo)} {d['doc_id']} {name} {len(data)} bytes", flush=True)
            time.sleep(PAUSE)
    except FormHit as e:
        print('STOP: form or licence page instead of a document:', e, flush=True)
        sys.exit(3)
    finally:
        chrome.close()
        shutil.rmtree(tmpdir, ignore_errors=True)


def calibration_ids():
    sample = list(csv.DictReader(open(os.path.join(ROOT, 'measurement', 'calibration_sample.csv'))))
    surveys = {r['survey'] for r in sample}
    waves = {r['wave'] for r in sample}
    ids = [d['doc_id'] for d in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_documents.csv')))
           if d['survey'] in surveys and d['kind'] in ('national_questionnaire', 'method')]
    # Masters of the sampled waves. The wave 6 Silatech MENA module (Arabic and English .doc)
    # is a regional add-on, not the master any sampled survey used, so it is left out.
    ids += [m['doc_id'] for m in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_masters.csv')))
            if m['wave'] in waves and 'MenaModule' not in m['title']]
    return list(dict.fromkeys(ids))


def known_answer_ids():
    """Every documentation item the inventory lists for the WVS known-answer set (section 3.4),
    which the checker receives in full, plus the masters of their waves."""
    rows = list(csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_surveys.csv'))))
    surveys = {r['survey'] for r in rows if r['known_answer'] == '1'}
    waves = {r['wave'] for r in rows if r['known_answer'] == '1'}
    ids = [d['doc_id'] for d in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_documents.csv')))
           if d['survey'] in surveys and d['kind'] in ALLOWED_KINDS]
    ids += [m['doc_id'] for m in csv.DictReader(open(os.path.join(WORK, 'inventory_wvs_masters.csv')))
            if m['wave'] in waves and 'MenaModule' not in m['title']]
    return list(dict.fromkeys(ids))


if __name__ == '__main__':
    if sys.argv[1] == 'calibration':
        main(calibration_ids())
    elif sys.argv[1] == 'known':
        main(known_answer_ids())
    elif sys.argv[1] == 'ids':
        main(sys.argv[2:])
