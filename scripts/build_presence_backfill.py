#!/usr/bin/env python3
"""Build the presence-confidence backfill from website-verification evidence.

    python3 scripts/build_presence_backfill.py \\
        --evidence data/verification_evidence --exhibits exhibits.json \\
        --out data/cleanup_dec2026/presence_confidence_backfill_dec2026.json

--evidence holds bN/facts_<museum_id>.json files: one entry per aircraft the
DB had at that museum, with the status the museum's site gave, a confidence
(high/medium/low), the museum URL and an issues list. --exhibits is a current
GET /api/v1/exhibits?limit=100000 dump; a row is written only for a link that
still joins that aircraft to that museum.

classify() holds the rules. In short:
  - the museum's complete list omits it (not_on_site / elsewhere) -> unverified
  - the site could not be read, or has no list ("unverified: ...") -> reported:
    the link rests on the secondary sources it was seeded from
  - the museum's page was only reachable as a stored copy -> listed if the
    match was high/medium, else reported; never confirmed, and undated
  - otherwise high -> confirmed, medium -> listed, low -> reported
confirmed and listed need a museum URL; without one the row drops to
reported. Links no batch reached are left 'unverified' (no row).

When a museum was checked more than once, the latest batch wins
(BATCH_ORDER below).
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

# Research dates of each batch directory; later entries supersede earlier ones.
BATCH_ORDER = [
    ("b2", "2026-12-07"), ("b3", "2026-12-07"), ("b4", "2026-12-07"), ("b5", "2026-12-07"),
    ("b6", "2026-12-07"), ("b7", "2026-12-07"), ("b8", "2026-12-07"),
    ("b9", "2026-12-08"), ("b10", "2026-12-08"), ("b11", "2026-12-08"), ("b12", "2026-12-08"),
    ("b13", "2026-12-08"), ("b14", "2026-12-08"), ("b15", "2026-12-08"), ("b16", "2026-12-08"),
    ("b17", "2026-12-08"), ("rr", "2026-12-08"),
    ("b18", "2026-12-09"), ("b19", "2026-12-09"), ("b20", "2026-12-09"),
]
ABSENT = {"not_on_site", "elsewhere"}


def _issues_text(fact):
    issues = fact.get("issues")
    if isinstance(issues, list):
        return " ".join(str(i) for i in issues).lower()
    return str(issues or "").lower()


def _http_url(url):
    if not isinstance(url, str) or len(url) > 500:
        return None
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc or "@" in parts.netloc:
        return None
    if re.search(r"[\x00-\x20\x7f]", url.strip()):
        return None
    return url.strip()


def classify(fact, batch_date):
    """(level, verified_at, verified_url, why) for one facts entry."""
    status = (fact.get("status") or "").strip().lower()
    conf = (fact.get("confidence") or "low").strip().lower()
    issues = _issues_text(fact)
    url = _http_url(fact.get("url"))
    if status in ABSENT:
        return ("unverified", batch_date, url,
                f"Museum's own list omits it ({status.replace('_', ' ')}).")
    if "unverified" in issues:
        return ("reported", batch_date, None,
                "Museum site unreadable or has no list; rests on secondary sources.")
    if "stored copy" in issues:
        if conf in ("high", "medium") and url:
            return ("listed", None, url, "Matched on a stored copy of the museum's page (undated).")
        return ("reported", None, None, "Only a stored copy of the museum's page; weak match.")
    if conf == "high" and url:
        return ("confirmed", batch_date, url, "Museum's own page names this airframe.")
    if conf in ("high", "medium") and url:
        return ("listed", batch_date, url, "Museum's page lists the type; airframe not identified.")
    return ("reported", batch_date, None, "Weak or no match on the museum's page.")


def load_evidence(root):
    """{(aircraft_id, museum_id): (fact, batch_date, batch)} -- latest batch wins."""
    out = {}
    root = Path(root)
    for batch, when in BATCH_ORDER:
        for f in sorted((root / batch).glob("facts_*.json")):
            m = re.match(r"facts_(\d+)\.json$", f.name)
            if not m:
                continue
            museum_id = int(m.group(1))
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            items = data.items() if isinstance(data, dict) else (
                (str(x.get("id")), x) for x in data if isinstance(x, dict))
            for key, fact in items:
                try:
                    aid = int(key)
                except (TypeError, ValueError):
                    continue
                if isinstance(fact, dict):
                    out[(aid, museum_id)] = (fact, when, batch)
    return out


def build(evidence, exhibits):
    """Backfill rows for links that still exist, plus a summary Counter."""
    links = {}
    for e in exhibits:
        a = e.get("aircraft") or {}
        links[(a.get("id") or e.get("aircraft_id"), e.get("museum_id"))] = e
    rows, summary = [], collections.Counter()
    for (aid, mid), (fact, when, batch) in sorted(evidence.items()):
        link = links.get((aid, mid))
        if link is None:
            summary["link gone (deleted or relinked since)"] += 1
            continue
        level, verified_at, url, why = classify(fact, when)
        current = link.get("presence_confidence") or "unverified"
        if current == level and level == "unverified":
            summary["already unverified"] += 1
            continue
        rows.append({"id": link["id"], "aircraft_id": aid, "museum_id": mid,
                     "expect": current, "presence_confidence": level,
                     "verified_at": verified_at, "verified_url": url,
                     "why": f"{batch}: {why}"})
        summary[level] += 1
    return rows, summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--exhibits", required=True, help="GET /api/v1/exhibits dump (JSON)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dump = json.loads(Path(args.exhibits).read_text(encoding="utf-8"))
    exhibits = dump["results"] if isinstance(dump, dict) else dump
    rows, summary = build(load_evidence(args.evidence), exhibits)
    Path(args.out).write_text(json.dumps({
        "source_date": "2026-12",
        "note": "Presence confidence from website-verification batches 2-20; see "
                "scripts/build_presence_backfill.py for the rules.",
        "rows": rows,
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(rows)} rows -> {args.out}")
    for k, v in summary.most_common():
        print(f"  {v:6d}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
