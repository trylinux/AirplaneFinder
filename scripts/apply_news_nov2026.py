#!/usr/bin/env python3
"""Apply the 90-day news sweep (29 Aug - 27 Nov 2026) to the live catalogue.

One-off, curated: every operation below traces to a dated article listed in
data/_research/news_2026-11/NEWS_SWEEP_NOTES.md. Only COMPLETED events are
here; announcements live in the notes as a watch list. Resumable via
data/_research/news_2026-11/done.txt; every call is logged to actions.log.

    AIRPLANE_API_KEY=amt_... python3 scripts/apply_news_nov2026.py --dry-run
    AIRPLANE_API_KEY=amt_... python3 scripts/apply_news_nov2026.py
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


def log(tag, *parts):
    with LOG_F.open("a") as f:
        f.write(" ".join([tag] + [str(p) for p in parts]) + "\n")


def get_ac(i):
    s, d = call("GET", f"/aircraft/{i}")
    return (d.get("aircraft") or d) if s == 200 else None


def append_desc(i, note):
    a = get_ac(i)
    old = (a.get("description") or "").strip() if a else ""
    if note in old:
        return old
    return (old.rstrip(".") + ". " if old else "") + note


V = "Vintage Aviation News"
US = dict(operator_country="US", military_civilian="military", aircraft_type="fixed_wing", wing_type="monoplane")

CREATE = [  # (key, museum_id, status, fields)
 ("f117-udvar", 22, "on_display", dict(US, manufacturer="Lockheed", model="F-117", variant="A", tail_number="85-0818",
    model_name="Nighthawk", aircraft_name="The Overachiever", role_type="ground_attack",
    description="Prepared for display at Lockheed Martin Skunk Works, Palmdale; flown to Washington Dulles inside a USAF C-5M on 6 Oct 2026 and opened to the public 21 Oct 2026. The museum's first F-117 (Vintage Aviation News 23 Oct 2026; Air & Space Forces Magazine 18 Oct 2026).")),
 ("tav8b-hickory", 3436, "on_display", dict(US, manufacturer="McDonnell Douglas", model="TAV-8", variant="B", tail_number="164122",
    model_name="Harrier II", role_type="trainer",
    description="Flew in the Harrier Sunset Ceremony at MCAS Cherry Point on 3 Jun 2026; trucked to Hickory 13-14 Oct 2026 and reassembled 15 Oct 2026. On loan from the National Naval Aviation Museum, displayed beside AV-8B+ 164560 (Vintage Aviation News 23 Oct 2026).")),
 ("av8b-annapolis", 3412, "on_display", dict(US, manufacturer="McDonnell Douglas", model="AV-8", variant="B", tail_number="165429",
    model_name="Harrier II", role_type="ground_attack",
    description="Installed outside the stadium in May 2026 and dedicated 8 Nov 2026 to Naval Academy graduates who became Marine aviators. BuNo from the US Navy release of 26 May 2026; on National Naval Aviation Museum loan to the Marine Corps Aviation Association.")),
 ("av8b-nnam", 26, "on_display", dict(US, manufacturer="McDonnell Douglas", model="AV-8", variant="B", tail_number="166288",
    model_name="Harrier II", role_type="ground_attack",
    description="AV-8B+ described as the last Marine Corps-produced Harrier II+. Demilitarised at MCAS Cherry Point and trucked to Pensacola, arriving July 2026; F402 engine shown separately (Vintage Aviation News 21 Sep 2026).")),
 ("flagship-detroit", 167, "on_display", dict(manufacturer="Douglas", model="DC-3", tail_number="NC17334", aircraft_name="Flagship Detroit",
    operator_country="US", military_civilian="civilian", aircraft_type="fixed_wing", wing_type="monoplane", role_type="commercial_transport",
    description="Airworthy American Airlines DC-3, operated by the Flagship Detroit Foundation from 2004. Acquired by the Mid America Flight Museum and flown in on 20 Oct 2026 (Vintage Aviation News 22 Oct 2026).")),
 ("jf86f-estrella", 86, "under_restoration", dict(US, manufacturer="North American", model="F-86", variant="F", tail_number="52-4608",
    model_name="Sabre", role_type="test", aliases=["JF-86F", "N57963"],
    description="Record-setting JF-86F, later civil N57963. Wings and tail reached the museum in 2024; the fuselage arrived 5 Sep 2026 from Gilroy, California, donated by Dean Scott (Vintage Aviation News 22 Sep 2026).")),
 ("yak52-fargo", 3750, "on_display", dict(manufacturer="Yakovlev", model="Yak-52", variant="W", military_civilian="civilian",
    aircraft_type="fixed_wing", wing_type="monoplane", role_type="trainer",
    description="Added to the collection late Aug 2026. No registration published (Valley News Live 31 Aug 2026; General Aviation News 1 Sep 2026).")),
 ("mk30-mof", 24, "on_display", dict(manufacturer="Amazon Prime Air", model="MK30", military_civilian="civilian", aircraft_type="fixed_wing", role_type="drone",
    description="Prototype delivery drone, on permanent display in the Uncrewed Aerial Vehicles exhibit (General Aviation News 10 Nov 2026).")),
 ("f5e-leatherneck", 271, "in_storage", dict(US, manufacturer="Northrop", model="F-5", variant="E", tail_number="73-0932",
    model_name="Tiger II", role_type="fighter",
    description="Ex-Royal Saudi Air Force. Arrived at the museum's Hangar 297 restoration facility on 14 May 2026, being repainted in VMFT-401 aggressor colours. Not on public display - the museum's new building at the Great Park is not yet open (Vintage Aviation News 28 Oct 2026).")),
 ("cornell-nanton", 2711, "in_storage", dict(manufacturer="Fairchild", model="PT-26", tail_number="FV729", model_name="Cornell",
    operator_country="CA", military_civilian="military", aircraft_type="fixed_wing", wing_type="monoplane", role_type="trainer", aliases=["CF-CVO"],
    description="Ex-RCAF, later CF-CVO. Donated by Donald McLean of Lethbridge, owner since 1968, by 20 Oct 2026. To be repainted in BCATP trainer yellow for display; c/n reported as 1097 (Vintage Aviation News 23 Nov 2026).")),
 ("oriole-cradle", 3219, "under_restoration", dict(manufacturer="Curtiss", model="Oriole", military_civilian="civilian",
    aircraft_type="fixed_wing", wing_type="biplane", role_type="private", aliases=["R-197"],
    description="1919 Curtiss Oriole, formerly Argentine R-197; construction number not yet determined. Acquired from Century Aviation, East Wenatchee, and trucked to the museum's restoration hangar late July 2026. Restoration estimated at four to five years (Vintage Aviation News 8 Sep 2026).")),
 ("dakota-aviodrome", 3942, "on_display", dict(manufacturer="Douglas", model="C-47", tail_number="PH-PBA", model_name="Skytrain",
    operator_country="NL", military_civilian="civilian", aircraft_type="fixed_wing", wing_type="monoplane", role_type="transport", aliases=["Dakota", "DC-3"],
    description="Owned by Aviodrome since 1975; flew with the Dutch Dakota Association 1998-2024. New permanent presentation opened 16 Sep 2026: one side in 1944 Market Garden configuration, the other as the post-war Dutch government aircraft (Aviodrome press releases 9 and 17 Sep 2026).")),
 ("mirage571-excenevex", 2342, "on_display", dict(manufacturer="Dassault", model="Mirage III", variant="E", tail_number="571",
    operator_country="FR", military_civilian="military", aircraft_type="fixed_wing", wing_type="monoplane", role_type="fighter",
    description="Arrived by road 30 Oct 2026 from BA 116 Luxeuil, where it had been stored since the closure of the Nancy museum. Single source: Fox Alpha Zoulou heritage round-up, 1 Nov 2026.")),
 ("alouette2165-vannes", 2269, "on_display", dict(manufacturer="Sud Aviation", model="SA 318", variant="C", tail_number="2165", model_name="Alouette II",
    operator_country="FR", military_civilian="military", aircraft_type="rotary_wing", role_type="utility",
    description="Received 18 Sep 2026 by road from Dax, in time for the Vannes airport centenary. Single source: Fox Alpha Zoulou heritage round-up, 1 Nov 2026.")),
 ("iskierka-krakow", 4611, "on_display", dict(manufacturer="PZL-Mielec", model="M26", model_name="Iskierka", military_civilian="civilian",
    aircraft_type="fixed_wing", wing_type="monoplane", role_type="trainer",
    description="Not an ex-service airframe: assembled by the museum's conservation department from parts bought from PZL Mielec in 2010-2011, so it carries no registration. Placed on display in the Main Building 28 Oct 2026 (dlapilota.pl 22 Oct 2026; PAP/dzieje.pl 28 Oct 2026).")),
 ("mi24v-kunovice", 4033, "under_restoration", dict(manufacturer="Mil", model="Mi-24", variant="V", operator_country="CZ",
    military_civilian="military", aircraft_type="rotary_wing", role_type="ground_attack",
    description="On loan from the Vojensky historicky ustav Praha; described as the last Mi-24 to leave the 22nd helicopter base at Namest nad Oslavou. Being assembled for display at Kunovice in Nov 2026; serial not published (zdopravy.cz 17 Nov 2026).")),
 ("mi8ps-kunovice", 4033, "on_display", dict(manufacturer="Mil", model="Mi-8", variant="PS-11", tail_number="0835", construction_number="10835",
    operator_country="CZ", military_civilian="military", aircraft_type="rotary_wing", role_type="transport",
    description="Former government VIP helicopter, on VHU Praha loan; came by road from Praha-Kbely in Aug 2026 (zdopravy.cz 16 Aug and 17 Nov 2026).")),
 ("spacejet-aichi", 4455, "on_display", dict(manufacturer="Mitsubishi", model="SpaceJet", variant="M90", tail_number="JA26MJ",
    operator_country="JP", military_civilian="civilian", aircraft_type="fixed_wing", wing_type="monoplane", role_type="commercial_transport", aliases=["MRJ", "MRJ90"],
    description="Flight test aircraft No. 10. Towed from the final assembly hangar 31 Oct 2026 and moved into the museum 3 Nov 2026. The museum is closed for renovation and reopens 29 Jan 2027, when the aircraft goes on public view (Travel Watch 10 Nov 2026; Aichi Prefecture release 4 Nov 2026).")),
 ("f100-hars", 2854, "on_display", dict(manufacturer="Fokker", model="100", tail_number="VH-NPU", aircraft_name="Meekatharra",
    operator_country="AU", military_civilian="civilian", aircraft_type="fixed_wing", wing_type="monoplane", role_type="commercial_transport",
    description="Ex-QantasLink (Network Aviation), donated and flown Perth-Kalgoorlie-Shellharbour in Aug 2026; open for walk-through from Sept 2026 (Australian Aviation 18 Aug 2026; Illawarra Flame 8 Sep 2026).")),
]

NEW_MUSEUM = ("nitk", dict(name="NITK Surathkal MiG-21 Display", city="Surathkal", state_province="Karnataka", country="India",
    region="Asia", postal_code="575014", address="National Institute of Technology Karnataka, NH66, Surathkal",
    access_type="public", latitude=13.011191, longitude=74.796058),
    "on_display", dict(manufacturer="Mikoyan-Gurevich", model="MiG-21", operator_country="IN", military_civilian="military",
    aircraft_type="fixed_wing", wing_type="monoplane", role_type="trainer",
    description="Two-seat trainer variant, retired from the Indian Air Force; allotted Jan 2026, assembled on site Aug 2026 and unveiled in front of the Main Building 6 Oct 2026. Serial not published. Coordinates are the campus, not a fix on the airframe (News Karnataka 6 Oct 2026; Aaj Tak 7 Oct 2026)."))

RELINK = [  # (key, aircraft_id, old_link, new_museum, status, note appended to description)
 ("b25-nanton", 21309, 21321, 2711, "in_storage", "Given by the Reynolds-Alberta Museum after 30+ years in outdoor storage at Wetaskiwin; trucked to Nanton 23 Oct 2026, in storage awaiting restoration to RCAF colours (Okotoks Online 25 Oct 2026; Vintage Aviation News 23 Nov 2026)"),
 ("varsity-chetton", 15819, 15831, 1975, "under_restoration", "Gifted by the RAF Museum; dismantled at Cosford from 13 Oct 2026 and moved by road to Chetton in Nov 2026, being reassembled (Express & Star; Aviation Gazetteer update log Nov 2026)"),
 ("venom-coltishall", 14709, 14721, 1831, "under_restoration", "Fuselage moved from store at the de Havilland Aircraft Museum, London Colney, to the RAF Coltishall Heritage Centre in early Sep 2026; the WINGS were still at London Colney in Nov 2026 (Vintage Aviation News 16 Nov 2026)"),
 ("pby-eaa", 25164, 25176, 30, "on_display", "On loan from the American Heritage Museum / Collings Foundation to the EAA Aviation Museum, placed in the Eagle Hangar after AirVenture 2026 and expected to stay until summer 2027 - relink to Hudson MA when it returns (Vintage Aviation News 31 Aug and 17 Oct 2026)"),
 ("t6-canopee", 18649, 18661, 2273, "in_storage", "Formerly displayed at the Chateau de Savigny-les-Beaune; reported received by CANOPEE as T-6 Harvard II '88-10675', date not given. Single source: Fox Alpha Zoulou heritage round-up, 1 Nov 2026"),
]

STATUS = [  # (key, link_id, aircraft_id, status, description note or None, link notes or None)
 ("sbd-airzoo", 26401, 26389, "on_display", "Restoration complete; moved to public display in the WWII Wing of the Flight Innovation Center 1 Sep 2026. On National Naval Aviation Museum loan and scheduled to ship to the Flying Leatherneck Aviation Museum, Irvine, in summer 2027 (Vintage Aviation News 7 Sep 2026)", None),
 ("ak803-duxford", 14802, 14790, "under_restoration", "Arrived at the Aircraft Restoration Company, Duxford, 7 Sep 2026 from East Troy, Wisconsin, for restoration to airworthy (Vintage Aviation News 14 Sep 2026)", None),
 ("magister60-ba106", 18408, 18396, "on_display", "Placed on its pedestal by the Conservatoire de l'Air et de l'Espace d'Aquitaine (Fox Alpha Zoulou round-up 1 Oct 2026)", None),
 ("catalina-pointcook", 22234, 22222, "in_storage", "Hull moved into storage during the museum's display upgrade, outer wings at Wangaratta for restoration; not on public view (Vintage Aviation News 10 Nov 2026)", None),
 ("spirit-rhinebeck", 24675, 24663, None, None, "Wintering at the Florida Air Museum, Lakeland: flown down 13 Nov 2026, there through SUN 'n FUN (6-11 Apr 2027). Vintage Aviation News 14 Nov 2026."),
]
# Samuel Oschin Air and Space Center opened 13 Nov 2026 (General Aviation News 17 Nov 2026):
CSC_NOTE = "On public display in the Samuel Oschin Air and Space Center, opened 13 Nov 2026 (General Aviation News 17 Nov 2026)"
CSC = [1996, 2009, 2006, 2008, 2005, 2004, 2003]

PATCH = [  # (key, aircraft_id, fields, description note)
 ("e2c-midway", 2299, dict(variant="C", tail_number="166506"), "Recently retired E-2C (side number 600, ex-VAW-115) lifted onto the flight deck in early Nov 2026. It REPLACED E-2C BuNo 161227, displayed since 2004 and now removed; that airframe's fate rests with the National Naval Aviation Museum (Vintage Aviation News 18 Nov 2026)"),
 ("a1-midway", 2297, dict(tail_number="127922"), "Built as an AD-4W; returned to the ship in May 2026 after restoration by airwing volunteers at NAS North Island (Vintage Aviation News 9 Sep 2026)"),
 ("pby-aviodrome", 29667, dict(tail_number=None), "Identity corrected Nov 2026: this row carried PH-PBA, which is the museum's Dakota, not the Catalina. The Catalina's own registration needs confirming before it is filled in"),
]


def once(key, fn):
    if key in done:
        return
    if DRY:
        print("  [dry]", key); return
    ok = fn()
    print("  ok  " if ok else "  FAIL", key, flush=True)
    if ok:
        done.add(key); DONE_F.write_text("\n".join(sorted(done)))


def create(mid, status, fields):
    body = dict(fields, museum_id=mid, display_status=status)
    s, r = call("POST", "/aircraft", body); log("CREATE", mid, s, json.dumps(r)[:200])
    if s not in (200, 201): print("     ", s, r)
    return s in (200, 201)


def relink(aid, old_link, new_mus, status, note):
    s, r = call("POST", "/exhibits", {"aircraft_id": aid, "museum_id": new_mus, "display_status": status}); log("LINK", aid, new_mus, s)
    if s not in (200, 201): print("     ", s, r); return False
    s2, _ = call("DELETE", f"/exhibits/{old_link}"); log("DEL_LINK", old_link, s2)
    s3, r3 = call("PATCH", f"/aircraft/{aid}", {"description": append_desc(aid, note)}); log("DESC", aid, s3)
    return s2 in (200, 204) and s3 == 200


def status(link, aid, st, note, lnotes):
    body = {}
    if st: body["display_status"] = st
    if lnotes: body["notes"] = lnotes
    s, r = call("PATCH", f"/exhibits/{link}", body); log("STATUS", link, s, body)
    if s != 200: print("     ", s, r); return False
    if note:
        s, r = call("PATCH", f"/aircraft/{aid}", {"description": append_desc(aid, note)}); log("DESC", aid, s)
    return s == 200


def patch(aid, fields, note):
    s, r = call("PATCH", f"/aircraft/{aid}", dict(fields, description=append_desc(aid, note))); log("PATCH", aid, s, json.dumps(r)[:200])
    if s != 200: print("     ", s, r)
    return s == 200


def new_museum():
    key, mus, st, ac = NEW_MUSEUM
    s, r = call("POST", "/museums", mus); log("MUSEUM", s, json.dumps(r)[:200])
    if s not in (200, 201): print("     ", s, r); return False
    mid = (r.get("museum") or r).get("id")
    return create(mid, st, ac)


CSC_LINKS = {2003: 2053, 2006: 2056, 2004: 2054, 2009: 2059, 2005: 2055, 1996: 2046, 2008: 2058}


def csc():
    ok = True
    for aid in CSC:
        ok &= status(CSC_LINKS[aid], aid, "on_display", CSC_NOTE, None)
    return ok


for k, mid, st, f in CREATE: once(k, lambda: create(mid, st, f))
once(NEW_MUSEUM[0], new_museum)
for k, aid, ol, nm, st, note in RELINK: once(k, lambda: relink(aid, ol, nm, st, note))
for k, link, aid, st, note, ln in STATUS: once(k, lambda: status(link, aid, st, note, ln))
once("csc-open", csc)
for k, aid, f, note in PATCH: once(k, lambda: patch(aid, f, note))
print("done" if not DRY else "dry run - nothing written")
