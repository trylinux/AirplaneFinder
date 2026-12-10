#!/usr/bin/env python3
"""Find records that are not whole original airframes. Writes nothing to the database.

`aircraft.completeness` and `aircraft.is_replica` are new, so every record
starts out as a complete, original airframe -- including the nose sections,
fuselages, wrecks and replicas whose descriptions say otherwise. This reads
every description and writes the candidates to a TSV for review.

    AIRPLANE_BASE_URL=https://airplane.museum python3 scripts/plan_completeness.py

Output (next to the script, or --out):
    completeness_review.tsv

Columns: decision, id, tail_number, designation, completeness, is_replica,
confidence, evidence, description.

confidence
----------
high    the description says the EXHIBIT ITSELF is a part or a replica:
        "nose section only", "Cockpit section of ...", "Full-scale replica".
review  the words appear but may describe something else: "displayed beside
        the nose section of a Vulcan", "carries a replica Fat Man".

Nothing is applied from here. To apply, put `y` in the decision column of the
rows you accept (correcting completeness / is_replica in place if the
suggestion is wrong) and run apply_completeness.py. --accept-high pre-fills
`y` on the high-confidence rows so only the review rows need reading.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

COLUMNS = ["decision", "id", "tail_number", "designation", "completeness",
           "is_replica", "confidence", "evidence", "description"]

_PART = (r"nose|cockpit|flight deck|forward fuselage|front fuselage|fuselage|cabin|"
         r"tail|fin|wing|centre section|center section|rear fuselage")
_COCKPIT = re.compile(r"nose|cockpit|flight deck|forward fuselage|front fuselage", re.I)
_REPLICA_WORD = r"replica|reproduction|mock-?up|facsimile"

# The exhibit itself is a part. Each pattern is anchored to wording that makes
# the part the SUBJECT: "<part> only", "<part> section of", or the part named
# in the opening words of the description.
_PART_HIGH = [
    re.compile(rf"\b({_PART})( section)? only\b", re.I),
    re.compile(r"\b(section|sections|parts|remains|wreckage) only\b", re.I),
    re.compile(r"\bnot a complete (aircraft|airframe)\b", re.I),
    re.compile(rf"^\W*(the |a |an )?((preserved|restored|surviving|original|recovered) )?"
               rf"({_PART})( section| procedures trainer)?( only| of | from |[.,;:])", re.I),
]
_WRECK_HIGH = re.compile(r"^\W*(the |a )?(recovered |salvaged |excavated )?"
                         r"(wreck|wreckage|remains|crash remains)\b", re.I)
_PART_REVIEW = re.compile(
    r"nose section|cockpit section|fuselage section|forward fuselage|front fuselage|"
    r"fuselage only|cockpit only|wreckage|remains of|recovered wreck|\bhulk\b", re.I)

# The exhibit itself is a replica: said outright, or in the opening words.
_REPLICA_HIGH = [
    re.compile(rf"\bis an? ((full[- ]scale|full[- ]size|flying|static|wooden|"
               rf"fibreglass|fiberglass|plastic|non-flying|airworthy) )*({_REPLICA_WORD})\b", re.I),
    re.compile(rf"\b({_REPLICA_WORD})s?,? not an? (original|real|genuine)", re.I),
    re.compile(rf"^\W*(a |an |the )?((full[- ]scale|full[- ]size|flying|static|wooden|"
               rf"fibreglass|fiberglass|plastic|non-flying|airworthy|modern|faithful|"
               rf"\d/\d[- ]scale|scale) )*({_REPLICA_WORD})\b", re.I),
]
_REPLICA_REVIEW = re.compile(rf"\b({_REPLICA_WORD})s?\b", re.I)


def _extent(text: str, match: re.Match) -> str:
    """Which completeness value the matched wording points at."""
    found = match.group(0)
    if re.search(r"wreck|remains", found, re.I):
        return "wreckage"
    if _COCKPIT.search(found):
        return "cockpit"
    if re.search(r"\bfuselage\b", found, re.I) and not re.search(r"fuselage section", found, re.I):
        return "fuselage"
    if re.search(r"section|parts", found, re.I) and _COCKPIT.search(text[:120]):
        return "cockpit"
    return "section"


def classify(description: str | None):
    """(completeness, is_replica, confidence, evidence) or None for an
    ordinary record. Pure: no network, no database."""
    text = " ".join((description or "").split())
    if not text:
        return None
    completeness, replica, grades, evidence = "complete", False, [], []

    hit = next((m for p in _PART_HIGH if (m := p.search(text))), None)
    wreck = _WRECK_HIGH.search(text)
    if wreck:
        completeness, hit = "wreckage", wreck
        grades.append("high")
    elif hit:
        completeness = _extent(text, hit)
        grades.append("high")
    else:
        hit = _PART_REVIEW.search(text)
        if hit:
            completeness = _extent(text, hit)
            grades.append("review")
    if hit:
        evidence.append(hit.group(0).strip(" .,;:"))

    rhit = next((m for p in _REPLICA_HIGH if (m := p.search(text))), None)
    if rhit:
        replica = True
        grades.append("high")
    else:
        rhit = _REPLICA_REVIEW.search(text)
        if rhit:
            replica = True
            grades.append("review")
    if rhit:
        evidence.append(rhit.group(0).strip(" .,;:"))

    if not grades:
        return None
    return (completeness, replica,
            "review" if "review" in grades else "high", "; ".join(evidence))


def every_aircraft(client, per_page=100, pause=20):
    """Every record, a page at a time. The public search endpoint allows 120
    requests a minute and the catalogue is 300+ pages, so a 429 is expected
    part-way through: wait and ask for the same page again."""
    from airplane_api import ApiError
    page = 1
    while True:
        try:
            # Sorted by id: the default order is not unique, so pages
            # fetched a minute apart can repeat some rows and skip others.
            data = client.get("/api/v1/aircraft/search", page=page, per_page=per_page,
                              sort_by="id", sort_dir="asc")
        except ApiError as exc:
            if exc.status != 429:
                raise
            print(f"  rate limited at page {page}; waiting {pause}s", file=sys.stderr)
            time.sleep(pause)
            continue
        yield from data.get("results", [])
        if page >= (data.get("pages") or 1):
            return
        page += 1


def main() -> int:
    from airplane_api import AirplaneClient
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--api-key", default=None)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "completeness_review.tsv"))
    ap.add_argument("--accept-high", action="store_true",
                    help="pre-fill decision=y on high-confidence rows")
    args = ap.parse_args()
    client = AirplaneClient(base_url=args.base_url, api_key=args.api_key)

    rows, seen, counts = [], 0, {}
    ids = set()
    for a in every_aircraft(client):
        if a["id"] in ids:
            continue
        ids.add(a["id"])
        seen += 1
        # Already annotated: nothing to plan.
        if a.get("is_replica") or (a.get("completeness") or "complete") != "complete":
            counts["already annotated"] = counts.get("already annotated", 0) + 1
            continue
        verdict = classify(a.get("description"))
        if verdict is None:
            continue
        completeness, replica, confidence, evidence = verdict
        counts[confidence] = counts.get(confidence, 0) + 1
        rows.append({
            "decision": "y" if args.accept_high and confidence == "high" else "",
            "id": a["id"], "tail_number": a.get("tail_number") or "",
            "designation": f"{a.get('manufacturer') or ''} {a.get('full_designation') or a.get('model')}".strip(),
            "completeness": completeness, "is_replica": "true" if replica else "false",
            "confidence": confidence, "evidence": evidence,
            "description": " ".join((a.get("description") or "").split()),
        })
    rows.sort(key=lambda r: (r["confidence"] != "high", r["designation"], r["id"]))
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{seen:,} records read, {len(rows):,} candidates -> {args.out}")
    for key in ("high", "review", "already annotated"):
        print(f"  {key:<18} {counts.get(key, 0):,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
