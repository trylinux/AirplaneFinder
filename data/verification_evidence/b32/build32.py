import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b32/'; R='/home/claude/airplanefinder/data/'; D='batch32'
ids=[m for m in json.load(open('/home/claude/v/b32_ids.json')) if os.path.exists(f'/home/claude/v/b32/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM={3686,3516,3757,3565,4620}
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
ALLOW={3408:"weebly.com",3310:"legion201.org",4458:"toyoyama.lg.jp",4613:"muzeumsp.pl",3243:"dvidshub.net",3611:"wwbirthplace.com"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 32) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC={26048,25663,25664,26903,26553,30281,30989,30990}
NOMISS={3621,4457}
FORCEDESC=set()
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
# Wright Brothers National Memorial 3440
R_(3440,25790,"The park's visitor-centre history page calls its 1903 Flyer a replica, commissioned by Harry Combs and given to the park for the 2003 centennial.")
R_(3440,25791,"The National Park Service says the visitor centre and Centennial pavilion hold reproductions of the 1902 glider and the 1903 Flyer.")
# Michigan Heroes Museum 3604
W(3604,"https://www.miheroes.org/","michiganheroesmuseum.org now redirects to a parked domain; the museum's current site is miheroes.org.")
# American Legion Post 201 Alpharetta 3310
W(3310,"https://legion201.org/","alpharettapost201.org no longer resolves; the post's current site is legion201.org, whose Walk of Memories page lists the outdoor exhibits.")
# Museo Storico dei Motori e dei Meccanismi, Palermo 4207
p(4207,28487,{"construction_number":"115"},"The museum's G.59 page gives production series VII, construction number (N.C.) 115, for MM53530.",need='any')
# MHI Oe Clock Tower Aviation Archive 4457
W(4457,"https://www.mhi.com/jp/company/overview/museum/nagoya","The listed MHI museum URL no longer serves the page; MHI's current page for the archive is under company/overview/museum/nagoya.")
# JAXA Sagamihara Campus 4463
R_(4463,29098,"ISAS's visitor page says the outdoor display holds full-scale models (原寸模型) of the M-3SII and M-V rockets.")
R_(4463,29097,"ISAS's English visitor page describes the outdoor M-V as a full-scale model.")
# A szovjet repuloter titkai, Berekfurdo 3917
p(3917,28142,{"tail_number":"403"},"The museum's restoration page is titled 'Mi-24 (403)'.",need='any')
p(3917,28143,{"tail_number":"9603"},"The museum gives tactical number 9603 for its MiG-21MF on its Hungarian, English and Russian pages.",need='any')
FORCEDESC|={28142,28143}
# Muzeum Obrony Przeciwlotniczej, Koszalin 4613
p(4613,30096,{"tail_number":"1226"},"The Air Force Museum's page for its Koszalin branch gives the Iskra side number 1226 (44th Naval Aviation Base colours).",need='any')
FORCEDESC|={30096}
# Luxembourg Aviation Museum (Fligermusee) 3997
st(3997,29648,'in_storage',"The museum's news posts say it closed to the public on 30 September 2026 for renovation, planning to reopen in 2027.")
st(3997,29649,'in_storage',"The museum's news posts say it closed to the public on 30 September 2026 for renovation, planning to reopen in 2027.")
# NOVAPARK Flugzeughotel Graz 3887
p(3887,27428,{"variant":"200"},"The hotel's history and restaurant pages call its rooftop airliner a Boeing 727-200.",need='any')
# Muzeum Lotnictwa i Techniki Wojskowej, Rogowo 4623
st(4623,29901,'in_storage',"The Rogowo branch page carries the notice 'MUZEUM W REMONCIE!' (museum closed for renovation).")
st(4623,29900,'in_storage',"The Rogowo branch page carries the notice 'MUZEUM W REMONCIE!' (museum closed for renovation).")
FORCEDESC|={30917}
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
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 32 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch32_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
# DBI
di(26049,{"is_replica":True},"Own description: a full-scale reproduction.")
di(26554,{"is_replica":True},"Own description: a replica of the Wright Flyer.")
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch32_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch32_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b32/list.txt','w').write(' '.join(LIST))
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
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b32")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 32 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch32_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
