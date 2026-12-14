#!/usr/bin/env python3
"""Plan the removal of aliases that name a different aircraft type.

    AIRPLANE_BASE_URL=https://airplane.museum python3 scripts/plan_alias_cleanup.py \\
        --out data/alias_cleanup_dec2026.json
    python3 scripts/plan_alias_cleanup.py --dump exhibits.json --out ...

Reads every aircraft (from the public exhibits endpoint, or a saved dump of
it), applies `alias_exclusions.py`, and writes a file in the shape
`apply_corrections.py` takes: one aircraft patch per record whose alias set
shrinks, with the full kept list, because PATCH replaces aliases wholesale.

Generate it immediately before applying. A plan made from an old snapshot
would write back that snapshot's alias list and drop anything added since.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alias_exclusions import clean  # noqa: E402


def _aircraft(dump: str | None, base: str) -> dict[int, tuple[int, dict]]:
    if dump:
        data = json.load(open(dump, encoding="utf-8"))
    else:
        url = base.rstrip("/") + "/api/v1/exhibits?limit=100000"
        with urllib.request.urlopen(url, timeout=300) as fh:
            data = json.load(fh)
    out = {}
    for row in data["results"]:
        a = row["aircraft"]
        out.setdefault(a["id"], (row["museum_id"], a))
    return out


def plan(aircraft: dict[int, tuple[int, dict]]):
    patches, stats = [], collections.Counter()
    for aid in sorted(aircraft):
        mid, a = aircraft[aid]
        cur = [s for s in (a.get("aliases") or []) if s and s.strip()]
        kept, dropped = clean(a.get("model"), a.get("variant"), cur)
        if not dropped:
            continue
        for name, _ in dropped:
            stats[((a.get("model") or "").upper(), name)] += 1
        reasons = sorted({why for _, why in dropped})
        patches.append({
            "id": aid,
            "museum_id": mid,
            "expect": [a.get("model"), a.get("tail_number")],
            "set": {"aliases": kept},
            "why": "Drop " + ", ".join(n for n, _ in dropped) + ". " + " ".join(reasons),
        })
    return patches, stats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dump", help="saved /api/v1/exhibits JSON instead of fetching")
    ap.add_argument("--base-url", default=os.environ.get("AIRPLANE_BASE_URL", "https://airplane.museum"))
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    patches, stats = plan(_aircraft(args.dump, args.base_url))
    json.dump({
        "museum_id": None,
        "source_date": "2026-12",
        "note": "Alias clean-up: names of other aircraft types removed per "
                "data/_research/alias_exclusions.tsv. Regenerate right before applying.",
        "deletes": [], "aircraft_patches": patches, "exhibit_patches": [], "relinks": [],
    }, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(patches)} aircraft, {sum(stats.values())} aliases removed -> {args.out}")
    for (model, name), n in stats.most_common(40):
        print(f"  {n:5d}  {model:14s} {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
