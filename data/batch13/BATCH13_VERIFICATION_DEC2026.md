# Website verification, batch 13 (45 museums) — Dec 2026

There are correction and description files for 32 museums. Apply the corrections first: 24 description records expect a value that a correction sets.

**Opt-in deletes (need `--apply --delete`):**
- **`batch13_deletes_dec2026.json`:**
  - SAA Museum Society (693) DC-3 38265 repeats ZS-BXF "Klapperkop" (38376).
  - SAA Museum Society (693) "Vickers Viking C-352L" 38267 is really the CASA 352L "Jan van Riebeeck" ZS-AFA (38379).
  - SAA Museum Society (693) "Piper L-18" 38268 is really the Lodestar "Andries Pretorius" ZS-ASN (38378).
  - Karhula (3096) Muna-Harakka 23509: the museum says it is only a detachable cockpit fitted to Harakka II H-57 (23504).
- **`singapore_6283_duplicate_deletes_dec2026.json`:** museum 6283 is a second record for the Singapore Air Force Museum (526), with the same address, coordinates and site.
  - Its 18 placeholder aircraft have no serials, and each one repeats a 526 record.
  - After the deletes, remove the empty museum record 6283 itself (`DELETE /api/v1/museums/6283`). The corrections script can't delete museums.

**Policy:** as before.
- **Scratch-folder fix:** mid-batch, agents moved their scratch files from `/tmp` to a folder each. One agent had found another museum's page in `/tmp`.
- **Contamination check:** at build time, every source URL was checked against its museum's domain. None was out of place.

**Live dry run, 8 Dec 2026:**
- 91 aircraft patches, 11 status changes and 22 deletes across both files.
- 210 descriptions ready; 24 more wait on corrections.
- Every guard passed. Tests: 89,398 passed.

## Changes worth knowing about
- **Victory Museum (1318):** the museum's encyclopedia is a complete list.
  - 12 exhibits are mock-ups, which our data didn't flag.
  - Bort numbers: Il-2 151, I-16 91.
  - Variants: Hurricane IIA, Bf 109 F-2, I-16 type 10, DI-6Sh, Mi-8MT.
  - P-63A, works no. 44011.
  - The LaGG-3 bort 43 and MiG-29 bort 26 were held back because the same type and number exist elsewhere in Russia.
- **Karhula (3096):**
  - Gauntlet GT-400 / OH-XGT (the DB had GL-400).
  - H-57 is a plain Harakka II, not a PIK-7.
  - Moottoriharakka builder is Alanne.
  - 5 glider registrations filled.
- **Shannon (4982):** 7 identities filled from the museum's own pages:
  - Buccaneer XX897
  - One-Eleven G-AVMZ
  - Lightning XM144
  - Jaguar GR1 XX826
  - EI-COZ
  - EI-CIN
  - G-BTVV

  The Spitfire is a replica section.
- **Wanaka (2961):**
  - Lodestar ZK-XUS.
  - S.E.5a is a 7/10-scale replica, ZK-SET.
  - Team Max ZK-JDW (the DB had the letters swapped).
  - MiG-15UTI VH-LHP.
  - S-55 VH-ORA.
  - Tiger Moth is a replica.
- **Connecticut (3341):**
  - T-38A 61-0900 (not 60-).
  - UH-34D BuNo 147173.
  - N7021G.
  - S-55 is on display.
  - S-60 and Bell 47 are under restoration.
- **Kawaguchiko (4448):** Ki-43 and G4M are restored and on display; F-86F and T-33 are on courtyard display. c/ns filled: Ki-43 6750, C6N 1290.
- **Oakland (84):** KA-3B, NTA-4J, KA-6D, TAV-8A aliases; ERCO 415-C; Vin Fiz and Gnatsum are replicas.
- **McChord (112):**
  - HH-43A is in storage ("NOT ON DISPLAY").
  - SA-10A was built by Consolidated.
  - B-18B.
  - Display-marking aliases added.
- **Other museums:**
  - **Glenn L. Martin (3386):** T-34C 160509; AH-1S 66-15297.
  - **Temora (2857):** Wirraway and Vampire c/ns; Bird Dog 21491.
  - **Golden Age Flight (59):** c/n 93, N68584 PG-185B, KB-2G; Diamant under restoration.
  - **Graz (3876):** MiG-15 tail 50+94 cleared (it belongs to the museum's Transall); H-13H built by Agusta-Bell.
  - **Österlen (3026):** two Drakens in storage.
  - **Dessau (2130):** Ju 52 1Z+BY composite; F 13 and J 1 are replicas.
  - **Jeju (4472):** F-5A, not RF-5A.
  - **Tangmere (1988):** Hunter Mk 3.
  - **Replicas flagged** at Pioneer Village (327), Saratov (1335), Rozanoff (2292), Kaunas (4977) and AéroRétro (2349).

## Not checkable, so no files (unverified)
- **No official site:**
  - Kaduna gate guards (6187)
  - Aktobe (4987)
  - Pintér Művek (3912)
  - Matarazzo (859)
- **Site names no aircraft:**
  - La Virgen del Camino (4647)
  - Seifertshofen (2203)
  - Central Armed Forces (1319)
  - Luftraum Süd (2200)
- **Unreachable or blocked:**
  - PAF Faisal (5055): tunnel closed.
  - Kanoya (4451): Cloudflare, no list.
  - Morayvia (1873): the Wix domain is not connected, so the website link is dead.
  - Großenhain (2140): TLS failure. The http domain redirects to Flieger-Stadl e.V. (Landshut), so the website field is probably wrong.

## Decisions for you
- **Gone or elsewhere:**
  - Kaunas An-26 (32233) is still at Šiauliai waiting to be moved.
  - Polish Army Museum Soyuz 30 capsule (30245) is at the Sadyba branch, a relink candidate to 4614.
  - Karhula Fw 44 23507, Bocian 23511 and K 8b 23513 have left the museum.
  - Wanaka Hiller 22647, Airtourer 22654 (possibly a duplicate of 22653) and P.166 22656 are not on its list.
- **Website fields:** Großenhain (wrong domain) and Morayvia (dead).
- **McChord access:** visitors need a JBLM visitor pass and REAL ID, and foreign nationals are temporarily barred. "restricted" would hide it from proximity search, which is meant for DoD-ID-only sites, so I left it "public". Your call.
- **Cross-museum serial clashes:**
  - UH-1M 66-15238 is at Glenn L. Martin (25476) and museum 3421 (25662).
  - Xavante 4616 is at Panambi (861) and the Paulo Bento monument.
  - MiG-21 "1981" is at Seifertshofen (2203) and Pflumm.
- **Duplicate leads:**
  - Polish Army Museum Yak-40 "044": 30234 and 38519.
  - Kaunas Mi-2 32230 and 32231.
  - Rozanoff Jaguars A39 18414 and A99 18415 (not on the list, which has one Jaguar).
  - Aktobe L-39 32130 and 32141.
  - Matarazzo T-6 11173 and 11174.
  - Over-seeded sets at La Virgen del Camino and Pintér Művek.

## Flags only
- **Not on a complete list:**
  - Oakland DC-6 and S-2 noses; Virginia A-6E nose; Connecticut Christen Eagle; Österlen J 35J 35502.
  - Graz: AB 204B, L-19E, Vampire T.55, Metro.
  - Tangmere: Venom nose.
- **DB-internal:** Central Armed Forces records 11801, 11802 and 11804 have bort numbers only in their aliases.
- **Variant labels the museum states but we didn't change:**
  - Virginia Yankee AA-1 vs AA-1A.
  - USS Lexington KA-3B and AH-1S (aircraft markings differ in the museum's photos).
  - Chico A-7D in Navy markings.
- **Description fixes to make later:**
  - Golden Age Flight's location: Bakersfield/Shafter vs Tehachapi.
  - AéroRétro P-2: Bf 109 look, 2020 repaint, film.
  - Panambi: the two 737 histories are swapped.
  - Temora VH-DLO was never in the RAAF fleet.
  - Österlen "Johan Blå" arrived in 2010.
  - Kawaguchiko G4M forward fuselage is a 2012 new-build.

The missing-aircraft candidates are in `batch13_missing_candidates_dec2026.csv`.
