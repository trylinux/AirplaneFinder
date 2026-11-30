"""Format checker for type batch 02. Usage: python3 _check.py <slug> [<slug> ...]

Checks <slug>.type.json (type record) and <slug>.json (Learn profile) plus their
evidence files. Content accuracy is checked separately by the verifiers.
"""
import json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
ALLOWED = {"museum-20", "museum-26", "naval-history-heritage", "ref-smithsonian", "museum-33",
           "museum-34", "museum-1807", "museum-1987", "museum-36", "museum-101", "museum-4032",
           "museum-32", "museum-38", "museum-35", "museum-3170", "ref-nasa",
           "ref-air-and-space-forces-magazine", "wikipedia"}
BANNED = ["iconic", "legendary", "storied", "testament", "stands as", "cemented", "renowned",
          "beloved", "workhorse", "game-changer", "revolutionary", "not just", "in conclusion",
          "worth noting", "pivotal", "crucial role", "a true ", "truly", "remarkable", "boasting"]
FIELDS = {"model", "variant", "display_name", "manufacturer", "manufacturer_scope", "model_name",
          "also_built_by", "origin_country", "description", "aircraft_type", "role_type",
          "wing_type", "military_civilian", "first_flight_year", "introduced_year",
          "retired_year", "number_built", "spec_basis", "crew", "engines", "length_m",
          "wingspan_m", "height_m", "max_speed_kmh", "range_km", "ceiling_m", "source_name",
          "source_url", "wikipedia_url", "is_published"}
SPEC = ("crew", "engines", "length_m", "wingspan_m", "height_m", "max_speed_kmh", "range_km",
        "ceiling_m")
ROLES = {"bomber", "transport", "recon", "electronic_warfare", "fighter", "tanker",
         "search_rescue", "ground_attack", "utility", "trainer", "test", "drone"}


def style(txt, errs, where):
    if "—" in txt or "–" in txt or " - " in txt:
        errs.append(f"{where}: dash found")
    low = txt.lower()
    for b in BANNED:
        if b in low:
            errs.append(f"{where}: banned phrase '{b}'")


def check_type(slug):
    errs = []
    try:
        r = json.load(open(f"{D}/{slug}.type.json"))
    except Exception as e:
        return [f"type: cannot read: {e}"]
    if not isinstance(r, dict):
        return ["type: must be one JSON object"]
    unknown = {k for k in r if k not in FIELDS and not k.startswith("_")}
    if unknown:
        errs.append(f"type: unknown fields {sorted(unknown)}")
    for f in ("model", "display_name", "description"):
        if not str(r.get(f) or "").strip():
            errs.append(f"type: missing {f}")
    desc = r.get("description") or ""
    paras = [p for p in desc.split("\n\n") if p.strip()]
    if len(paras) != 3:
        errs.append(f"type: description has {len(paras)} paragraphs (need 3, split by \\n\\n)")
    if not 775 <= len(desc) <= 1090:
        errs.append(f"type: description {len(desc)} chars (need 775-1090)")
    style(desc, errs, "type")
    if r.get("aircraft_type") not in ("fixed_wing", "rotary_wing", "missile_rocket"):
        errs.append(f"type: aircraft_type {r.get('aircraft_type')!r}")
    if r.get("role_type") and r["role_type"] not in ROLES:
        errs.append(f"type: role_type {r['role_type']!r} not in vocabulary")
    if r.get("wing_type") and (r["wing_type"] not in ("monoplane", "biplane", "triplane")
                               or r.get("aircraft_type") != "fixed_wing"):
        errs.append("type: wing_type invalid or set on a non-fixed_wing type")
    if r.get("military_civilian") not in ("military", "civilian"):
        errs.append("type: military_civilian must be military or civilian")
    if any(r.get(f) not in (None, "") for f in SPEC) and not (r.get("spec_basis") or "").strip():
        errs.append("type: spec figures present but spec_basis missing")
    if len(r.get("spec_basis") or "") > 100:
        errs.append("type: spec_basis over 100 chars")
    for f in ("first_flight_year", "introduced_year", "retired_year", "number_built",
              "max_speed_kmh", "range_km", "ceiling_m"):
        if r.get(f) is not None and not isinstance(r[f], int):
            errs.append(f"type: {f} must be an integer")
    for f in ("length_m", "wingspan_m", "height_m"):
        if r.get(f) is not None and not isinstance(r[f], (int, float)):
            errs.append(f"type: {f} must be a number")
    if r.get("is_published") is not False:
        errs.append("type: is_published must be false (staged)")
    for f in ("source_url", "wikipedia_url"):
        if r.get(f) and not str(r[f]).startswith("https://"):
            errs.append(f"type: {f} must be https")
    if "grokipedia" in json.dumps(r).lower():
        errs.append("type: Grokipedia is not allowed")
    try:
        if len(open(f"{D}/{slug}.type.evidence.md").read()) < 300:
            errs.append("type: evidence file too short")
    except FileNotFoundError:
        errs.append("type: missing evidence file")
    return errs


def check_profile(slug):
    errs = []
    try:
        d = json.load(open(f"{D}/{slug}.json"))
    except Exception as e:
        return [f"profile: cannot read: {e}"]
    s = d.get("summary", "")
    secs = d.get("sections", [])
    cites = d.get("citations", [])
    if len(secs) != 1 or secs[0].get("heading", "") != "":
        errs.append("profile: need exactly one untitled section")
    body = secs[0]["body"] if secs else ""
    if "\n\n" in s or "\n\n" in body:
        errs.append("profile: blank line inside a paragraph")
    words = len(s.split()) + len(body.split())
    if not 100 <= words <= 150:
        errs.append(f"profile: {words} words (need 100-150)")
    txt = s + " " + body
    used = {int(n) for n in re.findall(r"\[(\d+)\]", txt)}
    if used != set(range(1, len(cites) + 1)):
        errs.append(f"profile: markers {sorted(used)} vs {len(cites)} citations")
    for c in cites:
        if c.get("source") not in ALLOWED:
            errs.append(f"profile: source not allowed: {c.get('source')}")
        if not str(c.get("url", "")).startswith("https://"):
            errs.append(f"profile: bad url {c.get('url')}")
        if not c.get("title"):
            errs.append("profile: citation missing title")
    style(txt, errs, "profile")
    if re.match(r"(?i)^the [^.]{0,60}? (is|was) an? ", s):
        errs.append("profile: opens with 'The X is a ...'")
    if d.get("status") != "draft":
        errs.append("profile: status must be draft")
    try:
        if len(open(f"{D}/{slug}.evidence.md").read()) < 200:
            errs.append("profile: evidence file too short")
    except FileNotFoundError:
        errs.append("profile: missing evidence file")
    return errs


bad = 0
for slug in sys.argv[1:]:
    errs = check_type(slug) + check_profile(slug)
    print(slug, "OK" if not errs else "FAIL " + "; ".join(errs))
    bad += bool(errs)
sys.exit(1 if bad else 0)
