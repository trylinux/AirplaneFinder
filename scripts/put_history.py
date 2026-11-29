#!/usr/bin/env python3
"""Upload a Learn history from a JSON file.

    AIRPLANE_HOST=airplane.museum AIRPLANE_KEY=amt_... \\
        python3 scripts/put_history.py data/learn/p-51.json --dry-run
    ... python3 scripts/put_history.py data/learn/p-51.json

The type slug is the file name (p-51.json -> /learn/p-51) unless --slug is
given. Keys starting with "_" are stripped, so the template's note can stay
in the file. A PUT replaces the whole history: sections and citations are
exactly what the file holds. See data/learn/TEMPLATE.json.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from airplane_api import AirplaneClient, ApiError  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--slug", help="type slug, when uploading a single file not named after it")
    ap.add_argument("--dry-run", action="store_true", help="validate on the server, save nothing")
    args = ap.parse_args()
    if args.slug and len(args.files) > 1:
        ap.error("--slug only makes sense with one file")
    c = AirplaneClient()
    failed = 0
    for path in args.files:
        slug = args.slug or os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as fh:
            body = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
        q = "?dry_run=true" if args.dry_run else ""
        try:
            out = c._request("PUT", f"/api/v1/learn/{slug}{q}", json=body)
        except ApiError as e:
            failed += 1
            errs = e.payload.get("errors") if isinstance(e.payload, dict) else None
            print(f"{slug}: {e.status}")
            for err in errs or [str(e)]:
                print(f"    {err}")
            continue
        if args.dry_run:
            print(f"{slug}: valid -- {out['sections']} sections, {out['citations']} citations, "
                  f"{out['word_count']} words{' (replaces existing)' if out['exists'] else ''}")
        else:
            print(f"{slug}: saved as {out['status']} -- {out['word_count']} words")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
