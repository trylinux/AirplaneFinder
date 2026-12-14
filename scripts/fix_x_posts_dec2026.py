#!/usr/bin/env python3
"""Reconcile the catalogue with 16 X/Twitter sightings checked 1 Dec 2026.

Background and per-row evidence: data/X_POSTS_CHECK_DEC2026.md

Dry run by default (prints the diff for every record). Apply with --apply.
Needs AIRPLANE_API_KEY (readwrite).

Safe to re-run: aliases are merged with whatever is live, citations are
appended only if not already present, and scalar fields are set to fixed
values, so a second run is a no-op.
"""
import argparse, json, os, sys, urllib.parse, urllib.request, urllib.error

BASE = os.environ.get("AIRPLANE_BASE", "https://airplane.museum")

FIXES = {
    # Pearl Harbor Aviation Museum A6M2. The Mitsubishi manufacture number
    # 5356 was stored as the TAIL and an unsourced 4461 as the c/n; the
    # description claimed BII-120, which is the Niihau Zero's code (row 7950).
    # Photos (airhistory 2013, X post Nov 2026) show it painted EII-102.
    4412: {
        "fields": {
            "tail_number": "",
            "construction_number": "5356",
            "description": (
                "A composite rebuild around Mitsubishi manufacture number 5356; parts of "
                "other wrecks are also reported, including c/n 5451 for the forward fuselage "
                "and c/n 5355. The forward section was recovered at Balalae in the Solomons "
                "in 1968 and the aircraft was rebuilt by Bob Diemert in Canada. It was later "
                "registered N58245 and flown by the Confederate Air Force marked EII-142.\n\n"
                "It is painted as EII-102 and displayed in Hangar 37. It is not the Niihau "
                "Zero (manufacture number 2266, tail code BII-120), whose wreckage is shown "
                "separately in the same hangar."
            ),
        },
        "add_aliases": ["EII-102", "EII102", "EII-142", "EII142"],
        "add_sources": [
            {"source": "airhistory-net", "url": "https://airhistory.net/photo/95803/EII-102",
             "title": "A6M2 c/n 5356 painted EII-102, Dec 2013", "source_date": "2013-12"},
        ],
    },
    # The Niihau Zero wreckage: record its manufacture number.
    7950: {
        "fields": {"construction_number": "2266"},
        "add_aliases": ["BII-120", "BII120", "Niihau Zero"],
        "add_sources": [
            {"source": "ref-pacific-wrecks",
             "url": "https://pacificwrecks.com/restore/usa/pearl-harbor-aviation-museum.html",
             "title": "A6M2 manufacture number 2266, tail BII-120"},
        ],
    },
    # National WWII Museum C-47A: the museum DOES publish the serial.
    26012: {
        "fields": {
            "tail_number": "42-93096",
            "description": (
                "Suspended in the Louisiana Memorial Pavilion. The museum gives its serial as "
                "42-93096, an Oklahoma City-built C-47A delivered on 8 April 1944 that flew "
                "the major European airborne operations; it later appeared in the film A "
                "Bridge Too Far and joined the collection in 2006. Aerial Visuals identifies "
                "it as C-47A-20-DK construction number 12970, formerly Finnish Air Force "
                "DO-12 and formerly civil N58NA."
            ),
        },
        "add_aliases": ["096"],
        "add_sources": [
            {"source": "museum-3504", "url": "https://www.nationalww2museum.org/node/662",
             "title": "C-47 42-93096"},
        ],
    },
    # Museum of Flight 737-130: the first 737, NASA 515, had no identity.
    6397: {
        "fields": {
            "tail_number": "N515NA",
            "construction_number": "19437",
            "aircraft_name": "NASA 515",
            "description": (
                "The first Boeing 737 built (line number 1), first flown on 9 April 1967. "
                "Boeing used it as a flight-test aircraft before selling it to NASA in 1974, "
                "where it flew from Langley Research Center as the Transport Systems Research "
                "Vehicle, NASA 515. It has been at the Museum of Flight since September 2003 "
                "and is the last surviving 737-100."
            ),
        },
        "add_aliases": ["NASA515", "N515NA"],
        "add_sources": [
            {"source": "museum-24", "url": "https://museumofflight.org/aircraft/boeing-737-130",
             "title": "Boeing 737-130"},
            {"source": "wikipedia", "url": "https://en.wikipedia.org/wiki/NASA_515",
             "title": "NASA 515"},
        ],
    },
    # Museum of Aviation P-40N: a TP-40N two-seat conversion in P-40E markings.
    24867: {
        "fields": {
            "description": (
                "On USAF loan from the National Museum of the USAF, and listed in the loan "
                "register as P-40N 42-105927. The serial checks against the P-40N FY42 block. "
                "Built as a P-40N, it was later converted to a two-seat TP-40N trainer, and it "
                "is marked as a shark-mouthed P-40E flown by Col. Robert L. Scott Jr. of the "
                "23rd Fighter Group. It was logged indoors in the Eagle Building on 15 "
                "October 2022."
            ),
        },
        "add_aliases": ["TP-40N", "TP40N"],
        "add_sources": [
            {"source": "warbird-registry",
             "url": "https://warbirdregistry.org/p40registry/p40-42105927.html",
             "title": "TP-40N 42-105927"},
        ],
    },
    # Pima HH-60G: an HH-60G is a Pave Hawk, matching the other two HH-60G rows.
    5267: {"fields": {"model_name": "Pave Hawk"}, "add_aliases": [], "add_sources": []},
    # Edwards F-16XL ship 1 flew for NASA as 849.
    823: {
        "fields": {
            "description": (
                "The first of the two F-16XLs, a single-seater first flown on 3 July 1982. "
                "NASA Dryden flew it from 1988 as NASA 849; it was retired in 2009 and is "
                "displayed at the museum."
            ),
        },
        "add_aliases": ["NASA 849", "NASA849", "N849NA"],
        "add_sources": [
            {"source": "museum-67", "url": "https://flighttestmuseum.org/general-dynamics-f-16xl/",
             "title": "General Dynamics F-16XL"},
        ],
    },
    # Tulsa A-10: the serial IS published (museum's own fundraising page).
    7560: {
        "fields": {
            "tail_number": "78-0591",
            "description": (
                "Acquired in 2026 through the museum's Operation Warthog campaign and dedicated "
                "on 16 April 2026, it stands outdoors as a gateway guardian. A 1978-built "
                "airframe, 78-0591 flew in Operation Desert Storm."
            ),
        },
        "add_aliases": [],
        "add_sources": [
            {"source": "museum-229",
             "url": "https://www.gofundme.com/f/a-warriors-journey-home-the-a10-warthog-comes-to-tulsa",
             "title": "A-10 78-0591 (museum fundraiser)"},
        ],
    },
    # NNAM TH-57C: 162688 is outside every TH-57C BuNo block (162666-162686);
    # the museum's TH-57 is the last training airframe, 162668 / E-106.
    6006: {
        "fields": {
            "tail_number": "162668",
            "description": (
                "The last TH-57 in Navy pilot training, side number E-106 of Training Air Wing "
                "Five. It made its final flight from NAS Whiting Field to the museum on 19 "
                "September 2025, and the type's sundown ceremony was held here on 27 January 2026."
            ),
        },
        "add_aliases": ["E-106"],
        "add_sources": [
            {"source": "dvids", "url": "https://www.dvidshub.net/news/556973",
             "title": "TH-57 final landing at the National Naval Aviation Museum",
             "source_date": "2026-01-28"},
        ],
    },
    # NMUSAF NC-131H TIFS: serial was blank.
    4240: {
        "fields": {
            "tail_number": "53-7793",
            "description": (
                "The Total In-Flight Simulator, converted from C-131B 53-7793 and flown for the "
                "Air Force by Calspan. The last C-131 in the USAF inventory, it was flown to the "
                "museum on 7 November 2008."
            ),
        },
        "add_aliases": ["N793VS"],
        "add_sources": [
            {"source": "airhistory-net", "url": "https://www.airhistory.net/photo/830865/N793VS",
             "title": "NC-131H TIFS 53-7793 / N793VS"},
        ],
    },
    # NASM (Mall) XP-59A: serial was blank.
    25330: {
        "fields": {"tail_number": "42-108784", "construction_number": "27-1"},
        "add_aliases": [],
        "add_sources": [
            {"source": "wikipedia", "url": "https://en.wikipedia.org/wiki/Bell_P-59_Airacomet",
             "title": "Bell P-59 Airacomet: surviving aircraft"},
        ],
    },
    # Dakota Territory P-51D: give it its name.
    27020: {
        "fields": {
            "aircraft_name": "Little Horse",
            "description": (
                "A P-51D-30-NT, 45-11586 (c/n 124-48339), later converted to a two-seat TP-51D "
                "and restored in 2005 as N51PE \"Little Horse\". It is airworthy and may be away "
                "during the summer show season."
            ),
        },
        "add_aliases": ["TP-51D", "TP51D"],
        "add_sources": [
            {"source": "ref-mustangsmustangs",
             "url": "https://mustangsmustangs.com/p-51/survivors/serial/45-11586",
             "title": "45-11586 N51PE Little Horse"},
        ],
    },
    # Nanton B-25: 108-37520 is a c/n for the 44-31xxx block; 44-86726 is 108-47480.
    21309: {
        "fields": {"construction_number": "108-47480"},
        "desc_replace": [("108-37520", "108-47480")],
        "add_aliases": [],
        "add_sources": [
            {"source": "airhistory-net", "url": "https://airhistory.net/photo/317297/5237",
             "title": "B-25J Mitchell Mk.3PT 5237, c/n 108-47480"},
        ],
    },
    # B-24J 44-48781: no longer on display at Barksdale; being dismantled and
    # restored for the Mighty Eighth museum. Link status changed in LINK_FIXES.
    25992: {
        "fields": {
            "aircraft_name": "Rupert the Roo II",
            "description": (
                "A Ford Willow Run-built B-24J-20-FO, construction number 3636, displayed at "
                "Barksdale for more than 30 years, latterly as 'Rupert the Roo II'. It has been "
                "reallocated, on loan from the National Museum of the USAF, to the National "
                "Museum of the Mighty Eighth Air Force. Disassembly and restoration began in "
                "February 2026 and the museum expects it to arrive in Pooler in early spring 2027."
            ),
        },
        "add_aliases": [],
        "add_sources": [
            {"source": "museum-3288", "url": "https://www.mightyeighth.org/b-24-liberator/",
             "title": "A Liberator's Journey", "source_date": "2026-07"},
        ],
    },
}

# Exhibit links whose display status no longer matches where the airframe is.
LINK_FIXES = {
    # aircraft_id: (museum_id, display_status, notes)
    25992: (47, "under_restoration",
            "Being dismantled and restored for the National Museum of the Mighty Eighth Air "
            "Force (Pooler, GA); not on display. Relink to museum 3288 when it arrives."),
}

# New airframes the posts show that the catalogue lacks. "find" is how a
# re-run recognises the record already exists.
CREATES = [
    {"find": {"q": "43-52436"},
     "record": {
        "manufacturer": "Convair", "model": "XC-99", "tail_number": "43-52436",
        "military_civilian": "military", "role_type": "transport", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "US", "year_built": 1947,
        "aliases": ["XC99", "C-99"],
        "description": (
            "The only XC-99 built, a cargo derivative of the B-36 first flown on 23 November "
            "1947. After decades parked at Kelly AFB, Texas, it was dismantled in 2004 and moved "
            "in pieces to the museum. It is not part of the public display."),
        "museum_id": 20, "display_status": "in_storage"},
     "sources": [{"source": "wikipedia", "url": "https://en.wikipedia.org/wiki/Convair_XC-99",
                  "title": "Convair XC-99"}]},
    {"find": {"q": "F-GSTD"},
     "record": {
        "manufacturer": "Airbus", "model": "A300-600ST", "model_name": "Beluga",
        "tail_number": "F-GSTD", "construction_number": "776",
        "military_civilian": "civilian", "role_type": "freighter", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "FR", "year_built": 1998,
        "aliases": ["BelugaST", "Beluga ST", "Super Transporter", "Tango Delta", "A300600ST"],
        "description": (
            "BelugaST number 4. Retired from Airbus's component-transport fleet in 2025, it was "
            "moved from the Airbus flight line to the museum in June 2026 and has been visible "
            "to visitors from outside since 25 June 2026; the cargo hold is to open later."),
        "museum_id": 2257, "display_status": "on_display"},
     "sources": [{"source": "museum-2257",
                  "url": "https://metropole.toulouse.fr/actualites/un-beluga-aeroscopia",
                  "title": "Un Beluga a aeroscopia"}]},
    {"find": {"q": "162159"},
     "record": {
        "manufacturer": "Grumman", "model": "C-2", "variant": "A", "model_name": "Greyhound",
        "tail_number": "162159", "military_civilian": "military", "role_type": "transport",
        "aircraft_type": "fixed_wing", "wing_type": "monoplane", "operator_country": "US",
        "aliases": ["Rawhide 40", "C2A", "C2"],
        "description": (
            "The last C-2A in Navy service, Rawhide 40 of VRC-40. It made the type's final "
            "in-service flight from Norfolk to NAS Pensacola on 28 July 2026, joining the Blue "
            "Angels for a flypast, and was handed to the museum, which plans to display it "
            "from 2027."),
        "museum_id": 26, "display_status": "under_restoration"},
     "sources": [{"source": "vintage-aviation-news",
                  "url": "https://vintageaviationnews.com/aviation-museum-news/valiant-air-command-welcomes-c-2a-greyhound-as-navy-retires-type.html",
                  "title": "Valiant Air Command welcomes C-2A Greyhound as Navy retires type"},
                 {"source": "dvids", "url": "https://www.dvidshub.net/news/570994",
                  "title": "C-2A Greyhound's six decades of service ends at NAS Pensacola"}]},
    {"find": {"q": "N511WC"},
     "record": {
        "manufacturer": "Douglas", "model": "World Cruiser", "model_name": "World Cruiser",
        "aircraft_name": "Seattle II", "tail_number": "N511WC",
        "military_civilian": "civilian", "role_type": "experimental", "aircraft_type": "fixed_wing",
        "wing_type": "biplane", "operator_country": "US",
        "aliases": ["Douglas World Cruiser", "DWC"],
        "description": (
            "A full-scale flying replica of the 1924 Douglas World Cruiser, scratch-built by "
            "Robert Dempster. After appearing at EAA AirVenture 2026 it went on loan to the "
            "museum for at least a year. A replica, not an original airframe."),
        "museum_id": 30, "display_status": "on_display"},
     "sources": [{"source": "vintage-aviation-news",
                  "url": "https://vintageaviationnews.com/vintage-aviation/douglas-world-cruiser-replica-makes-oshkosh-debut.html",
                  "title": "Douglas World Cruiser replica makes Oshkosh debut"}]},
    {"find": {"museum_id": 30, "designation": "1912 Monoplane"},
     "record": {
        "manufacturer": "Epps", "model": "1912 Monoplane", "model_name": "Epps Monoplane",
        "military_civilian": "civilian", "role_type": "experimental", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane",
        "description": (
            "A replica of the 1912 open-cockpit, wire-braced monoplane designed by Ben T. Epps, "
            "Georgia's first aviator, added to the museum in October 2026. A replica, not an "
            "original airframe."),
        "museum_id": 30, "display_status": "on_display"},
     "sources": [{"source": "museum-30",
                  "url": "https://generalaviationnews.com/2026/11/12/eaa-aviation-museum-adds-six-historic-aircraft/",
                  "title": "EAA Aviation Museum adds six historic aircraft"}]},
]


def call(method, path, key=None, body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "AirplaneFinder-fix/1.0")
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")


_slug_ok = {}


def source_exists(slug):
    if slug not in _slug_ok:
        st, res = call("GET", "/api/v1/sources?q=" + urllib.parse.quote(slug))
        _slug_ok[slug] = st == 200 and any(r["slug"] == slug for r in res["results"])
        if not _slug_ok[slug]:
            print(f"   !! source slug {slug!r} not registered; citation skipped")
    return _slug_ok[slug]


def put_sources(aid, current, add, key, apply):
    add = [s for s in add if source_exists(s["source"])]
    have = {(c["source"], c.get("url")) for c in current}
    add = [s for s in add if (s["source"], s["url"]) not in have]
    if not add:
        return 0, 0
    if not apply:
        return len(add), 0
    keep = [{"source": c["source"], "url": c.get("url"), "title": c.get("title"),
             "source_date": c.get("source_date"), "basis": c["basis"]}
            for c in sorted(current, key=lambda c: c["position"])]
    st, res = call("PUT", f"/api/v1/aircraft/{aid}/sources", key,
                   {"sources": keep + [dict(s, basis="record") for s in add]})
    print(f"   SOURCES {st}" + ("" if st == 200 else f" {res}"))
    return len(add), int(st != 200)


def find_existing(find):
    if "q" in find:
        st, res = call("GET", "/api/v1/aircraft/search?per_page=20&q=" + urllib.parse.quote(find["q"]))
        hits = [a for a in res.get("results", []) if a.get("tail_number") == find["q"]]
        return hits[0]["id"] if hits else None
    st, res = call("GET", f"/api/v1/museums/{find['museum_id']}")
    for row in res.get("aircraft", []):
        a = row.get("aircraft", row)
        if a.get("full_designation") == find["designation"] or a.get("model") == find["designation"]:
            return a["id"]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    key = os.environ.get("AIRPLANE_API_KEY") or os.environ.get("AIRPLANE_KEY")
    if args.apply and not key:
        sys.exit("AIRPLANE_API_KEY is not set")
    failures = 0

    print("## Field fixes")
    for aid, fix in FIXES.items():
        st, cur = call("GET", f"/api/v1/aircraft/{aid}")
        if st != 200:
            print(f"!! {aid}: GET {st}"); failures += 1; continue
        a = cur["aircraft"]
        fields = dict(fix.get("fields", {}))
        desc = a.get("description") or ""
        for old, new in fix.get("desc_replace", []):
            if old in desc:
                fields["description"] = desc = desc.replace(old, new)
        patch = {}
        for f, v in fields.items():
            if (a.get(f) or "") != v:
                patch[f] = v
                print(f"  {aid} {f}: {a.get(f)!r} -> {v!r}")
        aliases = list(a["aliases"])
        new = [x for x in fix.get("add_aliases", []) if x not in aliases]
        if new:
            patch["aliases"] = aliases + new  # PATCH replaces the whole list
            print(f"  {aid} aliases +{new}")
        n_src, _ = put_sources(aid, cur["sources"], fix.get("add_sources", []), key, False)
        print(f"== {aid} {a['full_designation']}: {len(patch)} field change(s), {n_src} new source(s)")
        if not args.apply:
            continue
        if patch:
            st, res = call("PATCH", f"/api/v1/aircraft/{aid}", key, patch)
            print(f"   PATCH {st}" + ("" if st == 200 else f" {res}"))
            failures += st != 200
        failures += put_sources(aid, cur["sources"], fix.get("add_sources", []), key, True)[1]

    print("## Display-status fixes")
    for aid, (mid, status, notes) in LINK_FIXES.items():
        st, cur = call("GET", f"/api/v1/aircraft/{aid}")
        link = next((m for m in cur["museums"] if m["id"] == mid), None)
        if not link:
            print(f"!! {aid}: no link to museum {mid}"); failures += 1; continue
        if link["display_status"] == status and (link.get("notes") or "") == notes:
            print(f"== {aid} @ {mid}: already {status}"); continue
        print(f"== {aid} @ {link['name']}: {link['display_status']} -> {status}")
        if args.apply:
            st, res = call("PATCH", f"/api/v1/exhibits/{link['link_id']}", key,
                           {"display_status": status, "notes": notes})
            print(f"   PATCH {st}" + ("" if st == 200 else f" {res}"))
            failures += st != 200

    print("## New records")
    for c in CREATES:
        rec = c["record"]
        label = f"{rec['manufacturer']} {rec['model']} {rec.get('tail_number') or ''}".strip()
        existing = find_existing(c["find"])
        if existing:
            print(f"== {label}: already present as {existing}"); continue
        print(f"== {label}: CREATE at museum {rec['museum_id']} ({rec['display_status']})")
        if not args.apply:
            continue
        st, res = call("POST", "/api/v1/aircraft", key, rec)
        print(f"   POST {st}" + ("" if st == 201 else f" {res}"))
        if st != 201:
            failures += 1; continue
        failures += put_sources(res["id"], [], c["sources"], key, True)[1]

    print("dry run only; re-run with --apply" if not args.apply else f"done, {failures} failure(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
