# Type batch 02 brief (airplane.museum, Nov 2026)

You are writing, for each aircraft TYPE assigned to you, two things for airplane.museum,
a register of preserved aircraft:

1. a **type record**: one write-up and one spec block that every preserved airframe of the
   type inherits on its page. One wrong figure appears on every one of those pages, with
   nothing marking it as a guess. **Omitting a field is always better than guessing at one.**
2. a **Learn profile**: a short sourced history that appears on /learn/<slug>.

Work only in /home/claude/typebatch2/. Do not touch any other folder. Read the examples first:
_EXAMPLE_type_b-29.json, _EXAMPLE_type_hurricane.json, _EXAMPLE_profile_mig-23.json,
_EXAMPLE_profile_b-29.json.

## Files you write, per type (slug given in your assignment)

- `<slug>.type.json`: ONE JSON object (not an array), the type record.
- `<slug>.type.evidence.md`: for every figure and every factual sentence in the record, the
  claim, the URL, and a short verbatim quote (under 25 words) from that page.
- `<slug>.json`: the Learn profile.
- `<slug>.evidence.md`: same as above, for the profile, keyed by citation number.

Then run `python3 /home/claude/typebatch2/_check.py <slug>`; it must print OK for both parts.

Only state what a page you actually fetched (WebFetch) says. No facts from memory. Never cite
a page you did not read. **Never use Grokipedia.** Source order: the manufacturer's or a
national museum's type page (NMUSAF fact sheets, RAF Museum, Fleet Air Arm Museum, Smithsonian,
Naval History and Heritage Command, Ingenium, AWM), then Wikipedia for structure with its
linked references for figures, then Joe Baugher for US designation history.

## Part 1: the type record

Fields (omit any you cannot source):
- `model` (the designation exactly as given in your assignment), `variant`: omit (base type).
- `display_name`: maker + designation + name, e.g. "Republic F-84 Thunderjet".
- `manufacturer`: the ORIGINAL designer, as commonly written (e.g. "McDonnell", "Saab").
- `manufacturer_scope`: ONLY the value given in your assignment, otherwise omit.
- `model_name`: the popular name ("Voodoo"). Blank when the name IS the designation
  (Swordfish, Victor, Nimrod, Buccaneer, Comet, Viscount). For Soviet types the library's
  convention is the NATO reporting name as model_name (MiG-21 "Fishbed", Yak-40 "Codling"),
  unless the type has a well-known Russian name, in which case use that (Il-2 "Shturmovik"
  is a class word, not a name: use the NATO name only if one exists, else blank).
- `also_built_by`: genuine licence builders or second sources, "; " separated.
- `origin_country`: two-letter code of the country of DESIGN: US, GB, FR, DE, SE, JP, IT, CA;
  the library's convention for Soviet design bureaux is SU, and RU for post-1991 Russian designs.
- `aircraft_type`: fixed_wing | rotary_wing | missile_rocket (the V-1 is missile_rocket).
- `role_type`: one of bomber, transport, recon, electronic_warfare, fighter, tanker,
  search_rescue, ground_attack, utility, trainer, test, drone. Airliners are transport.
- `wing_type`: monoplane | biplane | triplane, fixed_wing only; omit otherwise.
- `military_civilian`: military | civilian (airliners civilian).
- `first_flight_year`, `introduced_year`, `retired_year`, `number_built`.
- `spec_basis`: MANDATORY whenever any spec figure is published. A bare variant designation,
  max 100 chars, e.g. "F-101B". Every figure must describe that one variant, from ONE source.
  When sources disagree, take one source's whole set rather than the best of each.
- `crew` (text, e.g. "2"), `engines` (text, e.g. "2 x Pratt & Whitney J57-P-55"),
  `length_m`, `wingspan_m`, `height_m` (metres, 2 dp; rotor diameter in wingspan_m),
  `max_speed_kmh` (integer), `range_km` (integer, normal range, NOT combat radius or ferry
  range; omit if only those are given), `ceiling_m` (integer). Convert from imperial yourself
  and check the arithmetic; source metric conversions are often wrong.
- `number_built`: say in the description what it counts (licence production included or not).
  If sources disagree materially, omit it and write "more than N" in the text only if every
  source supports that.
- `retired_year`: null/omitted means STILL IN SERVICE SOMEWHERE. Only fill it with the year
  the LAST operator anywhere retired it, sourced. Do not use a US retirement date for a type
  still flying elsewhere. If unclear, omit and say so in your reply.
- `source_name`, `source_url`: the single best primary page used. `wikipedia_url`: the
  English Wikipedia article for the type.
- `is_published`: false (the batch is staged for review).
- `description`: **three paragraphs, 775 to 1,090 characters in total**, separated by "\n\n":
  1. What it is, what problem it was built for, who designed it, first flight.
  2. Service: operators, production and export scale, wars, retirement.
  3. What a visitor standing in front of one can notice (engines, wing, intakes, turrets,
     markings typical of survivors, why so many or so few survive).
  It describes the TYPE, never one airframe. Plain specific sentences, British spelling.

## Part 2: the Learn profile

Exact shape (see the profile examples):
{"_note": "Draft profile, Nov 2026. Two paragraphs.", "summary": "<paragraph 1>",
 "status": "draft", "sections": [{"heading": "", "body": "<paragraph 2>"}],
 "citations": [{"source": "<registry slug>", "url": "<exact URL you fetched>", "title": "<page title>"}]}

- Exactly TWO paragraphs (summary, then one untitled section). 100 to 150 words in total.
- Every sentence carrying a fact ends with a marker [n], the n-th citation (1-based). Every
  citation used at least once.
- It must NOT repeat the type description's sentences; it is the history (why it was wanted,
  what happened to it), told differently.
- Where sources disagree, leave the detail out or use a rounder figure both support. No kill
  ratios or contested combat claims. No superlatives unless the source states them. Nothing
  about operations after 2022.
- Voice: open with something concrete (who wanted it, why, a telling fact), never "The X is a ...".
  No em or en dashes anywhere (also not in the type description). No semicolon chains, no
  rhetorical questions, no exclamation marks. Banned: iconic, legendary, storied, testament,
  stands as, cemented, renowned, beloved, workhorse, game-changer, revolutionary, "not just",
  "in conclusion", "worth noting", pivotal, "crucial role", "a true", truly, remarkable, boasting.
  No mention of this website or of museums to visit.
- Citation `source` must be one of these registry slugs (the server rejects anything else):
  museum-20 (nationalmuseum.af.mil), museum-26 (navalaviationmuseum.org),
  naval-history-heritage (history.navy.mil), ref-smithsonian (airandspace.si.edu, si.edu,
  smithsonianmag.com), museum-33 (rafmuseum.org.uk), museum-34 (iwm.org.uk),
  museum-1807 (fleetairarm.com, royalnavymuseums.org.uk), museum-1987 (armyflying.com),
  museum-36 (museeairespace.fr), museum-101 (cmvvs.ru), museum-4032 (vhu.cz),
  museum-32 (ingeniumcanada.org), museum-38 (awm.gov.au), museum-35 (deutsches-museum.de),
  museum-3170 (americanhelicopter.museum), ref-nasa (nasa.gov),
  ref-air-and-space-forces-magazine (airandspaceforces.com), wikipedia (en.wikipedia.org).
  Prefer a primary museum or official page as [1]; at least one non-Wikipedia source where
  one exists.

## When you finish

Reply with one line per type: slug, description chars, profile words, which fields you left
out on purpose and why (source conflicts, only radius given, etc.), and any data oddity you
noticed in the assignment notes. Keep the reply short; the files are the deliverable.
