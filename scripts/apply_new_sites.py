#!/usr/bin/env python3
"""Create museum records that do not exist yet, then move aircraft onto them.

For aircraft filed under the wrong site when the right site has no record.
The data file holds:

  museums  [{key, name, city, state_province, country, region, address?,
             postal_code?, website?, access_type?, latitude?, longitude?, why}]
  relinks  [{aircraft_id, from_museum_id, to_museum_key, expect: [model, tail],
             display_status?, why}]

A museum is matched on name + city + country (the bulk importer's key); it is
created only if absent, so a re-run is safe. A relink is guarded: the aircraft
must still be linked to from_museum_id and still match "expect". The new link
is posted first and the old one deleted after, which needs --delete.

Dry run by default:
    python3 scripts/apply_new_sites.py --data data/duplicates/breckenridge_new_sites_dec2026.json
    python3 scripts/apply_new_sites.py --data ... --apply --delete
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient, ApiError  # noqa: E402

MUSEUM_FIELDS = ("name", "city", "state_province", "country", "region", "address",
                 "postal_code", "website", "access_type", "latitude", "longitude")


def norm(v):
    return (v or "").strip() or None


def find_museum(client, m):
    hits = client.get("/api/v1/museums/search", q=m["name"], per_page=100)["results"]
    for h in hits:
        if all((h.get(k) or "").strip().lower() == m[k].strip().lower()
               for k in ("name", "city", "country")):
            return h
    return None


def call(fn, *a, **kw):
    for attempt in range(6):
        try:
            time.sleep(0.6)
            return fn(*a, **kw)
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
    client = AirplaneClient()
    if args.apply and not client.api_key:
        print("error: --apply needs AIRPLANE_API_KEY", file=sys.stderr)
        return 2

    ids, failed = {}, 0
    for m in spec.get("museums", []):
        hit = find_museum(client, m)
        if hit:
            ids[m["key"]] = hit["id"]
            print(f"  EXISTS museum {hit['id']} {m['name']} ({m['city']})")
            continue
        body = {k: m[k] for k in MUSEUM_FIELDS if m.get(k) is not None}
        print(f"  CREATE museum {m['name']} ({m['city']}, {m.get('state_province')})\n        {m['why']}")
        if args.apply:
            try:
                created = call(client.post, "/api/v1/museums", json=body)
                ids[m["key"]] = created["id"]
                print(f"  ok   created museum {created['id']}")
            except Exception as e:
                failed += 1
                print(f"  FAIL create {m['name']}: {type(e).__name__}: {e}", file=sys.stderr)

    for c in spec.get("relinks", []):
        aid, src = c["aircraft_id"], c["from_museum_id"]
        d = client.get(f"/api/v1/aircraft/{aid}")
        a = d["aircraft"]
        link = next((x for x in d.get("museums", []) if x["id"] == src), None)
        ok = (link is not None and a.get("model") == c["expect"][0]
              and norm(a.get("tail_number")) == norm(c["expect"][1]))
        dst = ids.get(c["to_museum_key"])
        print(f"  RELINK aircraft {aid} {a.get('model')} {a.get('tail_number') or '-'}: "
              f"museum {src} -> {dst or c['to_museum_key'] + ' (to be created)'}\n        {c['why']}"
              + ("" if ok else "\n        ** SKIP: changed since review"))
        if not (ok and args.apply):
            continue
        if dst is None:
            print(f"  hold relink {aid}: museum {c['to_museum_key']} was not created")
            continue
        try:
            call(client.post, "/api/v1/exhibits", json={
                "aircraft_id": aid, "museum_id": dst,
                "display_status": c.get("display_status", "on_display")})
            print(f"  ok   linked {aid} -> {dst}")
            if args.delete:
                call(client.delete, f"/api/v1/exhibits/{link['link_id']}")
                print(f"  ok   removed old link {link['link_id']}")
            else:
                print(f"  hold delete of old link {link['link_id']} (needs --delete)")
        except Exception as e:
            failed += 1
            print(f"  FAIL relink {aid}: {type(e).__name__}: {e}", file=sys.stderr)

    if not args.apply:
        print("\nDry run - nothing written.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
