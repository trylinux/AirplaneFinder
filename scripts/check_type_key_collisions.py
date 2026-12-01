#!/usr/bin/env python3
"""Find airframes a type would claim that are a DIFFERENT aircraft.

The type key drops punctuation, and an airframe is matched on its model
key AND its model+variant key. So a type whose designation spells another
aircraft's model plus variant claims that aircraft too: the Grumman F4F
Wildcat (key F4F) claimed eight Luftwaffe F-4F Phantoms (model "F-4",
variant "F", key F4F), and an exact match beats the F-4's own base record.

This lists every such hit, for types and their aliases, honouring scopes.
Run it after writing a batch and before publishing it; the fix is
normally a manufacturer_scope on the type (see README_aircraft_types.md).

    AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_... \\
        python3 scripts/check_type_key_collisions.py

With an API key, unpublished (staged) types are checked too. Exit status 1
when anything collides that is not listed in INTENDED.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from airplane_api import AirplaneClient, ApiError  # noqa: E402
from plan_type_aliases import match_key, scope_matches  # noqa: E402

# (type or alias designation, airframe model) pairs that look like a
# collision but are the same aircraft recorded split across model and
# variant: AV-8 + S is the AV-8S Harrier, FM + 2 the FM-2 Wildcat.
INTENDED = {
    ("AV-8S", "AV-8"), ("AV-8A", "AV-8"), ("AV-8C", "AV-8"),
    ("FM-2", "FM"), ("T-41A", "T-41"), ("S2F", "S-2"),
}


def main():
    client = AirplaneClient()
    try:
        types = client.get("/api/v1/aircraft-types")
        aircraft = list(client.iter_aircraft())
    except ApiError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    # key -> [(designation, scope, type label)]
    claims = {}
    for t in types:
        label = t.get("display_name") or t.get("model")
        claims.setdefault(match_key(t.get("model"), t.get("variant")), []).append(
            (t.get("model"), t.get("manufacturer_scope") or "", label, t.get("manufacturer_scope") or ""))
        for a in t.get("aliases") or []:
            claims.setdefault(match_key(a.get("designation")), []).append(
                (a.get("designation"), a.get("manufacturer_scope") or "", label,
                 t.get("manufacturer_scope") or ""))

    hits = Counter()
    for a in aircraft:
        base = match_key(a.get("model"))
        full = match_key(a.get("model"), a.get("variant"))
        if not full or full == base:
            continue
        for designation, scope, label, type_scope in claims.get(full, ()):
            if match_key(designation) == base:
                continue
            if (designation, a.get("model")) in INTENDED:
                continue
            mfr = a.get("manufacturer")
            if scope_matches(scope, mfr) and scope_matches(type_scope, mfr):
                hits[(label, designation, mfr, a.get("model"), a.get("variant"))] += 1

    if not hits:
        print(f"no collisions: {len(types)} types, {len(aircraft):,} airframes checked")
        return 0
    print("A type claims airframes of a different aircraft:")
    for (label, designation, mfr, model, variant), n in hits.most_common():
        print(f"  {n:4}  {label} ({designation})  <-  {mfr} {model} variant {variant}")
    print("Scope the type to its builders, or add the pair to INTENDED if it IS "
          "the same aircraft.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
