#!/usr/bin/env python3
"""Write per-airframe descriptions for March Field Air Museum (museum id 27).

WHY
---
Of the 95 aircraft linked to March Field, 89 had no description and the rest
had a one-line stub (the KC-135A's said it "came from Travis"; the museum says
it arrived from Carswell AFB in December 1992). Every description in
data/california/march_field_descriptions_dec2026.json was written from that
aircraft's own page on marchfield.org, read in December 2026.

WHAT IT DOES
------------
For each record:
  1. GET /api/v1/aircraft/<id> and check model + tail still match the
     "expect" pair, so a record that has been merged, relinked or renumbered
     since is skipped, not overwritten.
  2. PATCH {"description": ...} only. No other field is sent, so aliases,
     model_name etc. are untouched (PATCH replaces aliases only if sent).
  3. Add a record-basis citation to the marchfield.org page. Sources are
     PUT as a whole list, so existing citations are read first and kept;
     the old batch-basis "museum-27" homepage citation is replaced by the
     page-level one.

Two March Field records are deliberately NOT in the file:
  - A-6E 154162 (id 206): not on the museum's website; photos 2003-2023 put
    this airframe at Palm Springs Air Museum. Needs a relink, not a
    description.
  - VH-3A 150617 (id 38506): not on the website; its existing description
    (Nixon Library loan, under restoration) is kept.

Usage:
    export AIRPLANE_BASE_URL=https://airplane.museum
    export AIRPLANE_API_KEY=amt_your_readwrite_key
    python3 scripts/apply_march_field_descriptions.py           # dry run
    python3 scripts/apply_march_field_descriptions.py --apply
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient  # noqa: E402

DATA = (Path(__file__).resolve().parent.parent / "data" / "california"
        / "march_field_descriptions_dec2026.json")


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
    p.add_argument("--data", default=str(DATA))
    p.add_argument("--no-sources", action="store_true",
                   help="write descriptions only, leave citations alone")
    args = p.parse_args()

    spec = json.loads(Path(args.data).read_text(encoding="utf-8"))
    slug, date = spec["source_slug"], spec["source_date"]
    client = AirplaneClient()

    if args.apply and not client.api_key:
        print("error: --apply needs AIRPLANE_API_KEY (readwrite)", file=sys.stderr)
        return 2

    museum = client.get(f"/api/v1/museums/{spec['museum_id']}")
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
                title = f"March Field Air Museum - {a.get('model')}" \
                        f"{a.get('variant') or ''} page"
                client.put(f"{path}/sources",
                           {"sources": merged_sources(existing, slug, r["url"],
                                                        title, date)})
            print(f"  ok   {path}")
        except Exception as e:  # keep going; report at the end
            failed += 1
            print(f"  FAIL {path}: {type(e).__name__}: {e}", file=sys.stderr)
        time.sleep(0.2)
    print(f"\napplied {len(plan) - failed}/{len(plan)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
