# Batch 20 verification — December 2026

This batch covers the next 45 museums that list a website, largest first: one with 10 aircraft, 38 with 8 and 6 with 7. Each was checked against the museum's own pages, or its official owner or operator pages, using a fresh exhibits dump (`exhibits_dec9e`, 2026-12-09).

The batch-1 museums (Pima, NMUSAF, Belgrade, Kraków, Angers) were excluded by hand, because their IDs were not tracked. Greybull 4722 was skipped because its only listed website is Wikipedia.

The rules are the same as in batches 14–19:
- Only first-party pages can justify a change.
- Secondary sources, serials read from photos and stored (cached) copies produce flags only.
- No archives or caches, no user-agent changes and no TLS bypass.

Many web-fetch permission prompts timed out while the user was away. The affected museums are listed under Re-runs.

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 14 |
| Descriptions only (the museum's pages confirm the DB) | 10 |
| Flags only or unverified | 21 |

**Changes:** Olympic 110, CAF Central Texas 183, CAF Highland Lakes 184, Trenchard 2026, Cité de l'espace 2271, Qantas Founders 2887, Hallinportti 3093, Celebrate Freedom 3449, Aviation Heritage Park 3519, CAF Minnesota 3735, Minnesota Military and Veterans 3736 (website), Musée Spitfire 3972, NASA Armstrong 52 and CAF Houston 185.

**Descriptions only:** Champaign 390, Oregon 769, Kent Battle of Britain 1991, Great War Flying 2700, Moody 3303, Lakehurst 3398, Tokyo Metropolitan CIT 4461, Boramae 4469 and Skarżysko-Kamienna 4619. Mighty Eighth 3288 is also in this group: its list matches the DB, but it has no new text.

**Flags only or unverified:**
- **Re-runs needed** (blocked, or the permission prompt timed out): Wattisham 1842, Midland 182, RTAFA 583, Nellis 135, Coffeyville 280, Liberty 386, Warluis 2315 (host outage), Vermont 3353, Stonehenge 3852 (domain may be dead), Happy Hooligans 3753, Malmstrom 3843 (stored copies) and Vance 239 (stored copies).
- **Stored copies only:** Seymour Johnson 3461.
- **Official site has no display content:** Tobyhanna 3213, MCB Hawaii 298 and Buckley 314.
- **No list:** Eastern Carolina 3444 (city site) and WACO 392 (audio-tour stop titles only).
- **Type list without text:** Driggs 128.
- **Website gone:** Torzhok 1367 (VK page unreadable, no other site) and Dart Airport 3233 (domain parked).

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` (24 museums) | 21 aircraft patches, 8 statuses, 1 museum website (3736) |
| `*_descriptions_dec2026.json` | 94 descriptions. Apply them after the corrections; 3 depend on patched serials and skip if run first. |
| `batch20_dbinternal_dec2026.json` | 8 fixes taken from records' own descriptions (see below) |
| `batch20_deletes_dec2026.json` | 3 opt-in deletes (see Decisions) |
| `batch20_missing_candidates_dec2026.csv` | 54 aircraft the museums list that the DB lacks |

Main changes:
- **Replicas:**
  - Qantas Founders: Avro 504K 22071, DH.50 22072 and DH.61 "Apollo" 22073.
  - Cité de l'espace: the garden spacecraft are full-size replicas (Apollo LM 18669, Ariane 5 18668, Chang'e 4/Yutu-2 18675, Sentinel 18674, XMM-Newton 18673), and the Soyuz 18671 is a reproduction. The Mir 18670 stays original: it consists of real ground-test modules.
- **Serials:**
  - T-38 26155: N5951 → 66-8381 (NASA 901).
  - SH-3H 26158: 156501.
  - Mirage 5BR 27607: BR04.
  - NASA TF-8A 236 and F-8C 237 gain their BuNos 141353 and 145546 as aliases. The wrong "Crusader II" alias is dropped from 236.
- **Variants:** AT-6A 6925 and 6937, N3N-3 6938, X-29A 3125.
- **Statuses:**
  - Olympic: P-51D 5701, AH-1S 5702, HH-1K 5703 and HH-43 5704 change from in_storage to on_display (they are on the collection list).
  - Under restoration: PT-19 6929, AH-1 "Annie" 25844, L-17 26885 and N2S-1 26887.
- **Completeness:** Chipmunk WB626 16339 is a cockpit; Karhu 48 23487 is a fuselage frame.
- **Names:** 747 VH-EBQ 22066 is "City of Bunbury". Its Shuttle Carrier aliases are dropped.
- **Website:** Minnesota Military and Veterans 3736 changes from the parked mnmilitarymuseum.org to mnvetmuseum.org.

DB-internal fixes (from records' own descriptions):
- `is_replica`: Coffey Zero 10445, Henry Nieuport 17 10443, Waco Cootie 8545, F4B-3 25803, Seymour Johnson Spitfire 25891 and S.E.5a 25239.
- Construction numbers: RF-4B 25799 (3689) and Brock KB-2 7669 (TC-6).

## Decisions for the user

1. **Opt-in deletes** (`batch20_deletes_dec2026.json`, needs `--delete`):
   - 20860 Great War Flying Dr.I C-GDRI: the museum has one Dr.I, C-GFJK, which is record 20859.
   - 233 NASA NB-52B 52-008: NASA transferred it to the Air Force Flight Test Museum, where it is already record 804.
   - 25238 Vermont S.E.5a C1096: same type, markings and single source as 25239, and the museum refers to "our biplane". It is a duplicate; 25239 is kept and marked replica in the DB-internal file.
2. **Mighty Eighth B-24J 44-48781:** this is DB 25992 at Barksdale 47. It was dismantled in February 2026 and is being restored off-site; the museum expects it at Pooler in spring 2027. Relink it now or after it arrives?
3. **CAF Highland Lakes 184:** the unit's list does not include T-37B 6931, F-100F 6932, AT-38B 6933 or A-7D 6934. Are they airport displays wrongly linked to the squadron, or bad records?
4. **CAF Central Texas 6923 P-63F:** it is not on the wing's list; a secondary source puts it with the P-63 Sponsor Group near Houston. Move it or delete it?
5. **CAF Minnesota 26881 P-51C "Red Tail":** CAF HQ assigns it to the Red Tail Squadron, and the DB has no other record of it. Keep it, or move it to a Red Tail Squadron museum record?
6. **CAF Houston 6941 L-39:** it is not one of the wing's six assigned aircraft, and the DB records it as a fuselage. Keep it as a static fuselage or delete it?
7. **Oregon 769:** Zero 10445, Nieuport 17 10443 and Breezy 10444 are not on the museum's list, and their FAA registrations were cancelled. Keep or delete?
8. **Trenchard 2026:** Typhoon ZJ911 (gate guardian) and Hunter XF527 belong to RAF Halton itself, not the museum. Relink them?
9. **Duplicate found in the DB:** Sea Knight 25802 and 25804 (both BuNo 150941).
10. **Dart Airport 3233:** the domain is parked and the museum may have closed. All 8 records rest on a single source.
11. **Stonehenge 3852:** the domain is dead (its name servers refuse the zone). Clear the website field?
12. **Warluis 2315:** OVH shows the site as suspended. Clear the website field, or wait?
13. **Browser session:** Nellis 135, RTAFA 583, Coffeyville 280, Wattisham 1842 and Happy Hooligans 3753 refuse automated fetching even with approval.

## Update after apply (2026-12-09)

The user applied batch 20, including deletes 20860 and 233, which the live site confirms. The re-run below added one opt-in delete (25238) and 15 missing candidates. Corrections and descriptions are unchanged.

## Re-runs (2026-12-09, user present)

All 12 blocked museums were re-run with the user approving web-fetch prompts. None produced a live first-party page, so no new changes were made:
- **Stored copies only, flags only:** Midland 182, Liberty 386, Vermont 3353, Vance 239, Malmstrom 3843 and Warluis 2315.
- **Still unreadable:** Nellis 135 (the site refuses fetches), RTAFA 583 (robots.txt unreachable), Coffeyville 280 (Cloudflare), Wattisham 1842 (TLS failure; the homepage copy dates from about 2018), Happy Hooligans 3753 (client errors) and Stonehenge 3852 (DNS dead).

Findings from the stored copies (flags):
- **Midland 182:**
  - F-14A 160403 "Fast Eagle 102" has its own page there, so it does belong at Midland.
  - The wing calls the T-28 a T-28A and the L-5 an L-5G.
  - The L-17's manufacturer is ambiguous.
  - The static-display page shows 12 types the DB lacks (added to the CSV). The 10 member-owned aircraft are excluded.
- **Liberty 386:** the Trimotor registrations may be crossed between records. The site gives N9667 "serial #13" for 8465 (DB N9684) and lists NC-9684 for 8464. A Harvard IV is added to the CSV.
- **Vermont 3353:** F-4D, H-13E, OH-6A and UH-1V match by type. The T-33A and F-94A are not mentioned.
- **Vance 239:** the T-38A was moved from the west gate to the main gate on 1 Nov 2014. The T-37's tribute marking 68-8041 fits the last T-37 to leave Vance. The T-1A is unconfirmed.
- **Malmstrom 3843:**
  - Secondary sources support the DB's UH-1F 65-7956, so the base's "UH-1N" is probably loose wording.
  - Secondary sources give other serials for the KC-97 (52-2638 vs 53-0360), the T-33 (56-1779 vs 57-0574) and the F-84F (52-6974 vs 52-6969).
- **Warluis 2315:** the site calls the Gazelle an SA 342L (DB SA 341F). Mirage IIIE 573 has been on loan from the Musée de l'Air since 1999, without its engine. Magister 438 also carried F-WIMQ.

## Missing candidates (in the CSV)

- **Kent Battle of Britain 1991:** 19 items, mostly replicas (gate Hurricanes, Spitfires, Defiant, Bf 109E film replicas) and fragments (Ju 87 rear fuselage, Bf 109E wings, Gotha fuselage).
- **Cité de l'espace 2271:** 8, mostly replicas (JWST mirror, Orion, Mars rovers, Astérix, LM cockpit) plus a real Vulcain engine.
- **Musée Spitfire 3972:** Spitfire XIV RM921 (on display) and RM747 (restoration project, location unknown).
- **One each:**
  - Aviation Heritage Park 3519: F-105F, under restoration.
  - NASA Armstrong 52: HL-10.
  - Minnesota Military 3736: TG-3A glider.
  - Eastern Carolina 3444: TAV-8B "T-Bird", dedicated September 2026.
  - Lakehurst 3398: F/A-18 (from an article title only).
  - Skarżysko 4619: Lim-2R.
  - Driggs 128: T-28.
  - WACO 392: CG-4A.
  - Vance 239: A-10 by the softball fields.
  - Malmstrom 3843: Genie rocket.
  - Liberty 386: Harvard IV.
  - Vermont 3353: Genie rocket.
  - Warluis 2315: V1 flying bomb.
- **Midland 182:** 12 static-display types: F-111E, I-16, Swordfish, TG-3A, F-100, UH-1H, AH-1S, F-4E, PV-2D, Moth Minor, a MiG and one unidentified.
- **Excluded:**
  - Olympic: a T-28 mounted on a trailer for display.
  - Mighty Eighth: the B-24J (see Decision 2).
  - Tokyo CIT: an engine.

## Flags (no change made)

- **Olympic 110:** serials are not published; the "UH-1 Huey Mobile" rental display may or may not be 5700.
- **Qantas 2887:**
  - 707 22067: the museum says 707-138; the DB says 138B, and its aliases Re'em and Intercontinental are junk.
  - DC-3 22068 was built as a C-47 in 1944.
  - Super Constellation 22069 is painted as VH-EAM "Southern Spray"; its BuNo is unconfirmed.
- **Highland Lakes 184:** PT-19 6929 was built as a Fleet PT-26 for the RCAF. Navion 6930 is a 1948 civil Navion A, shown as an L-17.
- **Champaign 390:** Culver Cadet 8453 is not on the museum's list.
- **Trenchard 2026:** the Meteor nose VZ568 16338 is not mentioned.
- **Great War Flying 2700:** the Camel 20866 is a new build with a mock-up fuselage. The D.VII marking 5324/18, the S.E.5a's 7/8 scale and the Nieuport 28 C.1 variant are unconfirmed.
- **Central Texas 183:** AT-6 6925 and C-45 6924 are described as member-owned but listed by the wing as CAF aircraft. P-39 6920 now wears the "Old Crow" scheme.
- **Mighty Eighth 3288:** MiG-17 24853 is "Russian built" per the museum vs ex-Bulgarian in the DB. Bf 109 24857 and P-51 24858 are models.
- **Kent Battle of Britain 1991:**
  - Sea Fury VW589 15211 is probably a bad seed: a secondary source puts it on a roof in Malta.
  - Storch 15210 hangs indoors (the DB says outside), and VP546 is the RAF Museum's serial.
  - The CASA 2.111 variant is given as H-16 on one page and H-6 on another.
- **WACO 392:** tour stop "1934 UMF-3" (the DB has model UMF and no variant); stop "WACO 9's" suggests more than one Waco 9.
- **Cité de l'espace 2271:** Coralie 18672's Blue Streak aliases are wrong; the Soyuz TM/TMA aliases are unsupported.
- **Celebrate Freedom 3449:** Cobra 25842 is 68-15352 per the museum vs 66-15352 per the DB and FAA (the DB value is kept). Bell 47J-2 25848 is not on the list. The S variant is unconfirmed on all Cobras.
- **Eastern Carolina 3444:** F9F-8P 25801 has an RF-9F alias, and its BuNo 127487 is also claimed by the Sullenberger museum.
- **CAF Minnesota 3735:** the SNJ 26886 was built for the Navy, which conflicts with its Harvard 4 / RCAF 20306 aliases. The L-17 26885 is a civil Navion F.
- **Musée Spitfire 3972:** the cockpit page says F-84G but the aircraft is an F-84E; the Tomahawk 27612 may be inert or a model.
- **Aviation Heritage Park 3519:** the J-3 hangs indoors; the SH-3H is painted as a VH-3D Marine One.
- **Minnesota Military 3736:** the new building opened in September 2026, so the recorded outdoor locations may be stale. An extra Huey on loan from MNHS may be a third airframe.
- **NASA Armstrong 52:**
  - SR-71A 118: NASA's undated page says it is on display, but the DB keeps in_storage after 2026 removal reports. Its manufacturer should read Lockheed.
  - The F-104 826 is a G, not an N.
- **CAF Houston 185:** L-17 6940 manufacturer: Ryan or North American.
- **Moody 3303:** the HH-60G's installation is unconfirmed. P-40 24859: 42-105702 vs A29-526. The air park had "7 fighters" in 2015; the DB has 6.
- **Lakehurst 3398:** the A-4B's permanent home is Hangar 1. F-14A 25612 may be a fire-training airframe.
- **Seymour Johnson 3461:**
  - A base caption calls the F-15B 25886 an F-15E.
  - P-51D 25892: the DB note says it moved to New Orleans in 2016, but a 2017 base tour lists a P-51. Hold any delete.
- **Malmstrom 3843:** the base calls four aircraft by other designations: F-101B, KC-97G, B-25J and UH-1N. The UH-1N vs UH-1F 27203 conflict is serious, because the DB serial was inferred from a truncated loan row.
- **Vance 239:** T-37B 68-8050 is painted as 68-8041. The T-1A 38507 rests only on The Aviationist.
- **Driggs 128:** the owner Dr Richard Sugden was honoured in December 2026; watch the collection's status. T-34B 6637 is not mentioned.
- **Others:**
  - Torzhok Mi-6 12509: tail "88" is a bort number.
  - Warluis PA-18 19271: tail "3205" looks like a c/n.
  - Nellis F-117A 6693: its description says YF-117A.
  - MCB Hawaii F-4S 7938: painted as 155894.
  - Tobyhanna: F-14 24197 is A vs D; OV-1D 24184 vs OV-1B.
  - Alias junk on UH-1H 9276 (RTAFA) and UH-1V 25233 (Vermont).

## Checks

- Dry run against https://airplane.museum:
  - 41 PATCH and DELETE lines (21 aircraft, 8 statuses, 1 museum, 8 DB-internal, 3 opt-in deletes).
  - 91 descriptions to write; 3 skip until the corrections are applied.
  - No unexpected skips.
- Agent output scanned for injected spam: clean.
- Every facts URL is on the museum's domain or an allowed operator domain: CAF HQ for 183, 185 and 3735, and mnvetmuseum.org for 3736.
- Test suite: 89,405 passed.
