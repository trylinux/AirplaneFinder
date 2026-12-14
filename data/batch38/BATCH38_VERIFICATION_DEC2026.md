# Batch 38 verification: December 2026

Batch 38 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 37. Most sites are in Germany, France, Israel, Turkey and the Gulf.

## Outcome

**Confirmed from first-party pages:**
- Luftbrückenmuseum Faßberg 2171
- Marinemuseum Wilhelmshaven 2174
- Transall Damme 2195
- Transall Rotenburg 2196
- Stetten am kalten Markt 2204
- Starfighter-Denkmal Zuffenhausen 2206
- Uffenheim 2216 (the museum's own older site)
- Weißkopf museum Leutershausen 2224
- Ramstein F-4 2254 (stored copies)
- LTG 61 Penzing 2256
- Hangar Y 2270
- Thiepval 2316
- Utah Beach 2318
- Camping du Haut Village 2334
- Musée Roger Sommer 2337
- Bétheny 2338
- Mirage F1 Avignon 2357 (serial read from photos)
- Noratlas de Provence 2358
- ECAUT chapel 2359
- Caravelle Guyane 2363
- Natura Lodge 2365
- Karmiel Skyhawk 2440
- MadaTech 2443
- Yifat 2464 (type not named)
- GUHEM 2550 (type only)
- Yeşilyurt open-air museum 2617 (serial read from a photo)
- ADPoly Al Ain 2665 (2023 catalogue, low confidence)

**Unverified, retry (TLS failure or unreachable):**
- Atlit 2423 (certificate failure, robots.txt unreachable)
- Kayseri Bilim Merkezi 2571
- Mersin Deniz Müzesi 2591
- UçakPark Çayırova 2635

**Unverified, site never names the aircraft:**
- Movie Park Bottrop 2192
- Uetersen-Heist 2197
- Motorworld Stuttgart 2205
- Mödlareuth 2223
- UniBw München 2235
- École navale 2280
- Overlord Museum 2323
- Meaux 2326
- Coëtquidan 2331
- Historial de la Vendée 2333
- France 40 Véhicules 2339
- Cyprus Motor Museum 2374
- KidZania Doha 2491
- FBQ Museum 2492

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 3 aircraft patches |
| `*_descriptions_dec2026.json` | 16 descriptions |
| `batch38_dbinternal_dec2026.json` | 1 replica flag |
| `batch38_presence_dec2026.json` | 45 rows: 7 confirmed, 13 listed, 25 reported |
| `batch38_deletes_dec2026.json` | Empty |
| `batch38_missing_candidates_dec2026.csv` | 8 candidates (see below) |

## Main changes

**Identity:**
- Weißkopf No. 21 16989: variant 21B. The museum's own pages call the hanging aircraft "Nr. 21b". The research group that built it (FFGW) calls it "Nr. 21B".
- Noratlas de Provence 19186: tail number F-AZVM, from the association's own history page for c/n 105.
- Karmiel Skyhawk 19534: name changed to "Liav Pilgud memorial Skyhawk". izkor.gov.il, the Ministry of Defense memorial register, lists the Karmiel A-4 monument as the memorial to Liav Pilgud, an air force helicopter mechanic. Gil Blau's izkor page lists no memorial. The description is replaced too.

**DB-internal:** Weißkopf No. 21 16989 gets is_replica, because its own description calls it a flying replica.

**Missing list:** the Avignon Caravelle seen on the Mirage F1 page (2357) is F-BOHA, which is already in the DB under Caravelle Guyane 2363. The GUHEM A320 is a full-scale model. Both are left off the missing list.

**Missing candidates:**
- Mödlareuth: DOWA 81, the 1981 escape aircraft. It is on permanent loan from the Deutsches Museum, hanging in the new permanent exhibition (museum news posts).
- Camping du Haut Village:
  - Skylander SK-105 full-size mock-up (would be flagged as a replica)
  - an unidentified 1963 Grumman
  - an unidentified helicopter in the "Maison Hélico" house
- ADPoly Al Ain: Falcon 20, Dornier 228, King Air C90 and Bell 206, all instructional airframes from the 2023 catalogue (in_storage).

## Decisions for the user

1. **Possible bad seed records** (the site has no aviation content at all):
   - France 40 Véhicules T-6H 18899
   - Historial de la Vendée Gazelle 18917
   - Cyprus Motor Museum Baby Lakes 19280
   - Mödlareuth Alouette II 16685
2. **Overlapping museum records:** Mirage F1 Gate Guard 2357 and Caravelle Guyane 2363 are both the Aéroclub Vauclusien static display at Avignon.
3. **Meaux SPAD XIII S5295 19018:** secondary sources also list S5295 at Le Bourget. It is either on loan or recorded at two museums.

## Flags

- **Ramstein 17752:** the base calls it an RF-4C. The DB says F-4E, and its aliases include the Israeli names Kurnass / Kurnass 2000.
- **Yeşilyurt F-4E 19812:** has the Kurnass aliases too. This adds to the F-4 alias clean-up.
- **Natura Lodge 19183:**
  - The lodge calls it a "1960s Cessna 170". 170 production ended in 1956, so it is probably a 172, as the DB says.
  - The new description fixes where the Little Prince theme is (in the mock control tower next to the aircraft) and the bed (one 100 cm bed).
- **Historial de la Vendée Gazelle 18917:** the aliases "Gazelle AH.1" and "SA 342" do not fit an SA 341F.
- **Uffenheim F-104G 17709:**
  - Licence-built by Fokker and on loan from the Luftwaffenmuseum.
  - The DB's JG 74 markings and its tail-from-24+70 claim are not on the museum's site.
- **Marinemuseum 16687:** the fake code 26+81 comes only from a secondary source.
- **MadaTech Kfir 19527:** a secondary source says C.1, while the DB says C1P.
- **ECAUT 18621:** a secondary source gives the variant as 2501F-3.
- **ADPoly MB-326 20086:** the catalogue puts an MB-326 in the hangar, but the DB describes it outdoors on a mound. This may be a second airframe.
- **UçakPark A340 19813:** the DB's claim that it burned on 5 Sep 2026 has no source. The alias "057" is probably the construction number.
- **Camping du Haut Village H-34 18517:** the site says it came from a Grenoble museum. The DB says it was bought in 2023 (ARDHAN).

## Checks

- **Dry run against https://airplane.museum:** 4 PATCH lines, 0 SKIP.
- **Descriptions:**
  - 15 to write.
  - 1 skipped until the corrections are applied. Noratlas 19186's expect string includes F-AZVM, so apply corrections first.
- **Descriptions withheld:** 16687, 17999, 17752 and 19023, because they rest on secondary sources, stored copies or photo-read serials.
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b38/`.
