import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b24/'; R='/home/claude/airplanefinder/data/'; D='batch24'
ids=[m for m in json.load(open('/home/claude/v/b24_ids.json')) if os.path.exists(f'/home/claude/v/b24/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM={4039,70,3623,4268,3664,3758,329,3754,245,406,568,1054,4211,3914,401,1695,1759,395,556,661,3855,3862,1956,620,1292}
# Statuses not taken automatically: old/archived pages, or partial access.
NOSTATUS={359}
EXCLST=set()
# Serials read off museum photos rather than text: never auto-filled.
PHOTO=set()  # photo-read, secondary-sourced (airhistory/AAMALAT), or c/n-style serials curated by hand
DB={m:{a['id']:a for a in json.load(open(V+f'db_{m}.json'))['aircraft']} for m in ids}
MUS={m:json.load(open(V+f'db_{m}.json'))['museum'] for m in ids}
F={m:json.load(open(V+f'facts_{m}.json')) for m in ids}
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower().encode('ascii','ignore').decode()).strip('_')[:40] or 'museum'
OUT={m:f"{m}_{slug(MUS[m]['name'])}" for m in ids if m not in SKIPM}
EX=json.load(open('/home/claude/v/exhibits_dec10g.json'))['results']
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
ALLOW={69:"commemorativeairforce.org",358:"commemorativeairforce.org",73:"army.mil",125:"mil.idaho.gov"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 24) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC={13880,13881,3802,3803}  # PEC handover unconfirmed; AG1 records would describe Texas units while linked to El Cajon
NOMISS=set()
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
# Overloon 3962
p(3962,29792,{"tail_number":"FR193","aliases":al(3962,29792,["L"])},"The museum: RAF Mitchell FR193, code L, of 320 (Dutch) Squadron.",need='any')
p(3962,29795,{"tail_number":"NN775"},"The museum: Lancaster NN775.",need='any')
C_(3962,29795,'wreckage',"The museum shows about 2,000 wreck pieces of NN775 laid out in its Lancaster Pavilion, not an airframe.")
R_(3962,29793,"The museum calls its Horsa a replica built with original hardware.")
# Air Group One CAF 69
W(69,None,"ag1caf.org now serves unrelated French marketing pages; the unit is not in the CAF HQ unit directory and no other official site was found.")
# Fort Irwin 73
W(73,"https://home.army.mil/irwin/my-fort/general-robert-w-cone-ntc-11th-acr-heritage-center","The museum reopened in August 2021 as the General Robert W. Cone NTC & 11th ACR Heritage Center; this is its current Army page.")
# CAF Missouri Wing 358
p(358,8318,{"variant":"E","tail_number":"N36681","aliases":al(358,8318,["L3E","L-3E"],drop=("L3S",))},"The wing's page and CAF HQ: Aeronca L-3E N36681 (built 1941 as a Model 65TAC Defender), not an L-3S.",need='any')
p(358,8317,{"tail_number":"N5264V","aliases":al(358,8317,["53353"])},"CAF HQ: TBM-3E N5264V; the wing's page gives BuNo 53353.",need='any')
p(358,8319,{"tail_number":"N1631M"},"CAF HQ lists the Missouri Wing PT-17 as N1631M.",need='any')
# Airline History Museum 359
p(359,8307,{"construction_number":"3294"},"The museum: DC-3 NC1945, msn 3294.",need='any')
p(359,8308,{"construction_number":"14142"},"The museum: Martin 404 N145S, msn 14142.",need='any')
# Tachiarai 4452
R_(4452,29576,"The museum: a full-scale model built for the film Godzilla Minus One, on display since July 2022.")
# Korolev Zhytomyr 5106
p(5106,32426,{"variant":"R-5V"},"The museum calls its rocket an R-5V, the geophysical vertical-launch version (8A62 stays as an alias).",need='any')
R_(5106,32429,"The museum calls it a life-size mockup of Gagarin's Vostok descent module.")
# Hangar 42 Blackpool 1922
R_(1922,15001,"The museum's display-team page calls 'Lucy' a Mark IX replica.")
p(1922,15003,{"variant":"E","is_replica":True,"aliases":al(1922,15003,["Bf 109E"],drop=("Avia S-199","Buchon","Buchón","Mezek","Gustav"))},"The museum calls it a full-scale Bf 109E replica (used in SAS Rogue Heroes); the S-199/Buchón/Gustav aliases belong to later G-model derivatives.",need='any')
# RAFO Air Force Technical College 1761
W(1761,"https://www.mod.gov.om/Home/RAFO","The stored college URL now redirects to the ministry's 404 page; the live RAFO page on mod.gov.om is the operator's current page and covers the college.")
# ETA Toledo 1293 (school's own Revista Álabes, eta.fau.mil.uy)
p(1293,13253,{"tail_number":"FAU 201","aliases":al(1293,13253,["201"],drop=("T-33 ETA",))},"Álabes 2018 cover caption: 'Lockheed T-33 \"T-Bird\" FAU 201 en la puerta de nuestra Escuela'.",need='any')
p(1293,13251,{"aliases":al(1293,13251,["XV721"])},"Álabes 2016: Wessex FAU 080 is ex-RAF XV721.",need='any')
p(1293,13252,{"tail_number":"FAU 079","aliases":al(1293,13252,["079","XT676"],drop=("078","WA536"))},"Álabes 2012, 2016 and 2018 name the school's two Wessex as FAU 080 and FAU 079 (ex-XT676), the latter a teaching airframe behind the hangar; FAU 078 (ex-XT668) is never placed at the school, and WA536 was its c/n.",need='any')
FORCEDESC={29574}  # museum contradicts DB origin (Taroa 1983, not Saipan 1979): replace even though shorter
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
DEL=[dl(7631,"American Military Heritage Museum, Enid: the museum's own page says 'The MIG exhibit has been relocated to another museum' and a War on Terrorism exhibit now stands in its place. Destination not given, so no relink target.")]
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 24 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch24_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
for _i in (11177,8960,27247):
    _a=EXA[_i][1]
    di(_i,{"aliases":[x for x in (_a.get('aliases') or []) if 'Cobra' not in x]},"Cobra-family aliases belong to the AH-1, not this UH-1H.")
def swap(i,drop,add,why):
    a=EXA[i][1]; out=[x for x in (a.get('aliases') or []) if x not in drop]
    [out.append(x) for x in add if x not in out]; di(i,{"aliases":out},why)
swap(27249,{'Minuteman III','LGM30G','MinutemanIII','Minuteman II','MinutemanII'},['Minuteman IA','Minuteman I','LGM30A'],"This is the LGM-30A Minuteman IA; the Minuteman II/III aliases belong to later variants (they had been swapped with record 27250).")
swap(27250,{'Minuteman IA','LGM30A','Minuteman II','MinutemanII'},['LGM30G'],"This is the LGM-30G Minuteman III; the Minuteman IA aliases belong to record 27249 and Minuteman II is the LGM-30F.")
dropal(15004,{"HM14","Flying Flea"},"HM14 / Flying Flea is the Mignet HM.14, not this MS.406.")
di(12095,{"construction_number":"7683107V"},"Own description gives c/n 7683107V; the field was blank.")
di(13912,{"construction_number":"3H-1604"},"Own description and aliases give c/n 3H-1604; the field was blank.")
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch24_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch24_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b24/list.txt','w').write(' '.join(LIST))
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
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b24")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 24 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch24_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
