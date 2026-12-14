#!/usr/bin/env python3
"""Import the March Field Air Museum top-up (18 missing items, Dec 2026).

Dry run by default: the server validates every row and reports what it would
create, writing nothing. Pass --apply to import for real.

Run it ONCE with --apply. Rows with no tail number are not de-duplicated by
bulk_import, so a second run would create those items again.

Usage:
    export AIRPLANE_BASE_URL=https://airplane.museum
    export AIRPLANE_API_KEY=amt_your_admin_key
    python3 scripts/import_march_field_topup.py            # dry run
    python3 scripts/import_march_field_topup.py --apply
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient  # noqa: E402

CSV = (Path(__file__).resolve().parent.parent / "data" / "california"
       / "march_field_topup_aircraft.csv")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()

    client = AirplaneClient()
    if not client.api_key:
        print("error: needs AIRPLANE_API_KEY (admin)", file=sys.stderr)
        return 2

    report = client.bulk_import_aircraft(data=CSV.read_text(encoding="utf-8"),
                                         fmt="csv", dry_run=not args.apply)
    errors = report.get("errors") or []
    print(f"{'APPLIED' if args.apply else 'DRY RUN'}: "
          f"created={report.get('created')} linked={report.get('linked')} "
          f"skipped={report.get('skipped')} errors={len(errors)}")
    for e in errors[:20]:
        print("  ", e)
    if not args.apply:
        print("\nNothing written. If created=18 and errors=0, re-run with --apply.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
