import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b27/'; R='/home/claude/airplanefinder/data/'; D='batch27'
ids=[m for m in json.load(open('/home/claude/v/b27_ids.json')) if os.path.exists(f'/home/claude/v/b27/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM={1051,1236,1294,1814,1332,1400,1830,2137,2202,2087,2219,2314,2336,2379,2335,2227,1705,2745}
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
ALLOW={1852:"gnatdisplayteam.com",2965:"airforcemuseum.co.nz",3049:"kffkjeller.no",2129:"thf-berlin.de",2222:"munich-airport.de",2230:"bundeswehr.de",2912:"merredin.wa.gov.au",3074:"egholmmuseum.dk",770:"oregonaviation.org"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 27) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC={16973,17658,22821}  # aircraft gone, photo-read, secondary-only
NOMISS={6076,4627,285,242,2230}
FORCEDESC=set()
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
# Manx Aviation and Military Museum 1881
p(1881,15319,{"construction_number":"2020","completeness":"complete"},"The museum: its ATP is c/n 2020 (built 1989), painted with the Manx registration G-MAUD it never carried, refurbished inside and out and open to board.",need='any')
p(1881,15320,{"construction_number":"110-234"},"The museum: Bandeirante G-BGYT, c/n 110-234.",need='any')
# National Space Centre 1952
p(1952,16258,{"tail_number":"F16","aliases":al(1952,16258,["L2000-73"])},"The museum's collection page: Blue Streak #F16, the last one built (object L2000-73), on loan from National Museums Liverpool.",need='any')
p(1952,16260,{"variant":"7K-OK"},"The museum's collection page calls its Soyuz a 7K-OK (object 2000-54).",need='any')
# Hans-Grade-Museum Borkheide 2127
p(2127,17257,{"construction_number":"10 20 05 101"},"The museum's Il-18 page gives Werknummer 10 20 05 101 for DDR-STE.",need='any')
# Tempelhof 2129
R_(2129,16977,"The airport's own page calls the Fw 200 a 2000s reconstruction (on loan from the Deutsches Technikmuseum).")
# Munich Airport visitor park 2222
st(2222,16610,'under_restoration',"The airport's historic-aircraft page: the Super Constellation is under restoration with Lufthansa Technik in 2026 and closed to visitors.")
# Airborne Museum Sainte-Mère-Église 2317
p(2317,18269,{"tail_number":"42-100825","aliases":al(2317,18269,["43-15159","315159","The Argonia"],drop=("Puff the Magic Dragon","Spooky"))},"The museum: the airframe's real serial is 42-100825 (439th TCG); it is painted as 43-15159 'The Argonia', the group commander's aircraft.",need='any')
# Kjeller Flyhistoriske Forening 3049
p(3049,23238,{"variant":"M"},"The association calls its Moth a DH.60M, LN-KFM.",need='any')
p(3049,23237,{"aliases":al(3049,23237,["LN-KFT","SE-ALP"])},"The association: Tiger Moth 189, civil LN-KFT (ex SE-ALP), built at Kjeller in 1935.",need='any')
# Oregon Aviation Historical Society 770
p(770,10446,{"aircraft_name":None},"The museum's Wimpy page: 'Wimpy' is the 1937 Les Long design built by Swede Ralston, a different airframe from this Story Special 2 (N1337N).",need='any')
# Gnat Display Team 1852
W(1852,"https://gnatdisplayteam.com/","gnatdisplayteam.co.uk fails TLS and redirects over http to gnatdisplayteam.com, the team's current site.")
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
DEL=[dl(16978,"Flughafen Berlin-Tempelhof: the site says it holds exactly three historic aircraft (Il-14P, C-54, Fw 200); there is no Nord 262."),
 dl(16973,"Fliegermuseum Bad Wörishofen: the museum's press page says the Me 109 no longer stands at the museum."),
 dl(14990,"Gnat Display Team: its fleet page lists three Gnat T.1s (XR538, G-MOUR, XR537) and one F.1; XP513 is not one of them."),
 dl(14991,"Gnat Display Team: XS104 is not in the team's listed fleet."),
 dl(14992,"Gnat Display Team: the team flies only Gnats; there is no Jaguar in its fleet.")]
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 27 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch27_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
# DBI
dropal(14833,{"HM14","Flying Flea"},"HM14 / Flying Flea is the Mignet HM.14, not this Fi 103.")
dropal(22743,{"Sea Vampire","SeaVampire"},"Sea Vampire is the naval variant, not this ex-RAF FB.5.")
di(15372,{"is_replica":True},"Own description: a full-size V-1 replica on an original launch-ramp section.")
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch27_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch27_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b27/list.txt','w').write(' '.join(LIST))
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
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b27")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 27 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch27_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
