"""Inventory of the documents the WVS posts for each survey in the frame (Task 11, phase 2).

planning/measurement_record.md, section 6. Listing pages only: no document is opened.

    python scripts/inventory_wvs.py fetch   # headless Chrome, one listing every ~5 s
    python scripts/inventory_wvs.py build   # parse the saved listings, write measurement/work/

Listings are saved in data/wvs_listings/ (gitignored); the inventory goes to measurement/work/
(gitignored until the WVS pilot passes, section 4.1). Languages come only from document titles;
where no title states one, the country's main language is used as a proxy (language_basis).
"""
import csv, glob, hashlib, html, json, os, re, subprocess, sys, time, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, 'data', 'wvs_listings')
WORK = os.path.join(ROOT, 'measurement', 'work')
BASE = 'https://www.worldvaluessurvey.org/'

def match():
    W = os.path.join(LIST, 'waves')
    alias={'United Kingdom':['Great Britain','United Kingdom - Great Britain','United Kingdom'],'United States':['United States','USA'],
     'South Korea':['South Korea','SouthKorea'],'South Africa':['South Africa','SouthAfrica','South-Africa'],'Russia':['Russia','Russian Federation'],
     'Ukraine':['Ukraine','Ukranie'],'Brazil':['Brazil','Brasil'],'Taiwan':['Taiwan','Taiwan ROC'],'Germany':['Germany','Germany East+West'],
     'Lithuania':['Lithuania','Lituania'],'Serbia':['Serbia','Serbia and Montenegro']}
    lst=[]
    for w in range(1,8):
        t=open(f'{W}/wave{w}.html',errors='replace').read()
        for i,n in re.findall(r'<tr id="(\d+)"[^>]*>\s*<td[^>]*>([^<]*)</td>',t)[1:]:
            m=re.match(r'(.*?)\s+(EVS/WVS\s+)?(\d{4})(?:/(\d{2,4}))?(\s+EVS)?$',n.strip())
            if m: lst.append(dict(wave=w,said=i,label=n,name=m.group(1).strip(),y1=int(m.group(3)),y2=int(m.group(3)[:2]+m.group(4)[-2:]) if m.group(4) else int(m.group(3))))
            else: lst.append(dict(wave=w,said=i,label=n,name=n.replace(' EVS','').strip(),y1=None,y2=None))
    fr=[x for x in csv.DictReader(open(os.path.join(ROOT, 'estimates', 'tables', 'surveys.csv'))) if x['program']=='WVS' and x['not_used_reason']!='not_asked']
    # Venezuela 2021 is outside the 55 countries; its documents serve the known-answer set only.
    fr.append(dict(iso3='VEN', country='Venezuela', survey='WVS:8622021', program='WVS', year='2021', used='0', not_used_reason='outside_frame'))
    out=[]
    for s in fr:
        names=alias.get(s['country'],[s['country']]); y=int(s['survey'][-4:])
        c=[l for l in lst if l['name'] in names and l['y1'] is not None and l['y1']-1<=y<=l['y2']+1]
        c.sort(key=lambda l:min(abs(y-l['y1']),abs(y-l['y2'])))
        out.append((s,c))
    return out

def parse():
    D = LIST
    tok=re.compile(r'class="?SMPApartado2"?>([^<]*)|class="?([a-z]*)_lnk"? onclick="javascript:(DocDownload[A-Za-z]*)\(\'(\d+)\'\)">([^<]*)|<div class="?SMPParrafo"?><b>([^<]*)</b>:\s*(.*?)</div>',re.S)
    out={}
    for f in sorted(glob.glob(D+'/w*_said*.html')):
        w,s=re.search(r'w(\d)_said(\d+)',f).groups()
        b=open(f,'rb').read(); t=b.decode('utf-8','replace')
        i=max(t.find('id="FICHA"'),t.find('id=FICHA')); body=t[i:t.find('function DocDownload')]
        m=re.search(r'class="?SMPApartado"?>\s*([^<]*?)\s*</div>',body)
        rec=dict(wave=int(w),said=s,title=html.unescape(m.group(1)).strip() if m else '',bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),notes={},docs=[])
        sec=None
        for g in tok.finditer(body):
            if g.group(1) is not None: sec=html.unescape(g.group(1)).strip()
            elif g.group(2): rec['docs'].append(dict(section=sec,filetype=g.group(2),fn=g.group(3),doc_id=g.group(4),title=re.sub(r'\s+',' ',html.unescape(g.group(5))).strip()))
            else: rec['notes'][g.group(6).strip()]=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',g.group(7)))).strip()
        out[f'{w}:{s}']=rec
    return out

def build():
    P = parse(); M = match(); OUT = WORK
    LT={'english':'English','spanish':'Spanish','french':'French','german':'German','italian':'Italian','dutch':'Dutch','portuguese':'Portuguese','czech':'Czech','slovak':'Slovak','serbian':'Serbian','romanian':'Romanian','turkish':'Turkish','korean':'Korean','japanese':'Japanese','mandarin':'Mandarin','chinese':'Chinese','russian':'Russian','ukrainian':'Ukrainian','ukranian':'Ukrainian','armenian':'Armenian','georgian':'Georgian','estonian':'Estonian','latvian':'Latvian','hindi':'Hindi','bengali':'Bengali','assamese':'Assamese','gujarati':'Gujarati','kannada':'Kannada','malyalam':'Malayalam','marathi':'Marathi','punjabi':'Punjabi','punjab':'Punjabi','telegu':'Telugu','telugu':'Telugu','afrikaans':'Afrikaans','sotho':'Sotho','tswana':'Tswana','xhosa':'Xhosa','zulu':'Zulu','hausa':'Hausa','igbo':'Igbo','yoruba':'Yoruba','filipino':'Filipino','bicol':'Bicol','cebuano':'Cebuano','hiligaynon':'Hiligaynon','iluko':'Ilocano','tausug':'Tausug','waray':'Waray','arabic':'Arabic'}
    SCRIPT={'Russian':'Cyrillic','Ukrainian':'Cyrillic','Belarusian':'Cyrillic','Bulgarian':'Cyrillic','Macedonian':'Cyrillic','Armenian':'Armenian','Georgian':'Georgian','Hindi':'Devanagari','Marathi':'Devanagari','Bengali':'Bengali','Assamese':'Bengali','Gujarati':'Gujarati','Kannada':'Kannada','Malayalam':'Malayalam','Punjabi':'Gurmukhi','Telugu':'Telugu','Japanese':'Japanese','Korean':'Hangul','Mandarin':'Han','Chinese':'Han','Arabic':'Arabic'}
    def script(l): return SCRIPT.get(l,'Latin')
    # country -> (main fieldwork language, proxy stratum as in measurement_record.md 3.3)
    C={'ALB':'Albanian','ARG':'Spanish','ARM':'Armenian','AUS':'English','BLR':'Russian','BIH':'Bosnian/Serbian/Croatian','BRA':'Portuguese','BGR':'Bulgarian','CAN':'English','CHL':'Spanish','CHN':'Mandarin','COL':'Spanish','CZE':'Czech','EST':'Estonian','FIN':'Finnish','FRA':'French','GEO':'Georgian','DEU':'German','HUN':'Hungarian','IND':'Hindi','ITA':'Italian','JPN':'Japanese','LVA':'Latvian','LTU':'Lithuanian','MEX':'Spanish','NLD':'Dutch','NZL':'English','NGA':'English','MKD':'Macedonian','NOR':'Norwegian','PER':'Spanish','PHL':'English','POL':'Polish','ROU':'Romanian','RUS':'Russian','SRB':'Serbian','SVK':'Slovak','SVN':'Slovenian','ZAF':'English','KOR':'Korean','ESP':'Spanish','SWE':'Swedish','CHE':'German','TWN':'Mandarin','TUR':'Turkish','UKR':'Ukrainian','GBR':'English','USA':'English','URY':'Spanish','VEN':'Spanish'}
    PROXY={}
    for i in 'AUS CAN GBR IRL NGA NZL PHL USA ZAF'.split(): PROXY[i]='Latin, English'
    for i in 'BGR BIH BLR MKD RUS SRB UKR'.split(): PROXY[i]='Cyrillic'
    for i in 'ARM CHN GEO IND JPN KOR TWN'.split(): PROXY[i]='Other scripts'
    KNOWN={'WVS:3561990','WVS:3561995','WVS:3562001','WVS:3562006','WVS:3562012','WVS:3562023','WVS:4101990','WVS:7521996','WVS:3481998','WVS:8622021'}
    def langs(t,country):
        t=re.sub(r'(Questionnaire)(?=[A-Z])',r'\1 ',t)
        out=[]
        for w in re.findall(r'[A-Za-z]+',t):
            k=w.lower()
            if k=='russia' and country!='Russia': k='russian'
            if k=='russian' and country=='Russia': continue   # "Questionnaire Russian 2005" names the country
            if k in LT and LT[k] not in out: out.append(LT[k])
        return out
    def kind(sec,t):
        tl=t.lower()
        if sec is None: return 'other'
        if 'Data' in sec: return 'data'
        if 'uestion' in sec:
            for k,v in [('back translation','back_translation'),('card','show_cards'),('cs codes','country_specific_codes'),('country specific codes','country_specific_codes'),('cover','cover_sheet'),('notes','notes'),('codebook','codebook')]:
                if k in tl: return v
            return 'national_questionnaire'
        if 'ethod' in sec:
            if 'card' in tl: return 'show_cards'
            return 'method'
        if 'Results' in sec: return 'results'
        return 'documentation'
    masters={w:[x for x in P[f'{w}:0']['docs'] if x['section'] and 'uestion' in x['section']] for w in range(1,8)}
    rows=[];docs=[]
    for s, cc in M:
        c=cc[0]; k=f"{c['wave']}:{c['said']}"; L=P[k]; iso=s['iso3']
        url=f"https://www.worldvaluessurvey.org/WVSDocumentationWV{c['wave']}.jsp"
        for x in L['docs']:
            kd=kind(x['section'],x['title'])
            if kd=='data': continue
            lg=langs(x['title'],s['country'])
            docs.append(dict(survey=s['survey'],country=s['country'],year=s['year'],wave=c['wave'],listing_said=c['said'],listing_label=c['label'],section=x['section'],kind=kd,title=x['title'],filetype=x['filetype'],languages_in_title=';'.join(lg),scan_or_digital='not stated',doc_id=x['doc_id'],link=x['fn'],listing_url=url,listing_query=f"AJDocumentationSmpl.jsp?CndWAVE={c['wave']}&SAID={c['said']}"))
        mine=[x for x in docs if x['survey']==s['survey']]
        nq=[x for x in mine if x['kind']=='national_questionnaire']
        meth=[x for x in mine if x['kind']=='method']
        qlang=[]; 
        for x in nq+[x for x in meth]:
            for l in x['languages_in_title'].split(';'):
                if l and l not in qlang and (x['kind']=='national_questionnaire'): qlang.append(l)
        status='national' if nq else ('master_only' if masters[c['wave']] else 'nothing')
        main=C[iso]
        if iso=='PHL' and 'Filipino' in [l for x in nq for l in x['languages_in_title'].split(';')]: main='Filipino'
        unl=sum(1 for x in nq if not x['languages_in_title'])
        if qlang:
            cand=qlang+([main] if unl else [])
            prim = main if main in cand else ([l for l in qlang if l!='English'] or qlang)[0]
            basis='title' if prim in qlang else 'title+proxy'
        else:
            prim=main; basis='proxy'
        sc=script(prim) if basis!='proxy' else {'Latin, English':'Latin','Cyrillic':'Cyrillic','Other scripts':script(main)}.get(PROXY.get(iso),'Latin')
        if basis=='proxy' and iso in('BIH','SRB'): sc='Cyrillic or Latin (proxy)'
        if basis!='proxy' and prim=='Serbian': sc='Cyrillic or Latin (not stated)'
        st= 'Latin, English' if (sc=='Latin' and prim=='English') else 'Latin, other languages' if sc=='Latin' else 'Cyrillic' if sc.startswith('Cyrillic') else 'Other scripts'
        if basis=='proxy': st=PROXY.get(iso,'Latin, other languages')
        rows.append(dict(survey=s['survey'],iso3=iso,country=s['country'],year=s['year'],used=s['used'],not_used_reason=s['not_used_reason'],known_answer=int(s['survey'] in KNOWN),
          wave=c['wave'],listing_label=c['label'],listing_said=c['said'],listing_sha256=L['sha256'],fieldwork_dates=L['notes'].get('Field-work dates',''),
          questionnaire_status=status,n_national_q=len(nq),n_method=len(meth),n_docs=len(mine),
          national_q_titles=' | '.join(x['title'] for x in nq),other_q_docs=' | '.join(f"{x['kind']}: {x['title']}" for x in mine if 'uestion' in (x['section'] or '') and x['kind']!='national_questionnaire'),
          method_titles=' | '.join(x['title'] for x in meth),languages_stated=';'.join(qlang),scripts_stated=';'.join(dict.fromkeys(script(l) for l in qlang)),
          primary_language=prim,language_basis=basis,primary_script=sc,stratum=st,proxy_stratum=PROXY.get(iso,'Latin, other languages'),
          flag_no_national_q=int(not nq),n_national_q_language_unstated=sum(1 for x in nq if not x['languages_in_title'])))
    os.makedirs(OUT,exist_ok=True)
    for name,R in [('inventory_wvs_surveys.csv',rows),('inventory_wvs_documents.csv',docs)]:
        w=csv.DictWriter(open(os.path.join(OUT,name),'w',newline=''),fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
    mw=[dict(wave=w,title=x['title'],doc_id=x['doc_id'],filetype=x['filetype'],listing_url=f"https://www.worldvaluessurvey.org/WVSDocumentationWV{w}.jsp",listing_sha256=P[f'{w}:0']['sha256']) for w in masters for x in masters[w]]
    w=csv.DictWriter(open(os.path.join(OUT,'inventory_wvs_masters.csv'),'w',newline=''),fieldnames=list(mw[0])); w.writeheader(); w.writerows(mw)
    print(len(rows),len(docs),len(mw))

def fetch():
    """Wave pages (country lists), then every survey listing and each wave's integrated listing."""
    os.makedirs(os.path.join(LIST, 'waves'), exist_ok=True)
    def chrome(url, out):
        prof = os.path.join(LIST, '.chrome')
        with open(out, 'wb') as fh:
            subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                            '--user-data-dir=' + prof, '--timeout=8000', '--dump-dom', url],
                           stdout=fh, stderr=subprocess.DEVNULL, timeout=60)
        time.sleep(4)
    for w in range(1, 8):
        chrome(f'{BASE}AJDocumentation.jsp?CndWAVE={w}&COUNTRY=', os.path.join(LIST, 'waves', f'wave{w}.html'))
    todo = [(w, '0') for w in range(1, 8)] + sorted({(c[0]['wave'], c[0]['said']) for _, c in match()})
    for w, s in todo:
        out = os.path.join(LIST, f'w{w}_said{s}.html')
        if os.path.exists(out) and os.path.getsize(out):
            continue
        try:
            chrome(f'{BASE}AJDocumentationSmpl.jsp?CndWAVE={w}&SAID={s}', out)
        except subprocess.TimeoutExpired:
            # Waves 6 and 7's integrated listings hung headless on 2026-12-14; they were fetched with curl.
            print('timed out:', w, s)

if __name__ == '__main__':
    {'fetch': fetch, 'build': build}[sys.argv[1]]()
