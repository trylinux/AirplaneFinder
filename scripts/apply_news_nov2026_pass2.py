#!/usr/bin/env python3
"""Second pass of the Aug-Nov 2026 news sweep: the regions and leads the
first pass did not reach. Same rules -- completed events only, every op
traced in data/_research/news_2026-11/NEWS_SWEEP_NOTES.md. Resumable.

    AIRPLANE_API_KEY=amt_... python3 scripts/apply_news_nov2026_pass2.py [--dry-run]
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


US = dict(operator_country="US", military_civilian="military")
OPS = [
 ("vh3a-march", lambda: create(27, "under_restoration", dict(US, manufacturer="Sikorsky", model="VH-3", variant="A", tail_number="150617",
    model_name="Sea King", aircraft_type="rotary_wing", role_type="transport", aliases=["Army One", "Marine One"],
    description="President Nixon's helicopter, owned by the Nixon Library, Yorba Linda. Arrived at March Field 29 Jun 2026 for a multi-year restoration; it is to return to the Nixon Library's planned Education Center, so relink when it does. BuNo from the Nixon Library record, not from the museum (DVIDS 10 Jul 2026; March Field Air Museum event page)."))),
 ("t1a-vance", lambda: create(239, "on_display", dict(US, manufacturer="Beechcraft", model="T-1", variant="A", tail_number="95-0071",
    model_name="Jayhawk", aircraft_type="fixed_wing", wing_type="monoplane", role_type="trainer",
    description="The 180th and last T-1A built. Dedicated as a static display near the main entrance, by the Visitor Center, at the T-1A sunset ceremony on 21 Aug 2026; the type left USAF service 31 Aug 2026 (The Aviationist 31 Aug 2026)."))),
 ("dr1-moron", lambda: create(1031, "on_display", dict(manufacturer="Fokker", model="Dr.I", military_civilian="civilian", aircraft_type="fixed_wing",
    wing_type="triplane", role_type="fighter",
    description="Airworthy Argentine-built replica by Antonio Garcia and Hector Puga, Warner Scarab engine. Flew in from General Rodriguez and joined the museum on loan in Nov 2026; registration and loan term not published (Vivi el Oeste 19 Nov 2026; Zonales 20 Nov 2026)."))),
 ("f4-sungurlu", lambda: site(dict(name="F-4 Phantom Monument -- Sungurlu Kent Park", city="Sungurlu", state_province="Çorum", country="Turkey",
    region="Asia", access_type="public", latitude=40.1638239, longitude=34.3753355),
    "on_display", dict(manufacturer="McDonnell Douglas", model="F-4", variant="E", operator_country="TR", military_civilian="military",
    aircraft_type="fixed_wing", wing_type="monoplane", role_type="fighter", model_name="Phantom II",
    description="Retired Turkish Air Force Phantom, reported as an F-4E 2020, placed in Kent Park by the municipality; installation announced complete 16 Sep 2026. Tail number not published. Coordinates are the town, not the park (Corum Hakimiyet 10 Sep 2026; Ajans Savunma 12 Sep 2026; Habercim19 16 Sep 2026)."))),
 ("pantera-taubate", lambda: site(dict(name="HM-1 Pantera Monument -- Parque Municipal do Sedes, Taubaté", city="Taubaté", state_province="São Paulo", country="Brazil",
    region="South America", address="Av. Dr. Benedito Elias de Souza, 675", access_type="public", latitude=-23.0124182, longitude=-45.5456827),
    "on_display", dict(manufacturer="Helibras", model="HM-1", model_name="Pantera", operator_country="BR", military_civilian="military",
    aircraft_type="rotary_wing", role_type="utility", aliases=["AS365K", "Panther"],
    description="Donated by the Comando de Aviacao do Exercito and handed to the city 19 Nov 2026 for Army Aviation's 40th anniversary. Rebuilt from components of several airframes, so it carries no single EB serial. Coordinates are the street, not a fix on the airframe (AeroJota 22 Nov 2026; Revista Sociedade Militar 23 Nov 2026)."))),
 ("cobra-gresham", lambda: site(dict(name="Gresham Veterans Memorial Park (planned) -- American Legion Post 390", city="Gresham", state_province="Wisconsin",
    country="United States", region="North America", access_type="public", latitude=44.8518159, longitude=-88.7869262),
    "in_storage", dict(US, manufacturer="Bell", model="AH-1", model_name="Cobra", aircraft_type="rotary_wing", role_type="ground_attack",
    description="Obtained through the Army Donations Program; arrived in Gresham under escort 9 Oct 2026 from Fort Hood, Texas, where it had been a museum display since 2003. To be the centrepiece of a veterans memorial park not yet built - dedication hoped for around Veterans Day 2027. Serial not published; coordinates are the village (WLUK FOX 11 9 Oct 2026; TCH Daily News 16 Oct 2026)."))),
 ("f84f-edwards", lambda: touch(868, note="Moved 14 Aug 2026 from the museum to the Edwards AFB south gate, near Lancaster Boulevard, as a permanent gate display (edwards.af.mil 18 Aug 2026)")),
 ("t33-tillamook", lambda: touch(10474, fields=dict(tail_number="51-4286", variant="A"), note="Ex-French Air Force under MDAP, at IWM Duxford 1979-2016 (American Air Museum from 1992), returned to the NMUSAF and loaned to Tillamook in 2025. Serial 51-4286 per the Duxford-era listings; one Vintage Aviation News caption transposes it as 51-2486")),
 ("p40c-tfc", lambda: touch(6232, 6236, "under_restoration", note="The Fighter Collection's airworthy P-40C (G-CIIO) made a wheels-up forced landing near Royston after engine failure on a test flight from Duxford, 28 Aug 2026; substantial damage, pilot unhurt (AviationNews.eu 4 Sep 2026)")),
 ("f1cz213-ysterplaat", lambda: touch(10086, 10098, "on_display", note="Unveiled at a heritage event at the SAAF Museum, AFB Ysterplaat (defenceWeb 23 Oct 2026; article body not readable, event date unconfirmed)")),
 ("amx-pedras", lambda: touch(10991, note="Inaugurated as a monument at Parque Casa dos Arcos 5 Sep 2026. It is ex FAB 5541 (c/n BX-042) but is PAINTED as FAB 5522, the number of another AMX stored at PAMA-SP (AeroJota 8 Sep 2026)")),
 ("s55x-volandia", lambda: touch(28740, 28752, "on_display", note="Full-scale replica in I-BALB markings, unveiled complete 24 Oct 2026 after about a decade of volunteer work; displayed in a former Caproni hangar (Vintage Aviation News 13 Nov 2026)")),
 ("il4-severomorsk", lambda: touch(34360, 34364, "under_restoration", note="Off its pedestal for restoration through 2026. The rebuilt fuselage returned to Severomorsk 21 Oct 2026; the wings were still in a Leningrad Oblast workshop and remounting had no date (Vesti Murman 21 Oct 2026)")),
]

for key, fn in OPS:
    if key in done: continue
    if DRY: print("  [dry]", key); continue
    ok = fn(); print("  ok  " if ok else "  FAIL", key, flush=True)
    if ok:
        done.add(key); DONE_F.write_text("\n".join(sorted(done)))
print("dry run" if DRY else "done")
