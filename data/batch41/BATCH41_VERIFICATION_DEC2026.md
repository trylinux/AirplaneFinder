# Batch 41 verification: December 2026

Batch 41 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 40. Almost all are small US displays: VFW and American Legion posts, Guard bases, parks and retail sites.

## Outcome

**Confirmed from first-party pages:**
- History Center Tompkins County 3232
- Stewart ANGB 3242 (stored copy)
- MoMA 3269
- TWA Hotel 3281
- Dobbins ARB 3305 (stored copies)
- Falcon Field VMP 3314
- Hunter Memorial Park 3321
- Fannin County VMP 3333 (photo only)
- Winvian Farm 3342
- Greater Middletown 3356
- Battleship New Jersey 3385
- Baltimore Museum of Industry 3391
- NMAH 3394
- South Plainfield 3405 (serial on the borough page)
- NJ Vietnam Veterans Memorial 3406
- Stratton ANGB 3240 (low, stored copies)

**Unverified, retry (blocked or unreachable):**
- VFW 369 Mexico 3266 (bot challenge)
- Cobb County Youth Museum 3313
- Chickamauga 3319

**Unverified, site never names the aircraft** (mostly vfw.org / legion.org national sites, retail and municipal pages):
- Bass Pro Harrisburg 3210
- Wilson Tech 3284
- Arnot Mall 3286
- Flying Cowboy 3299
- GA ANG Brunswick 3306
- Alma 3308
- VFW 2872 Athens 3309
- Legion 77 Conyers 3311
- Walk of Heroes 3312
- Legion 127 Buford 3316
- VFW 8433 Cairo 3317 and 3318
- Legion 157 3320
- VFW 8076 3322
- Legion 123 3323
- VFW 6605 3325
- Savannah State 3327
- Legion 120 3328
- Griffin 3331
- Webb Military Museum 3338
- 6th Cavalry 3339
- Cole Land Transportation 3349
- Aviation Museum of NH 3350
- Wright Museum 3351
- Loring 3379
- NJ Militia Museum 3400

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 3 websites |
| `*_descriptions_dec2026.json` | 9 descriptions |
| `batch41_dbinternal_dec2026.json` | Empty |
| `batch41_presence_dec2026.json` | 45 rows: 3 confirmed, 7 listed, 35 reported |
| `batch41_deletes_dec2026.json` | Empty |
| `batch41_missing_candidates_dec2026.csv` | 1 candidate |

## Main changes

**Websites:**
- Alma 3308: changed to cityofalmaga.gov. The old cityofalma.com now forwards to a GoDaddy for-sale page.
- 6th Cavalry 3339: cleared. The domain now serves gambling spam.
- NJ Militia Museum 3400: changed to njmilitiamuseum.gov/lawrenceville. The old nj.gov page returns 404, and DMAVA links to the new site.

**Descriptions (forced replacement of wrong claim):** Baltimore Museum of Industry Martin 162A 25568. The museum says it is 3/8 scale, not quarter-scale, and is on loan from NASM (A19530086000).

**Missing candidates:** Aviation Museum of NH, an EMB-110 cockpit section shown indoors as a hands-on exhibit (museum posts, 2024 and 2025).

## Decisions for the user

1. **Aviation Museum of NH C-47 25228:** the site shows only a simulator aircraft and a DC-3 that visited once. This is a likely bad seed and a delete candidate.
2. **Other possible bad seed records:**
   - Walk of Heroes Huey 25018 (only temporary 2015 event helicopters)
   - Wright Museum L-4 25229
   - Webb Military Museum MiG-21 nose 25021
   - Legion 120 Waynesboro T-33 24735 (the Legion's own index has no Post 120 in Waynesboro)
3. **6th Cavalry Museum 3339:** Wikipedia says the museum closed in 2023 and its artifacts went to the Fort Oglethorpe Welcome Center. That is a secondary source, so the closure rule was not applied.
4. **Stratton ANGB C-130D 24692:**
   - The DB description's "grey/orange repaint, restored 15 July 2026" appears nowhere first-party.
   - The unit history gives C-130D years of 1975 to 1984; the DB says 1985.
   - The text needs rewriting. It was not replaced because the only evidence is stored copies.

## Flags

- **VFW 6605 T-33 25014:** probably mixed up with the city's T-33 at the Recreation Department (52-9225).
- **VFW 8433 Cairo 3317/3318:** two records for the same post, one for a trailer Huey 25016 and one for a ground display 25017. Check whether they overlap.
- **Legion 127 Buford 24737:** the DB serial is 67-19519, but the boom number points to 66-16427.
- **Dobbins B-29 24818:** the NMUSAF loan list says B-29 (Wichita-built), not B-29A.
- **Greater Middletown Huey 25247:** the museum's own pages say both UH-1H and UH1-B.
- **NJ Militia Museum Cobra 25617:** a FY68 serial suggests it was built as an AH-1G, not an AH-1S.
- **Alma Cobra 24850:** the Warbird Registry entry ends in 2017, so it may no longer be there.
- **Cole Land Transportation Huey 25227:** the memorials page is now 404; only a stored copy mentions the Huey.
- **Weak website fields (national VFW / Legion homepages):** Athens, Conyers, Buford, Cairo, Donalsonville, Hartwell, Lexington, Warner Robins, Waynesboro.

## Checks

- **Dry run against https://airplane.museum:** 3 PATCH lines, 0 SKIP. Descriptions: 9 to write, 0 skipped.
- **Descriptions withheld:** 24691, 24818, 24692 (stored copies).
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b41/`.
