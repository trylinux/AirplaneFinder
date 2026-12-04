#!/usr/bin/env python3
"""Write per-airframe descriptions for one museum from a reviewed data file.

Generic version of the March Field script: every museum in the website
verification pass ships a data/<area>/<museum>_descriptions_<date>.json with
museum_id, source_slug, source_date and records[{id, expect, url, description}].

WHAT IT DOES
------------
For each record:
  1. GET /api/v1/aircraft/<id>, check it is still linked to the museum and
     that model + tail still match "expect"; anything else is skipped, not
     overwritten (records get merged, relinked and renumbered between passes).
  2. PATCH {"description": ...} only - no other field is sent, so aliases and
     names are untouched (PATCH replaces aliases only when they are sent).
  3. Add a record-basis citation to the museum's page for that aircraft.
     Sources are PUT as a whole list, so existing citations are read first and
     kept; the old batch-basis homepage citation for the same museum source is
     replaced by the page-level one.

Usage:
    export AIRPLANE_BASE_URL=https://airplane.museum
    export AIRPLANE_API_KEY=amt_your_readwrite_key
    python3 scripts/apply_museum_descriptions.py --data data/arizona/pima_descriptions_dec2026.json
    python3 scripts/apply_museum_descriptions.py --data data/arizona/pima_descriptions_dec2026.json --apply
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient, ApiError  # noqa: E402

# The API allows 120 requests a minute per client. Each record costs up to
# four calls (check, patch, read sources, write sources), so pace every call
# and back off on a 429 instead of dying half-way through a museum.
MIN_INTERVAL = 0.6          # seconds between calls -> 100/min, under the cap
RETRY_429 = 6


class Paced:
    def __init__(self, client):
        self._c = client
        self._last = 0.0
        self.api_key = client.api_key

    def _call(self, fn, *a, **kw):
        for attempt in range(RETRY_429 + 1):
            wait = MIN_INTERVAL - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            try:
                return fn(*a, **kw)
            except ApiError as e:
                if getattr(e, "status", None) != 429 or attempt == RETRY_429:
                    raise
                print(f"  rate limited; waiting 30s (retry {attempt + 1})",
                      file=sys.stderr)
                time.sleep(30)

    def get(self, *a, **kw):
        return self._call(self._c.get, *a, **kw)

    def patch(self, *a, **kw):
        return self._call(self._c.patch, *a, **kw)

    def put(self, *a, **kw):
        return self._call(self._c.put, *a, **kw)




def key(s):
    return re.sub(r"[^A-Z0-9#]", "", (s or "").upper())


def matches(aircraft, expect):
    want_model, want_tail = expect
    model = key(aircraft.get("model")) + key(aircraft.get("variant"))
    if key(want_model) not in model and key(want_model) not in key(aircraft.get("model")):
        return False
    have_tail = key(aircraft.get("tail_number"))
    if want_tail is None:
        return have_tail == ""
    return have_tail == key(want_tail)


def merged_sources(existing, slug, url, title, date):
    keep = []
    for s in existing:
        if s["source"] == slug and s.get("basis") == "batch":
            continue                      # superseded by the page citation
        if s["source"] == slug and (s.get("url") or "") == url:
            continue                      # re-run: re-add below at position 0
        item = {"source": s["source"], "basis": s.get("basis") or "record"}
        for f in ("url", "title", "source_date"):
            if s.get(f):
                item[f] = s[f]
        keep.append(item)
    page = {"source": slug, "url": url, "title": title,
            "source_date": date, "basis": "record"}
    return [page] + keep


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    p.add_argument("--data", required=True,
                   help="path to a <museum>_descriptions_<date>.json file")
    p.add_argument("--no-sources", action="store_true",
                   help="write descriptions only, leave citations alone")
    args = p.parse_args()

    spec = json.loads(Path(args.data).read_text(encoding="utf-8"))
    slug, date = spec["source_slug"], spec["source_date"]
    client = Paced(AirplaneClient())

    if args.apply and not client.api_key:
        print("error: --apply needs AIRPLANE_API_KEY (readwrite)", file=sys.stderr)
        return 2

    museum = client.get(f"/api/v1/museums/{spec['museum_id']}")
    museum_name = museum["museum"]["name"]
    at_museum = {a["id"] for a in museum["aircraft"]}

    plan, skipped = [], []
    for r in spec["records"]:
        if r["id"] not in at_museum:
            skipped.append((r, "no longer linked to this museum"))
            continue
        a = client.get(f"/api/v1/aircraft/{r['id']}")["aircraft"]
        if not matches(a, r["expect"]):
            skipped.append((r, f"now {a.get('model')} {a.get('variant')} / "
                               f"{a.get('tail_number')!r}"))
            continue
        changed = (a.get("description") or "").strip() != r["description"].strip()
        plan.append((r, a, changed))

    n_change = sum(1 for *_, c in plan if c)
    for r, a, changed in plan:
        tag = "write" if changed else "same "
        old = (a.get("description") or "")[:50].replace("\n", " ")
        print(f"  {tag} {r['id']:>6}  {a.get('model')} {a.get('variant') or ''} "
              f"{a.get('tail_number') or '-'}"
              + (f"   (was: {old!r})" if old and changed else ""))
    print(f"\n{n_change} description(s) to write, "
          f"{len(plan) - n_change} already current, {len(skipped)} skipped.")
    for r, why in skipped:
        print(f"  SKIP {r['id']}: {why}")

    if not args.apply:
        print("\nDry run - nothing written. Re-run with --apply.")
        return 0

    failed = 0
    for r, a, changed in plan:
        path = f"/api/v1/aircraft/{r['id']}"
        try:
            if changed:
                client.patch(path, {"description": r["description"]})
            if not args.no_sources:
                existing = client.get(f"{path}/sources")["sources"]
                title = (f"{museum_name} - {a.get('model')}"
                         f"{a.get('variant') or ''} page")
                client.put(f"{path}/sources",
                           {"sources": merged_sources(existing, slug, r["url"],
                                                        title, date)})
            print(f"  ok   {path}")
        except Exception as e:  # keep going; report at the end
            failed += 1
            print(f"  FAIL {path}: {type(e).__name__}: {e}", file=sys.stderr)
    print(f"\napplied {len(plan) - failed}/{len(plan)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
