#!/usr/bin/env python3
"""Apply a presence-confidence backfill through POST /api/v1/exhibits/presence.

    AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_... \\
        python3 scripts/apply_presence_confidence.py --data FILE          # dry run, the default
    ... python3 scripts/apply_presence_confidence.py --data FILE --apply

FILE is JSON: {"source_date": ..., "note": ..., "rows": [{"id", "aircraft_id",
"museum_id", "expect", "presence_confidence", "verified_at", "verified_url",
"why"}, ...]}. Rows go to the server in chunks of 500. The server applies a row
only if the exhibit still links that aircraft to that museum and its current
level equals "expect", so the run is idempotent: a second run skips
everything. A dry run asks the server to evaluate the same guards and roll
back, so its counts are exactly what --apply would do.

Needs migrate_presence_confidence.sql and the matching code on the server;
an older server answers 404/405 and the script stops before writing.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from airplane_api import AirplaneClient, ApiError  # noqa: E402

CHUNK = 500
LEVELS = ("confirmed", "listed", "reported", "unverified")
FIELDS = ("id", "aircraft_id", "museum_id", "expect", "presence_confidence",
          "verified_at", "verified_url")


def read_rows(path):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = doc.get("rows") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("file has no 'rows' list")
    for n, row in enumerate(rows):
        if row.get("presence_confidence") not in LEVELS or row.get("expect") not in LEVELS:
            raise ValueError(f"row {n}: presence_confidence/expect must be one of {LEVELS}")
        for f in ("id", "aircraft_id", "museum_id"):
            if not isinstance(row.get(f), int):
                raise ValueError(f"row {n}: {f} must be an integer")
    return doc, rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="backfill JSON file")
    ap.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--api-key", default=None)
    args = ap.parse_args()
    try:
        doc, rows = read_rows(args.data)
    except (OSError, ValueError) as exc:
        print(f"Cannot read {args.data}: {exc}", file=sys.stderr)
        return 1

    by_level = collections.Counter(r["presence_confidence"] for r in rows)
    print(f"{args.data}: {len(rows)} rows "
          + ", ".join(f"{by_level[lv]} {lv}" for lv in LEVELS if by_level[lv]))
    if doc.get("note"):
        print(f"  {doc['note']}")

    client = AirplaneClient(base_url=args.base_url, api_key=args.api_key)
    updated = skipped = 0
    reasons = collections.Counter()
    for start in range(0, len(rows), CHUNK):
        chunk = [{f: r.get(f) for f in FIELDS} for r in rows[start:start + CHUNK]]
        try:
            res = client.post("/api/v1/exhibits/presence",
                              json={"updates": chunk, "dry_run": not args.apply})
        except ApiError as exc:
            if exc.status in (404, 405):
                print("The server has no /api/v1/exhibits/presence endpoint yet: deploy the "
                      "presence-confidence change and run migrate_presence_confidence.sql first.",
                      file=sys.stderr)
            else:
                print(f"Rows {start}-{start + len(chunk) - 1} failed: {exc}", file=sys.stderr)
            print(f"Stopped. {'Written' if args.apply else 'Would write'} so far: {updated}.",
                  file=sys.stderr)
            return 1
        updated += res.get("updated", 0)
        skipped += res.get("skipped", 0)
        for s in res.get("skipped_rows", []):
            reasons[s.get("reason", "?")] += 1
        print(f"  rows {start + 1}-{start + len(chunk)}: "
              f"{res.get('updated', 0)} {'updated' if args.apply else 'to update'}, "
              f"{res.get('skipped', 0)} skipped")

    print(f"\n{'Updated' if args.apply else 'Would update'} {updated}; skipped {skipped}.")
    for reason, n in reasons.most_common():
        print(f"  skipped {n}: {reason}")
    if not args.apply:
        print("Dry run - nothing written. Re-run with --apply.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
