#!/usr/bin/env python3
"""Link the eight live facts into the catalogue, and fix three of them.

Run AFTER migrate_aircraft_facts_designations.sql is applied and this
branch is deployed -- until then the API ignores "designations".

    AIRPLANE_HOST=airplane.museum AIRPLANE_KEY=amt_... python3 scripts/fix_facts_nov2026.py --dry-run
    AIRPLANE_HOST=airplane.museum AIRPLANE_KEY=amt_... python3 scripts/fix_facts_nov2026.py

What changes (audit 29 Nov 2026):
  * all 8: designations added. Every fact had aircraft_id NULL, so none
    linked anywhere in the catalogue.
  * #5 Harrier, #7 An-225, #8 Cessna 172: source was a bare homepage
    (nasm.si.edu, antonov.com, cessna.txtav.com); replaced with a page
    that actually states the fact.
  * #6 Wright Flyer: text was WRONG. Only the first flight (120 ft) was
    shorter than a 747's wingspan; Wilbur's fourth that day went 852 ft.
  * #8 Cessna 172: "in production longer than any other aircraft" skips
    the 1986-1996 production gap and is not what sources say. The sourced
    record is "more built than any other aircraft".
  * #5 Harrier: "a system called thrust vectoring in forward flight" was
    garbled; rewritten.
An-225 will still show no catalogue link: the only one was destroyed in
2022 and nothing in the collection matches. Its admin row flags that.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from airplane_api import AirplaneClient  # noqa: E402

CHANGES = {
    1: {"designations": "SR-71"},
    2: {"designations": "B-52, NB-52"},
    3: {"designations": "B-36, RB-36"},
    4: {"designations": "U-2, TR-1"},
    5: {"designations": "Harrier, AV-8, TAV-8, Sea Harrier, P.1127, XV-6",
        "fact": ("The Harrier hovers on a single Pegasus engine whose four nozzles swivel "
                 "together: pointed straight down they lift it vertically, turned to the "
                 "rear they drive it forward like a conventional jet."),
        "source_url": "https://si.edu/object/hawker-siddeley-xv-6a-kestrel-fga-mk-1:nasm_A19740943000"},
    6: {"designations": "Flyer",
        "fact": ("The first powered flight, on 17 December 1903, covered 120 feet -- less "
                 "than the wingspan of a Boeing 747. Wilbur's fourth flight that day "
                 "reached 852 feet.").replace(" -- ", " — ")},
    7: {"designations": "An-225",
        "source_url": "https://en.wikipedia.org/wiki/Antonov_An-225_Mriya"},
    8: {"designations": "172, T-41",
        "fact": ("Since deliveries began in 1956, more Cessna 172 Skyhawks have been built "
                 "than any other aircraft in history."),
        "source_url": "https://aopa.org/news-and-media/all-news/2019/december/pilot/budget-buy-cessna-172"},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    c = AirplaneClient()
    live = {f["id"]: f for f in c.get("/api/v1/facts", include_inactive="true")["results"]}
    for fid, patch in CHANGES.items():
        cur = live.get(fid)
        if cur is None:
            print(f"#{fid}: not found, skipped"); continue
        diff = {k: v for k, v in patch.items()
                if (", ".join(cur.get(k) or []) if k == "designations" else cur.get(k)) != v}
        if not diff:
            print(f"#{fid}: already done"); continue
        print(f"#{fid}: {', '.join(diff)}")
        if args.dry_run:
            continue
        out = c.patch(f"/api/v1/facts/{fid}", json=diff)
        link = out.get("link")
        print(f"    -> {link['url'] + ' (' + str(link['airframe_count']) + ')' if link else 'no catalogue match'}")


if __name__ == "__main__":
    main()
