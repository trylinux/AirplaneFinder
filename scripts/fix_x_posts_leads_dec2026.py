#!/usr/bin/env python3
"""Apply the verified leads from the 8 Dec 2026 X-posts sheet.

Leads:    data/X_POSTS_LEADS_DEC2026.md
Evidence: data/X_POSTS_VERIFIED_DEC2026.md (one line per record, with source)

Dry run by default (prints the diff for every record). Apply with --apply.
Needs AIRPLANE_API_KEY. Field fixes, exhibit links and new records need a
readwrite key; registering the five new sources and removing the two old
exhibit links (the relinks) need an admin key. Without admin the script says
what it could not do and carries on.

Safe to re-run: aliases are merged with whatever is live, citations are
appended only if not already present, scalar fields are set to fixed values,
relinks check the live links first, and creates look the record up first.
"""
import argparse, json, os, sys, urllib.parse, urllib.request, urllib.error

BASE = os.environ.get("AIRPLANE_BASE", "https://airplane.museum")

# Sources cited below that the registry does not hold yet (admin key).
NEW_SOURCES = [
    {"slug": "ref-key-aero", "name": "Key.Aero", "kind": "news",
     "homepage_url": "https://www.key.aero/"},
    {"slug": "ref-krdo", "name": "KRDO NewsChannel 13", "kind": "news",
     "homepage_url": "https://krdo.com/"},
    {"slug": "ref-vanguardia-mx", "name": "Vanguardia", "kind": "news",
     "homepage_url": "https://vanguardia.com.mx/"},
    {"slug": "ref-adn40", "name": "ADN40", "kind": "news",
     "homepage_url": "https://www.adn40.mx/"},
    {"slug": "ref-rod-bearden", "name": "Rod's Aviation Photos", "kind": "other",
     "homepage_url": "https://www.rodbearden.com/"},
    {"slug": "ref-airmuseums-uk", "name": "airmuseums.co.uk", "kind": "other",
     "homepage_url": "https://airmuseums.co.uk/"},
]

FIXES = {
    # ── Moves ──────────────────────────────────────────────────────────────
    # Harrier T.4N XW268 left City of Norwich for Flixton on 16 Oct 2026.
    # The link itself moves in RELINKS.
    14544: {
        "fields": {
            "construction_number": "212007",
            "description": (
                "Built as a Harrier T.2 in 1970, later converted to T.4 and then to T.4N "
                "for the Royal Navy, where it flew with 899 Naval Air Squadron as '720'. "
                "It was damaged in a heavy landing at Yeovilton on 27 June 1994, stripped "
                "for spares and sold as scrap. A private owner recovered it in 2008 and "
                "kept it at the City of Norwich Aviation Museum, where restoration began. "
                "It arrived at the Norfolk and Suffolk Aviation Museum, Flixton, on "
                "16 October 2026."
            ),
        },
        "add_aliases": ["720"],
        "add_sources": [
            {"source": "museum-1839", "url": "https://aviationmuseum.site/",
             "title": "NASAM blog: Special Update - Arrival of XW268",
             "source_date": "2026-10"},
            {"source": "thunder-and-lightnings",
             "url": "https://www.thunder-and-lightnings.co.uk/harrier/survivor.php?id=1382",
             "title": "Harrier survivor XW268"},
        ],
    },
    # SBD-4 10508 went from Castle's store to USS Hornet in Sept 2026.
    370: {
        "fields": {
            "description": (
                "On loan from the National Naval Aviation Museum. The fuselage and tail "
                "are BuNo 10508; the wings come from other aircraft. It spent more than "
                "twenty years outdoors in a yard in Kansas and was later held in store at "
                "Castle Air Museum. The parts arrived aboard USS Hornet in September "
                "2026, where the museum's volunteers are restoring it for display in the "
                "hangar bay."
            ),
        },
        "add_aliases": ["NZ5021"],
        "add_sources": [
            {"source": "museum-58", "url": "https://uss-hornet.org/exhibits/sbd-4-dauntless/",
             "title": "SBD-4 Dauntless Bu.No.10508", "source_date": "2026-10"},
            {"source": "vintage-aviation-news",
             "url": "https://vintageaviationnews.com/aviation-museum-news/combat-veteran-sbd-4-dauntless-comes-aboard-uss-hornet.html",
             "title": "Combat-Veteran SBD-4 Dauntless Comes Aboard USS Hornet",
             "source_date": "2026-10"},
        ],
    },

    # ── Identity fills ─────────────────────────────────────────────────────
    # DeLand's Tomcat: the row said the BuNo was uncorroborated. It is not.
    10164: {
        "fields": {
            "variant": "B",
            "tail_number": "161426",
            "construction_number": "436",
            "description": (
                "Delivered to VF-143 as an F-14A in August 1982 and rebuilt to F-14B "
                "standard in 1998. It also served with VF-103 and finally VF-101, whose "
                "markings and side number 103 it wears. It was flown to DeLand on "
                "31 May 2005."
            ),
        },
        "add_aliases": ["F-14B", "F14B", "AD-103", "F-14A+"],
        "add_sources": [
            {"source": "airhistory-net", "url": "https://www.airhistory.net/photo/670359/161426",
             "title": "F-14B 161426 / AD-103, c/n 436"},
            {"source": "ref-f-14-association",
             "url": "http://www.f-14association.com/images/display/display-161426.htm",
             "title": "Deland Naval Air Station Museum: 161426"},
        ],
    },
    913: {
        "fields": {"tail_number": "163271"},
        "add_aliases": ["85-1372"],
        "add_sources": [
            {"source": "silverhawk",
             "url": "https://www.silverhawkauthor.com/post/warplanes-of-the-usa-california-santa-rosa-pacific-coast-air-museum",
             "title": "F-16N BuNo 163271, ex USAF 85-1372"},
        ],
    },
    # NNAM: three rows with no identity, and the F-14D's published BuNo.
    6015: {
        "fields": {
            "tail_number": "66261",
            "description": (
                "BuNo 66261, accepted by the Navy in September 1945 and put straight into "
                "storage at Litchfield Park. It returned to service in 1952 as a P4Y-2G "
                "and was later civil-registered N7682C and N2870G. Hawkins and Powers of "
                "Greybull, Wyoming, donated it to the museum, where it arrived in 1983. "
                "It is displayed as 66304 'V514'. Damaged by Hurricane Ivan in 2004."
            ),
        },
        "add_aliases": ["66304", "V514", "N7682C", "N2870G", "P4Y-2G"],
        "add_sources": [
            {"source": "silverhawk",
             "url": "https://silverhawkauthor.com/aviation/aviation-united-states-of-america/warplanes-of-the-usa-consolidated-pb4y-2-privateer/",
             "title": "PB4Y-2 BuNo 66261, National Naval Aviation Museum"},
        ],
    },
    6062: {
        "fields": {"tail_number": "80373"},
        "add_aliases": ["F7F-3", "F7F3", "N7654C"],
        "add_sources": [
            {"source": "ref-rod-bearden",
             "url": "https://www.rodbearden.com/US2018/Pensacola%20Navy%20Museum/Index.htm",
             "title": "National Naval Aviation Museum, 2018: F7F-3 80373 '12', ex N7654C",
             "source_date": "2018"},
        ],
    },
    6087: {
        "fields": {"construction_number": "5128"},
        "add_aliases": ["N1K2-J", "N1K2J", "343-19", "A343-19"],
        "add_sources": [
            {"source": "ref-airmuseums-uk", "url": "https://airmuseums.co.uk/aircraft",
             "title": "N1K2-J c/n 5128 'A343-19'"},
        ],
    },
    6069: {
        "fields": {"tail_number": "161159"},
        "add_aliases": [],
        "add_sources": [
            {"source": "naval-history-heritage",
             "url": "https://www.history.navy.mil/content/history/museums/nnam/explore/collections/aircraft/f/f-14d-tomcat.html",
             "title": "F-14D Tomcat, Bureau Number 161159"},
        ],
    },
    # Shearwater: 12431 is the one serial every source agrees on. The second
    # Sea King row stays blank (12401 and 12441 are both reported there).
    21420: {
        "fields": {
            "variant": "A",
            "tail_number": "12431",
            "construction_number": "61-338",
            "description": (
                "CH-124A 12431, delivered to the Royal Canadian Navy as 4031 and built in "
                "Canada by United Aircraft. It flew with HS 50, 423 and 443 Squadrons and "
                "is displayed in the markings it wore at retirement."
            ),
        },
        "add_aliases": ["4031", "CH-124A", "CH124A"],
        "add_sources": [
            {"source": "caspir",
             "url": "https://caspir.warplane.com/aircraft/serial-search/aircraft-no/200000416",
             "title": "Sea King CH-124A serial 4031 / 12431"},
            {"source": "abpic",
             "url": "https://abpic.co.uk/pictures/model/Sikorsky%20CH-124A%20Sea%20King",
             "title": "12431 at Shearwater Aviation Museum, 8 Aug 2022", "source_date": "2022-08"},
        ],
    },
    # Madrid's Catalina is an ex-US Navy aircraft in Spanish colours; the row
    # described it as a Spanish Air Force machine and held the paint as its tail.
    30712: {
        "fields": {
            "tail_number": "46596",
            "description": (
                "Built for the US Navy in 1944 as BuNo 46596. It never served in Spain: "
                "it is painted as DR.1-1 '74-21', the Spanish Air Force's only PBY-5A. "
                "It carries the taller fin of a PBY-6A, fitted in 1967, and is sometimes "
                "listed as that variant."
            ),
        },
        "add_aliases": ["DR.1-1", "DR1-1", "74-21", "BuNo 46596"],
        "add_sources": [
            {"source": "eurodemobbed",
             "url": "https://www.eurodemobbed.org.uk/locations.php?location=1346",
             "title": "Cuatro Vientos Museum: 46596, 'DR.1-1' 74-21", "source_date": "2026-04"},
            {"source": "airhistory-net",
             "url": "https://www.airhistory.net/photo/965126/DR-1-1/74-21",
             "title": "PBY-5A ex US Navy 46596 displayed as DR.1-1", "source_date": "2026-08"},
        ],
    },
    # Shannon's DC-3 is N28AA; N139PB (the post's identity) is its PBA-era mark.
    10264: {
        "fields": {
            "variant": "A",
            "tail_number": "N28AA",
            "construction_number": "2239",
            "description": (
                "Built in June 1940 and first registered NC25666. Provincetown-Boston "
                "Airline flew it as N139PB from 1978, latterly on Eastern Express "
                "services, until 1988. It was later restored and flown as 'Stars and "
                "Stripes' by Ron Alexander, and the museum bought it and flew it to "
                "Shannon Airport on 6 January 2021."
            ),
        },
        "add_aliases": ["N139PB", "N25666", "NC25666", "DC-3A"],
        "add_sources": [
            {"source": "aerial-visuals",
             "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=52423",
             "title": "DC-3A c/n 2239, N28AA, Shannon Air Museum"},
            {"source": "airhistory-net", "url": "https://www.airhistory.net/photo/673381/N28AA",
             "title": "N28AA at Shannon Air Museum, 29 Dec 2023", "source_date": "2023-12"},
        ],
    },
    # Aliases for painted or earlier identities, plus construction numbers.
    6425: {
        "fields": {"construction_number": "1368"},
        "add_aliases": ["NC13711", "N13711", "DC-2-118B"],
        "add_sources": [
            {"source": "vintage-aviation-news",
             "url": "https://vintageaviationnews.com/warbird-articles/adams-profile-reports-douglas-dc-2-n13711.html",
             "title": "Douglas DC-2 N1934D, displayed as TWA NC13711"},
        ],
    },
    6426: {
        "fields": {"construction_number": "2245"},
        "add_aliases": ["NC91008", "N91008", "NC15591", "DC-3-277C"],
        "add_sources": [
            {"source": "airhistory-net", "url": "https://www.airhistory.net/airframe/9018/2245",
             "title": "DC-3-277C c/n 2245, N138D, displayed as NC91008"},
        ],
    },
    4418: {
        "fields": {"construction_number": "46501"},
        "add_aliases": ["G-BELO", "N183AT", "G-GCAL", "N10DC", "N101AA"],
        "add_sources": [
            {"source": "airhistory-net", "url": "https://www.airhistory.net/photo/604563/G-BELO",
             "title": "DC-10-10 c/n 46501 / line no. 2: registration history"},
        ],
    },
    37939: {
        "fields": {
            "description": (
                "Nose section only. Built in 1970 for Court Line as G-AXMH, it flew with "
                "Dan-Air as G-BDAS from 1975 and British World Airlines as G-OBWB from "
                "1992, then went to Albarka Air of Nigeria as 5N-BBP in 2000. It was "
                "stored at Luqa and broken up in early 2006, when the nose came to the "
                "museum."
            ),
        },
        "add_aliases": ["G-BDAS", "G-AXMH", "G-OBWB"],
        "add_sources": [
            {"source": "airhistory-net",
             "url": "https://www.airhistory.net/collection/37/Malta-Aviation-Museum",
             "title": "5N-BBP, c/n 202, ex G-OBWB, G-BDAS, G-AXMH"},
        ],
    },
    # Liberty's second Tri-Motor is N9684 (5-AT-40); the row held N9667.
    8465: {
        "fields": {
            "tail_number": "N9684",
            "construction_number": "5-AT-40",
            "description": (
                "Ford 5-AT-B N9684, airframe 5-AT-40, built in 1929 and flown by Island "
                "Airlines between Port Clinton and the Lake Erie islands from 1946 to "
                "1952. The Tri-Motor Heritage Foundation and EAA Chapter 1247 have been "
                "rebuilding it to fly in the museum's hangar; it made its first engine "
                "runs outside the museum in autumn 2026."
            ),
        },
        "drop_aliases": ["NC9667"],
        "add_aliases": ["NC9684", "5-AT-40"],
        "add_sources": [
            {"source": "vintage-aviation-news",
             "url": "https://vintageaviationnews.com/vintage-aviation/tri-motor-heritage-foundations-ford-tri-motor-completes-first-engine-runs-at-the-liberty-aviation-museum.html",
             "title": "Tri-Motor Heritage Foundation's Ford Tri-Motor completes first engine runs",
             "source_date": "2026-10"},
        ],
    },
    # USS Hornet rows the same sources identify.
    1922: {
        "fields": {"tail_number": "55052"},
        "add_aliases": [],
        "add_sources": [
            {"source": "eurodemobbed",
             "url": "http://www.eurodemobbed.org.uk/locations.php?location=6280",
             "title": "Alameda - USS Hornet", "source_date": "2024-03"},
        ],
    },
    1925: {
        "fields": {"tail_number": "124915"},
        "add_aliases": [],
        "add_sources": [
            {"source": "eurodemobbed",
             "url": "http://www.eurodemobbed.org.uk/locations.php?location=6280",
             "title": "Alameda - USS Hornet", "source_date": "2024-03"},
        ],
    },
}

# Airframes that moved. The new link is created first (readwrite); the old
# one is then removed (admin). aircraft_id: (from_museum, to_museum, status, notes)
RELINKS = {
    14544: (1828, 1839, "under_restoration",
            "Arrived from the City of Norwich Aviation Museum on 16 October 2026."),
    370: (43, 58, "under_restoration",
          "On loan from the National Naval Aviation Museum. Arrived from Castle Air "
          "Museum's store in September 2026."),
}

# New airframes. "find" is how a re-run recognises the record already exists.
CREATES = [
    {"find": {"q": "XX285"},
     "record": {
        "manufacturer": "British Aerospace", "model": "Hawk", "variant": "T.1A",
        "model_name": "Hawk", "tail_number": "XX285", "construction_number": "312110",
        "military_civilian": "military", "role_type": "trainer", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "GB", "year_built": 1979,
        "aliases": ["Hawk T1A", "Hawk T.1", "CK"],
        "description": (
            "Delivered to the RAF on 23 May 1979 and converted to T.1A standard in 1986. "
            "It flew with 151 Squadron at Chivenor and later with 100 Squadron at Leeming "
            "as 'CK', and went into store at RAF Shawbury in March 2022. The RAF passed "
            "it to the museum, where it arrived in September 2026."),
        "museum_id": 1883, "display_status": "on_display"},
     "sources": [{"source": "ukserials", "url": "http://www.ukserials.com/results.php?serial=XX",
                  "title": "XX285: stored Shawbury, to Elvington Museum 09/2026",
                  "source_date": "2026-09"},
                 {"source": "aerial-visuals",
                  "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=185045",
                  "title": "Hawk T.1A XX285, c/n 312110/111"}]},
    {"find": {"q": "G-AVMO"},
     "record": {
        "manufacturer": "BAC", "model": "One-Eleven", "variant": "510ED",
        "model_name": "One-Eleven", "aircraft_name": "Lothian Region",
        "tail_number": "G-AVMO", "construction_number": "143",
        "military_civilian": "civilian", "role_type": "commercial_transport",
        "aircraft_type": "fixed_wing", "wing_type": "monoplane", "operator_country": "GB",
        "year_built": 1968,
        "aliases": ["BAC 1-11", "BAC111", "1-11", "One Eleven", "OneEleven", "forward fuselage"],
        "description": (
            "Forward fuselage only. Built in 1968 for British European Airways and flown "
            "by British Airways on the Edinburgh and Glasgow shuttles until December "
            "1992. It stood outdoors at the National Museum of Flight, East Fortune, "
            "until it was broken up there in March 2026 because of corrosion. The "
            "forward fuselage was saved and arrived at Gatwick Aviation Museum on "
            "1 June 2026."),
        "museum_id": 1997, "display_status": "on_display"},
     "sources": [{"source": "ref-key-aero",
                  "url": "https://www.key.aero/article/scottish-bac-one-eleven-scrapped",
                  "title": "Gatwick museum receives BAC 1-11 fuselage", "source_date": "2026-07"},
                 {"source": "museum-270",
                  "url": "https://www.nms.ac.uk/national-museum-of-flight/removal-of-bac-1-11",
                  "title": "Removal of BAC 1-11"},
                 {"source": "airhistory-net",
                  "url": "https://www.airhistory.net/original-type/190/BAC-111-One-Eleven",
                  "title": "G-AVMO forward fuselage at Gatwick Aviation Museum, 6 Nov 2026",
                  "source_date": "2026-11"}]},
    {"find": {"q": "132057"},
     "record": {
        "manufacturer": "North American", "model": "FJ", "variant": "2", "model_name": "Fury",
        "tail_number": "132057", "construction_number": "181-131",
        "military_civilian": "military", "role_type": "fighter", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "US",
        "aliases": ["FJ-2", "FJ2", "BuNo 132057", "WR-5"],
        "description": (
            "Flown by Marine squadron VMF-312, the Checkerboards, whose markings and code "
            "WR-5 it wears. It was at Patriots Point in South Carolina by 1990 and has "
            "been aboard Hornet since May 1999."),
        "museum_id": 58, "display_status": "on_display"},
     "sources": [{"source": "aerial-visuals",
                  "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=17156",
                  "title": "FJ-2 Fury BuNo 132057, c/n 181-131"},
                 {"source": "eurodemobbed",
                  "url": "http://www.eurodemobbed.org.uk/locations.php?location=6280",
                  "title": "Alameda - USS Hornet", "source_date": "2024-03"}]},
    {"find": {"q": "141821"},
     "record": {
        "manufacturer": "Grumman", "model": "F-11", "variant": "A", "model_name": "Tiger",
        "tail_number": "141821", "construction_number": "138",
        "military_civilian": "military", "role_type": "fighter", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "US",
        "aliases": ["F-11A", "F11A", "F11F-1", "F11F", "BuNo 141821", "205", "cockpit section"],
        "description": (
            "Nose section only, marked 205. The aircraft last flew with training squadron "
            "VT-26 and went into storage in 1961. The museum also takes the cockpit to "
            "outside events."),
        "museum_id": 58, "display_status": "on_display"},
     "sources": [{"source": "aerial-visuals",
                  "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=7042",
                  "title": "F-11A Tiger BuNo 141821, c/n 138"},
                 {"source": "eurodemobbed",
                  "url": "http://www.eurodemobbed.org.uk/locations.php?location=6280",
                  "title": "Alameda - USS Hornet", "source_date": "2024-03"}]},
    {"find": {"q": "N697BJ"},
     "record": {
        "manufacturer": "McDonnell Douglas", "model": "DC-9", "variant": "32",
        "tail_number": "N697BJ", "construction_number": "47799",
        "military_civilian": "civilian", "role_type": "commercial_transport",
        "aircraft_type": "fixed_wing", "wing_type": "monoplane", "operator_country": "US",
        "year_built": 1979,
        "aliases": ["DC-9-32", "DC9", "N3510T", "N926LG"],
        "description": (
            "Line number 918, delivered to Texas International as N3510T in August 1979 "
            "and passed to Continental in the 1982 merger. It later flew as N926LG and "
            "finally as N697BJ, the Columbus Blue Jackets hockey team's aircraft. The "
            "museum bought it in September 2016. It is parked on the airport away from "
            "the museum building and is not part of the public display."),
        "museum_id": 173, "display_status": "in_storage"},
     "sources": [{"source": "spottingmode", "url": "https://www.spottingmode.com/wro/texas/",
                  "title": "Amarillo: DC-9 belongs to the local museum, not on display",
                  "source_date": "2024-11"}]},
    {"find": {"museum_id": 142, "designation": "King Air"},
     "record": {
        "manufacturer": "Beechcraft", "model": "King Air", "variant": "200",
        "military_civilian": "civilian", "role_type": "transport", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "year_built": 1976,
        "aliases": ["King Air 200", "Super King Air", "N287KA"],
        "description": (
            "The aircraft that carried Sinaloa cartel figures Ismael Zambada and Joaquin "
            "Guzman Lopez to Santa Teresa on 25 July 2024, where both were arrested. The "
            "FBI seized it and in mid-2026 placed it with the museum under an initial "
            "two-year agreement; it stands outside the main hangar. It wears N287KA, a "
            "registration that belongs to a different aircraft, so no identity is "
            "recorded."),
        "museum_id": 142, "display_status": "on_display"},
     "sources": [{"source": "ref-vanguardia-mx",
                  "url": "https://vanguardia.com.mx/noticias/fbi-dona-a-museo-avion-utilizado-para-trasladar-a-el-mayo-zambada-a-estados-unidos-JP21840229",
                  "title": "FBI dona a museo avion utilizado para trasladar a 'El Mayo' Zambada",
                  "source_date": "2026-07"},
                 {"source": "ref-adn40",
                  "url": "https://www.adn40.mx/seguridad/2026-07-30/el-avion-del-caso-el-mayo-zambada-es-exhibido-en-un-museo-de-estados-unidos/",
                  "title": "El avion del caso El Mayo Zambada es exhibido en un museo de Estados Unidos",
                  "source_date": "2026-07"}]},
    {"find": {"q": "162710"},
     "record": {
        "manufacturer": "Grumman", "model": "F-14", "variant": "A", "model_name": "Tomcat",
        "tail_number": "162710", "construction_number": "556",
        "military_civilian": "military", "role_type": "fighter", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "US",
        "aliases": ["F-14A", "F14A", "F14", "BuNo 162710"],
        "description": (
            "On permanent loan from the National Naval Aviation Museum, where it stood "
            "on the flight line. It left NAS Pensacola by road on 9 September 2026 and "
            "reached Pueblo about two weeks later. The museum plans to show it for six "
            "months and then take it in for restoration. The Bureau Number is as "
            "reported locally; the museum has not published it."),
        "museum_id": 305, "display_status": "on_display"},
     "sources": [{"source": "ref-krdo",
                  "url": "https://krdo.com/news/2026/09/23/f-14-tomcat-fighter-jet-arrives-at-pueblo-air-museum/",
                  "title": "F-14 Tomcat fighter jet arrives at Pueblo Weisbrod Museum",
                  "source_date": "2026-09"},
                 {"source": "silverhawk",
                  "url": "https://silverhawkauthor.com/united-states-of-america/aviation-united-states-of-america/united-states-naval-aviation/warplanes-of-the-usa-grumman-f-14-tomcat/",
                  "title": "162710, National Naval Aviation Museum, c/n 556"}]},
    {"find": {"q": "N34XM"},
     "record": {
        "manufacturer": "VanMeter Smith Racing", "model": "SR-1", "model_name": "Snoshoo",
        "aircraft_name": "Limitless", "tail_number": "N34XM", "construction_number": "SR-1004",
        "military_civilian": "civilian", "role_type": "experimental", "aircraft_type": "fixed_wing",
        "wing_type": "monoplane", "operator_country": "US",
        "aliases": ["Snoshoo", "Snoshoo SR-1", "SR-1.1.1", "Race 34"],
        "description": (
            "A homebuilt Formula One racer, race number 34, flown by Justin Meaders to "
            "the class's national championship in 2018, 2021 and 2022. Meaders, who is "
            "paraplegic, flew it with a two-stick hand-control system in place of rudder "
            "pedals. He donated it to the Smithsonian, which put it on display in "
            "December 2026."),
        "museum_id": 22, "display_status": "on_display"},
     "sources": [{"source": "museum-22",
                  "url": "https://airandspace.si.edu/newsroom/press-releases/national-air-and-space-museum-receives-aircraft-raced-paraplegic-pilot",
                  "title": "National Air and Space Museum Receives Aircraft Raced by Paraplegic Pilot",
                  "source_date": "2026-12"},
                 {"source": "aerial-visuals",
                  "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=171695",
                  "title": "SR-1 Snoshoo c/n SR-1004, N34XM"}]},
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


_registry = None
_warned = set()


def source_exists(slug):
    """Check the whole registry once. ?q= returns only the 20 shortest names,
    which hides short slugs such as museum-22 behind museum-22xx."""
    global _registry
    if _registry is None:
        st, res = call("GET", "/api/v1/sources")
        _registry = {r["slug"] for r in res["results"]} if st == 200 else set()
    if slug not in _registry and slug not in _warned:
        _warned.add(slug)
        print(f"   !! source slug {slug!r} not registered; citation skipped")
    return slug in _registry


def register_sources(key, apply):
    print("## New sources")
    for s in NEW_SOURCES:
        if s["slug"] in _registry:
            print(f"== {s['slug']}: already registered"); continue
        print(f"== {s['slug']}: REGISTER ({s['name']})")
        if not apply:
            continue
        st, res = call("POST", "/api/v1/sources", key, s)
        if st in (201, 409):
            _registry.add(s["slug"])
        else:
            print(f"   POST {st} {res}  (admin key needed; citations to it will be skipped)")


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

    source_exists("wikipedia")  # loads the registry
    register_sources(key, args.apply)
    if not args.apply:
        # a dry run counts citations as they will be once the sources exist
        _registry.update(s["slug"] for s in NEW_SOURCES)

    print("## Field fixes")
    for aid, fix in FIXES.items():
        st, cur = call("GET", f"/api/v1/aircraft/{aid}")
        if st != 200:
            print(f"!! {aid}: GET {st}"); failures += 1; continue
        a = cur["aircraft"]
        patch = {}
        for f, v in fix.get("fields", {}).items():
            if (a.get(f) or "") != v:
                patch[f] = v
                print(f"  {aid} {f}: {a.get(f)!r} -> {v!r}")
        drop = set(fix.get("drop_aliases", []))
        aliases = [x for x in a["aliases"] if x not in drop]
        new = [x for x in fix.get("add_aliases", []) if x not in aliases]
        if new or len(aliases) != len(a["aliases"]):
            patch["aliases"] = aliases + new  # PATCH replaces the whole list
            gone = [x for x in a["aliases"] if x in drop]
            print(f"  {aid} aliases +{new}" + (f" -{gone}" if gone else ""))
        n_src, _ = put_sources(aid, cur["sources"], fix.get("add_sources", []), key, False)
        where = ", ".join(m["name"] for m in cur["museums"])
        print(f"== {aid} {a['manufacturer']} {a['full_designation']} @ {where}: "
              f"{len(patch)} field change(s), {n_src} new source(s)")
        if not args.apply:
            continue
        if patch:
            st, res = call("PATCH", f"/api/v1/aircraft/{aid}", key, patch)
            print(f"   PATCH {st}" + ("" if st == 200 else f" {res}"))
            failures += st != 200
        failures += put_sources(aid, cur["sources"], fix.get("add_sources", []), key, True)[1]

    print("## Relinks")
    for aid, (src, dst, status, notes) in RELINKS.items():
        st, cur = call("GET", f"/api/v1/aircraft/{aid}")
        if st != 200:
            print(f"!! {aid}: GET {st}"); failures += 1; continue
        links = {m["id"]: m for m in cur["museums"]}
        label = f"{aid} {cur['aircraft']['full_designation']} {cur['aircraft'].get('tail_number') or ''}"
        if dst in links and src not in links:
            print(f"== {label}: already at museum {dst}"); continue
        if dst not in links:
            print(f"== {label}: LINK to museum {dst} ({status})")
            if args.apply:
                st, res = call("POST", "/api/v1/exhibits", key,
                               {"aircraft_id": aid, "museum_id": dst,
                                "display_status": status, "notes": notes})
                print(f"   POST {st}" + ("" if st == 201 else f" {res}"))
                if st != 201:
                    failures += 1; continue  # never remove the old link without the new one
        if src in links:
            print(f"== {label}: UNLINK from {links[src]['name']} (link {links[src]['link_id']})")
            if args.apply:
                st, res = call("DELETE", f"/api/v1/exhibits/{links[src]['link_id']}", key)
                print(f"   DELETE {st}" + ("" if st == 200 else f" {res}  (admin key needed)"))
                failures += st != 200

    print("## New records")
    for c in CREATES:
        rec = dict(c["record"])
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
