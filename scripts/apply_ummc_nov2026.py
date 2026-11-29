#!/usr/bin/env python3
"""UMMC Museum Complex, Verkhnyaya Pyshma (museum 1415): roster audit against
the museum site, ru.wikipedia, russianplanes.net and regional press. Marks
replicas and rebuilds, fixes identities, adds exhibits missing from the
catalogue. Notes in data/_research/news_2026-11/UMMC_NOTES.md. Resumable.

    AIRPLANE_API_KEY=amt_... python3 scripts/apply_ummc_nov2026.py [--dry-run]
"""
import json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

H = os.environ.get("AIRPLANE_BASE_URL", "https://airplane.museum").rstrip("/") + "/api/v1"
KEY = os.environ.get("AIRPLANE_API_KEY") or os.environ.get("AIRPLANE_KEY", "")
DRY = "--dry-run" in sys.argv
OUT = Path(__file__).resolve().parent.parent / "data" / "_research" / "news_2026-11"
DONE_F, LOG_F = OUT / "done.txt", OUT / "actions.log"
done = set(DONE_F.read_text().split("\n")) if DONE_F.exists() else set()


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    hdr = {"Authorization": f"Bearer {KEY}"}
    if data is not None:
        hdr["Content-Type"] = "application/json"
    req = urllib.request.Request(H + path, data=data, method=method, headers=hdr)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as f:
                return f.status, json.loads(f.read() or b"{}")
        except urllib.error.HTTPError as e:
            txt = e.read().decode()[:300]
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(3 * (attempt + 1)); continue
            return e.code, {"error": txt}


def log(*parts):
    with LOG_F.open("a") as f:
        f.write(" ".join(str(p) for p in parts) + "\n")


def desc(i, note):
    s, d = call("GET", f"/aircraft/{i}")
    old = ((d.get("aircraft") or d).get("description") or "").strip() if s == 200 else ""
    return old if note in old else (old.rstrip(".") + ". " if old else "") + note


def create(mid, st, f):
    s, r = call("POST", "/aircraft", dict(f, museum_id=mid, display_status=st)); log("CREATE", mid, s, json.dumps(r)[:160])
    if s not in (200, 201): print("     ", s, r)
    return s in (200, 201)


def site(mus, st, f):
    s, r = call("POST", "/museums", mus); log("MUSEUM", s, json.dumps(r)[:160])
    if s not in (200, 201): print("     ", s, r); return False
    return create((r.get("museum") or r).get("id"), st, f)


def touch(aid, link=None, st=None, fields=None, note=None):
    ok = True
    if link and st:
        s, r = call("PATCH", f"/exhibits/{link}", {"display_status": st}); log("STATUS", link, s); ok &= s == 200
    body = dict(fields or {})
    if note: body["description"] = desc(aid, note)
    if body:
        s, r = call("PATCH", f"/aircraft/{aid}", body); log("PATCH", aid, s, json.dumps(r)[:160]); ok &= s == 200
        if s != 200: print("     ", s, r)
    return ok




def relink(aid, old_link, new_mus, st, note):
    s, r = call("POST", "/exhibits", {"aircraft_id": aid, "museum_id": new_mus, "display_status": st}); log("LINK", aid, new_mus, s)
    if s not in (200, 201): print("     ", s, r); return False
    s2, _ = call("DELETE", f"/exhibits/{old_link}"); log("DEL_LINK", old_link, s2)
    return s2 in (200, 204) and touch(aid, note=note)


def delete(aid):
    s, r = call("DELETE", f"/aircraft/{aid}"); log("DEL_AC", aid, s)
    if s not in (200, 204, 404): print("     ", s, r)
    return s in (200, 204, 404)




M = 1415
W = " (ru.wikipedia, Muzeinyi kompleks UGMK)"
F = " (feuf.livejournal.com walk-round, Nov 2022; single source)"
RP = " (russianplanes.net)"


def ac(mfr, model, variant, tail, cn, year, role, d, at="fixed_wing", wing="monoplane", mc="military", st="on_display", cc="RU"):
    f = dict(manufacturer=mfr, model=model, operator_country=cc, military_civilian=mc, aircraft_type=at, role_type=role, description=d)
    if variant: f["variant"] = variant
    if tail: f["tail_number"] = tail
    if cn: f["construction_number"] = cn
    if year: f["year_built"] = year
    if at == "fixed_wing": f["wing_type"] = wing
    return lambda: create(M, st, f)


def n(aid, note, **fields):
    return lambda: touch(aid, fields=fields or None, note=note)


OPS = [
 # the Mi-26 was already in the catalogue, at Lukhovitsy
 ("ummc-mi26-relink", lambda: relink(12050, 12062, M, "on_display", "Built Rostov 1983, stored at LII Gromov from 1995. Trucked to Verkhnyaya Pyshma 3 Feb 2025, assembled beside the Wings of Victory hall and opened to visitors 22-23 Dec 2025 (ura.news; identity from russianplanes.net, photographed there 16 Aug 2026)")),
 ("ummc-mi26-dedupe", lambda: delete(38550)),
 # identities
 ("ummc-mig21", n(12597, "russianplanes records it as a MiG-21PFM, bort 01; a local source calls it a PF built 1962. The museum's first aircraft, placed 2010", variant="PFM", tail_number="01")),
 ("ummc-su17", lambda: touch(12614, fields=dict(tail_number="43", operator_country="RU", year_built=1987))),  # RU needed: Su-17M4 43 at Kamensk-Shakhtinsky (11928) is a different airframe
 ("ummc-su7", n(12639, "Bort 07" + RP, tail_number="07")),
 ("ummc-il14", n(12636, "Bort 01; ex DOSAAF, later privately registered RA-01301. On the civil 'Aviaperron' apron opened 13 Aug 2025" + RP, tail_number="01")),
 ("ummc-yak9", n(12612, "Bort 43 per russianplanes (Sept 2024); originality not stated", tail_number="43")),
 ("ummc-mig29", n(12620, "The fifth MiG-29 (9.12) prototype, 904; ex Khodynka and the Zadorozhny museum, here since May 2018" + RP)),
 ("ummc-tu134", n(12627, "Painted as CCCP-65047; built Kharkiv 1977. On the Aviaperron apron" + RP, year_built=1977)),
 ("ummc-mi2", n(12604, "Restored 2024 in first-prototype colours and painted CCCP-15871, which is not its own registration")),
 ("ummc-an2", n(12638, "PZL-Mielec 1987, ex Perm Aeroflot, crop work to March 2000; given to the museum 2023 and unveiled 10 Aug 2026 after a two-year restoration with a clear panel in one wing. Press gives no registration, so the match to RA-33353 rests on the 1987 c/n batch and on sources describing only one An-2 here (mkugmk.ru news)")),
 ("ummc-buran", n(12647, "Arrived 5 Aug 2024; shown in the Buran exhibition centre opened 20 Jan 2026, restoration continuing (mkugmk.ru)")),
 ("ummc-mig23", n(12642, "One source calls it the MiG-23MLDG, an experimental aircraft with the Gardenia jammer, ex Zadorozhny museum" + F)),
 ("ummc-tu16", n(12618, "Ex LII Gromov engine test-bed, built 1958. A local source gives the c/n as 8204108 rather than 8204105; unresolved")),
 ("ummc-tu154", n(12640, "Unverified: 2025 sources report only a Tu-154 cockpit section at the museum and none names RA-85287. This may be that nose only, or not here at all")),
 # what is a replica and what is not
 ("ummc-i16", n(12600, "Full-scale mock-up" + W)),
 ("ummc-lagg", n(12609, "Full-scale mock-up" + W + ". russianplanes puts bort 43 on the Yak-9U, not this aircraft")),
 ("ummc-yak3", n(12616, "Full-scale mock-up" + W)),
 ("ummc-mbr2", n(12615, "Full-size mock-up incorporating some original parts" + F)),
 ("ummc-mig3-8", n(12633, "Full-size papier-mache model hung from the ceiling (igor113.livejournal.com, 2021; single source)")),
 ("ummc-mig3-31", n(12632, "New-build static by Aviarestavratsiya, Novosibirsk; first marked 5 'Gvardiya', later repainted 31 (igor113.livejournal.com, 2021; single source)")),
 ("ummc-mig3-5", n(12607, "Probable duplicate of the bort 31 row: one source says the aircraft marked 5 was repainted as 31 (igor113.livejournal.com, 2021)")),
 ("ummc-il2", n(12606, "Rebuilt around a two-seat Il-2 wreck found near Tosno; armoured hull and undercarriage original" + F)),
 ("ummc-p39", n(12624, "Composite assembled from several Airacobras, over 70 percent original; painted as G. A. Rechkalov's aircraft. Sources say only P-39 or P-39D" + F)),
 ("ummc-p63", n(12621, "Restored wreck found on Shumshu, Kuril Islands, in 1990; most parts original" + F)),
 ("ummc-pe2", n(12623, "Restored by ARG from a wreck found in 1999 (lost 12 Aug 1942), using the original centre section, wing panels, gear and tail. Stands outside the Wings of Victory hall")),
 ("ummc-sb", n(12610, "Rebuilt by ARG from fuselage, wing and nacelle fragments found in Primorsky Krai; acquired 2014. Sources give the factory number as 187")),
 ("ummc-u2", n(12605, "Restored original found near Kandalaksha, flown after restoration" + F)),
 # on the roster, not in the catalogue
 ("ummc-yak40", ac("Yakovlev", "Yak-40", None, "RA-87503", "9520240", 1975, "transport", "Ex Uktus; in the collection over ten years, first shown on the Aviaperron apron opened 13 Aug 2025 (eanews.ru, russianplanes.net)", mc="civilian")),
 ("ummc-an24", ac("Antonov", "An-24", "T", None, None, 1968, "transport", "Military freighter in service to 1998; on the Aviaperron apron opened 13 Aug 2025. Identity not published (eanews.ru, oblgazeta.ru)")),
 ("ummc-an72", ac("Antonov", "An-72", None, None, None, 1987, "transport", "Arrived July 2025; on the Aviaperron apron opened 13 Aug 2025. Identity not published (eanews.ru, oblgazeta.ru)")),
 ("ummc-c47", ac("Douglas", "C-47", None, None, None, None, "transport", "Civil-registered until 2016. In the lower hall in 2022, reported outside the Wings of Victory hall in 2025. Identity not published" + W, cc="US")),
 ("ummc-bf109", ac("Messerschmitt", "Bf 109", "G-6", None, None, None, "fighter", "Original: shot down 1944 near Petsamo (pilot Willi Schlammer), recovered 1997 near Nikel and restored" + W, cc="DE")),
 ("ummc-fw190", ac("Flug Werk", "FW 190", "A-8/N", None, None, None, "fighter", "Flug Werk new-build replica from the 1990s, formerly flown" + W, cc="DE")),
 ("ummc-pby", ac("Consolidated", "PBY", "5A", None, None, None, "recon", "Catalina; the largest exhibit in the Wings of Victory hall. Identity not published" + W, cc="US")),
 ("ummc-b25", ac("North American", "B-25", "J", None, None, None, "bomber", "Wings of Victory hall. Identity and originality not published" + W, cc="US")),
 ("ummc-a20", ac("Douglas", "A-20", "H", None, None, None, "bomber", "Ex US Army, restored to flying condition in the 1990s, imported via Lithuania in 2018" + W, cc="US")),
 ("ummc-p51", ac("North American", "P-51", None, None, None, None, "fighter", "Wings of Victory hall. Variant, identity and originality not published" + W, cc="US")),
 ("ummc-avro504", ac("Avro", "504", None, None, None, 2009, "trainer", "Flying replica, built in Argentina in 2009" + W, wing="biplane", cc="GB")),
 ("ummc-bi1", ac("Bereznyak-Isayev", "BI-1", None, None, None, None, "test", "Full-scale mock-up" + W)),
 ("ummc-i15", ac("Polikarpov", "I-15", None, None, None, None, "fighter", "Full-scale mock-up" + W, wing="biplane")),
 ("ummc-la17", ac("Lavochkin", "La-17", "R", None, None, None, "drone", "Ex Medyn; under restoration in Jan 2023 (igor113 and sverdlovskavia LiveJournal)")),
 ("ummc-la5fn", ac("Lavochkin", "La-5", "FN", "72", None, None, "fighter", "Wings of Victory hall; originality not stated (russianplanes.net; feuf.livejournal.com)")),
 ("ummc-yak28", ac("Yakovlev", "Yak-28", "P", None, None, None, "fighter", "Ex Khodynka; outdoor area (sverdlovskavia.livejournal.com, Jul 2025; single source)")),
 ("ummc-spit", ac("Supermarine", "Spitfire", "Mk Vb", None, None, None, "fighter", "Non-flying new assembly using original parts, built at Sandown, Isle of Wight" + F, cc="GB")),
 ("ummc-p40", ac("Curtiss", "P-40", None, None, None, None, "fighter", "Kittyhawk in the Wings of Victory hall; originality not stated" + F, cc="US")),
 ("ummc-la5f", ac("Lavochkin", "La-5", "F", None, None, None, "fighter", "Wings of Victory hall; originality not stated" + F)),
 ("ummc-i153", ac("Polikarpov", "I-153", None, None, None, None, "fighter", "Wings of Victory hall; originality not stated" + F, wing="biplane")),
]

for key, fn in OPS:
    if key in done: continue
    print(("DRY " if DRY else "RUN ") + key)
    if DRY: continue
    if fn():
        done.add(key); DONE_F.write_text("\n".join(sorted(done)))
    else:
        print("   FAILED", key)
