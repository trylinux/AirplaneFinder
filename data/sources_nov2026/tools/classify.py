import json,re
SRC=re.compile(r"""\b(russianplanes|aerial ?visuals|faa\b|registry|wikipedia|\bosm\b|openstreetmap|aviationmuseum\.eu|nmusaf|spottingmode|bharat rakshak|adf-serials|baugher|abpic|demobbed|hmdb|airhistory|flickr|tripadvisor|street ?view|satellite|google|museum'?s? (?:own )?(?:website|page|site|collection page|listing)|website|warbirds\.in|warbirdsofindia|jetphotos|airliners\.net|planespotters|scramble|dvids|caspir|silverhawk|livejournal|wikimapia|panoramio|yandex|vk\.com|facebook|youtube|instagram|news|magazine|loan list|per [A-Z]|according to|listed by|photographed|photo(?:graph)?s? (?:dated|of|from|taken)|checked|confirmed by|reported by|survey|inventory|\.(?:com|net|org|ru|ua|uk|de|fr|pl|cz|eu|info|ca|au|in|mil|gov)\b)""",re.I)
def needs_rewrite(d):
    s=d.strip()
    if not s: return False
    if s[0].islower(): return True
    if not re.search(r'[.!?)"”]$',s): return True
    if s.count(';')>=2: return True
    if re.search(r'\bcurrency\b|\bc/n\b|\bvia\b [A-Z]|\b(?:TOS|SOC|w/o|WFU|wfu)\b',s): return True
    # many short fragments separated by commas with no verb is hard; leave
    return False
def mentions_source(d): return bool(SRC.search(d or ''))
if __name__=='__main__':
    ex=json.load(open('exhibits_2026-11-29.json'))['results']
    ac={}
    for r in ex: ac.setdefault(r['aircraft']['id'],r['aircraft'])
    nr=[i for i,a in ac.items() if needs_rewrite(a['description'] or '')]
    ms=[i for i,a in ac.items() if mentions_source(a['description'] or '')]
    u=set(nr)|set(ms)
    print('aircraft',len(ac),'rewrite',len(nr),'mentions',len(ms),'union',len(u),'chars',sum(len(ac[i]['description']) for i in u))
