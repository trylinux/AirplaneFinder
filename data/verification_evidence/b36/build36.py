import json, re, os, collections, csv
EXCL=set()
V='/home/claude/v/b36/'; R='/home/claude/airplanefinder/data/'; D='batch36'
ids=[m for m in json.load(open('/home/claude/v/b36_ids.json')) if os.path.exists(f'/home/claude/v/b36/facts_{m}.json') and m not in EXCL]
# No museum-page evidence usable for changes: site blocked/unreadable, or secondary-only.
SKIPM=set()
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
EX=json.load(open('/home/claude/v/exhibits_dec11e.json'))['results']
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
ALLOW={1627:"loyolaschooltrivandrum.com",1682:"rscnagpur.gov.in",1070:"argentina.gob.ar"}
def dom(u): return urllib.parse.urlparse(u).netloc.lower().replace('www.','')
for m in OUT:
    md=dom(MUS[m].get('website') or '')
    for i,v in F[m].items():
        u=v.get('url') or ''
        if u.startswith('http') and md and md.split('.')[-2] not in dom(u) and ALLOW.get(m,'~') not in dom(u):
            print('URL-DOMAIN?',m,i,dom(u),'vs',md)# ---- hand-curated, museum-sourced (batch 36) ----
R_=lambda m,i,why: p(m,i,{"is_replica":True},why,need='any')
C_=lambda m,i,c,why: p(m,i,{"completeness":c},why,need='any')
NODESC=set()
NOMISS=set()
FORCEDESC=set()
def W(m,url,why): MP[m]={"expect":{"website":MUS[m].get("website")},"set":{"website":url},"why":why}
W(1070,"https://www.argentina.gob.ar/fuerzaaerea/patrimonio-cultural/museos/cordoba-tecnologia-aeroespacial","The listed argentina.gob.ar address now redirects to the Fuerza Aérea Argentina's page for the museum.")
FORCEDESC|={12388}
NODESC|={13549}
FORCEDESC|={11953}
NOMISS|={860}
W(1607,None,"junagarh.org resets over https and serves a Namecheap parked-domain page over http/www; no first-party replacement site found. Cleared so the site does not link to it.")
W(1627,"https://www.loyolaschooltrivandrum.com/","The listed loyolaschool.org belongs to Loyola Elementary School in Los Altos, California, a different school; this is Loyola School Thiruvananthapuram's own site.")
p(1627,13794,{"tail_number":"TS575","aliases":al(1627,13794,["TS-575"],drop=("TS-509","TS509"))},"The school's LENS Feb-Mar 2023 newsletter says the MiG-27 ML gifted by the IAF in 2021 and displayed at the entrance bears the number TS 575. The TS-509 aliases belong to an airframe placed elsewhere by the DB's own description.",need='any')
NODESC|={13900}
W(1682,"https://rscnagpur.gov.in/","ramansciencecentre.gov.in does not resolve; the operator NCSM lists rscnagpur.gov.in as the Raman Science Centre's official site.")
NODESC|={13633}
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
json.dump({"museum_id":None,"source_date":"2026-12","note":"Batch 36 opt-in deletes. Review, then --apply --delete.","deletes":DEL,"aircraft_patches":[],"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch36_deletes_dec2026.json",'w'),indent=2,ensure_ascii=False)
DBI=[]
def di(i,setv,why):
    mid,a=EXA[i]; DBI.append({"id":i,"museum_id":mid,"expect":[a['model'],a['tail_number']],"set":setv,"why":why})
def dropal(i,bad,why):
    a=EXA[i][1]; di(i,{"aliases":[x for x in (a.get('aliases') or []) if x not in bad]},why)
# DBI
json.dump({"museum_id":None,"source_date":"2026-12","note":"DB-internal fixes taken from records' own descriptions.","deletes":[],"aircraft_patches":DBI,"exhibit_patches":[],"relinks":[]},open(R+f"{D}/batch36_dbinternal_dec2026.json",'w'),indent=2,ensure_ascii=False)
with open(R+f"{D}/batch36_missing_candidates_dec2026.csv",'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["museum_id","museum","item","detail"])
    for m in ids:
        if not os.path.exists(V+f'missing_{m}.json'): continue
        if m in NOMISS: continue
        for x in json.load(open(V+f'missing_{m}.json')):
            if isinstance(x,dict) and 'member-owned' in (x.get('note') or ''): continue
            if isinstance(x,dict):
                w.writerow([m,MUS[m]['name'],x.get('designation') or x.get('model') or x.get('name') or x.get('type') or '',json.dumps({k:v for k,v in x.items() if k not in('designation','model','name','type')},ensure_ascii=False)[:400]])
            else: w.writerow([m,MUS[m]['name'],str(x),''])
open('/home/claude/v/b36/list.txt','w').write(' '.join(LIST))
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
        try: _ev[(int(k), m)] = (fact, "2026-12-10", "b36")
        except ValueError: pass
_rows, _sum = bp.build(_ev, EX)
json.dump({"source_date": "2026-12-10",
           "note": "Batch 32 presence confidence; rules in scripts/build_presence_backfill.py.",
           "rows": _rows}, open(R + f"{D}/batch36_presence_dec2026.json", "w"), indent=1, ensure_ascii=False)
print("presence rows", len(_rows), dict(_sum))
