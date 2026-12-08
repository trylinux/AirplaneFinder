"""Remove links to a lapsed/hijacked domain from one museum's citations.

The citation itself (source, title, date, basis) is kept; only its URL is
dropped, so the record still says where the fact came from without sending
visitors to a site that now redirects elsewhere. Covers the museum's own
citations and those of every aircraft linked to it.

Dry run by default:
    python3 data/batch12/strip_dead_domain_links.py --museum 3175 --domain eaglesmereairmuseum.org
    ... --apply        (needs AIRPLANE_API_KEY, readwrite)
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from airplane_api import AirplaneClient  # noqa: E402


def cleaned(sources, domain):
    out, hits = [], 0
    for s in sources:
        item = {"source": s["source"], "basis": s.get("basis") or "record"}
        for f in ("url", "title", "source_date"):
            if s.get(f):
                item[f] = s[f]
        if domain in (item.get("url") or ""):
            item.pop("url")
            hits += 1
        out.append(item)
    return out, hits


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--museum", type=int, required=True)
    p.add_argument("--domain", required=True)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    c = AirplaneClient()
    if a.apply and not c.api_key:
        print("error: --apply needs AIRPLANE_API_KEY", file=sys.stderr)
        return 2
    m = c.get(f"/api/v1/museums/{a.museum}")
    targets = [f"/api/v1/museums/{a.museum}/sources"]
    targets += [f"/api/v1/aircraft/{x['id']}/sources" for x in m["aircraft"]]
    failed = total = 0
    for path in targets:
        time.sleep(0.3)
        new, hits = cleaned(c.get(path)["sources"], a.domain)
        if not hits:
            continue
        total += hits
        print(f"  {'fix ' if a.apply else 'would fix'} {path}: {hits} link(s)")
        if a.apply:
            try:
                c.put(path, {"sources": new})
            except Exception as e:  # keep going; report at the end
                failed += 1
                print(f"  FAIL {path}: {e}", file=sys.stderr)
    print(f"\n{total} link(s) to {a.domain}" + ("" if a.apply else " - dry run, nothing written."))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
