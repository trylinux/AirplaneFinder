"""Assemble the apply plan from the snapshot, the agents' output and the batch map.

Writes <plan>/sources.json, citations_aircraft.jsonl, citations_museums.jsonl,
descriptions.jsonl, and stats.json.
"""
import csv, collections, glob, json, os, re, sys

W = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/claude/airplanefinder"
PLAN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, "plan")
os.makedirs(PLAN, exist_ok=True)

ex = json.load(open(os.path.join(W, "exhibits_2026-11-29.json")))["results"]
mus = {m["id"]: m for m in json.load(open(os.path.join(W, "museums_2026-11-29.json")))}
ac, at = {}, collections.defaultdict(list)
for r in ex:
    ac.setdefault(r["aircraft"]["id"], r["aircraft"])
    if r["museum_id"] not in at[r["aircraft"]["id"]]:
        at[r["aircraft"]["id"]].append(r["museum_id"])

core = {r["slug"]: r for r in csv.DictReader(open(os.path.join(W, "registry_core.tsv")), delimiter="\t")}
core_by_domain = {}
for s, r in core.items():
    m = re.match(r"https?://(?:www\.)?([^/]+)", r["homepage_url"] or "")
    if m and s not in ("google-street-view", "satellite-imagery", "web-archive"):
        core_by_domain.setdefault(m.group(1).lower(), s)

sources = {}  # slug -> dict
for s, r in core.items():
    sources[s] = {"slug": s, "name": r["name"], "homepage_url": r["homepage_url"] or None,
                  "kind": r["kind"]}
used = collections.Counter()


def slugify(text, limit=70):
    import unicodedata
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return t[:limit].strip("-") or "x"


# A citation must name an identifiable source. These are descriptions of a
# kind of source, not a source anyone could look up.
GENERIC = re.compile(r"^(the )?((february|feb|december|dated|visit|press|feature|news|base|museum-list|survivor|surviving[- ]\w+|\w+ survivors?|dated)\s*)*(report|reports|article|compilation|list|listing|caption|source|survey|blog|log|register|inventory|registers)s?$|^compilation$|^airframe registers$|^visitor log$|^forum gate-guard inventory$|^(aviation|local|municipal) press$", re.I)
NEW_ALIAS = {
    "abrapac-aeronaves-preservadas-e-estocadas-no-brasil-2019": "ref-abrapac",
    "wrecks-and-relics-online": "spottingmode", "wrecks-and-relics": "spottingmode",
    "harold-skaarup": "ref-skaarup",
    "wikidata": "web-wikidata.org", "google-maps": "satellite-imagery",
}
NEWSY = re.compile(r"news|times|gazette|post|herald|journal|tribune|daily|press|tv|radio|magazine|pravda|izvestia|telegraph|courier|observer|record\b", re.I)


def museum_source(mid):
    m = mus.get(mid)
    if not m:
        return None
    slug = f"museum-{mid}"
    if slug not in sources:
        sources[slug] = {"slug": slug, "name": m["name"][:200], "homepage_url": m.get("website") or None,
                         "kind": "museum", "notes": "The holding museum's own website and published pages."}
    return slug


def resolve(ref, mids):
    ref = (ref or "").strip()
    if ref in core:
        return ref
    if ref == "museum":
        withweb = [m for m in mids if mus.get(m, {}).get("website")]
        pick = (withweb or mids or [None])[0]
        return museum_source(pick) if pick else None
    if ref.startswith("web:"):
        dom = ref[4:].strip().lower()
        dom = re.sub(r"^https?://", "", dom).split("/")[0]
        dom = dom[4:] if dom.startswith("www.") else dom
        if not dom or "." not in dom:
            return None
        if dom in core_by_domain:
            return core_by_domain[dom]
        slug = ("web-" + re.sub(r"[^a-z0-9.-]", "-", dom))[:80]
        if slug not in sources:
            sources[slug] = {"slug": slug, "name": dom, "homepage_url": f"https://{dom}/", "kind": "other"}
        return slug
    if ref.startswith("new:"):
        name = ref[4:].strip()
        if not name or GENERIC.search(name):
            return None
        alias = NEW_ALIAS.get(slugify(name))
        if alias:
            return alias
        slug = "ref-" + slugify(name)
        if slug not in sources:
            sources[slug] = {"slug": slug, "name": name[:200], "homepage_url": None,
                             "kind": "news" if NEWSY.search(name) else "other"}
        return slug
    return None


def clean_cit(c, mids, basis):
    slug = resolve(c.get("source"), mids)
    if not slug:
        return None
    out = {"source": slug, "basis": basis}
    for k, lim in (("title", 300), ("url", 1000), ("source_date", 10)):
        v = (c.get(k) or "").strip()
        if v:
            out[k] = v[:lim]
    if out.get("url") and not re.match(r"https?://", out["url"]):
        out.pop("url")
    if out.get("source_date") and not re.fullmatch(r"\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?", out["source_date"]):
        out.pop("source_date")
    return out


# ── batch map ─────────────────────────────────────────────────────────
def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


name2dir = collections.defaultdict(set)
for f in glob.glob(REPO + "/data/**/*.csv", recursive=True):
    d = os.path.relpath(f, REPO + "/data").split("/")[0]
    if d.startswith("_"):
        continue
    if "/" not in os.path.relpath(f, REPO + "/data"):
        d = "ROOT:castle_air_museum_NOTES.md" if "castle" in f else None
        if not d:
            continue
    try:
        for row in csv.DictReader(open(f, errors="ignore")):
            n = row.get("museum_name") or (row.get("name") if "city" in row else None)
            if n:
                name2dir[norm(n)].add(d)
    except Exception:
        pass
EXTRA = {  # museums renamed/merged after their batch was imported
    "March Field Air Museum": {"california"},
    "Royal Malaysian Air Force Museum -- Sendayan": {"malaysia_singapore", "africa_asia_sep2026"},
    "UMMC Museum Complex (Battle Glory of the Urals) -- Verkhnyaya Pyshma": {"NEWS:UMMC"},
    "Aviapark Oreshkovo -- Vorotynsk": {"NEWS:ORESHKOVO"},
}
for n, ds in EXTRA.items():
    name2dir[norm(n)] |= ds

batch = json.load(open(os.path.join(W, "batch_sources.json")))
batch["NEWS:UMMC"] = {"research_month": "2026-11", "sources": [
    {"source": "mkugmk", "title": "Centre pages and news"},
    {"source": "russianplanes", "title": "Museum photographs"},
    {"source": "wikipedia", "title": "Russian Wikipedia article"},
    {"source": "web:feuf.livejournal.com", "title": "Walk-round, November 2022"},
    {"source": "web:igor113.livejournal.com", "title": "Walk-rounds, 2021-23"},
    {"source": "web:sverdlovskavia.livejournal.com", "title": "Walk-round, July 2025"}]}
batch["NEWS:ORESHKOVO"] = {"research_month": "2026-11", "sources": [
    {"source": "web:aviaparkoreshkovo.ru", "title": "Exhibit pages"},
    {"source": "russianplanes", "title": "Oreshkovo listing"}]}


def batch_for(key, depth=0):
    b = batch.get(key)
    if not b or depth > 3:
        return None, []
    if not b.get("sources") and b.get("inherit"):
        return batch_for(b["inherit"], depth + 1)
    return b.get("research_month"), b.get("sources") or []


MULTI = {"eurasia_sep2026", "eurasia_sep2026_w3", "eurasia_sep2026_w4", "africa_asia_sep2026",
         "zero_sweep_sep2026", "ROOT:WORLDS_LARGEST_NOTES.md"}
UNIVERSAL = {"wikipedia", "openstreetmap", "spottingmode", "aviationmuseum-eu", "aerial-visuals",
             "satellite-imagery", "google-street-view", "abpic", "airhistory-net", "jetphotos"}


def batch_cits(mids):
    out, seen = [], set()
    for mid in mids:
        m = mus.get(mid)
        if not m:
            continue
        for d in sorted(name2dir.get(norm(m["name"]), ())):
            month, lst = batch_for(d)
            for c in lst:
                cc = clean_cit(c, [mid], "batch")
                # Batch provenance names only the general databases a batch
                # leaned on. Site-specific sources (one blog, one site log,
                # one country's press) would misattribute across a batch
                # that spans many sites or countries.
                if cc and not (cc["source"] in core or cc["source"].startswith("museum-")):
                    continue
                # Batches spanning many countries keep only worldwide sources:
                # a UK serial register says nothing about a Japanese museum.
                if cc and d in MULTI and not (cc["source"] in UNIVERSAL or cc["source"].startswith("museum-")):
                    continue
                if cc:
                    # A batch title describes how the BATCH used the source
                    # ("Arkansas Air & Military Museum walk-through"), which
                    # reads as a claim about this record. Name only.
                    cc.pop("title", None)
                    cc.pop("url", None)
                if cc and month:
                    cc["source_date"] = month
                if cc and (cc["source"], cc.get("title")) not in seen:
                    seen.add((cc["source"], cc.get("title")))
                    out.append(cc)
    return out[:10]


# ── agent output ──────────────────────────────────────────────────────
agent = {}
for f in sorted(glob.glob(os.path.join(W, "out", "c*.jsonl"))):
    for line in open(f):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        agent[r["id"]] = r
held = set(json.load(open(os.path.join(W, "held_ids.json")))) if os.path.exists(os.path.join(W, "held_ids.json")) else set()

desc_rows, cit_rows, stats = [], [], {}
for aid, a in sorted(ac.items()):
    mids = at[aid]
    recs = []
    r = agent.get(aid)
    if r and aid not in held:
        for c in r.get("citations") or []:
            cc = clean_cit(c, mids, "record")
            if cc:
                recs.append(cc)
            else:
                stats["citation_unresolved"] = stats.get("citation_unresolved", 0) + 1
        old, new = a["description"] or "", (r.get("description") or "").strip()
        if r.get("action") == "rewrite" and new and new != old:
            desc_rows.append({"id": aid, "old": old, "new": new})
    rec_srcs = {c["source"] for c in recs}
    bats = [c for c in batch_cits(mids) if c["source"] not in rec_srcs]
    allc = recs[:30] + bats
    if allc:
        cit_rows.append({"id": aid, "sources": allc})
        k = "aircraft_with_record_citation" if recs else "aircraft_batch_only"; stats[k] = stats.get(k, 0) + 1
    else:
        stats["aircraft_uncited"] = stats.get("aircraft_uncited", 0) + 1
    for c in allc:
        used[c["source"]] += 1

mus_rows = []
for mid, m in sorted(mus.items()):
    cl = []
    if m.get("website"):
        cl.append({"source": museum_source(mid), "basis": "record", "title": "Official website"})
    cl += batch_cits([mid])
    if cl:
        mus_rows.append({"id": mid, "sources": cl})
        stats["museums_cited"] = stats.get("museums_cited", 0) + 1
    else:
        stats["museums_uncited"] = stats.get("museums_uncited", 0) + 1
    for c in cl:
        used[c["source"]] += 1

srcs = [s for slug, s in sorted(sources.items()) if used[slug]]
# Every cited slug must be registered, or bulk_cite rejects the whole batch
# (an alias pointing at a slug nothing created did exactly that once).
_registered = {s["slug"] for s in srcs}
_dangling = {c["source"] for r in cit_rows + mus_rows for c in r["sources"]} - _registered
assert not _dangling, f"cited but not registered: {sorted(_dangling)}"
json.dump(srcs, open(os.path.join(PLAN, "sources.json"), "w"), ensure_ascii=False, indent=1)
for name, rows in (("citations_aircraft", cit_rows), ("citations_museums", mus_rows), ("descriptions", desc_rows)):
    with open(os.path.join(PLAN, f"{name}.jsonl"), "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
stats.update({"aircraft": len(ac), "museums": len(mus), "sources": len(srcs),
              "descriptions_changed": len(desc_rows), "agent_rows": len(agent), "held": len(held),
              "top_sources": dict(used.most_common(25))})
json.dump(stats, open(os.path.join(PLAN, "stats.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in stats.items() if k != "top_sources"}, indent=1))
