# Verification brief: type batch 02

You are an independent fact-checker. You did NOT write these files. Assume nothing is right until a
page you fetched yourself says it. Work only in /home/claude/typebatch2/. Do NOT edit the type or
profile files; write only your .verify.json files.

For each slug you are given there are two files to check:
- `<slug>.type.json`: a type record. Its `description` (three paragraphs) and its spec fields
  (first_flight_year, introduced_year, retired_year, number_built, spec_basis, crew, engines,
  length_m, wingspan_m, height_m, max_speed_kmh, range_km, ceiling_m, also_built_by, origin_country,
  model_name) appear on EVERY page of every preserved airframe of the type. One wrong number is
  hundreds of wrong pages.
- `<slug>.json`: a Learn profile. "summary" is paragraph 1 and sections[0].body paragraph 2;
  [n] refers to the n-th entry of "citations" (1-based).

Do not trust the evidence files; you may read them to find which page a claim came from.

## Method

1. Fetch every cited profile URL, and the type record's source_url and wikipedia_url, yourself
   (WebFetch). Fetch further pages (manufacturer, national museum, Joe Baugher) to settle figures.
   If a page will not load, try once more; claims resting only on it are UNVERIFIABLE.
2. Type record, field by field:
   - Every spec figure must describe the variant named in spec_basis, and all of them from ONE
     coherent source set. Flag a figure from a different variant, combat radius or ferry range
     given as range_km, a wrong metric conversion (redo every conversion: 1 ft = 0.3048 m,
     1 mph = 1.609344 km/h, 1 kn = 1.852 km/h, 1 nmi = 1.852 km, 1 mi = 1.609344 km).
   - number_built: does it count licence production, and does the description say which? If
     reputable sources differ materially, the right answer is to omit it.
   - retired_year: must be the LAST operator anywhere. If any operator still flies it, it must be
     absent. If the year is not the last operator's, it is WRONG.
   - first_flight_year / introduced_year: check against two sources.
   - origin_country is the country of design (Soviet bureaux use SU by this library's convention).
   - Description: check every factual sentence as for the profile below.
3. Profile, sentence by sentence, against the pages cited for that sentence (not your memory):
   SUPPORTED, WRONG (page says something different), UNSUPPORTED (page does not say it, including
   superlatives and causal links), OVERSTATED (page says something weaker).
4. For anything not SUPPORTED, give a minimal fix: a replacement sentence or value that IS supported,
   or "DELETE" (for a field: "OMIT"). Keep the voice: plain, specific, no em/en dashes, British
   spelling. Do not add new facts unless a page you fetched states them.

## Output: /home/claude/typebatch2/_verify/<slug>.verify.json

{
  "slug": "<slug>",
  "pages": [{"url": "...", "loaded": true}],
  "type_findings": [
    {"verdict": "WRONG|UNSUPPORTED|OVERSTATED|UNVERIFIABLE",
     "field": "<field name, or 'description'>",
     "current": "<the exact current value or the exact sentence, character for character>",
     "problem": "<what the source actually says, with a short quote and URL>",
     "fix": "<replacement value or sentence, or OMIT / DELETE>"}
  ],
  "profile_findings": [
    {"verdict": "...", "where": "summary|body",
     "sentence": "<exact sentence, character for character>",
     "problem": "...", "fix": "<replacement sentence with its [n] markers, or DELETE>"}
  ],
  "supported_count": <number of checks that passed>
}

Empty finding lists mean everything checked out. Finish with one line per slug: slug, number of
problems, the worst one.
