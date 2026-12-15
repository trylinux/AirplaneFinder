#!/usr/bin/env python3
"""Build data/events/museum_events.json from the airshow research CSV.

The CSV is one row per (museum, event) with free-text date columns for
2026 and 2027. The site wants something stricter:

  * one record per EVENT, hosted by one or more museums -- Thunder Over
    the Heartland and Wings Over Houston are each listed under two museums
    in the CSV and must not become two events;
  * dated occurrences as real ISO start/end dates, with the free text kept
    only where nothing better is known ("TBA (September 2027)");
  * a small, closed set of event categories and series statuses the page
    can style, with the CSV's own wording kept as a label.

Corrections found while checking the CSV against official sources are in
OVERRIDES below rather than edited into the CSV, so every change made to
the research is visible and reviewable in one place.

Rows with no museum_id are written to the "unmatched" list and never
imported: an event must hang off a museum the database already holds.

Usage
    python3 scripts/build_events_from_csv.py --csv data/events/raw/air_museum_airshows.csv \
        --out data/events/museum_events.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

ISO_RANGE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})(?:\s+to\s+(\d{4}-\d{2}-\d{2}))?\s*(?:\((.+)\))?$"
)

# Free-text event_type -> closed category. Order matters: first match wins.
CATEGORY_RULES = [
    ("expo", ("expo", "trade")),
    # "fly-in" must not be a bare "flyin" needle: that is a substring of
    # "flying", and filed every Duxford Flying Day as a fly-in.
    ("fly_in", ("fly-in", "fly in")),
    ("flying_day", ("flying day", "flying display", "flight demo")),
    ("open_house", ("open house", "open day")),
    ("airshow", ("airshow", "air show", "air fest", "airfest", "air fair")),
    # A bare "Wings & Wheels" is a fly-in with a car show; one that says
    # Airshow has already matched above.
    ("fly_in", ("wings & wheels", "wings and wheels")),
]

STATUS_MAP = {
    "active": "active",
    "limited operations": "limited",
    "periodic": "active",
    "on hiatus": "paused",
    "paused in 2026": "paused",
    "paused / unscheduled": "paused",
    "cancelled / no 2026-2027 displays": "paused",
    "replaced by stemfest": "discontinued",
}

ROLE_MAP = {"host": "host", "co-host / on-site": "on_site"}

# Keyed by (museum_id, event_name) exactly as the CSV spells them.
# Each entry names its evidence.
OVERRIDES = {
    ("28", "Warriors Over the Wasatch Air Show"): {
        # Hill AFB postponed the June 2026 show (Iran War operational
        # commitments, 14 Apr 2026) and later set 1-2 May 2027. The CSV
        # records the 2026 dates as if the show ran. Sources: hill.af.mil
        # article 4459396; KSL 51633456.
        "dates_2026": "Cancelled (postponed to 2027)",
    },
    ("1819", "Shuttleworth Vintage Aircraft Club Fly-In"): {
        # Event URL 404s; this fly-in is not among the seven 2027 air shows
        # Shuttleworth announced, so the 2027 date is unconfirmed.
        "event_website": "https://www.shuttleworth.org/air-shows",
        "dates_2027": "2027-08-21 (unconfirmed)",
    },
    ("1819", "Shuttleworth Wings & Wheels Air Show"): {
        # Shuttleworth's own 2026 season announcement gives 31 May.
        "dates_2026": "2026-05-31",
    },
    ("49", "Oregon International Air Show - McMinnville"): {
        "event_website": "https://oregonairshow.com/",  # /mcminnville/ 404s
    },
    ("164", "CAF Aviation Discovery Fest"): {
        "event_website": "",  # aviationdiscoveryfest.org redirects to a 404
    },
}


def slugify(text: str) -> str:
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:80].rstrip("-")


def category_for(label: str) -> str:
    low = label.lower()
    for cat, needles in CATEGORY_RULES:
        if any(n in low for n in needles):
            return cat
    return "other"


def parse_dates(raw: str, column_year: int) -> dict | None:
    """One occurrence from a CSV date cell, or None for 'did not happen'."""
    raw = (raw or "").strip()
    if not raw or raw.upper().startswith("N/A"):
        return None
    m = ISO_RANGE.match(raw)
    if m:
        start = date.fromisoformat(m[1])
        end = date.fromisoformat(m[2]) if m[2] else start
        if end < start:
            raise ValueError(f"end before start: {raw!r}")
        note = (m[3] or "").strip() or None
        tentative = bool(note and re.search(r"tentative|unconfirmed", note, re.I))
        return {"year": start.year, "start_date": start.isoformat(),
                "end_date": end.isoformat(), "date_text": None,
                "note": note, "tentative": tentative, "cancelled": False}
    cancelled = bool(re.match(r"(cancel|not held|not scheduled|none scheduled|on hiatus"
                              r"|discontinued)", raw, re.I))
    # A "2028 (Biennial...)" cell in the 2027 column describes 2028.
    ym = re.match(r"^(20\d\d)\b", raw)
    year = int(ym[1]) if ym else column_year
    return {"year": year, "start_date": None, "end_date": None, "date_text": raw,
            "note": None, "tentative": False, "cancelled": cancelled}


def _identity(row: dict) -> tuple:
    """Rows describing the same real event share a name and both years' dates.

    Website is deliberately NOT part of it: Thunder Over the Heartland is
    filed under two Topeka museums, each pointing at its own home page.
    """
    return (slugify(row["event_name"]), row["dates_2026"], row["dates_2027"])


def build(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    events: dict[str, dict] = {}
    unmatched = []
    rows = [{**r, **OVERRIDES.get((r["museum_id"], r["event_name"]), {})} for r in rows]
    # "Wings and Wheels" is the name of five unrelated fly-ins. A name shared
    # by events that are NOT the same event gets the town added to every one
    # of them, so no slug depends on CSV row order.
    identities: dict[str, set] = {}
    for r in rows:
        if r["museum_id"]:
            identities.setdefault(slugify(r["event_name"]), set()).add(_identity(r))
    ambiguous = {s for s, ids in identities.items() if len(ids) > 1}
    for row in rows:
        if not row["museum_id"]:
            unmatched.append({"museum_name": row["museum_name"], "city": row["city"],
                              "country": row["country"], "event_name": row["event_name"],
                              "reason": "museum not in airplane.museum"})
            continue
        slug = slugify(row["event_name"])
        if slug in ambiguous:
            slug = slugify(f'{row["event_name"]} {row["city"]}')
        role = ROLE_MAP[row["hosting_role"].strip().lower()]
        host = {"museum_id": int(row["museum_id"]), "role": role}
        if slug in events:
            ev = events[slug]
            # Same event under a second museum: dates and website must agree,
            # otherwise these are two different events sharing a name.
            if ev["_identity"] != _identity(row):
                raise SystemExit(f"slug collision with differing dates: {slug}")
            if host["museum_id"] not in {h["museum_id"] for h in ev["hosts"]}:
                ev["hosts"].append(host)
            continue
        occurrences = []
        for col, yr in (("dates_2026", 2026), ("dates_2027", 2027)):
            occ = parse_dates(row[col], yr)
            if occ:
                occurrences.append(occ)
        status = STATUS_MAP.get(row["status"].strip().lower())
        if status is None:
            raise SystemExit(f"unmapped status {row['status']!r} on {slug}")
        events[slug] = {
            "slug": slug,
            "name": row["event_name"].strip(),
            "category": category_for(row["event_type"]),
            "type_label": row["event_type"].strip(),
            "status": status,
            "frequency": row["frequency"].strip() or None,
            "website": row["event_website"].strip() or None,
            "description": row["notes"].strip() or None,
            "hosts": [host],
            "occurrences": occurrences,
            "_identity": _identity(row),
        }
    out = []
    for ev in sorted(events.values(), key=lambda e: e["slug"]):
        ev.pop("_identity")
        out.append(ev)
    return out, unmatched


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.csv, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    events, unmatched = build(rows)
    doc = {"generated_from": Path(args.csv).name, "events": events, "unmatched": unmatched}
    Path(args.out).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8")
    hosts = sum(len(e["hosts"]) for e in events)
    print(f"{len(rows)} rows -> {len(events)} events, {hosts} museum links, "
          f"{len(unmatched)} unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
