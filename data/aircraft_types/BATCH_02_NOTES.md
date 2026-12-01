# Batch 02 (Nov 2026): alias gaps, biggest families, famous types 02

41 type records, 41 Learn profiles and 33 aliases. Every record is staged with
`is_published: false`.

The batch had three parts:

- **Alias gaps:** seven names recorded as the model of a type that was already
  written. These need no new text.
- **Biggest uncovered families:** the 11 largest groups of uncovered airframes
  that turned out to be one aircraft each.
- **Famous types 02:** 30 well-known types that had no write-up.

Each record and profile was written by one agent and checked by a second agent
that hadn't seen the writer's evidence. The checker fetched every source itself
and redid every unit conversion. Its findings are in
`data/_research/learn_batch02/<slug>.verify.json`.

All 92 sentence and value fixes were applied as exact replacements by
`_apply_verify.py`. Every judgement call on a spec block is recorded in that
script's `FIELD_DECISIONS`.

## Reach

Measured against the live catalogue on 29 Nov 2026, when 44.0% of 31,251
airframes inherited a write-up.

**Alias gaps (existing types), 136 airframes:**

| Alias | Type | Airframes |
|---|---|---|
| TA-4 | A-4 | 32 |
| Phantom (McDonnell) | F-4 | 22 |
| Tiger Moth | DH.82 | 21 |
| Sabre | F-86 | 21 |
| UC-45 | C-45 | 15 |
| DH.98 | Mosquito | 14 |
| TB-25 | B-25 | 11 |

**Families:**

| Type | Aliases | Airframes |
|---|---|---|
| F-101 | CF-101, RF-101 | 107 |
| J 35 | Saab 35, 35 (Saab), Draken | 101 |
| A-26 | B-26 (Douglas) | 77 |
| CT-114 | CL-41 | 61 |
| F-102 | TF-102 | 60 |
| Il-14 | | 56 |
| MiG-27 | | 56 |
| C-119 | | 55 |
| Hawk | | 53 |
| Tu-134 | | 53 |
| F-8 | F8U, F-8 (LTV) | 45 |

**Famous 02:**

| Type | Airframes | Type | Airframes |
|---|---|---|---|
| F-111 (+FB-111, EF-111) | 62 | PBY (+Canso, OA-10) | 43 |
| Su-25 | 43 | 727 | 40 |
| Buccaneer | 38 | F4F (+FM-2) | 37 |
| C-54 (+DC-4, R5D) | 34 | KC-135 (+C-135, EC-135) | 28 |
| Viscount | 29 | Ju 52 (+AAC.1) | 27 |
| Fi 103 | 27 | SBD (+A-24) | 27 |
| 707 | 26 | Il-2 | 23 |
| MiG-31 | 23 | P-39 | 22 |
| I-16 | 21 | Mirage 2000 | 21 |
| Sea Fury | 18 | Nimrod | 18 |
| B-47 | 17 | Lysander | 15 |
| Comet (+DH.106) | 14 | Ki-43 | 14 |
| Me 163 | 13 | Swordfish | 13 |
| F8F | 12 | Ju 88 | 11 |
| Beaufighter | 11 | Victor | 11 |

The total is about 1,660 airframes. Run `type_coverage.py` after import to
confirm.

## Code change: multi-builder scopes

A `manufacturer_scope` may now list alternative builders separated by `|`. The
slug takes the first one. This was needed for two types:

- **Buccaneer:** the builder changed name partway through production (Blackburn
  became Hawker Siddeley; the two names don't prefix-match), and an unrelated
  aircraft shares the string (Buzzman Buccaneer SX, an ultralight amphibian).
  No single scope could keep both Blackburn and Hawker Siddeley and still refuse
  the ultralight. The scope is `Blackburn|Hawker Siddeley`.
- **Hawk:** the scope is `British Aerospace|BAE`. The `BAE` prefix covers both
  "BAE Systems" and "BAe". It refuses the Pilcher hang glider, the Curtiss
  biplane, Cox and the CGS microlight. The builder's original name, Hawker
  Siddeley, isn't in the data.

The alternative fix, a scoped alias pointing at its own scoped type, can't
work. An alias must satisfy its target type's scope too.

## Scope decisions

**Scoped:**

- **707 → Boeing:** keeps out Avro 707 delta research aircraft (3).
- **727 → Boeing:** a bare number, same precedent as the 737 and 747.
- **F-8 → `Vought|LTV`:** keeps out 11 Gloster Meteor F.8s recorded as model
  "F-8". See Data defects. LTV is Vought after the 1961 merger. The batch
  first tried an alias scoped to LTV, but it reached nothing, because an alias
  must also satisfy its target's scope. The scope was changed on production
  on 30 Nov 2026.

- **F4F → `Grumman|General Motors|Eastern`:** added 1 Dec 2026, after the
  import. The type key drops punctuation, so the Wildcat's key `F4F` is also
  model "F-4" + variant "F": eight Luftwaffe F-4F Phantoms, where an exact
  model-and-variant match beats the F-4's base record. The scope keeps all 13
  Wildcats and the 16 FM-1/FM-2s and returns the Phantoms to the F-4 text.
  The slug became `f4f-grumman` (the profile file was renamed to match).
  `scripts/check_type_key_collisions.py` now finds this class of problem;
  run it before publishing any batch.

**Left unscoped:**

- **Il-14:** the data includes Avia (Czechoslovakia) and VEB (East Germany)
  licence builds.
- **PBY:** Canadian Vickers built some.
- **Beaufighter:** Australian DAP built some.
- **Ki-43:** one row is the Texas Aircraft Factory reproduction.
- **F8F:** one "Curtiss" row is probably a mislabel.
- **Nimrod:** "Hawker" prefix-matches "Hawker Siddeley".

**Aliases scoped:**

- **B-26 → Douglas:** keeps out the Martin Marauder (6).
- **35 → Saab:** keeps out the Beech Bonanza and Porterfield.
- **EC-135 → Boeing:** keeps out one Eurocopter.
- **Phantom → McDonnell:** keeps out one Phantom Aeronautics ultralight.

## Not aliased, and why (added to JUDGEMENT)

- **Fury → Sea Fury:** the Fury is the 1930s Hawker biplane, a different
  aircraft.
- **Martlet → F4F:** the only row is a Southern Martlet, a 1930s British light
  aircraft.
- **Mystère IV / Mystere IV:** 14 rows each under the accented and plain
  spellings. That is a data-pass question, not an alias.

## Aliased with a judgement call (same precedent as TF-104, AT-33, PT-13)

- **TA-4 and TF-102:** two-seat trainers. Their length differs from the base
  type's spec block, which the page labels with `spec_basis`.
- **FM-2 → F4F:** the FM-2 has a different engine (R-1820-56). The F4F record's
  spec block is the FM-2 itself, and the description explains the difference.
- **EF-111 → F-111:** the Raven was converted from F-111As, and the description
  covers the fin pod and canoe radome.

## retired_year

Blank still means the type is in service somewhere. Here, blank also means "no
source gives the last operator's year".

**Years set, as the last operator anywhere:**

| Type | Year | Last operator |
|---|---|---|
| F-101 | 1987 | Canada, EF-101B and CF-101F (Canada's NORAD squadrons stood down in 1984) |
| F-8 | 1999 | French Navy; the Rafale M arrived in 2000 |
| B-47 | 1977 | US Navy EB-47E; USAF 1969 |
| MiG-27 | 2023 | Kazakhstan; Sri Lanka removed it from service by Dec 2021 |
| Il-2 | 1954 | Bulgaria, Yugoslavia and Mongolia |
| I-16 | 1953 | Spain |
| SBD | 1959 | Mexico; soft, from the infobox and defenceaviation.com |
| Buccaneer | 1994 | RAF |
| Victor | 1993 | RAF |
| Nimrod | 2011 | RAF |
| F-111 | 2010 | RAAF |
| Me 163 | 1945 | |
| Fi 103 | 1945 | |

**Left blank on purpose:**

- **Comet:** 1997 was the last flight of a Ministry of Technology trials
  airframe, not an operator retiring the type.
- **Ju 88:** the infobox's "1951 (France)" is unsourced, and Spain flew Ju 88s
  in 1952.
- **No last-operator year found:** Ju 52, A-26 (Colombia 1980 or Indonesia
  1977), C-119 (Taiwan 1995 or 1997), Swordfish, Lysander, Beaufighter, Sea
  Fury (target tugs to the mid-1970s), PBY, F4F, F8F (Thailand), P-39, Ki-43.
- **CT-114:** no formal fleet retirement date yet. The 2026 Snowbirds season was
  its last.
- **Still flying:** Hawk, Su-25, MiG-31, Mirage 2000, KC-135, 727, 707, Il-14,
  Tu-134, C-54/DC-4 (civil) and J 35 (civil Drakens).

## Spec blocks: decisions and figures rejected

- **F8F:** the writer's block was Wikipedia's, headed F8F-2, but its dimensions,
  speed and ceiling don't match the Navy's F8F-2 Standard Aircraft
  Characteristics (1 Sep 1949). The block was replaced from that sheet as one
  set. The sheet's range is with a 150 gal drop tank, so range is omitted.
- **Su-25:** Wikipedia's "Su-25K late production" block mixes Jane's with
  Sukhoi's own figures and lists R-195 engines, which only the T/TM and BM had.
  It was re-based on Gordon and Dawes via Milavia as one baseline Su-25 set
  with R-95Sh engines.
- **MiG-27:** the Airforce Technology set gave height 6 m. Two sources say 5 m.
  It was re-based on Wikipedia's MiG-27K block as one set. Range is omitted
  (780 km combat, 2,500 km ferry, no plain range).
- **Sea Fury:** the RAN Mk 11 set is kept whole (700 km/h). BAE and Wikipedia
  give the FB.11 740 km/h. This is a choice of source, not an error.
- **Mirage 2000:** the spec block is the 2000D fiche. The fiche says all
  versions share the same dimensions, which is false. Single-seaters are about
  14.36 m long, not 14.55 m. The record is labelled 2000D, so it is correct as
  labelled.
- **Values omitted after verification:**
  - Tu-134 length and height: a SkyBrary line that its own table contradicts.
  - Me 163 height: "about 9 ft on take-off dolly".
  - Swordfish ceiling: Mk II figures run from 9,500 to 19,250 ft.
  - KC-135 max speed: 530 mph is a cruise figure.
  - P-39 range: no fuel condition given.
  - Hawk range: 2,520 km is a ferry figure.
- **number_built** is omitted wherever sources differ materially. The text uses
  a figure every source supports ("more than 2,400"). This applies to F-101
  (785/807), F-102, A-26, C-119, B-47, J 35 (611/644/651), Il-14 (1,345 to
  3,500), Il-2, I-16, Ju 52, P-39, PBY, F4F, C-54, 727, 707, Viscount, Comet,
  Fi 103, Sea Fury, F-111, MiG-31 and Mirage 2000.

## Display names

- Soviet types follow the library convention: maker + designation + NATO name
  ("Ilyushin Il-14 Crate").
- **Il-2:** model_name is blank. Its NATO name "Bark" exists, but it is obscure
  and post-dates the aircraft's fame.
- **Ju 52:** model_name is blank. "Tante Ju" is a nickname and stays in the text.

## Data defects found

- **"F-8" rows built by Gloster (11):** Brazilian Air Force Meteor F.8s.
  FIXED 1 Dec 2026: now model "Meteor", variant "F.8", under the Meteor
  write-up.
- **Mystère IV:** recorded under two spellings, 14 rows each. FIXED 1 Dec
  2026: the 14 "Mystere IV" rows moved to "Mystère IV", the accented form the
  manufacturer spelling pass standardised on.
- **"F4F rows with manufacturer McDonnell Douglas (8)":** not a data defect.
  They are F-4F Phantoms that the F4F type key matched. See the F4F scope
  above.
- **B-47 rows (17)** carry no manufacturer at all.
- **Fewer original survivors than rows:** Ju 88 (two complete originals,
  others recovered), Il-2 (about a dozen), Me 163 (at least 10) and Fi 103
  (many reproductions). Some rows are wrecks or replicas, and their
  per-airframe records should say so.
- **Hawk: 8 BAE Systems and 4 BAe rows.** Both are now reached by the
  multi-builder scope.
- **Sources with wrong URL slugs:** the NMUSAF Me 163B fact sheet and an
  NMUSAF Beaufighter page both sit under unrelated slugs ("messerschmitt-bf-109",
  "boeing-bird-of-prey"). They serve the right content.

## Stage and review the Learn histories

After deploying this change and importing the new types as unpublished, run
`python3 scripts/put_history.py data/learn/nimrod.json --dry-run` with a staff
key that has write access. Check that it validates without replacing an existing
history. Then upload that one draft and preview `/learn/nimrod` while signed in
as staff before uploading the rest of the batch as drafts. Use only this batch's
files: the uploader replaces a profile's whole history.

Review both drafts before publishing. Publish the type first, then the history;
a draft history is not public just because its type has been published.
