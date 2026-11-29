#!/usr/bin/env python3
"""Aviapark Oreshkovo: fold the three "Vorotynsk Aircraft Monuments" records
(5248, 5255, 5276) into one museum, correct identities against the museum's
own exhibit pages (aviaparkoreshkovo.ru, read 27 Nov 2026), and add exhibits
whose identity the museum publishes. Also a Mi-26 for the UMMC complex (1415).
Notes in data/_research/news_2026-11/ORESHKOVO_NOTES.md. Resumable.

    AIRPLANE_API_KEY=amt_... python3 scripts/apply_oreshkovo_nov2026.py [--dry-run]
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



M = 5248
SRC = " (aviaparkoreshkovo.ru exhibit page, read 27 Nov 2026)"
RP = " (russianplanes.net only, photographed at the park Sep-Oct 2026)"


def museum(mid, f):
    s, r = call("PATCH", f"/museums/{mid}", f); log("MUSEUM_PATCH", mid, s, json.dumps(r)[:160])
    if s != 200: print("     ", s, r)
    return s == 200


def drop_museum(mid):
    s, d = call("GET", f"/museums/{mid}")
    if s == 404: return True
    if d.get("aircraft") or (d.get("museum") or {}).get("aircraft"):
        print("      museum", mid, "not empty - left alone"); return False
    s, r = call("DELETE", f"/museums/{mid}"); log("DEL_MUSEUM", mid, s)
    return s in (200, 204)


def ac(mfr, model, variant, tail, cn, year, role, d, at="fixed_wing", wing="monoplane", mc="military", st="on_display", mid=M, src=SRC):
    f = dict(manufacturer=mfr, model=model, operator_country="RU", military_civilian=mc, aircraft_type=at, role_type=role, description=d + src)
    if variant: f["variant"] = variant
    if tail: f["tail_number"] = tail
    if cn: f["construction_number"] = cn
    if year: f["year_built"] = year
    if at == "fixed_wing": f["wing_type"] = wing
    return lambda: create(mid, st, f)


MOVE = "Record moved from a separate 'Vorotynsk Aircraft Monuments' pin; it is an exhibit of Aviapark Oreshkovo."
OPS = [
 ("ore-museum", lambda: museum(M, dict(name="Aviapark Oreshkovo -- Vorotynsk", address="ul. Aerodromnaya 4 (Oreshkovo airfield)", website="https://aviaparkoreshkovo.ru/", access_type="public"))),
] + [(f"ore-relink-{a}", (lambda a=a, l=l: relink(a, l, M, "on_display", MOVE))) for a, l in
     [(34059, 34063), (34060, 34064), (34062, 34066), (34061, 34065), (34063, 34067), (34066, 34070), (34065, 34069), (34064, 34068)]] + [
 ("ore-drop-5255", lambda: drop_museum(5255)),
 ("ore-drop-5276", lambda: drop_museum(5276)),
 # identity corrections
 ("ore-mi8-cafe", lambda: touch(34081, fields=dict(tail_number="RA-22929", year_built=1985, military_civilian="civilian"),
    note="Ex Aeroflot Yakutsk CCCP-22929, later SakhAviaTrans and Eltsovka; withdrawn Novosibirsk-Severny Sep 2019, bought 2021 and converted into the park's helicopter cafe" + SRC)),
 ("ore-mig25p", lambda: touch(34072, fields=dict(variant="P"),
    note="An original MiG-25P, not a PD: written off after a fire in the mid-1970s and used as an instructional airframe at the PVO Academy, Kalinin; at Oreshkovo since April 2024" + SRC)),
 ("ore-mig31", lambda: touch(34085, link=34089, st="under_restoration", fields=dict(construction_number="38400154512"),
    note="Ex PVO museum Savasleyka; c/n and 'in restoration' status from russianplanes.net only (Sep-Oct 2026). The museum has no exhibit page for it yet")),
 ("ore-mig21u", lambda: touch(34059, fields=dict(year_built=1967), note="Built 1967 at Znamya Truda, Moscow; at Oreshkovo since 2022. The museum's page gives the bort as 66, russianplanes as 21 blue" + SRC)),
 ("ore-mig27", lambda: touch(34076, fields=dict(year_built=1983), note="First aircraft of the export batch for India (32-29L), first flight 9 Mar 1983, Mikoyan test aircraft to 1991; at Oreshkovo since 2022. The museum's page gives the bort as 01, russianplanes as 23 blue" + SRC)),
 # exhibits with a published identity that were not catalogued
 ("ore-p42", ac("Sukhoi", "P-42", None, None, "36911005601", None, "test", "T10-15, the P-42 record aircraft: a stripped early-series Su-27 that set 27 time-to-height records in 1986-88. At Oreshkovo since 2025")),
 ("ore-mig21mt", ac("Mikoyan-Gurevich", "MiG-21", "MT", "15", "964015", 1971, "fighter", "Ex 234 GvIAP Kubinka, Altenburg, Veshchevo; last flight 2 Sep 1983, then MEI training ground. Rescued by Albatros Aero c.2010. Conserved awaiting restoration to flight; russianplanes records it as RA-3075G", st="in_storage")),
 ("ore-ka26", ac("Kamov", "Ka-26", None, "CCCP-19646", "7605318", None, "utility", "Delivered 23 Jan 1976 to the Ukhtomsky helicopter plant's flight-test complex. At Oreshkovo since summer 2022, flew again 4 Sep 2022; airworthy", at="rotary_wing", mc="civilian")),
 ("ore-mig3", ac("Mikoyan-Gurevich", "MiG-3", None, "RA-1563G", "3872", None, "fighter", "Airworthy rebuild (Allison V-1710) on the basis of MiG-3 3872 of 122 IAP, shot down 15 Aug 1942 and recovered 2005; flying since 2009, marked 65 white. Zadorozhny / Krylataya Pamyat Pobedy collection, based at Oreshkovo since 2020")),
 ("ore-il14", ac("Ilyushin", "Il-14", "T", "CCCP-91612", "147001640", 1957, "transport", "'Penguin', named for M. R. Farikh. Built 27 Sep 1957, ex Soviet AF calibration aircraft; returned to flight 2012, based at Oreshkovo since 14 Oct 2018; airworthy", mc="civilian")),
 ("ore-c47", ac("Douglas", "C-47", "A", "N4550J", "6055", 1942, "transport", "Ex USAAF 41-38672, F-BEFF, F-OGFJ; flew the Alsib-2015 Alaska-Siberia route. Based at Oreshkovo since Oct 2018, Zadorozhny museum since 2022; airworthy. The page prints the US registration as both N4550J and N455DJ", mc="civilian")),
 ("ore-bonanza", ac("Beechcraft", "V35", "B", "RA-07849", "D-9964", 1977, "utility", "Ex N358T. Privately owned and airworthy, based at Oreshkovo since 2020 and listed among the park's exhibits", mc="civilian")),
 ("ore-snj", ac("North American", "SNJ", "4", "RA-2232G", "88-11798", 1943, "trainer", "Ex N43NA, marked 26939. Bought from the Military Aviation Museum, Virginia Beach; in Russia since Aug 2013, based at Oreshkovo since 2021; airworthy")),
 ("ore-i15", ac("Polikarpov", "I-15", "bis", "9", "4439", None, "fighter", "Airworthy rebuild by Aviarestavratsiya, Novosibirsk (first flight July 2002) using parts of I-15bis 4439 found in Karelia in 1997. Zadorozhny collection since 2009, based at Oreshkovo since 2020", wing="biplane")),
 ("ore-i153", ac("Polikarpov", "I-153", None, "RA-1562G", "6326", None, "fighter", "Airworthy rebuild by Aviarestavratsiya on the remains of c/n 6326, delivered to the Alpine Fighter Collection, New Zealand, in 1997 and later bought back. Marked 75 white; based at Oreshkovo since 2020", wing="biplane")),
 ("ore-dit", ac("Polikarpov", "DIT", None, "RA-0281G", None, 2003, "trainer", "Flying replica of the two-seat I-15bis trainer, built Novosibirsk 2003; marked 23. Zadorozhny / Krylataya Pamyat Pobedy collection", wing="biplane")),
 ("ore-po2", ac("Polikarpov", "Po-2", None, "RA-2239G", None, 2020, "trainer", "Flying replica built new in 2020 (M-11FR engine), marked 9; based at Oreshkovo since 2021", wing="biplane")),
 ("ore-ut2", ac("Yakovlev", "UT-2", "B", "RA-2724G", None, 2016, "trainer", "New-build flying reconstruction to original drawings, first flight 13 Oct 2016; based at Oreshkovo since July 2019")),
 ("ore-nieuport", ac("Nieuport", "17", None, "1910", None, 2012, "fighter", "Full-size replica of A. A. Kozakov's Nieuport 17 serial 1910, built 2012 by Rusavia", wing="biplane")),
 ("ore-uti20", ac("Mikoyan-Gurevich", "MiG-15", "UTI", "RA-0488G", None, None, "trainer", "Airworthy, marked 20 red; flew again 2011, based at Oreshkovo since 20 Feb 2025. Identity disputed: the museum says Novosibirsk-built 1954, c/n 1315312; russianplanes records it as an Aero CS-102, c/n 922280")),
 ("ore-l29", ac("Aero", "L-29", None, "RA-3323G", None, None, "trainer", "Airworthy; flown by the Kaluga 'Reaktory' display team, based at Oreshkovo", mc="civilian")),
 ("ore-mi8", ac("Mil", "Mi-8", "T", "RA-22648", "8095", 1980, "utility", "Kazan-built, ex Aeroflot East Siberia (Kirensk) CCCP-22648; last flight July 2003. Under full restoration at the park", at="rotary_wing", mc="civilian", st="under_restoration")),
 ("ore-mig23p", ac("Mikoyan-Gurevich", "MiG-23", "P", "23", "390618680", None, "fighter", "Cockpit section only (nose and partly working cockpit), shark-mouth scheme; presumed ex 472 IAP Kursk, written off 2008. Handed to the park in 2024")),
 ("ore-mi24k", ac("Mil", "Mi-24", "K", None, "3532014712434", None, "recon", "Nose section only. Damaged in Afghanistan, then Perm military aviation technical school; shown at the Perm aviation museum 2000-2024. Transfer agreed June 2025", at="rotary_wing")),
 ("ore-mig29-57", ac("Mikoyan-Gurevich", "MiG-29", None, "57", "2960509197", 1984, "fighter", "Izdeliye 9.12. No museum exhibit page yet", src=RP)),
 ("ore-mig29-26", ac("Mikoyan-Gurevich", "MiG-29", None, "26", "2960710836", 1986, "fighter", "Izdeliye 9.13. No museum exhibit page yet", src=RP)),
 ("ore-tu143", ac("Tupolev", "Tu-143", None, None, None, None, "drone", "Reys reconnaissance drone; the museum publishes no individual identity")),
 ("ore-tu141", ac("Tupolev", "Tu-141", None, None, None, None, "drone", "Strizh reconnaissance drone; the museum publishes no individual identity")),
 # UMMC
 ("ummc-name", lambda: museum(1415, dict(name="UMMC Museum Complex (Battle Glory of the Urals) -- Verkhnyaya Pyshma"))),
 ("ummc-mi26", ac("Mil", "Mi-26", None, None, None, 1983, "transport", "Built 1983, ex LII Gromov, Zhukovsky; delivered to the museum's outdoor area in 2025 (reports differ between February and December). Bort and c/n not published", at="rotary_wing", mid=1415, src=" (regional press, 2025)")),
]

for key, fn in OPS:
    if key in done: continue
    print(("DRY " if DRY else "RUN ") + key)
    if DRY: continue
    if fn():
        done.add(key); DONE_F.write_text("\n".join(sorted(done)))
    else:
        print("   FAILED", key)
