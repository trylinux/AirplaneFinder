import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b26/'; R='/home/claude/airplanefinder/data/'; D='batch26'
ids=[m for m in json.load(open('/home/claude/v/b26_ids.json')) if os.path.exists(f'/home/claude/v/b26/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM={122,4627,4637,189,315,4902,6076,240,669,1039,775,330,696,238,677,528,648,402,774,841}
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
def al(m,i,add=(),drop=()):
    out=[x for x in (DB[m][i].get('aliases') or []) if x not in drop]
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
ALLOW={1033:"museonavaldelanacion.wordpress.com",285:"commemorativeairforce.org",4473:"kau.ac.kr",4531:"tku.edu.tw",6312:"portsanantonio.us"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 26) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC={11618,8693,8695,32434,32436,7661,7662,7663,31069,10329}  # photo-read, stored-copy, deleted, or meta text
NOMISS={6076,4627,285,242}
FORCEDESC=set()
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
# Tamkang University 4531 (aero.tku.edu.tw display page)
p(4531,31070,{"variant":"U206F","tail_number":"B-11101"},"The department's display page: Cessna U206F B-11101, donated by Taiwan Airlines in Dec 1988.",need='any')
p(4531,31068,{"tail_number":"0214"},"The department's display page: ROCAF F-100A 0214, transferred in Mar 1988.",need='any')
p(4531,31067,{"tail_number":"5845"},"The department's display page: PL-1 Chieh Shou 5845, donated by the Air Force in 1989.",need='any')
# Stockton Field Aviation Museum 96
p(96,3082,{"aircraft_name":"Hell's Belle"},"The museum's page: A-26C 'Hell's Belle', its newest aircraft.",need='any')
# Fremont County War Memorial Park 316
MP[316]={"expect":{"city":"Canon City"},"set":{"city":"Penrose"},"why":"The county gives the park's address as 60298 US Highway 50, Penrose, CO 81240, at Fremont County Airport."}
# Singapore Discovery Centre 527
W(527,"https://www.defencecollectivesg.com/singapore-discovery-centre/","sdc.com.sg now redirects to the centre's page on the Defence Collective Singapore site, which runs it.")
# Tuskegee Airmen NHS 660
p(660,9727,{"aircraft_name":"Duchess Arlene"},"The NPS FAQ: the replica red-tail P-51 is painted as 'Duchess Arlene', flown by 1st Lt. Robert W. Williams.",need='any')
# CAF Jayhawk Wing 285
W(285,"https://commemorativeairforce.org/units/44","cafjayhawks.org now redirects to a placeholder that only links to Facebook; CAF HQ's unit page lists the wing's three aircraft.")
# Aviation Heritage Center of Wisconsin 717
p(717,10321,{"aircraft_name":"City of Clintonville"},"The museum's DC-3 page calls it the 1941 DC-3 'City of Clintonville'.",need='any')
# Fort McCoy 726 (Equipment Park guide)
p(726,10328,{"variant":"S"},"The garrison's Equipment Park guide lists it as an AH-1S Cobra.",need='any')
p(726,10329,{"variant":"H"},"The garrison's Equipment Park guide lists it as a UH-1H.",need='any')
# B-52 Victory Museum Hanoi 638
C_(638,9534,'wreckage',"The museum: wreckage from several B-52s shot down over Hanoi in December 1972, laid out in the bomber's full-size outline.")
# Freedom Park Omaha 351
W(351,"https://parks.omaha.gov/freedom-park/","parks.cityofomaha.org/freedom-park/ now redirects to the city's parks.omaha.gov page.")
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
DEL=[dl(31069,"Tamkang University: the aerospace department's display page says C-45 B-205 was scrapped as unrepairable and dismantled on 30 Jul 2015."),
 dl(7163,"National Vietnam War Museum: the Contemplation Garden page describes one mounted Huey (record 7161) and a separate set of Huey rotor blades with dedication plaques; this second UH-1 record turned the blade memorial into an aircraft."),
 dl(32435,"KPI State Polytechnic Museum: its outdoor-exhibits page shows one An-2 (record 32434); this second An-2 came from an OpenStreetMap way about 15 m from the same plinth.")]
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 26 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch26_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
# DBI
_a=EXA[9548][1]; di(9548,{"aliases":[x for x in (_a.get('aliases') or []) if 'Cobra' not in x]},"Cobra-family aliases belong to the AH-1, not this UH-1H.")
dropal(9549,{"T-37","T37","Tweet"},"T-37 / Tweet is the trainer the A-37 was derived from, not this A-37B.")
_a=EXA[31620][1]; di(31620,{"variant":None,"aliases":list(dict.fromkeys((_a.get('aliases') or [])+['Coke']))},"'Coke' is the An-24's NATO reporting name, not a variant.")
dropal(30535,{"Beluga","Super Transporter","SuperTransporter"},"Beluga/Super Transporter is the A300-600ST; this is passenger A300-600R HL7240.")
dropal(3084,{"Shooting Star","ShootingStar","T-33","T-Bird","Seastar"},"T-33/Shooting Star/Seastar aliases belong to Lockheed jets, not this PV-1.")
dropal(7343,{"Strike Eagle","StrikeEagle","Ra'am"},"Strike Eagle and Ra'am are the F-15E/F-15I, not this USAF F-15A.")
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch26_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch26_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b26/list.txt','w').write(' '.join(LIST))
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
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b26")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 26 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch26_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
