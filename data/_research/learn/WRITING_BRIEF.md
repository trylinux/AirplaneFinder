# Learn profile brief (airplane.museum)

You are writing short, sourced history profiles of aircraft TYPES for airplane.museum,
a register of preserved aircraft. Each profile appears on /learn/<slug>.

## Output: one JSON file per type, written to /home/claude/learn_batch2/<slug>.json
Exact shape (see _EXAMPLE_mig-23.json and _EXAMPLE_t-33.json in this folder):
{
  "_note": "Draft profile, Nov 2026. Two paragraphs.",
  "summary": "<opening paragraph, 2-4 sentences, with [n] markers>",
  "status": "draft",
  "sections": [{"heading": "", "body": "<second paragraph, one paragraph, with [n] markers>"}],
  "citations": [{"source": "<registry slug>", "url": "<exact page URL you read>", "title": "<page title>"}]
}
Plus /home/claude/learn_batch2/<slug>.evidence.md: for EVERY factual claim in the profile,
the claim, the citation number, and a short verbatim quote (under 25 words) from the page that
supports it. This file is how your work gets checked. A claim with no quote will be cut.

## Content rules (non-negotiable)
- Exactly TWO paragraphs total: "summary" is paragraph one, the single untitled section is paragraph two. No blank lines inside either.
- 100 to 150 words in total.
- Only state what a page you actually fetched (WebFetch) says. No facts from memory. Never cite a page you did not read.
- Every sentence carrying a fact ends with a marker [n]; [n] is the n-th entry of "citations", numbered from 1, in order. Every citation must be used at least once. No unused citations.
- Where sources disagree (dates, production totals, kill counts) leave the detail out or use a rounder figure both support. Never give kill ratios or contested combat claims.
- No superlatives ("most", "first", "best", "fastest") unless the source states it.
- Prefer a primary museum or official page as [1]; use Wikipedia when no primary page covers a fact. At least one non-Wikipedia source where one exists.
- Some types are deliberately split from close relatives. Write about THIS record only:
  harvard = the Commonwealth Harvard name/production (Noorduyn, Canadian Car & Foundry, RAF/RCAF use), not a generic T-6 piece;
  t-6-north-american = the US T-6/AT-6/SNJ Texan;
  ct-133 = Canadair's Nene-engined Silver Star, not the Lockheed T-33;
  at-26 = Embraer's licence-built MB-326 Xavante in Brazil;
  mb-326 = the Aermacchi aircraft;
  dc-3 = the airliner (a separate C-47 profile exists, do not repeat it);
  oh-58 covers the OH-58 Kiowa and the civil 206 JetRanger;
  sea-king covers Sikorsky S-61/SH-3 and Westland Sea King;
  h-19 covers the Sikorsky H-19/S-55;
  s-2-grumman is the Grumman Tracker; t-38-northrop the Northrop Talon; 47-bell the Bell 47; 737-boeing the Boeing 737.

## Voice: make it read like a knowledgeable person wrote it
- Open with something concrete and specific (who wanted it, why, a telling fact), never "The X is a ...".
- Plain, varied sentences. A short sentence now and then. Concrete nouns and numbers.
- NO em dashes or en dashes. No semicolon chains. No rhetorical questions. No exclamation marks.
- Banned words/phrases: iconic, legendary, storied, testament, stands as, cemented, renowned, beloved, workhorse, game-changer, revolutionary (unless quoting), "not just ... but", "in conclusion", "it is worth noting", "played a pivotal/crucial role", "a true", "truly", "remarkable", "boasting".
- British spelling, matching the rest of the site: licence (noun), programme, defence, theatre, manoeuvre. Units as the source gives them.
- No mention of this website, of museums visiting, or of "today you can see".

## Citation sources: use ONLY these registry slugs (the server rejects anything else)
- museum-20  National Museum of the United States Air Force (nationalmuseum.af.mil fact sheets, best for USAF types and the foreign types it holds)
- museum-26  National Naval Aviation Museum (navalaviationmuseum.org)
- naval-history-heritage  Naval History and Heritage Command (history.navy.mil, incl. its aircraft pages)
- ref-smithsonian  Smithsonian (airandspace.si.edu object pages, si.edu, smithsonianmag.com Air & Space)
- museum-33  Royal Air Force Museum London (rafmuseum.org.uk)
- museum-34  Imperial War Museum Duxford (iwm.org.uk)
- museum-1807  Fleet Air Arm Museum, Yeovilton (fleetairarm.com / royalnavymuseums.org.uk)
- museum-1987  Army Flying Museum (armyflying.com)
- museum-36  Musée de l'Air et de l'Espace (museeairespace.fr)
- museum-101  Central Air Force Museum, Monino (cmvvs.ru)
- museum-4032  Letecké muzeum Kbely (vhu.cz)
- museum-32  Canada Aviation and Space Museum (ingeniumcanada.org)
- museum-38  Australian War Memorial (awm.gov.au)
- museum-35  Deutsches Museum Flugwerft Schleissheim (deutsches-museum.de)
- museum-3170  American Helicopter Museum (americanhelicopter.museum)
- ref-nasa  NASA (nasa.gov)
- ref-air-and-space-forces-magazine  Air & Space Forces Magazine (airandspaceforces.com, incl. "Airpower Classics" PDFs)
- wikipedia  Wikipedia (en.wikipedia.org)
If a site blocks fetching, try another source; do not invent URLs. URLs must be real pages you fetched.

## Workflow per type
1. WebSearch for a primary page (e.g. "nationalmuseum.af.mil <type> fact sheet", "rafmuseum <type>", "airandspace.si.edu <type>").
2. WebFetch it and the Wikipedia article; note facts with quotes.
3. Write the two paragraphs, then the evidence file. Re-read: every fact quoted? two paragraphs? 100-150 words? no dashes?
4. Validate: python3 /home/claude/learn_batch2/_check.py <slug>  (must print OK)

When finished, reply with one line per type: slug, word count, sources used, and anything you left out because sources conflicted.
