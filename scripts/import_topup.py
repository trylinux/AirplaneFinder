#!/usr/bin/env python3
"""Import a museum top-up CSV through /api/v1/aircraft/bulk_import.

Dry run by default: the server validates every row and reports what it would
create, writing nothing. Pass --apply to import for real.

Run --apply ONCE per file. Rows with no tail number are not de-duplicated by
bulk_import, so a second run would create those items again.

Usage:
    export AIRPLANE_BASE_URL=https://airplane.museum
    export AIRPLANE_API_KEY=amt_your_admin_key
    python3 scripts/import_topup.py --csv data/arizona/pima_topup_dec2026_aircraft.csv
    python3 scripts/import_topup.py --csv data/arizona/pima_topup_dec2026_aircraft.csv --apply
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from airplane_api import AirplaneClient  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True)
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()

    path = Path(args.csv)
    text = path.read_text(encoding="utf-8")
    n = sum(1 for _ in csv.DictReader(text.splitlines()))
    client = AirplaneClient()
    if not client.api_key:
        print("error: needs AIRPLANE_API_KEY (admin)", file=sys.stderr)
        return 2

    report = client.bulk_import_aircraft(data=text, fmt="csv",
                                         dry_run=not args.apply)
    errors = report.get("errors") or []
    print(f"{'APPLIED' if args.apply else 'DRY RUN'} {path.name}: rows={n} "
          f"created={report.get('created')} linked={report.get('linked')} "
          f"errors={len(errors)}")
    for e in errors[:20]:
        print("  ", e)
    if not args.apply:
        print(f"\nNothing written. If created={n} and errors=0, re-run with --apply.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
