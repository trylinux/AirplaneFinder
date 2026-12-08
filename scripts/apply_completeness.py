#!/usr/bin/env python3
"""Apply reviewed completeness / is_replica decisions from plan_completeness.py.

    AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_... \\
        python3 scripts/apply_completeness.py              # dry run, the default
    ... python3 scripts/apply_completeness.py --apply

Reads completeness_review.tsv and writes ONLY the rows whose decision column
is `y`. Each is a two-field PATCH; nothing else on the record is touched.
Needs the columns from migrate_airframe_completeness.sql on the server and
refuses to run without them, because an older server would accept the PATCH
and silently drop both fields. Idempotent and safe to re-run.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from airplane_api import AirplaneClient, ApiError  # noqa: E402

VALUES = {"complete", "cockpit", "fuselage", "section", "wreckage"}
YES = {"y", "yes", "true", "1"}


def read_plan(path):
    """[(id, completeness, is_replica)] for accepted rows; raises on a bad one."""
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for n, row in enumerate(csv.DictReader(fh, delimiter="\t"), start=2):
            if (row.get("decision") or "").strip().lower() not in YES:
                continue
            completeness = (row.get("completeness") or "").strip().lower()
            if completeness not in VALUES:
                raise ValueError(f"line {n}: completeness {completeness!r} is not one of {sorted(VALUES)}")
            out.append((int(row["id"]), completeness,
                        (row.get("is_replica") or "").strip().lower() in YES))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    ap.add_argument("--plan", default=str(Path(__file__).resolve().parent / "completeness_review.tsv"))
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--api-key", default=None)
    args = ap.parse_args()
    try:
        plan = read_plan(args.plan)
    except (OSError, ValueError) as exc:
        print(f"Cannot read the plan: {exc}", file=sys.stderr)
        return 1
    client = AirplaneClient(base_url=args.base_url, api_key=args.api_key)
    done = already = failed = 0
    for aid, completeness, replica in plan:
        try:
            before = client.get(f"/api/v1/aircraft/{aid}")["aircraft"]
        except ApiError as exc:
            print(f"  MISSING {aid}: {exc}", file=sys.stderr)
            failed += 1
            continue
        if "completeness" not in before or "is_replica" not in before:
            print("This server has no completeness / is_replica fields. Run "
                  "migrate_airframe_completeness.sql and deploy first.", file=sys.stderr)
            return 1
        want = {"completeness": completeness, "is_replica": replica}
        diff = {k: v for k, v in want.items() if before.get(k) != v}
        if not diff:
            already += 1
            continue
        print(f"  {aid:<6} {before.get('full_designation') or before.get('model'):<14} "
              f"{before.get('tail_number') or '-':<12} {diff}")
        if args.apply:
            try:
                client.patch(f"/api/v1/aircraft/{aid}", json=diff)
            except ApiError as exc:
                print(f"  FAILED {aid}: {exc}", file=sys.stderr)
                failed += 1
                continue
        done += 1
    print(f"\n{done} {'changed' if args.apply else 'to change'}, {already} already correct, {failed} failed")
    if not args.apply and done:
        print("Dry run. Re-run with --apply to write.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
