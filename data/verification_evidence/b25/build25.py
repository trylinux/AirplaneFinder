import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b25/'; R='/home/claude/airplanefinder/data/'; D='batch25'
ids=[m for m in json.load(open('/home/claude/v/b25_ids.json')) if os.path.exists(f'/home/claude/v/b25/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM={2838,2704,2350,2968,3395,3122,2930,2272,2940,2404,3615,3411,3619,2410,3747,2721,2159,3452,3485,3853,4036,3282}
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
ALLOW={2889:"bundaberg.qld.gov.au",2719:"yukoncollections.ca",2936:"b24australia.org.au"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 25) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC={22756,22757,28166,28168,28261,28263,17653,25222,22013,23065}  # photo-read or secondary-sourced detail; Puss Moth original-vs-reconstruction unresolved
NOMISS={2966,3851,3347}
FORCEDESC={18382,18384}  # museum identity differs from the DB text
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
# Southward 2966
p(2966,22753,{"construction_number":"DHA503","aliases":al(2966,22753,["NZ1417"])},"The museum: DH.82A Tiger Moth ZK-AOX, c/n DHA503, ex-RNZAF NZ1417, built by de Havilland Australia in 1941.",need='any')
p(2966,22754,{"aliases":al(2966,22754,["WA444"],drop=("Sea Vampire","SeaVampire"))},"The museum: Vampire FB.5 NZ5770, ex-RAF WA444. Sea Vampire is a different naval variant.",need='any')
# Canadian War Museum 2814
R_(2814,20694,"The museum's Billy Bishop article calls its Nieuport 17 a replica.")
# B-24 Liberator Memorial 2936
p(2936,21735,{"aliases":al(2936,21735,["B-24R","B24R"],drop=("Privateer","Liberator Express"))},"The museum: built as a B-24M and redesignated B-24R after being fitted with search radar. Privateer and Liberator Express are other types.",need='any')
# Norsk Teknisk Museum 3044
C_(3044,23305,'fuselage',"The museum shows the whole Caravelle fuselage, which visitors walk through; only the wings and tail were removed.")
# Arlanda Flygsamlingar 2977
p(2977,22823,{"construction_number":"7962","aliases":al(2977,22823,["127947","WT949"])},"The museum: Skyraider SE-EBB, maker's c/n 7962, ex-Royal Navy WT949; 127947 is its US Navy BuNo, not the c/n.",need='any')
p(2977,22825,{"construction_number":"1978","aliases":al(2977,22825,["SE-BHF","Kl 35 D"])},"The museum: Klemm Kl 35 D (Sk 15A 5049) SE-BHF, c/n 1978.",need='any')
p(2977,22824,{"aliases":al(2977,22824,["F4-71","SE-BYA"])},"The museum gives the Tp 2's F 4 code as F4-71 (civil SE-BYA).",need='any')
# Yukon Transportation Museum 2719
p(2719,21536,{"construction_number":"PH-1"},"The museum's collections portal (journey log book, accession 2006.3.2) gives the Miniplane's manufacturer serial as PH-1.",need='any')
# Traditionsgemeinschaft JaBoG 43 Oldenburg 2176
C_(2176,18044,'cockpit',"The museum presents Alpha Jet 40+29 as a front-cockpit section restored by its members; the complete Alpha Jet outside is 40+44.")
# Musée des Arts et Métiers 2325
p(2325,18382,{"model":"R.U1","variant":None,"aliases":al(2325,18382,["Breguet R.U1"],drop=("Breguet Richet","Gyroplane"))},"The museum: a 1911 Breguet biplane labelled 'R.U1 n°40' (80 hp Salmson), flown by Brégi from Casablanca to Fez and donated in 1912; it is not the Breguet-Richet Gyroplane rotorcraft.",need='any')
p(2325,18384,{"model":"REP 1"},"The museum calls it the REP 1 of 1906, Esnault-Pelterie's first aeroplane, not the later Type A.",need='any')
# Museum Bevrijdende Vleugels 3961
p(3961,29715,{"aircraft_name":"Darlin' Dorien"},"The museum's Dakota page names its C-53 \"Darlin' Dorien\".",need='any')
# HarckocsiPark Budaörs 3915
p(3915,28165,{"variant":"MF"},"The park's vehicle list has a MiG-21MF page (its two-seater is listed separately as a MiG-21UM).",need='any')
# Tairawhiti Aviation Museum 2969
p(2969,22759,{"tail_number":"NZ2505"},"The museum's history page names its Avenger as NZ2505.",need='any')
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
DEL=[dl(28167,"HarckocsiPark, Budaörs: the park's 32-item vehicle list has no L-39; the record was seeded only from an OpenStreetMap tag.")]
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 25 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch25_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
_a=EXA[25221][1]
di(25221,{"aliases":[x for x in (_a.get('aliases') or []) if 'Cobra' not in x and 'Twin Huey' not in x and 'TwinHuey' not in x]},"Cobra-family and Twin Huey aliases belong to other types, not this UH-1H.")
dropal(20959,{"Wright Flyer","WrightFlyer"},"This is the Kitty Hawk Flyer eVTOL; Wright Flyer is the 1903 aeroplane.")
dropal(19335,{"Turbo Beaver","TurboBeaver"},"Own description: a piston L-20B Beaver, not a Turbo Beaver.")
for _i,_w in ((22010,"Own description: a reconstruction of Hinkler's 1911-12 glider."),(22011,"Own description: a full-scale replica of G-EBOV (the original is in the Queensland Museum)."),(22012,"Own description: a full-scale replica of Hinkler's Ibis."),(26987,"Own description: a full-size P-51D replica."),(17732,"Own description: a full-scale Dr.I replica."),(17733,"Own description: an He 178 mock-up."),(29714,"Own description: a full-size Horsa replica.")):
    di(_i,{"is_replica":True},_w)
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch25_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch25_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b25/list.txt','w').write(' '.join(LIST))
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
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b25")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 25 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch25_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
