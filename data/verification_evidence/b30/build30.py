import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b30/'; R='/home/claude/airplanefinder/data/'; D='batch30'
ids=[m for m in json.load(open('/home/claude/v/b30_ids.json')) if os.path.exists(f'/home/claude/v/b30/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM={1672,2002,1684,2283}
# Statuses not taken automatically: old/archived pages, or partial access.
NOSTATUS=set()
EXCLST=set()
# Serials read off museum photos rather than text: never auto-filled.
PHOTO=set()  # photo-read, secondary-sourced (airhistory/AAMALAT), or c/n-style serials curated by hand
DB={m:{a['id']:a for a in json.load(open(V+f'db_{m}.json'))['aircraft']} for m in ids}
MUS={m:json.load(open(V+f'db_{m}.json'))['museum'] for m in ids}
F={m:json.load(open(V+f'facts_{m}.json')) for m in ids}
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower().encode('ascii','ignore').decode()).strip('_')[:40] or 'museum'
OUT={m:f"{m}_{slug(MUS[m]['name'])}" for m in ids if m not in SKIPM}
EX=json.load(open('/home/claude/v/exhibits_dec10h.json'))['results']
n=lambda t: re.sub(r'[^0-9A-Z]','',(t or '').upper())
TAILIDX=collections.defaultdict(list); MODEL={}; MUSOF=collections.defaultdict(set); EXA={}
for x in EX:
    a=x['aircraft']; TAILIDX[n(a['tail_number'])].append(a['id']); MODEL[a['id']]=n(a['model']); MUSOF[x['museum_id']].add(a['id']); EXA[a['id']]=(x['museum_id'],a)
P={m:[] for m in OUT}; X={m:[] for m in OUT}; MP={}; SKIPPED=[]
def ex(m,i): a=DB[m][i]; return [a['model'],a['tail_number']]
import sys as _s; _s.path.insert(0,'/home/claude/airplanefinder/scripts'); from alias_exclusions import excluded as _exc
def al(m,i,add=(),drop=()):
    _a=DB[m][i]
    out=[x for x in (_a.get('aliases') or []) if x not in drop and not _exc(_a.get('model'),_a.get('variant'),x)]
    for x in add:
        if x not in out: out.append(x)
    return out
def p(m,i,s,why,need='high'):
    c=F[m][str(i)].get('confidence')
    if need=='high' and c!='high': SKIPPED.append((m,i,'not high: '+why)); return
    a=DB[m][i]; s={k:v for k,v in s.items() if a.get(k)!=v}
    t=s.get('tail_number')
    if t and any(j!=i and MODEL.get(j)==n(s.get('model',a['model'])) for j in TAILIDX.get(n(t),[])): SKIPPED.append((m,i,'serial clash '+t)); return
    for x in P[m]:
        if x['id']==i: x['set'].update(s); x['why']+=' '+why; return
    if s: P[m].append({"id":i,"expect":ex(m,i),"set":s,"why":why})
def st(m,i,s,why):
    X[m]=[x for x in X[m] if x['aircraft_id']!=i]
    if DB[m][i]['display_status']!=s: X[m].append({"aircraft_id":i,"expect":ex(m,i),"set":{"display_status":s},"why":why})
S="per the museum's own page"
# ---- generic status pass (high confidence, museum page) ----
for m in OUT:
    if m in NOSTATUS: continue
    for i,v in F[m].items():
        s=v.get('status')
        if s in('on_display','in_storage','under_restoration') and v.get('confidence')=='high' and DB[m][int(i)]['display_status']!=s:
            X[m].append({"aircraft_id":int(i),"expect":ex(m,int(i)),"set":{"display_status":s},"why":f"Status per the museum's own page ({(v.get('url') or '')[:90]})."})
for m in OUT: X[m]=[x for x in X[m] if x['aircraft_id'] not in EXCLST]
# contamination check: every facts url should be on the museum's own (or designated) domain
import urllib.parse
ALLOW={1568:"hpsbegumpet.org.in",1750:"vismuseum.gov.in",1581:"iisc.ac.in",1185:"museocarabineros.cl",1587:"indusuni.ac.in"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 30) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC={13856,15383,16420,16421,13974,17856,17685,13986,18706,17735,17736}  # photo-read, secondary or stored copy
NOMISS={1655,2116,1742}
FORCEDESC=set()
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
# Museo Historico Carabineros 1185
p(1185,12799,{"variant":"C"},"The museum's collection catalogue (item VC4) lists the helicopter as a Hughes 269 C.",need='any')
# Hyderabad Public School Begumpet 1568
W(1568,"https://www.hpsbegumpet.org.in/","The listed hps.edu.in redirects to a different school (Hamdard Public School); the school's own site is hpsbegumpet.org.in, which reports the Jaguar handover.")
# Lashenden Air Warfare Museum 1993
st(1993,15234,'under_restoration',"The museum says its Veterans Operating Base volunteers are restoring the Fa 330 at their workshop near Maidstone.")
W(1993,"https://lashendenairwarfaremuseum.co.uk/","The www host fails the TLS handshake; the museum's own http address redirects to the bare domain, which serves the site.")
# University of Sheffield LVV 1916
p(1916,15999,{"variant":"T.1A"},"The LVV case study on its Hawk digital-twin demonstrator calls XX184 a Hawk T1A.",need='any')
# St George's RAF Chapel of Remembrance, Biggin Hill 2007
R_(2007,16270,"The chapel's Gate Guardian pages say both gate guardians are full-size replicas, installed in summer 2010; this one is marked as Hurricane P2921 GZ-L.")
R_(2007,16269,"The chapel's Gate Guardian pages say both gate guardians are full-size replicas, installed in summer 2010; this one is marked as Spitfire K9998 QJ-K.")
# Zeppelin Museum Friedrichshafen 2116
R_(2116,18131,"The museum describes its Hindenburg as a 33 m partial reconstruction (Teilrekonstruktion) of the passenger areas built from the original plans.")
# Historisch-Technisches Museum Peenemuende 2165
R_(2165,17392,"The museum's exhibitions page says the A4 (V2) is shown in the outdoor area as a replica (Nachbau).")
R_(2165,17391,"The museum's exhibitions page says the Fi 103 (V1) is shown in the outdoor area as a replica (Nachbau).")
# The Tank Museum 2065
C_(2065,16325,'section',"The museum's Hamilcar page says the exhibit is pieces of a Hamilcar recovered in 1990 from a farm at Christian Malford, where they had been used as a shed.")
# Le Surplus Portes-les-Valence 2345
p(2345,18924,{"construction_number":"307"},"The shop's Avions page gives construction number 307 for Mirage 5BR BR07.",need='any')
FORCEDESC|={18924}
# Lufthansa Group Hangar One 2245
p(2245,17614,{"aliases":al(2245,17614,["D-CDLH"])},"The Hangar One Ju 52 fact sheet gives D-CDLH as the current registration, with D-AQUI as the historical one.",need='any')
p(2245,17615,{"aliases":al(2245,17615,["D-ALAN"])},"Hangar One presents its Super Star as D-ALAN; the tail number stays N7316C.",need='any')
# Visvesvaraya Industrial and Technological Museum 1750
W(1750,"https://www.vismuseum.gov.in/","vitm.gov.in does not connect; the museum's current site is vismuseum.gov.in, which carries its pages and annual reports.")
# Rolls-Royce Deutschland Museum Oberursel 2244
p(2244,17760,{"construction_number":"8388"},"The museum's UH-1D sheet gives serial number 8388 for 72+68.",need='any')
p(2244,17761,{"aliases":al(2244,17761,["99+08"])},"The museum's G.91 sheet says 31+99 later flew as 99+08 with Condor Flugdienst until 1992.",need='any')
# Memorial Pegasus 2322
R_(2322,19022,"The museum describes its Horsa as a life-size replica, built for the 60th anniversary of D-Day and opened in June 2004.")
# ---- generic serial fills ----
done={(m,x['id']) for m in P for x in P[m]}
DELIDS=set()
BADFILL=set()
CLEAN=re.compile(r'^[A-Z]{0,3}[-\.+]?[A-Z0-9][A-Z0-9\-\.+/]{1,11}$')
for m in OUT:
    if True: continue  # no generic fills in batch 14
    for i,v in F[m].items():
        i=int(i); a=DB[m][i]; s=(v.get('serial') or '').strip()
        if (m,i) in done or i in DELIDS or (m,i) in BADFILL or re.fullmatch(r'(19|20)\d\d',s) or a.get('tail_number') or v.get('confidence')!='high' or not CLEAN.match(s): continue
        if any(j!=i and MODEL.get(j)==n(a['model']) for j in TAILIDX.get(n(s),[])): SKIPPED.append((m,i,'serial clash '+s)); continue
        P[m].append({"id":i,"expect":ex(m,i),"set":{"tail_number":s},"why":f"Identifier {S}; DB field was blank."})
# ---- write per-museum files ----
os.makedirs(R+D,exist_ok=True); LIST=[]; SUM=[]
for m,sl in OUT.items():
    spec={"museum_id":m,"aircraft_patches":P[m],"exhibit_patches":X[m],"relinks":[],"deletes":[]}
    if m in MP: spec["museum_patch"]=MP[m]
    json.dump(spec,open(R+f"{D}/{sl}_corrections_dec2026.json",'w'),indent=2,ensure_ascii=False)
    post={x['id']:x['set'] for x in P[m]}; recs=[]
    for i,v in F[m].items():
        i=int(i); a=DB[m][i]
        if not v.get('f') or v.get('confidence')=='low' or m in NOSTATUS and v.get('confidence')!='high': continue
        if i in NODESC: continue
        url=v.get('url') or ''
        if not url.startswith('http') or 'archive' in url: continue
        dsc=v['f'].strip(); cur=(a.get('description') or '').strip()
        if re.search(r'\b(the page|fact sheet|DB |not stated|unverified|the site|photo|museum page)\b',dsc,re.I) or (len(dsc)<=len(cur) and i not in FORCEDESC): continue
        s=post.get(i,{})
        recs.append({"id":i,"expect":[s.get('model',a['model']),s.get('tail_number',a['tail_number'])],"url":url,"description":dsc})
    json.dump({"_note":f"Descriptions for {MUS[m]['name']} (museum id {m}), Dec 2026, from the museum's own pages. Replaces shorter text only. Apply after the corrections file.",
               "museum_id":m,"source_slug":f"museum-{m}","source_date":"2026-12","records":sorted(recs,key=lambda r:r['id'])},open(R+f"{D}/{sl}_descriptions_dec2026.json",'w'),indent=2,ensure_ascii=False)
    LIST.append(f"{D}/{sl}"); SUM.append((m,MUS[m]['name'],len(P[m]),len(X[m]),len(recs),len(F[m])))
# ---- opt-in deletes ----
def al2(i,add): a=EXA[i][1]; out=list(a.get('aliases') or []); [out.append(x) for x in add if x not in out]; return out
def dl(i,why):
    mid,a=EXA[i]; return {"id":i,"expect":[a['model'],a['tail_number']],"museum_id":mid,"why":why}
DEL=[]
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 30 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch30_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
# DBI
di(19019,{"is_replica":True},"Own description: a full-size replica; no original Typhoon airframe.")
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch30_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch30_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b30/list.txt','w').write(' '.join(LIST))
for r in SUM: print(*r)
print('patches',sum(r[2] for r in SUM),'status',sum(r[3] for r in SUM),'desc',sum(r[4] for r in SUM))
print('skipped',len(SKIPPED)); [print('  ',s) for s in SKIPPED]

# ---- presence confidence for every link this batch checked ----
import importlib.util
_spec = importlib.util.spec_from_file_location("bp", "/home/claude/airplanefinder/scripts/build_presence_backfill.py")
bp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(bp)
_ev = {}
for m in ids:
    for k, fact in json.load(open(V + f"facts_{m}.json")).items():
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b30")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 30 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch30_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
