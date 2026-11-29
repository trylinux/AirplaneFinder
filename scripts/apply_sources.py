#!/usr/bin/env python3
"""Apply the sources + description plan to a live airplane.museum.

Plan directory (default data/sources_nov2026/plan) holds:
    sources.json              [{slug, name, homepage_url, kind, publisher, notes}]
    (each .jsonl may be committed as .jsonl.gz; both are read)
    citations_aircraft.jsonl  {"id": 123, "sources": [citation, ...]}
    citations_museums.jsonl   {"id": 45,  "sources": [...]}
    descriptions.jsonl        {"id": 123, "old": "...", "new": "..."}

Steps, each resumable (progress logged under <plan>/../applied/):
    sources       POST /api/v1/sources; 409 = already there, fine.
    cite          POST /api/v1/sources/bulk_cite, 400 records a call.
                  Replace semantics, so re-running is harmless.
    descriptions  For each row: GET the record, and PATCH only if the live
                  description still equals "old". Anything edited since the
                  snapshot is skipped and listed in drifted.jsonl, never
                  overwritten.
    rollback      The reverse of descriptions: PATCH "old" back wherever the
                  live text still equals "new".

    AIRPLANE_KEY=amt_... python3 scripts/apply_sources.py sources cite descriptions
    add --dry-run to check every bulk_cite batch without writing.

The bulk endpoint shares the bulk_import limit (200/hour by default); the
whole catalogue is ~95 calls. Description PATCHes run on one thread by
default (--threads N for more; see the option help for why one).
"""
import argparse, json, os, sys, threading, time, queue, urllib.error, urllib.request

HOST = os.environ.get("AIRPLANE_HOST", "https://airplane.museum")
KEY = os.environ.get("AIRPLANE_KEY", "")
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PLAN = os.path.join(HERE, "..", "data", "sources_nov2026", "plan")


def call(method, path, body=None, tries=5):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Authorization": f"Bearer {KEY}", "User-Agent": "airplane-museum-apply-sources/1"}
    # Content-Type only with a body: Flask answers a bodiless GET that claims
    # to be JSON with 400 Bad Request, which failed every read-back check.
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(HOST + path, data=data, method=method, headers=headers)
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            raw = e.read()
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                wait = 60 if e.code == 429 else 4 * (attempt + 1)
                print(f"  HTTP {e.code} on {path}; retrying in {wait}s", flush=True)
                time.sleep(wait)
                continue
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, {"raw": raw.decode(errors="replace")[:300]}
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < tries - 1:
                time.sleep(4 * (attempt + 1))
                continue
            return 0, {"error": str(e)}


def jsonl(path):
    """Read <path> or, if only the committed gzip exists, <path>.gz."""
    import gzip
    opener = (lambda: open(path)) if os.path.exists(path) else (lambda: gzip.open(path + ".gz", "rt"))
    with opener() as f:
        return [json.loads(l) for l in f if l.strip()]


class Log:
    def __init__(self, path):
        self.path = path
        self.done = set()
        if os.path.exists(path):
            self.done = {l.strip() for l in open(path) if l.strip()}
        self.fh = open(path, "a")
        self.lock = threading.Lock()

    def add(self, key):
        with self.lock:
            self.fh.write(f"{key}\n")
            self.fh.flush()
            self.done.add(str(key))


def step_sources(plan, logdir, dry):
    srcs = json.load(open(os.path.join(plan, "sources.json")))
    log = Log(os.path.join(logdir, "sources.done"))
    made = exist = 0
    for s in srcs:
        if s["slug"] in log.done:
            continue
        if dry:
            continue
        code, body = call("POST", "/api/v1/sources", s)
        if code == 201:
            made += 1
        elif code == 409:
            exist += 1
        else:
            sys.exit(f"source {s['slug']}: HTTP {code} {body}")
        log.add(s["slug"])
    print(f"sources: created={made} existing={exist} total={len(srcs)}")


def step_cite(plan, logdir, dry, batch=400):
    rows = [("aircraft", r) for r in jsonl(os.path.join(plan, "citations_aircraft.jsonl"))]
    rows += [("museums", r) for r in jsonl(os.path.join(plan, "citations_museums.jsonl"))]
    log = Log(os.path.join(logdir, "cite.done" if not dry else "cite.dryrun"))
    todo = [(g, r) for g, r in rows if f"{g}:{r['id']}" not in log.done]
    print(f"cite: {len(todo)} records to send ({len(rows) - len(todo)} already done)")
    missing = open(os.path.join(logdir, "cite_missing.jsonl"), "a")
    for k in range(0, len(todo), batch):
        chunk = todo[k:k + batch]
        while chunk:
            body = {"aircraft": {}, "museums": {}, "dry_run": dry}
            for g, r in chunk:
                body[g][str(r["id"])] = r["sources"]
            code, resp = call("POST", "/api/v1/sources/bulk_cite", body)
            if code == 200:
                for g, r in chunk:
                    log.add(f"{g}:{r['id']}")
                print(f"  {k + len(chunk)}/{len(todo)} {resp}", flush=True)
                break
            if code == 400 and resp.get("errors"):
                # Records deleted since the snapshot: drop them and resend.
                gone = {(e["group"], e.get("id")) for e in resp["errors"]
                        if e.get("errors") == ["no such record."]}
                other = [e for e in resp["errors"] if e.get("errors") != ["no such record."]]
                if other:
                    sys.exit(f"bulk_cite rejected: {json.dumps(other)[:2000]}")
                for g, rid in gone:
                    missing.write(json.dumps({"group": g, "id": rid}) + "\n")
                chunk = [(g, r) for g, r in chunk if (g, r["id"]) not in gone]
                continue
            sys.exit(f"bulk_cite HTTP {code}: {resp}")


def _desc_worker(q, log, drift, errs, counts, reverse):
    while True:
        try:
            row = q.get_nowait()
        except queue.Empty:
            return
        frm, to = (row["new"], row["old"]) if reverse else (row["old"], row["new"])
        code, cur = call("GET", f"/api/v1/aircraft/{row['id']}")
        if code == 404:
            drift.write(json.dumps({"id": row["id"], "reason": "deleted"}) + "\n")
            counts["drift"] += 1
        elif code != 200:
            errs.write(json.dumps({"id": row["id"], "get": code}) + "\n")
            counts["err"] += 1
        elif (cur["aircraft"]["description"] or "") == to:
            log.add(row["id"])
            counts["same"] += 1
        elif (cur["aircraft"]["description"] or "") != frm:
            drift.write(json.dumps({"id": row["id"], "reason": "edited since snapshot",
                                    "live": cur["aircraft"]["description"]}, ensure_ascii=False) + "\n")
            counts["drift"] += 1
        else:
            code, resp = call("PATCH", f"/api/v1/aircraft/{row['id']}", {"description": to})
            if code == 200:
                log.add(row["id"])
                counts["ok"] += 1
            else:
                errs.write(json.dumps({"id": row["id"], "patch": code, "resp": resp})[:600] + "\n")
                counts["err"] += 1
        n = sum(counts.values())
        if n % 500 == 0:
            print(f"  {n} {dict(counts)}", flush=True)


def step_descriptions(plan, logdir, dry, reverse=False, threads=1):
    rows = jsonl(os.path.join(plan, "descriptions.jsonl"))
    name = "rollback" if reverse else "descriptions"
    log = Log(os.path.join(logdir, f"{name}.done"))
    todo = [r for r in rows if str(r["id"]) not in log.done]
    print(f"{name}: {len(todo)} to do ({len(rows) - len(todo)} already done)")
    if dry:
        return
    q = queue.Queue()
    for r in todo:
        q.put(r)
    drift = open(os.path.join(logdir, f"{name}_drifted.jsonl"), "a")
    errs = open(os.path.join(logdir, f"{name}_errors.jsonl"), "a")
    counts = {"ok": 0, "same": 0, "drift": 0, "err": 0}
    ts = [threading.Thread(target=_desc_worker, args=(q, log, drift, errs, counts, reverse),
                           daemon=True) for _ in range(threads)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    print(f"{name}: {counts}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", nargs="+", choices=["sources", "cite", "descriptions", "rollback"])
    ap.add_argument("--plan", default=DEFAULT_PLAN)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--threads", type=int, default=1,
                    help="description PATCH workers (default 1). Every write also updates "
                         "the key owner's users row, so >1 writer contends on that row and "
                         "the server answers 500 until a retry wins")
    a = ap.parse_args()
    if not KEY:
        sys.exit("Set AIRPLANE_KEY to an admin API key.")
    logdir = os.path.join(os.path.dirname(os.path.abspath(a.plan)), "applied")
    os.makedirs(logdir, exist_ok=True)
    for s in a.steps:
        if s == "sources":
            step_sources(a.plan, logdir, a.dry_run)
        elif s == "cite":
            step_cite(a.plan, logdir, a.dry_run)
        elif s == "descriptions":
            step_descriptions(a.plan, logdir, a.dry_run, threads=a.threads)
        elif s == "rollback":
            step_descriptions(a.plan, logdir, a.dry_run, reverse=True, threads=a.threads)


if __name__ == "__main__":
    main()
