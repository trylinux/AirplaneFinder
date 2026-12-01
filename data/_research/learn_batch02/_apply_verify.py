"""Apply verifier findings to the type records and Learn profiles.

Sentence fixes are exact replacements of the verifier's quoted sentence; a
finding whose sentence is no longer present is reported, never guessed at.
Field fixes go through FIELD_DECISIONS below, which is where every spec-block
judgement call is recorded (several verifier fixes are prose, not values).
"""
import glob, json, os, re

D = os.path.dirname(os.path.abspath(__file__))
OMIT = object()

# slug -> {field: value | OMIT}. Explicit, so a reviewer can read every call.
FIELD_DECISIONS = {
    "beaufighter": {"source_name": "Ingenium (Canada Aviation and Space Museum), Bristol Beaufighter TF.X",
                    "source_url": "https://ingeniumcanada.org/artifact/bristol-beaufighter-tfx"},
    "comet": {"retired_year": OMIT},
    "f-101": {"retired_year": 1987},
    # Navy F8F-2 Standard Aircraft Characteristics, 1 Sep 1949, as one set.
    # Its range is with a 150 gal drop tank, so range is omitted, not replaced.
    "f8f": {"length_m": 8.43, "wingspan_m": 10.82, "height_m": 4.17, "max_speed_kmh": 719,
            "ceiling_m": 11247, "range_km": OMIT,
            "source_name": "US Navy, F8F-2 Standard Aircraft Characteristics (1 September 1949)",
            "source_url": "https://www.wwiiaircraftperformance.org/F8F/F8F-2_Standard_Aircraft_Characteristics.pdf"},
    "hawk-british-aerospace": {"range_km": OMIT, "manufacturer_scope": "British Aerospace|BAE"},
    "buccaneer-blackburn": {"manufacturer_scope": "Blackburn|Hawker Siddeley"},
    "ju-88": {"retired_year": OMIT},
    "ju-52": {"model_name": OMIT},          # "Tante Ju" is a nickname, kept in the text
    "kc-135": {"max_speed_kmh": OMIT},
    "me-163": {"height_m": OMIT},
    # Re-based on Wikipedia's "Specifications (MiG-27K)" block as one set.
    "mig-27": {"length_m": 17.08, "wingspan_m": 13.97, "height_m": 5.0, "max_speed_kmh": 1885,
               "range_km": OMIT, "ceiling_m": 14000,
               "source_name": "Wikipedia, Mikoyan MiG-27, Specifications (MiG-27K)",
               "source_url": "https://en.wikipedia.org/wiki/Mikoyan_MiG-27"},
    "mig-31": {"ceiling_m": 20600},
    "p-39": {"range_km": OMIT},
    # Sea Fury: the verifier's speed finding is a choice between two sources,
    # not an error in the one used. The RAN Mk 11 set is kept whole.
    "su-25": {"engines": "2 x Soyuz/Tumansky R-95Sh", "spec_basis": "Su-25", "length_m": 15.36,
              "height_m": 5.2, "max_speed_kmh": 950, "range_km": 640, "ceiling_m": 7000,
              "source_name": "Milavia, Su-25 specifications, after Gordon and Dawes (2004)",
              "source_url": "https://milavia.net/aircraft/su-25/su-25_specifications.htm"},
    "swordfish": {"ceiling_m": OMIT},
    "tu-134": {"length_m": OMIT, "height_m": OMIT},
    "f4f": {"engines": "1 x Wright R-1820-56"},
}


def replace_sentence(text, old, new):
    if old not in text:
        return text, False
    if new.strip().upper() == "DELETE":
        out = text.replace(old, "")
        out = re.sub(r"[ ]{2,}", " ", out).replace(" \n", "\n").replace("\n ", "\n").strip()
        return out, True
    return text.replace(old, new), True


def main():
    misses = []
    for vf in sorted(glob.glob(f"{D}/_verify/*.verify.json")):
        slug = os.path.basename(vf)[:-len(".verify.json")]
        v = json.load(open(vf))
        tpath, ppath = f"{D}/{slug}.type.json", f"{D}/{slug}.json"
        t, p = json.load(open(tpath)), json.load(open(ppath))
        for f in v.get("type_findings", []):
            if f.get("field") == "description":
                t["description"], ok = replace_sentence(t["description"], f["current"], f["fix"])
                if not ok:
                    misses.append((slug, "type", f["current"][:80]))
        for field, val in FIELD_DECISIONS.get(slug, {}).items():
            if val is OMIT:
                t.pop(field, None)
            else:
                t[field] = val
        for f in v.get("profile_findings", []):
            key = "summary" if f.get("where") == "summary" else "body"
            if key == "summary":
                p["summary"], ok = replace_sentence(p["summary"], f["sentence"], f["fix"])
            else:
                body, ok = replace_sentence(p["sections"][0]["body"], f["sentence"], f["fix"])
                p["sections"][0]["body"] = body
            if not ok:
                misses.append((slug, "profile", f["sentence"][:80]))
        json.dump(t, open(tpath, "w"), indent=1, ensure_ascii=False)
        json.dump(p, open(ppath, "w"), indent=2, ensure_ascii=False)
    for m in misses:
        print("NOT FOUND", m)
    print("done;", len(misses), "unmatched")


if __name__ == "__main__":
    main()
