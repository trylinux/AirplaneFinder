#!/usr/bin/env python3
"""Pima Air & Space Museum corrections from the Dec 2026 website verification.

Checked against all 366 pages of pimaair.org's museum_aircraft feed.
Dry run by default. --apply writes the PATCH corrections. Deletions are a
separate flag, --delete, because they cannot be undone; each one is listed
with its reason and needs an admin key.

PATCHES (identity, from the museum's own page)
  5298  stored as "Westland Lynx AH.1 XX384"; Pima's page is a Westland
        Gazelle AH.1 XX384 (XX384 is in the Gazelle AH.1 serial block).
        Its aliases (Lynx, Super Lynx, Wildcat) are replaced as well.
  4525  McCulloch HUM-1 had no tail; Pima gives BuNo 133817.
  3978  DHA-3 Drover Mk.2 had no identity; Pima gives c/n 5009
        (ex VH-EBT, VQ-FAP, VH-ADN).

DELETIONS (records Pima does not hold)
  47    P-38L, no serial - seed record. Pima's only Lightning is P-38G
        42-12847 (id 4505). The record's own note already says its old serial
        belonged to the P-38L "Marge" in Superior, Wisconsin.
  51    F-16C 84-1301 "Block 25 F-16C with improved radar" - seed record.
        Pima lists exactly three F-16s (80-0509, 80-0527, 78-0077), all held.
  4476  Hurricane Mk.IIB, no serial - duplicate of 5198. Pima has one
        Hurricane, a replica marked "BG974"; 5198 already records that.

NOT HANDLED HERE (needs the NMUSAF pass)
  37    C-130E 62-1787 at Pima is a seed record. Pima's C-130A is 57-0457,
        but that airframe is stored as id 36 linked to NMUSAF. Resolve by
        relinking 36 to Pima and deleting 37 once NMUSAF's roster is checked.

Usage:
    export AIRPLANE_BASE_URL=https://airplane.museum
    export AIRPLANE_API_KEY=amt_your_admin_key
    python3 scripts/fix_pima_dec2026.py                 # dry run
    python3 scripts/fix_pima_dec2026.py --apply         # patches only
    python3 scripts/fix_pima_dec2026.py --apply --delete
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient  # noqa: E402

PIMA = 23

PATCHES = [
    # id, expected (model, tail) before, payload
    (5298, ("Lynx", "XX384"),
     # aliases are REPLACED by PATCH: drop the Lynx family names it inherited
     {"model": "Gazelle", "variant": "AH.1", "model_name": "Gazelle",
      "aliases": ["Gazelle", "SA341", "SA 341", "Gazelle AH1", "XX384"]}),
    (4525, ("HUM-1", None), {"tail_number": "133817", "operator_country": "US"}),
    (3978, ("DHA-3", None), {"construction_number": "5009"}),
]

DELETES = [
    (47, ("P-38", None), "seed record; Pima's Lightning is P-38G 42-12847 (id 4505)"),
    (51, ("F-16", "84-1301"), "seed record; not in Pima's collection"),
    (4476, ("Hurricane", None), "duplicate of 5198 (Pima's single replica Hurricane)"),
]


def check(client, aid, expect):
    d = client.get(f"/api/v1/aircraft/{aid}")
    a = d["aircraft"]
    model, tail = expect
    linked = any(m["id"] == PIMA for m in d.get("museums", []))
    ok = (linked and a.get("model") == model
          and (a.get("tail_number") or None) == tail)
    return ok, a


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    p.add_argument("--delete", action="store_true",
                   help="also run the DELETES (needs --apply and an admin key)")
    args = p.parse_args()
    client = AirplaneClient()

    plan = []
    for aid, expect, payload in PATCHES:
        ok, a = check(client, aid, expect)
        print(f"  PATCH {aid:>6} {a.get('manufacturer')} {a.get('model')} "
              f"{a.get('variant') or ''} {a.get('tail_number') or '-'} -> {payload}"
              + ("" if ok else "   ** SKIP: record changed since review"))
        if ok:
            plan.append(("patch", aid, payload))
    for aid, expect, why in DELETES:
        ok, a = check(client, aid, expect)
        print(f"  DELETE {aid:>5} {a.get('model')} {a.get('variant') or ''} "
              f"{a.get('tail_number') or '-'}: {why}"
              + ("" if ok else "   ** SKIP: record changed since review"))
        if ok:
            plan.append(("delete", aid, None))

    if not args.apply:
        print("\nDry run - nothing written.")
        return 0
    if not client.api_key:
        print("error: --apply needs AIRPLANE_API_KEY", file=sys.stderr)
        return 2
    failed = 0
    for kind, aid, payload in plan:
        if kind == "delete" and not args.delete:
            continue
        try:
            if kind == "patch":
                client.patch(f"/api/v1/aircraft/{aid}", payload)
            else:
                client.delete(f"/api/v1/aircraft/{aid}")
            print(f"  ok   {kind} {aid}")
        except Exception as e:
            failed += 1
            print(f"  FAIL {kind} {aid}: {type(e).__name__}: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
