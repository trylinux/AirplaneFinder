# Batch: famous types 01 (Nov 2026)

33 type records, 8 aliases, and a Learn profile for each type. Everything is
staged with `is_published: false`.

This batch was chosen by fame rather than by worklist rank. The SR-71, B-17
and their peers had no type record, so their pages had no write-up and no
Learn profile. Measured against the November catalogue snapshot, the records
reach **1,072 airframes** (1,031 direct, 41 through aliases).

Every record and profile was written by one agent and then fact-checked by a
second agent that hadn't seen the evidence files. The second agent fetched each
cited page itself and redid every unit conversion. Its findings were applied as
exact-sentence replacements. Where I overrode a finding, the reason is listed
below.

## Records and reach

| type | scope | airframes | | type | scope | airframes |
|---|---|---|---|---|---|---|
| Dr.I | | 60 | | Fw 190 | | 32 |
| F/A-18 (+CF-188) | | 63 | | Flyer | Wright | 32 |
| Hurricane | | 57 | | CH-47 (+Chinook) | | 32 |
| MiG-25 | | 55 | | Sea Harrier | | 28 |
| Harrier (+AV-8A/C/S) | | 73 | | Vulcan | | 26 |
| A-10 | Fairchild | 52 | | 747 | Boeing | 25 |
| B-52 (+NB-52) | | 51 | | B-29 | | 23 |
| 172 (+T-41A) | Cessna | 54 | | Lancaster | | 22 |
| XI (Blériot) | | 46 | | SR-71 | | 22 |
| F4U (+FG-1) | | 43 | | B-24 | Consolidated | 21 |
| P-47 | | 42 | | P-38 | | 21 |
| A6M | | 36 | | F6F | | 21 |
| B-17 | Boeing | 35 | | Concorde | | 19 |
| Camel | Sopwith | 17 | | Mosquito | | 14 |
| Me 262 | | 14 | | F-117 | | 13 |
| U-2 | Lockheed | 12 | | B-1 | Rockwell | 10 |
| B-2 | Northrop | 1 | | | | |

## Scope decisions

Each type was scoped only where an unrelated aircraft shares the designation
string. The counts in brackets are the airframes the scope keeps out.

- **B-17 → Boeing:** Saab B 17 (1).
- **B-24 → Consolidated:** 1 Beechcraft row, which is probably a mislabel.
- **U-2 → Lockheed:** Polikarpov U-2/Po-2 (3), Mitchell U-2 Superwing (3).
- **A-10 → Fairchild:** Aero A.10, AAC A-10 Wamira and Mitchell Wing A-10 (1 each).
- **B-1 → Rockwell:** a cluster of 1920s–30s B-1s: Ryan (3), Boeing, Fleet, Kinner, Bohannon and others.
- **B-2 → Northrop:** Brantly B-2 helicopters (7), Blackburn B-2 (1), Motte (1).
- **747 → Boeing:** the short string invites collisions.
- **Flyer → Wright:** Avid Flyer (1). This scope also drops the 4 "Kitty Hawk" rows; see Data defects.
- **172 → Cessna:** the short string invites collisions.
- **Camel → Sopwith:** Hiller Camel (1).

Left unscoped on purpose:

- **CH-47:** Boeing, Boeing Vertol and Kawasaki rows are all the same aircraft.
- **Concorde:** recorded under 8 different spellings.
- **A6M:** Mitsubishi and Nakajima rows. Nakajima licence-built more Zeros than Mitsubishi did.
- **Fw 190:** includes Flug Werk replicas.
- **Hurricane:** includes Canadian Car & Foundry, a genuine builder, and a Sindlinger homebuilt replica.
- **XI:** see the accent bug under Data defects.

## Aliases

Added to `CONFIRMED`:

- FG-1 → F4U
- AV-8A, AV-8C and AV-8S → Harrier
- CF-188 → F/A-18
- Chinook → CH-47
- T-41A → 172 (Cessna)
- NB-52 → B-52

Added to `JUDGEMENT`:

- **AV-8B:** the Harrier II, a redesign.
- **T-41B/C/D:** these are R172s with 210 hp engines and constant-speed props.
  - This leaves out 21 of the 26 T-41s.
  - The bare AV-8 alias planned earlier would have put first-generation text on 17 AV-8Bs.
- **PB4Y:** the string covers both the Liberator (PB4Y-1) and the Privateer (PB4Y-2).
- **A-12 / YF-12:** related to the SR-71 but not the same aircraft.
- **P.1127:** the Harrier's prototype, not the Harrier.
- **TR-1:** would be a safe U-2 alias, but rows for the Trident TR-1 share the string.

## retired_year

Under the skill's rule, a blank retired_year means the type is still in
service somewhere. Verifiers were asked to settle every blank on a type that
is out of service.

Years added, with the source conflicts each one resolves:

| type | year | basis |
|---|---|---|
| SR-71 | 1998 | the Air Force's final retirement (not NASA's 1999) |
| B-17 | 1968 | Brazil |
| Fw 190 | 1949 | France. Turkey gives 1947 or 1948 depending on the passage. |
| P-47 | 1963 | Peru. The Wikipedia infobox says 1966, but its citation doesn't mention Peru; the article's Operators section and Revista Defensa both say 1963. |
| A6M | 1945 | |
| Mosquito | 1963 | last RAF TT.35s; Yugoslavia stopped in 1962 |
| Lancaster | 1964 | RCAF. Ingenium says 1965; the description says "mid-1960s". |
| Dr.I | 1918 | |
| Camel | 1929 | RCAF struck off strength. The RAF withdrew its Camels in January 1920, and the description keeps that sentence. |

Left blank on purpose:

- **MiG-25:** the verifier proposed 2022, when Algeria formally retired it. I
  rejected that because Syria held 2 MiG-25Rs until Israeli strikes in December
  2024, and reports place Algerian airworthy examples in 2026. This should be
  revisited.
- **Hurricane:** no page gives a final retirement year. It reads as "in service"
  until someone sources one.
- **Harrier:** the AV-8 aliases serve operational-era airframes.
- **F-117:** officially retired in 2008, but the Air Force still flies some.
- **Flyer and XI:** neither was a service type in the usual sense.

## Figures left out (see each slug's evidence file)

- **number_built:**
  - **A6M:** totals run from 10,449 to 11,291.
  - **Harrier:** the infobox says 278, but the per-variant figures add up to 267.
  - **Sea Harrier:** the 98 figure is unsourced.
  - **CH-47:** sources give "over 1,200" and "around 500".
  - **Hurricane:** 14,233 vs 14,487; the description says "more than 14,000".
  - **XI:** 103 counts orders, not aircraft built.
- **Speed and range:**
  - **SR-71:** speed, range and ceiling are given only as lower bounds.
  - **F6F:** range is ambiguous.
  - **CH-47:** speed, because Boeing's "302 kph (170 KTAS)" contradicts itself.
  - **Range left blank:** Harrier, Sea Harrier and CH-47 sources give only radius or ferry range.
- **CH-47 length_m** is fuselage length, the only length Boeing publishes.
- **Vulcan engines** are stored as the source prints them ("Rolls-Royce
  Olympus"). In service they were Bristol Siddeley Olympus engines.
- **Spec block metric errors in the sources:** the A-10 fact sheet's own metric
  conversions are wrong (16.16 m, 4.42 m, 13,636 m), and so is NAVAIR's 13.5 m
  F/A-18 span. The records convert from the imperial figures instead.

## Kept out of the text

- **Ongoing operations:** nothing after 2022. The A-10's 2026 Middle East
  combat and the B-52's Iran operations were deliberately removed.
- **Kill counts and records:** no kill tallies, and no "longest raid" or
  "fastest" claims.
- **Recheck before publishing:**
  - **U-2:** "The US Air Force still flies the type" (retirement is planned, and Congress has moved to block it).
  - **A-10:** "service extended until at least 2030".

## Data defects found

- **Avia Fw 190 (1 row):** probably a mislabelled S-92. The Avia Me 262 row is the same pattern.
- **"Kitty Hawk" as manufacturer on 4 Wright Flyer rows:** this is a place, not a builder. The Flyer scope excludes them until they're corrected to Wright.
- **Accented scopes:**
  - **Slug:** `_unique_type_slug` turns "Blériot" into "bl-riot", so XI was left unscoped.
  - **Matching:** match noise-stripping drops the "É", so a scope of "Blériot" can't match a row spelled "Bleriot".
  - **Fix:** both should transliterate (NFKD) before stripping.
- **Harrier GR.5/GR.7/GR.9 (9 rows):** these are Harrier IIs and will inherit the first-generation text. A variant record or a Harrier II type is needed.
- **F/A-18E (2 rows, Boeing):** these are Super Hornets and will inherit the Hornet text, for the same reason.
- **W.A.R. F4U (1 row):** a half-scale homebuilt replica.
- **SR-71 rows:** split between "Lockheed Martin" (15) and "Lockheed" (7). Lockheed Martin didn't exist until 1995.
