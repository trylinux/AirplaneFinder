# Website verification, batch 8 (45 museums) — Dec 2026

Files for 41 museums: `data/batch8/<id>_<name>_corrections_dec2026.json` and `_descriptions_dec2026.json`.
Apply each corrections file before its descriptions file: 48 description records expect the serial or variant the corrections set, and are skipped until then.

Two opt-in cross-museum files, which need `--apply --delete`:
- **`batch8_deletes_dec2026.json`:** 8 deletes and 2 relinks.
  - CWH Tiger Moth 4947: the Vintage Wings record (21467) is stale; the aircraft moved to CWH in 2015.
  - Estrella JF-86F: 771 duplicates 38491, which keeps FU-608 as an alias.
  - NASM: the Bonanza (25324 = 5749) and the Lear Jet 23 (25327 = 5833) are each listed twice.
  - NASM: Smokey III UH-1H and F-86F 52-4689. The new records 25334 and 25333 are deleted. The existing records 5757 (Udvar-Hazy) and 7270 (Vintage Flying Museum) are moved to the Mall instead. Before applying, check that Vintage Flying Museum no longer shows 52-4689.
  - Tangmere Cadet: WT917 (15442) is just the wings of the WT913 composite.
  - Aeroseum Tp 84 843 (22771): scrapped, per the museum's news post of 8 May 2026.
- **`canopee_2273_into_2291_dec2026.json`:** museum 2273 "Conservatoire CANOPEE Châteaudun" duplicates museum 2291, the same association with the same airframes. 38 of 2273's aircraft records each match a 2291 record by serial and are deleted. The Harvard 41-33353 is the only airframe with no twin; it is moved to 2291 as under_restoration (it arrived on 17 Oct 2026). Museum 2273 is then empty, and its museum record has to be removed by hand.

Policy is unchanged from batches 6 and 7:
- Changes come only from the museum's own pages, at high confidence.
- A serial fill is refused when another record of the same type already holds that serial.
- Serials read off photos, secondary-only sites and archived copies give flags, not changes.

Live dry run on 7 Dec 2026:
- 117 aircraft patches, 27 status changes, 1 museum patch, 3 relinks and 46 deletes.
- 630 descriptions ready to write; 48 descriptions wait on corrections.
- Every guard passed.

## Not checkable, so no files
- **Ulyanovsk Civil Aviation Museum (1336):** the site blocks our IP (DDoS-Guard 403). All 41 records are unverified.
- **Muzeul Naţional al Aviaţiei Române (4893):** roaf.ro lists no airframes, and its HTTP 410 block from the Romanian MoD was not bypassed.
  - The site is under rehabilitation until April 2027, so on_display on all 42 records is doubtful. Recheck after the reopening.
  - Nine OSM-seeded "unidentified" MiG-15/19/21 records (31643-4, 31650-1, 31656-60) probably duplicate the identified airframes.
- **Fleet Air Arm Museum, Nowra (2858):** navy.gov.au was unreachable, so the checks are secondary-only (aviationmuseum.eu). Flags:
  - Sea Vampire: XG766 vs XG770.
  - Wessex: N7-221 vs N7-226.
  - Kalkara "N28-5" is probably N28-005.
  - A-4G N13-154906: the airframe shown is ex-BuNo 142874.
  - Not found: FB-111A forward fuselage, MH-60R 166402, Sea King N16-117 remains.
- **CANOPEE (2273):** merged into 2291, see above.
- **Files with flags only (no changes):**
  - **Savigny-lès-Beaune (2262):** no aircraft list.
  - **Russell (3618):** type-level evidence only.
  - **US Southwest Soaring (145):** the only list is a 2023 copy in Arquivo.pt, with no registrations.

## Status changes held back
- **Riga (4968):** the museum's exhibit pages are old, so serials and variants were taken but no statuses.
- **AWM (38):** the Mosquito, 504K, Wirraway and Ki-43 are on no current gallery page. Missing from a page is not evidence of storage, so these are flags only.
- **American Heritage (3343):**
  - 14 aircraft are at the Stow annex (open on event weekends) and 3 at Worcester airport.
  - The F4U-5NL is not at the museum.
  - "elsewhere" needs a destination museum record, so these are flags only.
- **Alberta (2709):** the 737-200 has been at Villeneuve Airport since 2013. The museum also gives its registration as C-GIPW, where the DB has C-GPIW.
- **NAFMC (2696):** CF-116 116739 is on a plinth at the Ramada Hotel (401, exit 526), and the Nieuport 11 replica is on loan to NDHQ Carling.
- **Estrella (86):** five privately owned, flying aircraft may be away from the museum at times (770, 777, 778, 790, 791).
- **Aeroseum (2975):** Hkp 2 02407 is described as stored, but the site doesn't list it.

## Duplicates and bad seed records (for the combined delete review)
- **Icelandic Aviation Museum (3138):**
  - Ercoupe TF-ZZZ (23745) is a placeholder copy of 23744.
  - Do 28 TF-LOW only visited the museum.
  - The Do 228, PZL-101, Kitfox, Yak-18T, RV-6 and DHC-2 are not on the site.
- **RepTár (3910):** Su-22M3 tail 10 (28228) duplicates tail 12, and Yak-52 tail 12 (28241) duplicates tail 04. The MiG-23MF note about five airframes from OSM is unsupported.
- **Riga (4968):** the MiG-27 (32201) is the MiG-23BM, bort 60 white.
- **Alberta (2709):** Beech 18 C-FDSV (20410) duplicates CF-RSX (20409).
- **American Helicopter (3170):** H-21 FR09 (23896) vs 55-4140; R-6A 23904 vs HOS-1 23911.
- **SW Soaring (145):** TG-1A 6792/6793 and Ka 4 6810/6811 (the museum lists one of each). TG-3A CF-ZAY vs the museum's "Schweizer 2-22".
- **MOTAT (2953):** Electra cutaway 22622 has the paint scheme of 22621; Pearse replicas 22631/22632.
- **Dübendorf (3892):** CASA 352L (30860) is not an exhibit (HB-HOY belongs to a German association). Häfeli DH-1 (30853) is probably the DH-3.
- **Košice (4064):** AeroMobil 30469; "Unidentified aircraft" 30475.
- **Rimini (4203):** An-2R 28577 is only a cabin. The C-119, Il-28, TS-8 and TS-11 are not on the site.
- **Pearl Harbor (31):** Seabee N6255K is not on the site.
- **Aviation Heritage WA (2911):** Anson VH-WAC (21713) is W2121's civil registration.
- **Aeroseum (2975):** not on the site:
  - Drakens 35415, 35482 and 35586.
  - Viggen nose sections 37401, 37405 and 37427.
  - Two Hkp 6s, an Hkp 1, Hkp 2 02036, the Sk 1 and Sk 50B 50036.
- **Aeroscopia (2257):** Mirage IIIC 90 (18164) is at the Ailes Anciennes site, waiting for paint. Check museum 2258 for a twin record, then move or delete it. HM.293 18173 describes the wrong airframe (F-JKHW).
- **Earlier in batch 8:**
  - Tiger PAH-2 17871 at Sinsheim is a bad seed.
  - Cadet 15442 (in the deletes file).

## Identity and serial flags (not applied)
- **NASM (21):**
  - Airphibian N74154 is also held by CASM record 21164.
  - New Shepard is a capsule mock-up.
  - The Cessna 172 may be a sit-in exhibit.
- **AWM (38):**
  - UH-1B 22392: the only UH-1B at the AWM is A2-1019; A2-389 is never mentioned.
  - Dakota A65-71 vs A65-73.
  - Wessex N7-216 is not on the site.
- **American Heritage (3343):**
  - PBY 25175 (N983CF) is not the museum's BuNo 2459.
  - Waco UIC: #3768 vs c/n 3767.
  - Fw 190: 93182 vs 931 862.
  - UC-78 vs JRC-1.
- **War Eagles (142):** the museum's 2016 newsletter thinks the A-26C is 44-33505, not 44-35493. The Fury is an FB MkII ("Magnificent Obsession", K-253), not a Sea Fury FB.11.
- **Estrella (86):**
  - T-34B serial copy error on the site.
  - US-2D identity (airhistory.net only).
  - UH-34D and UH-19D are composites.
  - Four civil-registered records have military serials (773 BuNo 131424, 774 67-14615, 789 61-3064, 790 43-48608).
- **March Field (27):**
  - P-39Q "42-2000" looks truncated.
  - PT-19B T43-5598 vs 43-55985.
  - BT-13A: the DB has civil N54865; the museum gives 41-1306 (a film conversion).
  - GT-38A is shown as a T-38A.
  - PT-13D is shown as a PT-17.
  - MiG-15 is a UTI.
- **Colombia (1212):** each page contradicts itself:
  - P-47 861/681.
  - OH-23 220/221.
  - MD 500 4251, F-80C 2061 and Mirage 3035 fall outside the serial ranges given.
  - OH-13 206 vs "the only survivor flies at Melgar".
- **Dübendorf (3892):** 13 serials read off photos only (e.g. J-2335, R-2118, J-2113), plus the F/A-18C (probably a simulator only) and the Do 27 (not found).
- **Eesti (4962):** photo-read serials. L-29 bort 08 vs OM-JLP; F-4 37+91 is labelled F-4C; Aero Commander 500 vs 680FL.
- **Alberta (2709):**
  - Mosquito: FB VI CF-HMQ vs B.35 VP189.
  - CF-104D is a TF-104G.
  - JN-4 3792/3793.
  - SR-9F vs FM.
  - Bell 206A/B.
- **BC Aviation (2714):**
  - Norseman Mk VI (medium).
  - Westwind IV vs Tradewind.
  - Lincoln Sport is not a replica.
  - Pietenpol built 1978–84.
  - Convair 580 C-FHKF (secondary only).
  - Super DC-3 "CG-JGO".
- **NAFMC (2696):**
  - CF-104 (D vs Mk I).
  - Sabre 23257: restoration status.
  - Spitfire and Hurricane replica markings ML380 and V7287.
- **Air Force Museum of NZ (2952):** Sioux NZ3706 vs NZ3705; Avenger TBF-1 vs TBF-1C; P-40 built as an F, restored as an E.
- **ROCAF Gangshan (4489):** F-104G cutaway, C-119L, C-123 and IDF are not in the hall. Three MiG-19-family airframes vs one record. Possible second PL-1.
- **Rimini (4203):**
  - Xavante, G.91PAN and S.208 are in "Sono stati qui" (no longer on site).
  - F-4 variant.
  - Su-17UM4 vs M4.
- **Aeroseum (2975):**
  - F337 c/n.
  - Sk 12: Fv number vs c/n.
  - Hkp 10B c/n 2099 vs 2284.
  - SG 38 is a GV38.
- **MOTAT (2953):** collection.motat.nz blocks Claude in robots.txt, so it was not crawled.
  - Fox Moth is a replica.
  - Tiger Moth 22606 is ZK-ANN.
  - Electra 10E.
  - NZ4600 is an RB-34.
  - Hind "remnants".
- **Košice (4064):**
  - Tu-154 OM-BYO and Yak-40 OM-BYE come from STM's acquisition list, which names no branch.
  - Four MiG-21s vs one record.
  - Po-2 replica.
- **Aviation Heritage WA (2911):** Lancaster now wears AF-C; Wirraway CA-5 vs CA-16.

## Access notes
- The Wayback Machine was tried three times (1336, 3170, 3435). The permission system refused it each time, and nothing from it was used. Future batch prompts now forbid it outright.
- These sites were read with WebFetch only after plain requests were refused: War Eagles, NAFMC, the Air Force Museum of NZ and Aeroseum. American Helicopter was read from search-cached pages only. No CAPTCHA, user-agent or TLS bypass was used.

## Top-up candidates (not added)
`batch8_missing_candidates_dec2026.csv` lists every museum item with no DB record. Main counts:
- **SW Soaring:** 26, mostly gliders and hang gliders.
- **NASM:** 20, mostly spacecraft.
- **RepTár:** 19.
- **Aeroseum:** 15.
- **Alberta:** 13.
- **CANOPEE:** 12, at 2291.
- **Dübendorf:** 11.
- **Košice:** 9.
- **Eesti:** 9.
- **Riga:** 6.
- **Aeroscopia:** 5.
- **MOTAT:** 5.
- **Others:** 3 or fewer each.

## Apply
```
export AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_...
for f in data/batch8/*_corrections_dec2026.json; do python3 scripts/apply_corrections.py --data "$f" --apply; done
for f in data/batch8/*_descriptions_dec2026.json; do python3 scripts/apply_museum_descriptions.py --data "$f" --apply; done
# opt-in, after review:
python3 scripts/apply_corrections.py --data data/batch8/batch8_deletes_dec2026.json --apply --delete
python3 scripts/apply_corrections.py --data data/batch8/canopee_2273_into_2291_dec2026.json --apply --delete
```
