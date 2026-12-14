#!/usr/bin/env python3
"""Load museum events (airshows, fly-ins) from a JSON file into the site.

Dry-run by default: it reads each event from the API by slug, reports
create / update / unchanged, and writes nothing. Pass --apply to write.
Writes are PUT /api/v1/events/<slug>, which replaces the event's hosts and
dates with what the file says, so re-running the same file is a no-op.

Input is the JSON scripts/build_events_from_csv.py writes: an object with
an "events" array (and an "unmatched" array, which is reported and never
imported). Needs an ADMIN API key for --apply; the dry run needs none.

Usage
    python3 scripts/import_events.py --file data/events/museum_events.json
    AIRPLANE_BASE_URL=https://airplane.museum \\
        python3 scripts/import_events.py --file data/events/museum_events.json --apply

Exit codes: 0 ok, 1 one or more events failed, 2 bad file or request failure.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from airplane_api import AirplaneClient, ApiError  # noqa: E402

_EVENT_KEYS = ("name", "category", "type_label", "status", "frequency", "website",
               "description")
_DATE_KEYS = ("year", "start_date", "end_date", "date_text", "note", "tentative", "cancelled")


def payload(ev: dict) -> dict:
    """The PUT body for one file record (drops the slug, which is in the URL)."""
    out = {k: ev.get(k) for k in _EVENT_KEYS}
    out["hosts"] = [{"museum_id": h["museum_id"], "role": h.get("role", "host")}
                    for h in ev["hosts"]]
    out["dates"] = [{k: d.get(k) for k in _DATE_KEYS if k in d}
                    for d in ev.get("occurrences", ev.get("dates", []))]
    return out


def comparable(body: dict) -> dict:
    """Normalise a PUT body or a GET response so the two compare equal."""
    return {
        **{k: (body.get(k) or None) for k in _EVENT_KEYS},
        "hosts": sorted((h["museum_id"], h.get("role", "host")) for h in body.get("hosts", [])),
        "dates": sorted(
            (d["year"], d.get("start_date"), d.get("end_date") or d.get("start_date"),
             d.get("date_text") or None, d.get("note") or None,
             bool(d.get("tentative")), bool(d.get("cancelled")))
            for d in body.get("dates", [])),
    }


def changed_fields(old: dict, new: dict) -> list[str]:
    a, b = comparable(old), comparable(new)
    return [k for k in b if a.get(k) != b[k]]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", required=True, type=Path)
    ap.add_argument("--apply", action="store_true", help="write; default is a dry run")
    ap.add_argument("--only", help="comma-separated slugs to restrict to")
    ap.add_argument("--base-url")
    ap.add_argument("--api-key")
    args = ap.parse_args(argv)

    try:
        doc = json.loads(args.file.read_text(encoding="utf-8"))
        events = doc["events"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: cannot read events from {args.file}: {exc}", file=sys.stderr)
        return 2
    only = set(args.only.split(",")) if args.only else None
    if only:
        events = [e for e in events if e["slug"] in only]
    for u in doc.get("unmatched", []):
        print(f"SKIP   {u['event_name']} -- {u['museum_name']} ({u['reason']})")

    client = AirplaneClient(base_url=args.base_url, api_key=args.api_key)
    if args.apply and not client.api_key:
        print("error: --apply needs an admin API key (AIRPLANE_API_KEY)", file=sys.stderr)
        return 2

    counts = {"create": 0, "update": 0, "same": 0, "failed": 0}
    for ev in events:
        slug, body = ev["slug"], payload(ev)
        try:
            existing = client.get(f"/api/v1/events/{slug}")
        except ApiError as exc:
            if exc.status != 404:
                print(f"FAIL   {slug}: {exc}", file=sys.stderr)
                counts["failed"] += 1
                continue
            existing = None
        except Exception as exc:  # network
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if existing is None:
            action, detail = "create", ""
        else:
            diff = changed_fields(existing, body)
            action, detail = ("update", " [" + ", ".join(diff) + "]") if diff else ("same", "")
        if action == "same":
            counts["same"] += 1
            continue
        tag = action.upper().ljust(6)
        if not args.apply:
            print(f"{tag} {slug}{detail}  (dry run)")
            counts[action] += 1
            continue
        try:
            client.put(f"/api/v1/events/{slug}", json=body)
            print(f"{tag} {slug}{detail}")
            counts[action] += 1
        except ApiError as exc:
            print(f"FAIL   {slug}: {exc}", file=sys.stderr)
            counts["failed"] += 1

    mode = "applied" if args.apply else "dry run"
    print(f"\n{mode}: {counts['create']} create, {counts['update']} update, "
          f"{counts['same']} unchanged, {counts['failed']} failed")
    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
