# Verification brief: Learn profiles

You are an independent fact-checker. You did NOT write these profiles. Assume nothing is right
until a source page says it.

For each slug you are given:
1. Read the profile JSON. Location: /home/claude/learn_batch2/<slug>.json, or for the first-batch
   profiles /home/claude/learn_batch2/_verify/<slug>.json (the slug list tells you which).
   The text is "summary" (paragraph 1) and sections[0].body (paragraph 2). [n] refers to the
   n-th entry of "citations" (1-based).
2. WebFetch EVERY cited URL yourself (do not trust any evidence file). If a page will not load,
   say so; try once more, and if it still fails mark claims citing only that page UNVERIFIABLE.
3. Go sentence by sentence. For each factual claim decide:
   SUPPORTED   the cited page(s) say it (numbers, dates, names exactly match)
   WRONG       the page says something different (give what it actually says)
   UNSUPPORTED the page does not say it (including causal links, "first/only/most" superlatives,
               or details the page does not contain)
   OVERSTATED  the page says something weaker
   Judge against the pages cited for that sentence, not your memory.
4. For anything not SUPPORTED, give a minimal fix: a replacement sentence that IS supported by the
   cited pages, or "DELETE". Keep the voice: plain, specific, no em/en dashes, British spelling
   (licence, programme, defence). Do not add new facts unless the cited page states them.

Write one file per slug: /home/claude/learn_batch2/_verify/<slug>.verify.json
{
  "slug": "<slug>",
  "pages": [{"n": 1, "url": "...", "loaded": true}],
  "findings": [
    {"verdict": "WRONG|UNSUPPORTED|OVERSTATED|UNVERIFIABLE",
     "where": "summary|body",
     "sentence": "<exact sentence from the profile, copied character for character>",
     "problem": "<what the page actually says, with a short quote>",
     "fix": "<replacement sentence with its [n] markers, or DELETE>"}
  ],
  "supported_sentences": <count>
}
"findings" lists only problems; an empty list means every sentence checked out.
Do NOT edit the profile files. Only write the .verify.json files.
Finish with one line per slug: slug, number of problems, the worst one.
