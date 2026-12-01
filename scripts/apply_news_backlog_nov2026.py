#!/usr/bin/env python3
"""Backlog from the Aug-Nov 2026 news sweep: real changes that surfaced
during the sweep but predate its 90-day window, each re-verified against a
dated source before it went in here. Two deletions, both duplicates.
Sources in data/_research/news_2026-11/NEWS_SWEEP_NOTES.md. Resumable.

    AIRPLANE_API_KEY=amt_... python3 scripts/apply_news_backlog_nov2026.py [--dry-run]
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


def poltava():
    s, d = call("GET", "/museums/5087")
    if any("MiG-23" in json.dumps(a) for a in d.get("aircraft", [])):
        print("      museum 5087 already holds a MiG-23 - skipped, check by hand"); return True
    return create(5087, "on_display", dict(manufacturer="Mikoyan-Gurevich", model="MiG-23", operator_country="UA", military_civilian="military",
        aircraft_type="fixed_wing", wing_type="monoplane", role_type="fighter",
        description="Brought from Kharkiv Oblast, restored and mounted in a banked attitude; assembly reported complete 4 Aug 2026. Variant and bort number not published (wing.com.ua 4 Aug 2026)."))


US = dict(operator_country="US", military_civilian="military", aircraft_type="fixed_wing", wing_type="monoplane")
MIL = dict(military_civilian="military", aircraft_type="fixed_wing", wing_type="monoplane")
OPS = [
 # ── new sites ──
 ("villatobas", lambda: site(dict(name="C-101 Monumento -- Mirador de la Cruz de San Andrés, Villatobas", city="Villatobas", state_province="Toledo",
    country="Spain", region="Europe", postal_code="45310", access_type="public", latitude=39.9018494, longitude=-3.3239156),
    "on_display", dict(MIL, manufacturer="CASA", model="C-101", variant="EB", tail_number="E.25-12", model_name="Aviojet", operator_country="ES", role_type="trainer",
    aliases=["79-12", "793-12"],
    description="Ex Academia General del Aire, in Patrulla Aguila colours; ceded to the town after the type's 2024 retirement and mounted at the mirador by the access road to EVA 2, on display by mid-July 2026. Coordinates are the town, not the mirador (Fly News 15 Jul 2026)."))),
 ("tuono", lambda: site(dict(name="Base Tuono -- Passo Coe, Folgaria", city="Folgaria", state_province="Trentino", country="Italy", region="Europe",
    access_type="public", latitude=45.8699969, longitude=11.2276823),
    "on_display", dict(MIL, manufacturer="North American", model="F-86", variant="K", tail_number="54-1288", model_name="Sabre", operator_country="IT", role_type="fighter",
    aliases=["4-74", "51-72"],
    description="Ex Royal Netherlands AF, Italian AF 1963-1972; tail section from FIAT-built 55-4858. Donated by the Club Frecce Tricolori di Vicenza, restored by GAVS Trento from Feb 2026 and inaugurated at Base Tuono 3 Aug 2026. The former NATO Nike-Hercules site's missiles are not catalogued here (Provincia di Trento release 3 Aug 2026; il Dolomiti 17 Feb 2026)."))),
 ("stepyanka", lambda: site(dict(name="Su-7B Monument -- Stsiapyanka, Minsk", city="Мінск", country="Belarus", region="Europe", access_type="public",
    latitude=53.9146131, longitude=27.6633113),
    "on_display", dict(MIL, manufacturer="Sukhoi", model="Su-7", variant="B", tail_number="29", operator_country="SU", role_type="ground_attack",
    description="Long-standing monument in the Stsiapyanka district near vulitsa Karvata. Restored at Minsk Civil Aviation Plant No. 407 from 3 Mar 2026 and returned 23 Apr 2026, repainted as '29' in tribute to Uladzimir Karvat - a tribute number, its earlier bort is not recorded. Coordinates are the district (Reform.news and Nasha Niva 23 Apr 2026)."))),
 ("polotsk", lambda: site(dict(name="MiG-15 Monument -- Polotsk Cadet School", city="Полацк", state_province="Vitebsk", country="Belarus", region="Europe",
    access_type="restricted", latitude=55.4870968, longitude=28.7589551),
    "on_display", dict(MIL, manufacturer="Mikoyan-Gurevich", model="MiG-15", operator_country="SU", role_type="fighter",
    description="Full-size airframe from the museum of the 116th Guards Assault Air Base, Lida; unveiled on the school grounds 19 May 2026. Painted '116' red as a tribute, not its own bort, so no identity is recorded. Variant not stated (Vitebsk region government 20 May 2026; Nasha Niva 22 May 2026)."))),
 ("gorno-altaysk", lambda: site(dict(name="Su-24 Monument -- Victory Park, Gorno-Altaysk", city="Gorno-Altaysk", state_province="Altai Republic", country="Russia",
    region="Asia", access_type="public", latitude=51.9676055, longitude=85.9063788),
    "on_display", dict(MIL, manufacturer="Sukhoi", model="Su-24", operator_country="RU", role_type="bomber",
    description="Installed in Park Pobedy, announced by the head of the Altai Republic 3 Sep 2026. Press says only 'Su-24 front-line bomber'; a channel post calls it an Su-24M ex-Chelyabinsk regiment. Bort not published (Tolk 3 Sep 2026; gorno-altaisk.info 4 Sep 2026)."))),
 ("subathu", lambda: site(dict(name="Pinegrove School MiG-21 -- Subathu", city="Subathu", state_province="Himachal Pradesh", country="India", region="Asia",
    postal_code="173206", access_type="restricted", latitude=30.9756052, longitude=76.9898045),
    "on_display", dict(MIL, manufacturer="Mikoyan-Gurevich", model="MiG-21", operator_country="IN", role_type="fighter",
    description="Unveiled at the school in Oct 2025. Variant and serial not published; private campus. Coordinates are the town (Tribune 18 Oct 2025)."))),
 ("cecil", lambda: site(dict(name="National POW/MIA Memorial & Museum -- NAS Cecil Heritage Plaza", city="Jacksonville", state_province="Florida",
    country="United States", region="North America", postal_code="32221", address="6112 POW-MIA Memorial Pkwy", access_type="public",
    latitude=30.2305238, longitude=-81.8897487),
    "on_display", dict(US, manufacturer="Lockheed", model="S-3", variant="B", tail_number="159746", model_name="Viking", role_type="recon",
    description="Dedicated 20 Feb 2026 as the US Naval Aviation Viking Fallen Comrades Memorial. Came from NASA Glenn Research Center, Cleveland, where it flew as a research aircraft from 2016 (POW/MIA Memorial 24 Feb 2026; Vintage Aviation News 19 Mar 2026)."))),
 # ── additions at existing sites ──
 ("yak40-mwp", lambda: create(4615, "in_storage", dict(MIL, manufacturer="Yakovlev", model="Yak-40", tail_number="044", construction_number="9840659",
    operator_country="PL", role_type="transport",
    description="Ex 36 SPLT government aircraft, built 1979. Moved from the museum's old Aleje Jerozolimskie site to the Cytadela on the night of 6-7 Nov 2025; not yet confirmed as open to visitors (dlapilota.pl 8 Nov 2025)."))),
 ("poltava-mig23", poltava),
 ("f28-yogya", lambda: create(447, "on_display", dict(MIL, manufacturer="Fokker", model="F28", tail_number="A-2801", model_name="Fellowship",
    operator_country="ID", role_type="transport",
    description="Former presidential aircraft of Skadron Udara 17, Halim. Arrived 29 Jun 2026 and inaugurated into the collection 30 Jul 2026 (Antara 5 Aug 2026)."))),
 ("f5e-fengshan", lambda: create(4518, "on_display", dict(MIL, manufacturer="Northrop", model="F-5", variant="E", tail_number="5150", model_name="Tiger II",
    operator_country="TW", role_type="fighter",
    description="Dismantled at Jiashan Air Base, Hualien, 19 Nov 2025 and moved to the school's Aircraft Park 22 Nov 2025; ribbon-cutting 5 May 2026 (Youth Daily News and China Times 6 May 2026)."))),
 ("cf188-coldlake", lambda: create(2721, "on_display", dict(MIL, manufacturer="McDonnell Douglas", model="CF-188", tail_number="188733", model_name="Hornet",
    operator_country="CA", role_type="fighter",
    description="Taken on strength 1985 with 410 Sqn; a training aid at 4 Wing from 2003 after heat damage. Moved to the museum 8 May 2024 for the RCAF centenary (Lakeland Connect 13 May 2024)."))),
 ("a10-dyess", lambda: create(187, "on_display", dict(US, manufacturer="Fairchild Republic", model="A-10", model_name="Thunderbolt II", role_type="ground_attack",
    description="Dedicated to the Linear Air Park 21 May 2026 with an F-16. Serial not published (Dyess AFB release 21 May 2026)."))),
 ("f16-dyess", lambda: create(187, "on_display", dict(US, manufacturer="General Dynamics", model="F-16", model_name="Fighting Falcon", role_type="fighter",
    description="Dedicated to the Linear Air Park 21 May 2026 with an A-10. Serial not published (Dyess AFB release 21 May 2026)."))),
 ("superhornet-psam", lambda: create(55, "on_display", dict(US, manufacturer="Boeing", model="F/A-18", variant="E", tail_number="165536", model_name="Super Hornet",
    role_type="fighter", aliases=["Blue Angels 5", "Top Gun Maverick"],
    description="Ex F-35 chase aircraft, the 'hero jet' of Top Gun: Maverick, then Blue Angels #5 from 2021. On long-term loan from the National Naval Aviation Museum; trucked in May 2026, public unveiling announced for 7 Nov 2026 (Vintage Aviation News 14 Jul 2026; NBC Palm Springs 5 Nov 2026)."))),
 ("t37-natal", lambda: create(891, "on_display", dict(MIL, manufacturer="Cessna", model="T-37", variant="B", tail_number="67-14748", construction_number="41005",
    model_name="Tweet", operator_country="US", role_type="trainer", aliases=["FAB 0930"],
    description="Displayed at Praca CFPM painted as FAB 0930, which it never was: this is a USAF airframe from AMARG supplied as an Excess Defense Article in 2013. The real FAB 0930 was a T-37C that went to South Korea in 1982 (Sociedade Militar 12 Nov 2026)."))),
 ("uti-oreshkovo", lambda: create(5248, "on_display", dict(MIL, manufacturer="Mikoyan-Gurevich", model="MiG-15", variant="UTI", tail_number="1341U",
    construction_number="1315341", operator_country="SU", role_type="trainer", aliases=["93 red", "ST-2"],
    description="Aviapark Oreshkovo exhibit. Built Novosibirsk 1954; recovered in 2025 from the abandoned Zvyozdny pioneer camp and presented Nov 2026 (aviaparkoreshkovo.ru exhibit page)."))),
 # ── moves and status ──
 ("ch125-trenton", lambda: relink(20825, 20837, 2696, "in_storage", "Received by the National Air Force Museum of Canada on 30 May 2026 from the BC Aviation Museum, Saanich; awaiting restoration, rotor blades and engine still in BC. This row previously placed it at Comox - no dated source for a Comox stay was found (NAFMC release 3 Jun 2026)")),
 ("ro41-musam", lambda: touch(28530, 28542, "on_display", note="Reconstruction unveiled in Hangar Badoni 16 Apr 2026 and now in the permanent display (inItaly 19 Apr 2026)")),
 ("a10-barnes", lambda: touch(25256, 25268, "in_storage", note="Displayed painted as 78-0648. Lifted off its pedestal 19 May 2026 after 29 years and towed about 3 Aug 2026 to the base's planned 'Field of Dreams' display area; not yet remounted as of Sep 2026 (104th FW 6 Aug 2026)")),
 ("mi26-oreshkovo", lambda: touch(34086, fields=dict(tail_number="68", construction_number="34001212083"), note="Ex LII Gromov, held in storage at Oreshkovo; photographed 12 Sep 2026 (russianplanes.net id371483)")),
 # ── notes on existing rows ──
 ("albacete-f1", lambda: touch(30686, note="Inaugurated on the roundabout of Avenida de Espana and Avenida de la Mancha about 10 Jun 2026. One report gives the serial as C.14-86, a single-seat number that conflicts with the two-seat mapping here - unresolved (El Espanol 10 Jun 2026)")),
 ("jesolo-amx", lambda: touch(28388, note="AMX Ghibli ex 51 Stormo, Istrana, on Aeronautica Militare loan to the Comune; placed on the viale del Marinaio roundabout 17 Jul 2026 and inaugurated 28 Jul 2026. MM not published (Comune di Jesolo 28 Jul 2026)")),
 ("su22-sosnowiec", lambda: touch(30286, note="REPORTED MOVED: the Silesian University of Technology donated it to the Muzeum Ratownictwa, Zbroslawice, with the road move planned for the night of 14 Mar 2026. No post-move report found - confirm, then relink (defence24.pl 10 Mar 2026)")),
 ("cherepovets-mig21", lambda: touch(34310, note="Arrived about 3 Aug 2026 as Victory Park's 28th exhibit and opened to the public about 22 Aug 2026, from an air base near Murom - consistent with Savasleyka but not named (cherinfo.ru 3 and 22 Aug 2026)")),
 ("lakehurst-f4", lambda: touch(25606, note="Restored by the Navy Lakehurst Historical Society May 2025 - Jun 2026 in VF-111 Sundowners markings and towed back to the air park 1 Jul 2026 (JB MDL release, Jul 2026)")),
 ("maringa-xavante", lambda: touch(11240, note="Blown off its support 1 Aug 2026 and craned away; restoration announced late Aug 2026. Reports conflict on whether it was remounted on 22 Aug (Maringa Post 1 Aug 2026; Sociedade Militar 28 Aug 2026)")),
 ("pby-collings", lambda: touch(25164, note="Ex PH-PBY (c/n 300, BuNo 2459), flown by Stichting Catalina from Lelystad until it left for the US on 29 May 2019")),
 # ── duplicates ──
 ("del-aviodrome-pby", lambda: delete(29667)),   # = PH-PBY, left 2019, now N459CF (row 25164)
 ("del-ysterplaat-rz", lambda: delete(38260)),   # Mirage III 857 is an R2Z (row 38383)
]

for key, fn in OPS:
    if key in done: continue
    if DRY: print("  [dry]", key); continue
    ok = fn(); print("  ok  " if ok else "  FAIL", key, flush=True)
    if ok:
        done.add(key); DONE_F.write_text("\n".join(sorted(done)))
print("dry run" if DRY else "done")
