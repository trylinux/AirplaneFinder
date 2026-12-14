# Batch 23 verification: December 2026

This batch covers the next 45 museums with a website, largest first: 44 with 5 aircraft and Greybull with 9. Each was checked against its own pages, or its owner's or operator's, using the exhibits dump of 2026-12-10 (`exhibits_dec10f`, taken after the missing-aircraft import). The rules are the same as in batch 22. Stored copies, photo-read serials and secondary sources produce flags only.

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 17 |
| Descriptions or presence only | 4 |
| Flags only, or unverified | 24 |

- **Changes from first-party pages (17):**
  - DeLand 703
  - Shannon 711
  - Stow Maries 1847
  - Greybull 4722
  - Brenzett 1992 (website)
  - Bunge 2980 (website)
  - Thorpe Camp 1930 (website)
  - NJ Militia Museum 3384 (website)
  - Gippsland 2933
  - FNQ Mareeba 2885
  - NASA Goddard 3392
  - MHM Dresden 2114
  - Battleship Cove 3344
  - Musée de l'Hydraviation 2264
  - Narromine 2861
  - Manchester Runway Visitor Park 1890 (DB-internal aliases)
  - National Museum of Scotland 1875 (DB-internal replica flag)
- **Descriptions or presence only (4):** Suffolk 1841, WinNova 3121, Rügen 2142, US Army Heritage Center 3179 (flags only: stored copies).
- **No first-party list or unreadable:**
  - NG Rocket Garden 787 (owner publishes no list)
  - Hill AFB 783
  - IV Brigada Aérea 1058 (one F-86F confirmed by serial at a ceremony, no list)
  - Brigada Aérea I 1291
  - Curbelo naval base 1295
  - Arkhangelsk 1360 (VK blocked)
  - Yeysk 1413 (mil.ru unreachable)
  - Hindustan 1567
  - Coltishall 1831 (domain dead)
  - Fishburn 1920
  - Curioseum 2241 (photos only)
  - MiG-Museum Sömmerda 2141 (photos only)
  - Pütnitz 2133 (photos only)
  - Laarbruch-Weeze 2173 (photos only)
  - HCT Dubai 2668
  - Ljungbyhed 3004
  - NSA Philadelphia 3216
  - McConnell 3445 (closed and moving)
  - Flying Tiger Heritage Park 3506
  - National Agricultural Aviation Museum 3522
  - NAS Meridian 3573
  - NAS JRB New Orleans 3587
  - 182nd AW 3622
  - Warfield 3410

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 14 aircraft patches, 3 statuses, 5 museum websites |
| `*_descriptions_dec2026.json` | 42 descriptions. Two wait for serial patches (Stow Maries B.E.2e, Greybull Aero Commander), so apply them after the corrections. |
| `batch23_dbinternal_dec2026.json` | 8 fixes from the records' own data: wrong-type aliases on the Manchester DC-10 nose, NSA Philadelphia ×4 and the Battleship Cove Huey; replica flags on Pilcher Hawk BAPC.49 and the McConnell P-40 |
| `batch23_presence_dec2026.json` | 225 rows (28 confirmed, 54 listed, 143 reported). Every row expects the link's current level. |
| `batch23_deletes_dec2026.json` | 3 opt-in deletes |
| `batch23_missing_candidates_dec2026.csv` | 24 items |

### Main changes

- **Identity:**
  - Stow Maries B.E.2e becomes A2767.
  - Stow Maries SE5a becomes G-BMDB, a 7/8-scale replica.
  - Greybull Aero Commander becomes N6252X.
  - FNQ C-47 gets c/n 32671.
  - Battleship Cove's second drone becomes a QH-50D "SNOOPY", rebuilt from original parts (replica).
  - Biscarrosse Albatross becomes an HU-16A.
  - Shannon DC-3 is named "Shannon Air Express".
  - Dresden "Propagandarakete 41" is added as an alias.
- **Replicas:** DeLand Jenny (2/3 scale), NASA Goddard Apollo CM (a model), Donnet-Lévêque reproduction, Narromine Wright Model A.
- **Completeness:** FNQ B-17 is a wing section and fragments; Biscarrosse Fabre Canard is a float only.
- **Status:** DeLand TV-2, Gippsland Oxford HN631 and Battleship Cove Huey 609 become under_restoration.
- **Websites:**
  - Greybull → museumofflight.us (was Wikipedia).
  - Bunge → bungeflygmuseum.se (was the airfield's site).
  - Thorpe Camp → thorpecamp.org (old domain parked).
  - NJ Militia Museum → njmilitiamuseum.gov (old page 404 after the Jan 2026 department split).
  - Brenzett cleared (no DNS).

## Apply order

1. Corrections
2. DB-internal fixes
3. Descriptions
4. Presence
5. Deletes, only if approved

## Decisions for the user

1. **Opt-in deletes:**
   - Greybull C-119L 31087 (N8505A) and 31088 (N37636): the museum says it has exactly two C-119s, both matched to other records.
   - Narromine Tiger Moth 22034: not in the complete collection list; probably seeded from a photo credit.
2. **Probable duplicates:**
   - Army Heritage Center Carlisle: 24196 AH-1F duplicates 24193, and 24195 UH-1 duplicates 24192. The museum shows one of each.
   - National Museum of Scotland Pilcher Hawk 15598 (BAPC.49) duplicates the original 15603. It probably belongs to another museum.
   - Warfield F-86 and F-100 may duplicate Glenn L. Martin records.
   - Brigada Aérea I C-47s and Wessex may duplicate Museo Aeronáutico records on the same base.
3. **Museums:**
   - McConnell 3445 is "temporarily closed, moving" since fall 2025. Set its 5 to in_storage?
   - Spirit of Coltishall 1831: domain dead. Re-point to rafcoltishallheritagecentre.co.uk (same site, link between the organisations unconfirmed)?
   - NAS JRB New Orleans: the website field is the regional homepage.
   - Ilopango 3144/3145: split record (from the import).
4. **Identity questions:**
   - Greybull KC-97: museum photo shows N1365N (Tanker 97), DB has N97HB.
   - Laarbruch Buccaneer nose: Gulf War pink "Luscious Lizzie", so ex-RAF S.2B, not S.2C XV337.
   - Sömmerda Su-22: photographed as "682", DB has 25+17.
   - Narromine Sabre A94-915: Mk 30 serial block, DB has Mk 32.
   - DeLand TV-2: may be an RT-33A. DeLand F-14 c/n "436" looks copied from the Jenny's SN-426.
   - NAS Meridian: T-2C 147522 has a T-2A BuNo; T-45C called a "static test article".
   - Hindustan "Twin Bonanza" may be the Seneca the university lists.
   - Rügen An-2 and Mi-2 wear military paint, not the civil markings their descriptions claim. The Mi-8 and Il-14 are still on secondary evidence only.

## Also in this push

`data/missing_import_dec2026/`:
- The applied import CSV is split into one file per museum, because the repo's tests require one museum per `*_aircraft.csv`.
- 10 imported rows were missing dashless search aliases (A-10 → A10 and similar). The CSVs are fixed, and `dashless_alias_fix_dec2026.json` patches the 10 live records.
- The earlier push missed this because only the app validator was run, not the test suite.

## Checks

- **Dry run against https://airplane.museum:** 33 PATCH/DELETE lines; 40 descriptions to write. Two descriptions skip until the corrections are applied (expected). The alias fix dry run shows 10 PATCH lines.
- **Presence rows:** all 225 match the live dump offline.
- **Evidence:** archived in `data/verification_evidence/b23/`.
- **Tests:** 89,880 passed.
