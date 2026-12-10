#!/usr/bin/env python3
"""Make the Concorde register read 18 survivors, which is how many there are.

    AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_... \\
        python3 scripts/fix_concorde_dec2026.py            # dry run, the default
    ... python3 scripts/fix_concorde_dec2026.py --apply

Twenty Concordes were built and eighteen survive (203 F-BTSC was lost at
Gonesse in 2000, 211 F-BVFD was scrapped in 1994). The catalogue showed 19
"airframes": 17 real ones, plus two records that are not surviving aircraft,
minus one survivor that was never entered.

  1. id 17271, Flugausstellung Hermeskeil -- a full-scale WOODEN REPLICA in
     F-WTSA markings that houses the museum's cafe. The record called it a
     replica nose; it is a whole replica. -> is_replica, description corrected.
  2. id 19001, Musee de l'Aviation Clement Ader -- a test fuselage section.
     -> completeness 'section'.
  3. G-BOAB (208), stored at Heathrow, was missing. -> new site + airframe,
     access 'restricted' and status 'in_storage': it sits airside at the
     British Airways engineering base and has never been open to visitors.

And while every Concorde row is open:

  4. Manufacturer was spelled seven ways, one of them "Concorde".
     -> "Aérospatiale/BAC" throughout.
  5. Variant mixed two numbering schemes. 100/101/102 is the MODEL variant
     (100 development, 101 Air France, 102 British Airways); 001-216 is the
     AIRCRAFT NUMBER, which is a construction number. G-AXDN and F-WTSA
     carried their aircraft numbers (101, 102) in the variant column, where
     they read as an Air France and a British Airways aircraft; G-BBDG
     carried 202. -> variant holds the model variant, construction_number
     holds the aircraft number, for all eighteen. The two prototypes keep
     001/002 as their variant: that is the designation they flew under. The
     two pre-production aircraft get no variant -- they were built outside
     the type certificate and the registers disagree on what to call them.

Steps 1 and 2 need the completeness / is_replica columns (run
migrate_airframe_completeness.sql and deploy first). Against a server that
does not have them yet the script says so and still does 3-5.

Idempotent: every step reads the record first and skips what is already right.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from airplane_api import AirplaneClient, ApiError  # noqa: E402

MAKER = "Aérospatiale/BAC"

# id -> (registration, variant, aircraft number, extra aliases)
# Registration is checked against the live record before anything is written,
# so a renumbered or merged row is refused rather than overwritten.
AIRFRAMES = {
    5305:  ("F-WTSS", "001", "001", []),
    14898: ("G-BSST", "002", "002", []),
    6176:  ("G-AXDN", None,  "101", ["Concorde", "Concorde 01", "Concorde 101"]),
    19173: ("F-WTSA", None,  "102", []),
    18156: ("F-WTSB", "100", "201", []),
    14464: ("G-BBDG", "100", "202", []),
    15960: ("G-BOAC", "102", "204", []),
    5775:  ("F-BVFA", "101", "205", []),
    70:    ("G-BOAA", "102", "206", []),
    17859: ("F-BVFB", "101", "207", []),
    18157: ("F-BVFC", "101", "209", []),
    24443: ("G-BOAD", "102", "210", []),
    37659: ("G-BOAE", "102", "212", []),
    5306:  ("F-BTSD", "101", "213", []),
    6418:  ("G-BOAG", "102", "214", []),
    18680: ("F-BVFF", "101", "215", []),
    14204: ("G-BOAF", "102", "216", []),
}

# The two records that are not surviving aircraft.
REPLICA_ID = 17271
REPLICA = {
    "manufacturer": MAKER,
    "is_replica": True,
    "completeness": "complete",
    "description": (
        "Full-scale wooden replica of Concorde, painted as the pre-production "
        "aircraft F-WTSA, which houses the museum's café. It is not an original "
        "airframe: the real F-WTSA is at the Musée Delta beside Paris-Orly. The "
        "replica stood at Hamburg Airport before it came to Hermeskeil in 1980."
    ),
}
SECTION_ID = 19001
SECTION = {"manufacturer": MAKER, "completeness": "section", "is_replica": False}

HEATHROW = {
    "name": "Concorde G-BOAB, London Heathrow",
    "city": "London",
    "state_province": "England",
    "country": "United Kingdom",
    "postal_code": "TW6",
    "region": "Europe",
    "address": "British Airways engineering base, Heathrow Airport, Hounslow",
    "access_type": "restricted",
    # Beside the threshold of runway 27L, where it has stood since 2013.
    "latitude": 51.4655,
    "longitude": -0.4320,
}
G_BOAB = {
    "manufacturer": MAKER,
    "model": "Concorde",
    "variant": "102",
    "tail_number": "G-BOAB",
    "construction_number": "208",
    "operator_country": "GB",
    "model_name": "Concorde",
    "aircraft_name": "Alpha Bravo",
    "aircraft_type": "fixed_wing",
    "wing_type": "monoplane",
    "military_civilian": "civilian",
    "role_type": "commercial_transport",
    "year_built": 1976,
    "aliases": ["Concorde", "Concorde 208", "Concorde 102", "GBOAB"],
    "description": (
        "British Airways Concorde 208, first flown from Filton on 18 May 1976. "
        "Its last flight was a positioning leg from New York to Heathrow on "
        "15 August 2000, after 22,296 hours; it was never given the "
        "modifications that returned the rest of the fleet to service after the "
        "Paris accident, and has stayed at Heathrow ever since. It stands "
        "airside beside the threshold of runway 27L and is moved to the British "
        "Airways engineering base from time to time. It is not open to the "
        "public, though it can be seen from aircraft using the runway and from "
        "outside the fence near Hatton Cross."
    ),
}


def changes(before: dict, want: dict) -> dict:
    """The subset of ``want`` that differs from the live record."""
    return {k: v for k, v in want.items() if before.get(k) != v}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--api-key", default=None)
    args = ap.parse_args()
    client = AirplaneClient(base_url=args.base_url, api_key=args.api_key)
    verb = "CHANGE" if args.apply else "would change"
    done = already = failed = deferred = 0

    def patch(aid: int, want: dict, label: str) -> None:
        nonlocal done, already, failed
        diff = changes(live[aid], want)
        if not diff:
            already += 1
            return
        print(f"  {verb} {aid:<6} {label}")
        for k, v in diff.items():
            print(f"      {k}: {live[aid].get(k)!r} -> {v!r}")
        if args.apply:
            try:
                client.patch(f"/api/v1/aircraft/{aid}", json=diff)
            except ApiError as exc:
                print(f"  FAILED {aid}: {exc}", file=sys.stderr)
                failed += 1
                return
        done += 1

    # Read everything first; refuse to continue on a record that is not the
    # one this script was written against.
    live = {}
    for aid in list(AIRFRAMES) + [REPLICA_ID, SECTION_ID]:
        try:
            live[aid] = client.get(f"/api/v1/aircraft/{aid}")["aircraft"]
        except ApiError as exc:
            print(f"  MISSING {aid}: {exc}", file=sys.stderr)
            return 1
        if live[aid].get("model") != "Concorde":
            print(f"  REFUSED {aid}: is a {live[aid].get('model')!r}, not a Concorde", file=sys.stderr)
            return 1
    for aid, (reg, *_rest) in AIRFRAMES.items():
        if live[aid].get("tail_number") != reg:
            print(f"  REFUSED {aid}: expected {reg}, found {live[aid].get('tail_number')!r}",
                  file=sys.stderr)
            return 1
    for aid in (REPLICA_ID, SECTION_ID):
        if live[aid].get("tail_number"):
            print(f"  REFUSED {aid}: expected no registration, found "
                  f"{live[aid]['tail_number']!r}", file=sys.stderr)
            return 1

    print("Manufacturer, variant and aircraft number:")
    for aid, (reg, variant, number, extra) in AIRFRAMES.items():
        want = {"manufacturer": MAKER, "variant": variant, "construction_number": number}
        # PATCH replaces the whole alias list, so send the existing ones too.
        have = live[aid].get("aliases") or []
        missing = [a for a in extra if a not in have]
        if missing:
            want["aliases"] = have + missing
        patch(aid, want, reg)

    print("Not surviving aircraft:")
    supported = "completeness" in live[REPLICA_ID] and "is_replica" in live[REPLICA_ID]
    for aid, want, label in ((REPLICA_ID, REPLICA, "Hermeskeil replica"),
                             (SECTION_ID, SECTION, "Lyon-Corbas fuselage section")):
        if not supported:
            want = {k: v for k, v in want.items() if k not in ("completeness", "is_replica")}
        patch(aid, want, label)
    if not supported:
        deferred = 2
        print("  DEFERRED: this server has no completeness / is_replica fields yet.\n"
              "            Run migrate_airframe_completeness.sql, deploy, and run this again.")

    print("G-BOAB:")
    hits = [a for a in client.search_aircraft(q="G-BOAB", per_page=50)["results"]
            if a.get("tail_number") == "G-BOAB"]
    if hits:
        already += 1
        print(f"  already in the register (id {hits[0]['id']})")
    else:
        sites = [m for m in client.search_museums(q=HEATHROW["name"], per_page=50)["results"]
                 if m.get("name") == HEATHROW["name"]]
        print(f"  {verb}: {'reuse site ' + str(sites[0]['id']) if sites else 'create site'} "
              f"{HEATHROW['name']!r} ({HEATHROW['access_type']}), "
              f"add G-BOAB c/n 208 as in_storage")
        if args.apply:
            try:
                site = sites[0] if sites else client.post("/api/v1/museums", json=HEATHROW)
                made = client.post("/api/v1/aircraft", json={
                    **G_BOAB, "museum_id": site["id"], "display_status": "in_storage"})
                print(f"      site {site['id']}, aircraft {made['id']}")
            except ApiError as exc:
                print(f"  FAILED G-BOAB: {exc}", file=sys.stderr)
                failed += 1
            else:
                done += 1
        else:
            done += 1

    print(f"\n{done} {'changed' if args.apply else 'to change'}, {already} already correct, "
          f"{deferred} deferred, {failed} failed")
    if not args.apply and done:
        print("Dry run. Re-run with --apply to write.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
