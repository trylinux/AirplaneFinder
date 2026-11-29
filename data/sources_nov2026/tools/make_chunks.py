import json,collections,os,random,sys
from classify import needs_rewrite, mentions_source
ex=json.load(open('exhibits_2026-11-29.json'))['results']
ac={}; where=collections.defaultdict(list)
for r in ex:
    ac.setdefault(r['aircraft']['id'],r['aircraft'])
    where[r['aircraft']['id']].append(f"{r['museum']['name']} ({r['museum']['country']})")
recs=[]
for i,a in ac.items():
    d=a['description'] or ''
    if not (needs_rewrite(d) or mentions_source(d)): continue
    ident=" ".join(x for x in [a['manufacturer'],a['full_designation'],a['model_name'] or '',(a['tail_number'] or ''), (f'"{a["aircraft_name"]}"' if a['aircraft_name'] else '')] if x)
    recs.append({"id":i,"aircraft":ident,"at":"; ".join(sorted(set(where[i]))),"description":d})
recs.sort(key=lambda r:(r['at'],r['id']))
os.makedirs('chunks',exist_ok=True)
N=int(sys.argv[1]) if len(sys.argv)>1 else 250
for k in range(0,len(recs),N):
    with open(f'chunks/c{k//N:03d}.jsonl','w') as f:
        for r in recs[k:k+N]: f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(recs), (len(recs)+N-1)//N)
random.seed(7); pilot=random.sample(recs,60)
with open('pilot.jsonl','w') as f:
    for r in pilot: f.write(json.dumps(r,ensure_ascii=False)+'\n')
