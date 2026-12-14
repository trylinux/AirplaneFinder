# Batch 25 verification: December 2026

This batch covers the next 45 museums that have a website, each with 4 aircraft.

- **Method:** each museum was checked against its own pages, or its operator's pages. Operators counted were Bundaberg council, Tredu, USNA, NHHC, the RAAF, the Aeronautica Militare, the Illinois DMA, base `.af.mil` and `.jb.mil` sites, and erzsebettaborok.hu.
- **Data:** checked against the exhibits dump of 2026-12-10 (`exhibits_dec10h`), taken fresh before the batch.
- **Rules:** the same as batch 24. Stored copies, serials read from photos and secondary sources produce flags only.
- **Descriptions:** ten were dropped because they would have published serials read from photos or taken from secondary sources.

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 11 |
| DB-internal fixes only | 6 |
| Descriptions or presence only | 8 |
| Flags only, or unverified | 20 |

- **Changes from first-party pages:**
  - Southward 2966
  - Canadian War Museum 2814
  - B-24 Liberator Memorial 2936
  - Norsk Teknisk Museum 3044
  - Arlanda Flygsamlingar 2977
  - Yukon Transportation Museum 2719
  - JaBoG 43 Oldenburg 2176
  - Arts et Métiers 2325
  - Bevrijdende Vleugels 3961
  - HarckocsiPark Budaörs 3915 (including the opt-in delete)
  - Tairawhiti 2969
- **DB-internal fixes only:** Hinkler Hall 2889, phanTECHNIKUM 2159, 132nd Wing 3747, Sa'dabad 2410, MAQ 2704, Maine Air Museum 3347.
- **Descriptions or presence only:**
  - Panzermuseum Munster 2198 (all 4 drones on the complete list)
  - Ailes Anciennes 74 2342
  - Lechfeld 2213
  - Dunsfold 2012
  - ASOM 3441
  - Stenbäcks 3015
  - HGM Wien 3873
  - Zánka 3916
- **Flags only, or unverified:**
  - Unreachable: MAQ 2838, MAQ 2704, Tehran Holy Defence 2404, Sa'dabad 2410, Air Combat Museum 3619 (TLS), NMUSN 3395 (TLS), 132nd Wing 3747, Brno 4036 ("temporarily restricted").
  - Stored copies only: RAAF East Sale 2940, Nhill 2930 (TLS), Pope AAF 3452, JB Lindsey Graham 3485, Wyoming ANG 3853, Musée Safran 2272.
  - No aircraft named on the site: Castel-Mauboussin 2350 (the site belongs to the flying club), TATATM 2968, Tredu 3122, Illinois 3615, USNA 3411, Vaughn 3282, Miracle of America 3851, Pozzuoli 4093.
  - Photos only: Cold Lake 2721.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 15 aircraft patches; no status or website changes |
| `*_descriptions_dec2026.json` | 35 descriptions. Two (REP 1 and the Tairawhiti Avenger) wait for their patches, so apply them after the corrections. |
| `batch25_dbinternal_dec2026.json` | 10 fixes taken from the records' own descriptions (listed below) |
| `batch25_presence_dec2026.json` | 177 rows (14 confirmed, 67 listed, 96 reported); every row expects the link's current level |
| `batch25_deletes_dec2026.json` | 1 opt-in delete |
| `batch25_missing_candidates_dec2026.csv` | 64 items (triage below) |

DB-internal fixes:
- **Replica flags** on Hinkler's glider, Avian and Ibis; the Des Moines P-51D; the Wismar Dr.I and He 178; and the Best Horsa.
- **Wrong-type aliases dropped:** Cobra and Twin Huey from the Maine UH-1H, Wright Flyer from the Kitty Hawk Flyer eVTOL, and Turbo Beaver from the Sa'dabad L-20B.

### Main changes

**Identity:**
- **Arts et Métiers, "Breguet Gyroplane" no. 40:** it is really the 1911 Breguet biplane R.U1 n°40 (Brégi, Casablanca to Fez). The model changes, the Gyroplane and Breguet-Richet aliases are dropped, and the description is replaced.
- **Arts et Métiers, REP "Type A":** it becomes the museum's REP 1 of 1906.
- **Arlanda Skyraider SE-EBB:** c/n becomes 7962. The old value, 127947, was the USN BuNo and moves to an alias, along with WT949.
- **Arlanda Sk 15A:** c/n 1978.
- **Arlanda Tp 2:** alias F4-71.
- **Southward Tiger Moth ZK-AOX:** c/n DHA503, with NZ1417 as an alias.
- **Southward Vampire:** WA444 added as an alias; the Sea Vampire aliases are dropped.
- **Yukon Miniplane:** c/n PH-1, from the museum's collections portal.
- **Werribee B-24:** B-24R added as an alias (built as an M, then radar-fitted). The Privateer and Liberator Express aliases are dropped.
- **Budaörs MiG-21:** variant MF.
- **Tairawhiti Avenger:** NZ2505, from the history page.
- **Best C-53:** named "Darlin' Dorien".

**Replicas and completeness:**
- **Canadian War Museum Nieuport 17:** a replica, according to the museum's Bishop article.
- **Oslo Caravelle "Finn Viking":** changed from cockpit to fuselage. Visitors walk through it; only the wings and tail were removed.
- **Oldenburg Alpha Jet 40+29:** changed to cockpit, a front section restored by members. The complete aircraft outside is 40+44.

## Apply order

1. Corrections
2. DB-internal fixes
3. Descriptions
4. Presence
5. The delete, only if approved

## Decisions for the user

**1. Opt-in delete**
- Budaörs L-39 28167: it is absent from the park's 32-item vehicle list and was seeded only from an OpenStreetMap tag.

**2. Duplicates and moves (held)**
- **MAQ 2704 / 2838:** almost certainly one museum entered twice (same name, website and Saint-Hubert site). They share no aircraft, so a merge would give 8.
- **HGM Wien Saab 29F 27386 and Draken 27387:** HGM lists both only at its Zeltweg branch (3874). Zeltweg already holds two 29Fs (27409, 27410) and Drakens 08/09/12/14/21. So 27386 is probably a duplicate, and 27387 (no. 13) could move to 3874.
- **NMUSN 3395:**
  - F4U 25578 and FG-1D 25580 both carry BuNo 92013, and so does the Intrepid's 24450.
  - Ohka 25579 and 25581 both carry c/n 5100.
- **Pope AAF 3452** (from stored copies of the NMUSAF loan list):
  - The only C-47 in the park is TC-47B 44-76462, but the DB has R4D-6 39098.
  - The C-119 is a C-119C, not the G the DB has.
- **Illinois UH-1 26594:** possibly the same airframe as 26592.

**3. Possibly bad records**
- Canadian War Museum Ju 88 20693: the only trace is an archive photo.
- Werribee Boomerang A46-147: the museum says only that one might be donated in future.
- Southward Blériot XI replica.
- Stenbäcks Safir 50003.
- Best Brantly B-2B.
- HGM Albatros B.II.
- Wismar MiG-21SPS and SG 38.
- Brno "Unidentified Aircraft" 28139.
- Wyoming F-84F 52-7019: Aerial Visuals places it in Sidney, NE.
- Air Combat Museum: all 4 records read like FAA registry entries.

**4. Status and identity flags**
- Stenbäcks AJS 37 is probably on display (reopened in 2019), not in_storage.
- Yukon FC-71C was "being restored" in December 2023.
- Tairawhiti Fletcher has an under-restoration sign (seen in a photo).
- Maine UH-1 is an Army Reserve loan, last mentioned in 2016.
- Maine Stinson is a bare frame.
- Castel-Mauboussin Rallye "68" (F-GPGE) crashed on 29 May 2026, according to the club. The museum's website may also point at the wrong organisation.
- JB Lindsey Graham C-47B: the loan list says VC-47D. The C-141B may be a fuselage only.
- Zánka MiG-21: the operator says MF, while the DB and the photo suggest bis.
- Pozzuoli MB-339: the variant field says A, but the description says PAN.
- Pozzuoli AMX: the serial comes only from OSM. The site describes a partial static demonstrator.
- Hinkler Puss Moth CF-APK: the DB says it is the original, restored; secondary sources call it a reconstruction.

**5. Retry later**
- Unreachable: 2838, 2704, 2404, 2410, 3747, 4036.
- TLS failures: 3395, 3619, 2930.
- Chrome-pass candidates (CDN 403): Pope 3452, JB Lindsey Graham 3485, Wyoming 3853, East Sale 2940, Safran 2272.

**6. Method question**
- At Nhill, https fails TLS but plain http serves the live site. The agent did not use http, treating it as a bypass. Should http be allowed when only the certificate is broken?

**7. Missing candidates (64)**

Firm, from first-party text:
- Arlanda: 33 listed (closed collection, now in store; list dated 2015)
- Hinkler: Avro Baby G-EACQ (original, on loan) and an Avro Baby sit-in replica
- Wismar: "Jung Mecklenburg" glider
- Budaörs: MiG-21UM, MiG-15UTI, Mi-24, Mi-2
- Yukon: Hiller 360
- Tairawhiti: Lodestar ZK-BUV
- Best: CG-4A frame and Waco replica
- Safran: Alouette II
- Stenbäcks: Hunter "African Queen"

Low priority:
- Cold Lake: two CT-133s and the CU-161 (photos only)
- USNA: AV-8B 165429 (BuNo from a photo; at the stadium)
- Dunsfold: 747 film sets
- The V-1, the Sperwer, spacecraft and missiles, if in scope

## Checks

- **Dry run against https://airplane.museum:**
  - 26 PATCH/DELETE lines: 15 patches, 10 DB-internal fixes and 1 DELETE.
  - 35 descriptions to write. 2 skip until the corrections are applied; this is expected.
- **Presence:** the dry run can't validate without the API key, so the 177 rows were checked offline. All match their links and current levels in `exhibits_dec10h`.
- **Evidence:** archived in `data/verification_evidence/b25/`.
- **Tests:** 90,006 passed.
