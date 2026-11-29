import json, re, sys
ALLOWED = {"museum-20","museum-26","naval-history-heritage","ref-smithsonian","museum-33","museum-34","museum-1807","museum-1987",
           "museum-36","museum-101","museum-4032","museum-32","museum-38","museum-35","museum-3170","ref-nasa",
           "ref-air-and-space-forces-magazine","wikipedia"}
BANNED = ["iconic","legendary","storied","testament","stands as","cemented","renowned","beloved","workhorse","game-changer",
          "not just","in conclusion","worth noting","pivotal","crucial role","a true ","truly","remarkable","boasting"]
bad = 0
for slug in sys.argv[1:]:
    errs = []
    try:
        d = json.load(open(f"/home/claude/learn_batch2/{slug}.json"))
    except Exception as e:
        print(slug, "FAIL cannot read:", e); bad += 1; continue
    s = d.get("summary", ""); secs = d.get("sections", []); cites = d.get("citations", [])
    if len(secs) != 1 or secs[0].get("heading", "") != "": errs.append("need exactly one untitled section")
    body = secs[0]["body"] if secs else ""
    if "\n\n" in s or "\n\n" in body: errs.append("blank line inside a paragraph: must be exactly two paragraphs")
    words = len(s.split()) + len(body.split())
    if not 100 <= words <= 150: errs.append(f"{words} words (need 100-150)")
    txt = s + " " + body
    used = {int(n) for n in re.findall(r"\[(\d+)\]", txt)}
    if used != set(range(1, len(cites) + 1)): errs.append(f"markers {sorted(used)} vs {len(cites)} citations")
    for c in cites:
        if c.get("source") not in ALLOWED: errs.append(f"source not allowed: {c.get('source')}")
        if not str(c.get("url", "")).startswith("https://"): errs.append(f"bad url: {c.get('url')}")
        if not c.get("title"): errs.append("citation missing title")
    if "—" in txt or "–" in txt or " - " in txt: errs.append("dash found")
    low = txt.lower()
    for b in BANNED:
        if b in low: errs.append(f"banned phrase: {b}")
    if re.match(r"(?i)^the [^.]{0,60}? (is|was) an? ", s): errs.append("opens with 'The X is a ...'")
    if d.get("status") != "draft": errs.append("status must be draft")
    try:
        ev = open(f"/home/claude/learn_batch2/{slug}.evidence.md").read()
        if len(ev) < 200: errs.append("evidence file too short")
    except FileNotFoundError:
        errs.append("missing evidence file")
    print(slug, "OK" if not errs else "FAIL " + "; ".join(errs), f"({words} words)")
    bad += bool(errs)
sys.exit(1 if bad else 0)
