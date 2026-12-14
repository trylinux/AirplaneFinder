#!/usr/bin/env python3
"""Apply reviewed corrections for one museum from a JSON file.

Generic successor to the per-museum fix_*.py scripts. The data file holds:

  museum_id         the museum every record must still be linked to
  aircraft_patches  [{id, expect: [model, tail], set: {...}, museum_id?, why}]
  exhibit_patches   [{aircraft_id, expect: [model, tail], set: {...}, why}]
                    (display_status / notes on the aircraft-museum link)
  relinks           [{aircraft_id, from_museum_id, to_museum_id, expect,
                      display_status, notes?, why}]  move an airframe: link it to
                    the new museum, then remove the old link (needs --delete)
  deletes           [{id, expect: [model, tail], museum_id?, why}]
                    (museum_id overrides the file-level guard museum)
  museum_patch      {expect: {field: value}, set: {...}, why}   (optional)

  museum_id may be null for a cross-museum file (e.g. the duplicate review);
  then every entry must carry its own museum_id. An aircraft patch may name
  requires_delete: <aircraft id>; it then runs only if that delete is in the
  plan and --delete is given, because it typically hands the deleted record's
  serial to the survivor and would otherwise hit the unique key.

Every change is guarded: the record must still be linked to the museum and
still match "expect", or it is reported and skipped. Dry run by default;
--apply writes patches; deletions also need --delete (admin key).

Usage:
    python3 scripts/apply_corrections.py --data data/france/espace_air_passion_corrections_dec2026.json
    python3 scripts/apply_corrections.py --data ... --apply [--delete]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient, ApiError  # noqa: E402


def norm(v):
    return (v or "").strip() or None


def guard(client, aid, expect, museum_id):
    try:
        d = client.get(f"/api/v1/aircraft/{aid}")
    except ApiError as e:
        if e.status != 404:
            raise
        # Already gone (e.g. a re-run after its delete succeeded): never matches.
        return False, {"_gone": True}, None
    a = d["aircraft"]
    link = next((m for m in d.get("museums", []) if m["id"] == museum_id), None)
    model, tail = expect
    ok = (link is not None and a.get("model") == model
          and norm(a.get("tail_number")) == norm(tail))
    return ok, a, link


def why_skip(a):
    return "\n        ** SKIP: " + ("record no longer exists" if a.get("_gone")
                                    else "changed since review")


def call(fn, *a):
    for attempt in range(6):
        try:
            time.sleep(0.6)
            return fn(*a)
        except ApiError as e:
            if e.status != 429 or attempt == 5:
                raise
            time.sleep(30)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--delete", action="store_true")
    args = p.parse_args()
    spec = json.loads(Path(args.data).read_text(encoding="utf-8"))
    mid = spec.get("museum_id")
    if mid is None:
        keyed = [*spec.get("aircraft_patches", []), *spec.get("deletes", [])]
        if (any("museum_id" not in c for c in keyed) or spec.get("exhibit_patches")
                or spec.get("museum_patch")):
            print("error: museum_id is null, so every aircraft patch and delete needs "
                  "its own museum_id (and exhibit/museum patches are not allowed)",
                  file=sys.stderr)
            return 2
    client = AirplaneClient()
    plan = []

    mp = spec.get("museum_patch")
    if mp:
        m = client.get(f"/api/v1/museums/{mid}")["museum"]
        ok = all((m.get(k) or None) == (v or None) for k, v in mp["expect"].items())
        print(f"  PATCH museum   {mid} {m.get('name')}: "
              + ", ".join(f"{k} {m.get(k)!r} -> {v!r}" for k, v in mp["set"].items())
              + f"\n        {mp['why']}"
              + ("" if ok else "\n        ** SKIP: museum record changed since review"))
        if ok:
            plan.append(("patch", f"/api/v1/museums/{mid}", mp["set"]))

    patches = []
    for c in spec.get("aircraft_patches", []):
        ok, a, _ = guard(client, c["id"], c["expect"], c.get("museum_id", mid))
        dep = c.get("requires_delete")
        print(f"  PATCH aircraft {c['id']:>6} {a.get('model')} "
              f"{a.get('variant') or ''} {a.get('tail_number') or '-'} -> {c['set']}"
              f"\n        {c['why']}" + (f" [after delete {dep}]" if dep else "")
              + ("" if ok else why_skip(a)))
        if ok:
            patches.append((dep, ("patch", f"/api/v1/aircraft/{c['id']}", c["set"])))
    for c in spec.get("exhibit_patches", []):
        ok, a, link = guard(client, c["aircraft_id"], c["expect"], mid)
        lid = link and link.get("link_id")
        cur = link and link.get("display_status")
        print(f"  PATCH exhibit  {lid} ({a.get('model')} {a.get('tail_number') or '-'}) "
              f"{cur} -> {c['set']}\n        {c['why']}"
              + ("" if ok and lid else why_skip(a)))
        if ok and lid:
            plan.append(("patch", f"/api/v1/exhibits/{lid}", c["set"]))
    for c in spec.get("relinks", []):
        src, dst = c["from_museum_id"], c["to_museum_id"]
        ok, a, link = guard(client, c["aircraft_id"], c["expect"], src)
        lid = link and link.get("link_id")
        print(f"  RELINK aircraft {c['aircraft_id']:>5} {a.get('model')} "
              f"{a.get('variant') or ''} {a.get('tail_number') or '-'}: museum {src} -> {dst}"
              f" ({c.get('display_status', 'on_display')})\n        {c['why']}"
              + ("" if ok and lid else why_skip(a)))
        if ok and lid:
            body = {"aircraft_id": c["aircraft_id"], "museum_id": dst,
                    "display_status": c.get("display_status", "on_display")}
            if c.get("notes"):
                body["notes"] = c["notes"]
            plan.append(("link", "/api/v1/exhibits", body))
            plan.append(("delete", f"/api/v1/exhibits/{lid}", None))
    already_deleted = set()
    for c in spec.get("deletes", []):
        ok, a, _ = guard(client, c["id"], c["expect"], c.get("museum_id", mid))
        if a.get("_gone"):
            already_deleted.add(c["id"])
            print(f"  DELETE aircraft {c['id']:>5}: already deleted - skip")
            continue
        print(f"  DELETE aircraft {c['id']:>5} {a.get('model')} "
              f"{a.get('tail_number') or '-'}: {c['why']}"
              + ("" if ok else "\n        ** SKIP: changed since review"))
        if ok:
            plan.append(("delete", f"/api/v1/aircraft/{c['id']}", None))
    planned_deletes = {int(step[1].rsplit("/", 1)[1]) for step in plan
                       if step[0] == "delete" and "/aircraft/" in step[1]}
    planned_deletes |= already_deleted
    for dep, step in patches:
        if dep is None:
            plan.append(step)
        elif dep in planned_deletes and args.delete:
            plan.append(step)
        else:
            why = "its delete was skipped" if dep not in planned_deletes else "needs --delete"
            print(f"  hold {step[1]} until aircraft {dep} is deleted ({why})")
    # Aircraft deletes run first: a duplicate must be gone before its serial is
    # given to the surviving record (unique full_designation + tail + country).
    plan.sort(key=lambda step: 0 if step[0] == "delete" and "/aircraft/" in step[1] else 1)

    if not args.apply:
        print("\nDry run - nothing written.")
        return 0
    if not client.api_key:
        print("error: --apply needs AIRPLANE_API_KEY", file=sys.stderr)
        return 2
    failed = 0
    for kind, path, payload in plan:
        if kind == "delete" and not args.delete:
            print(f"  hold delete {path} (needs --delete)")
            continue
        try:
            if kind == "patch":
                call(client.patch, path, payload)
            elif kind == "link":
                call(client.post, path, payload)
            else:
                call(client.delete, path)
            print(f"  ok   {kind} {path}")
        except Exception as e:
            failed += 1
            print(f"  FAIL {kind} {path}: {type(e).__name__}: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
