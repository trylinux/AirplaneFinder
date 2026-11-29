"""Move OV-1C Mohawk 68-15936 (N134AW, aircraft 26897) from American Wings
Air Museum, Blaine MN, to Flight Expo, Inc., Princeton MN.

Source: https://flightexpo.org/the-ov-1c-mohawk (read 28 Nov 2026) — American
Wings donated the Mohawk to Flight Expo after its main hangar at Anoka
County-Blaine Airport was dissolved. Flight Expo is based in Princeton MN
and rents hangars at Princeton Airport (flightexpo.org/history-1,
/new-aviation-facility).

    AIRPLANE_API_KEY=amt_... python3 scripts/move_mohawk_flightexpo.py --dry-run
    AIRPLANE_API_KEY=amt_... python3 scripts/move_mohawk_flightexpo.py

Idempotent: re-running finds the Flight Expo record and the new link and
skips what is already done.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

BASE = os.environ.get("AIRPLANE_BASE_URL", "https://airplane.museum")
KEY = os.environ.get("AIRPLANE_API_KEY") or os.environ.get("AIRPLANE_KEY")
DRY = "--dry-run" in sys.argv

AIRCRAFT_ID = 26897
OLD_LINK_ID = 26909          # American Wings Air Museum (museum 3738)
OLD_MUSEUM_ID = 3738

NEW_MUSEUM = {
    "name": "Flight Expo",
    "city": "Princeton",
    "state_province": "Minnesota",
    "country": "United States",
    "postal_code": "55371",
    "region": "North America",
    "address": "Princeton Municipal Airport (KPNM)",
    "website": "https://flightexpo.org/",
    "access_type": "appointment",
    "latitude": 45.5597,
    "longitude": -93.6081,
}

DESCRIPTION = (
    "Donated by the American Wings Air Museum to Flight Expo, Inc. (Princeton, Minnesota) "
    "after the museum's main hangar at Anoka County-Blaine Airport was dissolved; it had been "
    "a primary display piece at the Blaine hangar for years (flightexpo.org/the-ov-1c-mohawk, "
    "read 28 Nov 2026); "
    "FAA registry 2026: Grumman OV-1C serial 68-15936, YEAR-MFR 1969, registered N134AW to the "
    "American Wings Air Museum at Blaine - the last airframe still registered to that museum in "
    "the September 2026 file; "
    "Flight Expo is a volunteer aviation-education and preservation nonprofit based in Princeton "
    "that rents hangars at Princeton Airport; viewing by appointment"
)
LINK_NOTES = "Donated by American Wings Air Museum, Blaine MN (announced Nov 2026)."


def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if KEY:
        req.add_header("Authorization", "Bearer " + KEY)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")


def main():
    if not KEY and not DRY:
        sys.exit("Set AIRPLANE_API_KEY (readwrite; admin to delete the old link).")

    # 1. Flight Expo site record — reuse one if it already exists.
    _, found = call("GET", "/api/museums/search?" + urllib.parse.urlencode({"q": "Flight Expo"}))
    existing = [m for m in (found or {}).get("results", []) if m["city"] == "Princeton"
                and m.get("state_province") == "Minnesota"]
    if existing:
        museum_id = existing[0]["id"]
        print(f"museum: exists id={museum_id}")
    elif DRY:
        museum_id = None
        print("museum: would create", NEW_MUSEUM)
    else:
        st, m = call("POST", "/api/v1/museums", NEW_MUSEUM)
        if st != 201:
            sys.exit(f"museum create failed {st}: {m}")
        museum_id = m["id"]
        print(f"museum: created id={museum_id}")

    # 2. Current links for the airframe.
    _, rec = call("GET", f"/api/aircraft/{AIRCRAFT_ID}")
    links = {m["id"]: m["link_id"] for m in rec.get("museums", [])}
    print("current links:", links)

    # 3. New exhibit link.
    if museum_id and museum_id in links:
        print("link: already at Flight Expo")
    elif DRY:
        print("link: would POST /api/v1/exhibits", {"aircraft_id": AIRCRAFT_ID, "museum_id": museum_id,
              "display_status": "on_display", "notes": LINK_NOTES})
    else:
        st, r = call("POST", "/api/v1/exhibits", {"aircraft_id": AIRCRAFT_ID, "museum_id": museum_id,
                                                 "display_status": "on_display", "notes": LINK_NOTES})
        print("link: POST", st, r if st >= 300 else "")
        if st >= 300:
            sys.exit(1)

    # 4. Remove the Blaine link (the aircraft is no longer there).
    if OLD_MUSEUM_ID in links:
        if DRY:
            print(f"old link: would DELETE /api/v1/exhibits/{links[OLD_MUSEUM_ID]}")
        else:
            st, r = call("DELETE", f"/api/v1/exhibits/{links[OLD_MUSEUM_ID]}")
            print("old link: DELETE", st, r if st >= 300 else "")
    else:
        print("old link: already gone")

    # 5. Airframe description.
    if rec["aircraft"].get("description") == DESCRIPTION:
        print("description: up to date")
    elif DRY:
        print("description: would PATCH ->", DESCRIPTION)
    else:
        st, r = call("PATCH", f"/api/v1/aircraft/{AIRCRAFT_ID}", {"description": DESCRIPTION})
        print("description: PATCH", st, r if st >= 300 else "")


if __name__ == "__main__":
    main()
