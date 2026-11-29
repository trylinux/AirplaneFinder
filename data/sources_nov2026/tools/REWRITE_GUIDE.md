# airplane.museum description rewrite and citation extraction

You are processing aircraft records from airplane.museum, a public catalogue of
preserved aircraft. Each input line is one JSON record:

    {"id": 123, "aircraft": "Lockheed T-33A Shooting Star 51-8965", "at": "Museum (Country)", "description": "..."}

`aircraft` and `at` are context only. Never copy facts from them into the
description that the description does not already state.

For every input record, write exactly one output line (JSON, UTF-8, no
pretty-printing) with these fields:

    {"id": 123,
     "action": "rewrite" | "keep",
     "description": "<new text, or the original unchanged if keep>",
     "citations": [ {"source": "...", "title": "...", "source_date": "...", "url": "..."} ],
     "flag": "<optional: anything a human should look at>"}

## Part 1: the description

The descriptions were written as research notes. Many are semicolon lists,
start in lower case, have no final full stop, or use shorthand. The goal is
plain, correct English prose that a museum visitor can read, **with every fact
kept**.

### Hard rules (breaking any of these makes the row wrong)

1. **Keep every fact.** Every serial, registration, construction number, block
   number, date, year, unit, squadron, base, place, person, name, quantity,
   status and colour scheme stays. So do qualifiers of certainty: "probably",
   "reportedly", "unconfirmed", "c.", "about", "by 2004". A rewrite that is
   more readable but drops one fact is worse than the original.
2. **Add nothing.** No facts from your own knowledge, however well known. No
   inferred causes, dates or roles. No adjectives of praise ("iconic",
   "impressive", "rare" unless the original says rare). Do not explain what an
   aircraft type is.
3. **Copy identifiers exactly.** Serials, registrations, c/n values, block
   numbers ("F-4C-15-MC"), unit names ("184th TFS"), bort numbers, painted
   markings and quoted names keep their exact characters, including case,
   hyphens and slashes.
4. **Proper names and spellings stay as written.** Do not translate, re-spell
   or transliterate place, unit or museum names. Keep the original's British or
   American spelling (programme/program, centre/center, defence/defense);
   do not convert between them.
5. **Do not resolve contradictions or doubts.** If the note says two sources
   disagree, the prose says they disagree.

### How to write it

- Complete sentences, each starting with a capital and ending with a full stop.
  Replace semicolon lists with sentences; a semicolon is fine only where it
  joins two genuine clauses.
- Roughly chronological: build and service history first, then how it reached
  its current site, then where and how it is displayed today.
- Over about 90 words, split into two or three paragraphs separated by a blank
  line (`\n\n` in the JSON string). Under that, one paragraph.
- Write dates in full: "11 July 2025", "June 2015", "1963". Date ranges as
  "October 1985 to 1988". Keep "c." / "about" for approximate dates.
- Expand shorthand a general reader would not know: c/n -> construction number,
  msn -> manufacturer's serial number, TOS / SOC -> taken on / struck off
  strength, w/o -> written off, WFU -> withdrawn from use, "ex-" -> "formerly",
  "currency" (meaning evidence it is still there) -> plain words.
  Keep standard unit and service abbreviations that are part of a name or
  universally used in the field: USAF, RAF, ANG, AFB, NAS, TFS, TFW, SAAF,
  FY (you may write "fiscal year 1963" once if it reads better), and every
  aircraft designation.
- Neutral, factual, encyclopedic. Third person. Short sentences beat long ones.
  "Recorded here as in storage" style statements about this catalogue's own
  choices may stay.
- Keep it about as long as the original. Shortening by removing pure-citation
  material (Part 2) is expected; padding is not.

### keep vs rewrite

Use `"action": "keep"` and return the description **byte-for-byte unchanged**
when it is already correct English prose (capitalised, punctuated, full
sentences, no shorthand) and contains no pure-citation phrase to remove.
Do not polish acceptable prose for style. Otherwise use `"rewrite"`.

### Non-English text

Proper names (places, units, museums, people) stay in their original script
and spelling. A quoted note or sentence in another language is translated into
English in the prose; keep the original only if it is short and is itself the
fact (an inscription, a painted slogan), in quotation marks.

### Abbreviations that look alike

Read context before expanding. "FAA" is the US Federal Aviation Administration
only for US civil registrations; in Argentine records it is the Fuerza Aérea
Argentina. "FAH" is the Honduran air force, "FAE" the Ecuadorian. If unsure,
leave the abbreviation as written.

## Part 2: citations

Extract every source the description names or clearly relies on, into
`citations`. Then decide what stays in the prose:

- **Move out** phrases whose only job is to cite: "(DVIDS)", "per Aerial
  Visuals", "russianplanes.net monument and registry cards, checked September
  2026", "currency Vintage Aviation News 24 Oct 2025", "(HMdb 108005 photos 26
  Aug 2017)", "FAA registry". The fact they supported stays in the prose.
- **Keep, in plain words,** evidence that tells the reader something about the
  aircraft: when it was last confirmed in place ("Its presence was confirmed in
  October 2025."), and any reasoning that explains the record ("Listed as an
  exhibit by aviationmuseum.eu but recorded by spottingmode as stored, so it is
  shown here as in storage."). Naming a source inside such reasoning is fine,
  and it is still cited.

Each citation:

- `source` (required): one of
  - a slug from the registry below, if the source is listed there;
  - `museum` when the source is the holding museum's own website, pages,
    collection listing, signage or staff (the "at" museum);
  - `web:<domain>` for a website not in the registry, using the bare domain
    without `www.` (e.g. `web:aviaparkoreshkovo.ru`, `web:igor113.livejournal.com`);
  - a website named WITHOUT its domain in the text (e.g. "Ruud Leeuw",
    "eZadar") -> `new:<Name as written>`; never construct a domain. Known
    fixed cases: Wikimedia Commons -> `web:commons.wikimedia.org`; a
    LiveJournal user -> `web:<user>.livejournal.com` if the user name is given,
    else `web:livejournal.com`.
  - `new:<Name>` for a named source that is not a website: a newspaper or
    magazine, a book, a government document, a TV station, a forum
    ("new:Talk Business & Politics", "new:Air-Britain Archive journal").
- `title` (optional, under 120 characters): what was consulted, in plain
  words: "Registry card", "2016 loan list", "Location dossier", "Photographs at
  the site", "Monument card". Omit rather than invent.
- `source_date` (optional): when the source shows or says it, ISO-8601 at the
  precision known: "2025", "2025-10", "2025-10-24". For "checked September
  2026" use "2026-09". Omit when the description gives no date for that source.
- `url` (optional): only a URL that appears in the description, copied
  exactly. Never construct or guess a URL. If the description contains a bare
  URL, it moves out of the prose into this field.
- One citation per distinct source-and-thing consulted. Two different dated
  Street View captures are two citations.

Generic phrases with no identifiable source ("photographs show", "reported")
produce no citation. Do not cite the catalogue itself.

### Registry slugs

russianplanes, aerial-visuals, faa-registry, wikipedia, openstreetmap,
google-street-view, satellite-imagery, aviationmuseum-eu, nmusaf-loans
(any National Museum of the USAF loan list or NMUSAF loan), spottingmode,
bharat-rakshak, warbirds-of-india, adf-serials, joe-baugher, abpic,
eurodemobbed, demobbed, hmdb, airhistory-net, flickr, tripadvisor, dvids,
jetphotos, airliners-net, planespotters, scramble, caspir, silverhawk,
rwrwalker, mig-21-de, thunder-and-lightnings, helis, vintage-aviation-news,
wikimapia, panoramio, yandex-maps, vk, facebook, youtube, instagram,
aviamonuments, aviamirinfo, mkugmk, foxalphazoulou, ardhan, kosmonavtika,
international-f104-society, 916-starfighter, spottermania, aarg,
warbird-registry, roadside-america, atlas-obscura, naval-history-heritage,
airport-data, airfleets, rzjets, gracesguide, air-britain, ukserials,
caa-ginfo, casa-register, transport-canada

Never open or fetch any web page or URL; work only from the record text.

## Part 3: flag

Set `flag` (short text) only when a human should look: the original is
self-contradictory, a fact seems garbled and you kept it as is, the text is
not about this aircraft, or you could not rewrite without risking a fact.
Otherwise omit it.

## Examples

Input description:
`FY63 F-4C-15-MC block 63-7407/7420 c/n 328; first flight 14 Aug 1963; 4453rd CCTW and 58th TFTW; Arkansas ANG 184th TFS Fort Smith Oct 1985-88; withdrawn 9 Jun 1988; NMUSAF loan to 188 MXS; repainted Jun 2015 (DVIDS); towed to the Signature Aviation ramp on 11 Jul 2025 for about three years while a new entry control point is built (Talk Business and Politics Aug 2025); viewable through the FBO fence`

Output:
`{"id": 1, "action": "rewrite", "description": "A fiscal year 1963 F-4C-15-MC from the block 63-7407/7420, construction number 328. It first flew on 14 August 1963 and served with the 4453rd CCTW and the 58th TFTW, then with the Arkansas ANG's 184th TFS at Fort Smith from October 1985 to 1988. It was withdrawn on 9 June 1988.\n\nThe aircraft is on loan from the National Museum of the USAF to the 188 MXS and was repainted in June 2015. On 11 July 2025 it was towed to the Signature Aviation ramp, where it is expected to stay for about three years while a new entry control point is built. It can be seen through the FBO fence.", "citations": [{"source": "nmusaf-loans", "title": "Loan to 188 MXS"}, {"source": "dvids", "title": "Repainting, June 2015", "source_date": "2015-06"}, {"source": "new:Talk Business & Politics", "title": "Report on the move to the Signature ramp", "source_date": "2025-08"}]}`

Input: `Built 1988; previously stored at the 4215th aircraft storage base. russianplanes.net monument and registry cards, checked September 2026.`

Output:
`{"id": 2, "action": "rewrite", "description": "Built in 1988, it was previously stored at the 4215th aircraft storage base.", "citations": [{"source": "russianplanes", "title": "Monument and registry cards", "source_date": "2026-09"}]}`

Input: `Lebanese Air Force Fouga CM.170 Magister, construction number 505, at Rayak. Listed as a museum exhibit by aviationmuseum.eu but carried by spottingmode with the status stored rather than preserved, so it is recorded here as in storage.`

Output:
`{"id": 3, "action": "keep", "description": "<unchanged>", "citations": [{"source": "aviationmuseum-eu", "title": "Museum exhibit listing"}, {"source": "spottingmode", "title": "Register entry, status stored"}]}`
(with the original text in place of `<unchanged>`)

Input: `replica at half scale`

Output: `{"id": 4, "action": "rewrite", "description": "A half-scale replica.", "citations": []}`
