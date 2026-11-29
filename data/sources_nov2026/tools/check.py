"""Fact-preservation check for rewritten descriptions.

Every token in the original that carries an identifier or a number must
survive somewhere: in the new description, or in a citation (title, date,
url, source). Month names and day/month/year re-orderings are normalised,
and known shorthand expansions are accepted.

Usage: python3 check.py chunks/c000.jsonl out/c000.jsonl
Prints a summary and writes <out>.issues.jsonl.
"""
import json, re, sys

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
FULL = {"january": 1, "february": 2, "march": 3, "april": 4, "june": 6, "july": 7,
        "august": 8, "september": 9, "sept": 9, "october": 10, "november": 11, "december": 12}
SLUGS = None


def tokens(text):
    """Identifier-ish tokens: anything containing a digit, plus ALL-CAPS codes."""
    out = set()
    for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9/.\-+']*[A-Za-z0-9]|[0-9]", text or ""):
        t = t.strip(".-'")
        if not t:
            continue
        if re.search(r"\d", t):
            out.add(t)
        elif re.fullmatch(r"[A-Z]{2,}[A-Z0-9-]*", t) and len(t) <= 10:
            out.add(t)
    return out


def haystack(row):
    parts = [row.get("description") or ""]
    for c in row.get("citations") or []:
        for k in ("title", "source_date", "url", "source"):
            if c.get(k):
                parts.append(str(c[k]))
        d = c.get("source_date") or ""
        bits = d.split("-")
        parts.extend(bits)
        if len(bits) >= 2:
            parts.append(str(int(bits[1])))
        if len(bits) == 3:
            parts.append(str(int(bits[2])))
    return " ".join(parts)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


ALLOW_GONE = {  # shorthand the guide tells writers to expand
    "TOS", "TOC", "SOC", "WFU", "CN", "MSN", "FY", "OSM", "DVIDS", "HMDB", "NMUSAF",
    "ABPIC", "URL", "WWW", "HTTP", "HTTPS",
}


CITED_ABBR = {"FAA": {"faa-registry"}, "BR": {"bharat-rakshak"}, "WBI": {"warbirds-of-india"},
              "AV": {"aerial-visuals"}, "RP": {"russianplanes"}, "SM": {"spottingmode"}}


def missing(orig, row):
    hay = haystack(row)
    hay_n = norm(hay)
    hay_tokens = {norm(t) for t in re.findall(r"[A-Za-z0-9/.\-+']+", hay)}
    miss = []
    for t in tokens(orig):
        if t.upper() in ALLOW_GONE:
            continue
        n = norm(t)
        if not n:
            continue
        if n in hay_tokens or (len(n) >= 4 and n in hay_n):
            continue
        # "1985-88" -> "1985 to 1988"
        m = re.fullmatch(r"(\d{4})[-/](\d{2})", t)
        if m and m.group(1) in hay and (m.group(1)[:2] + m.group(2)) in hay:
            continue
        # ISO date "2017-05-28" written out as "28 May 2017"
        m = re.fullmatch(r"(\d{4})-(\d{2})(?:-(\d{2}))?", t)
        if m and m.group(1) in hay and (not m.group(3) or str(int(m.group(3))) in hay_tokens):
            continue
        # dd/mm/yyyy or mm/yyyy written out
        m = re.fullmatch(r"(?:(\d{1,2})/)?(\d{1,2})/(\d{4})", t)
        if m and m.group(3) in hay and (not m.group(1) or str(int(m.group(1))) in hay_tokens):
            continue
        # abbreviation moved into its citation
        if t.upper() in CITED_ABBR and CITED_ABBR[t.upper()] & {c.get("source") for c in row.get("citations") or []}:
            continue
        # "09-13" -> "09:00 to 13:00", "8-9" -> "8 and 9": every part present
        parts = [norm(x) for x in re.split(r"[-/]", t) if norm(x)]
        if len(parts) > 1 and all(p in hay_tokens or norm(p + "00") in hay_n for p in parts):
            continue
        # "ex-110th" -> "formerly with the 110th"
        if t.lower().startswith("ex-") and norm(t[3:]) in hay_tokens:
            continue
        # "c.2000" / "Oct" / "9Jun"
        if n.startswith("c") and n[1:] in hay_tokens:
            continue
        miss.append(t)
    return miss


def main(src, out):
    orig = {}
    for line in open(src):
        r = json.loads(line)
        orig[r["id"]] = r["description"]
    issues, seen, n_rw, n_keep = [], set(), 0, 0
    for i, line in enumerate(open(out)):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            issues.append({"line": i, "problem": f"bad json: {e}"})
            continue
        rid = row.get("id")
        if rid not in orig:
            issues.append({"id": rid, "problem": "unknown id"})
            continue
        seen.add(rid)
        o = orig[rid]
        if row.get("action") == "keep":
            n_keep += 1
            if row.get("description") != o:
                issues.append({"id": rid, "problem": "keep but text changed"})
        else:
            n_rw += 1
        d = row.get("description") or ""
        if o.strip() and not d.strip():
            issues.append({"id": rid, "problem": "empty description"})
            continue
        probs = []
        if d and d[0].islower() and not re.match(r"(de|von|van|da|di|le|la|du|der|al|el)[ -]|[a-z]+[A-Z]|e[A-Z]|i[A-Z]", d):
            probs.append("starts lowercase")
        for para in d.split("\n\n"):
            if para.strip() and not re.search(r"[.!?)\"”']$", para.strip()):
                probs.append("paragraph without final punctuation")
        if re.search(r"https?://", d):
            probs.append("url left in prose")
        mt = missing(o, row)
        if mt:
            probs.append("missing: " + ", ".join(mt[:12]))
        for c in row.get("citations") or []:
            s = c.get("source", "")
            if not s or not (s in SLUGS or s == "museum" or s.startswith("web:") or s.startswith("new:")):
                probs.append(f"bad source {s!r}")
            sd = c.get("source_date")
            if sd and not re.fullmatch(r"\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?", sd):
                probs.append(f"bad date {sd!r}")
            u = c.get("url")
            if u and u not in o:
                probs.append("url not in original")
        if len(d) > max(600, 2.0 * len(o)):
            probs.append("much longer than original")
        if probs:
            issues.append({"id": rid, "problem": "; ".join(probs)})
    for rid in orig:
        if rid not in seen:
            issues.append({"id": rid, "problem": "no output row"})
    with open(out + ".issues.jsonl", "w") as f:
        for x in issues:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"{out}: rows={len(seen)}/{len(orig)} rewrite={n_rw} keep={n_keep} issues={len(issues)}")
    return issues


if __name__ == "__main__":
    import csv
    SLUGS = {r["slug"] for r in csv.DictReader(open(__file__.rsplit("/", 1)[0] + "/registry_core.tsv"), delimiter="\t")}
    main(sys.argv[1], sys.argv[2])
