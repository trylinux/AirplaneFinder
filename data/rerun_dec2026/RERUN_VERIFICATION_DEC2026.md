# Re-run of timed-out museums — December 2026

Fourteen museums whose web fetches had timed out waiting for approval were re-run on 2026-12-08 with the user present to approve prompts. Approval fixed four of them; the rest are blocked by the site itself.

Same rules as batches 14–17: only the museum's own pages, or its official owner/operator pages, justify a change. Secondary sources, serials read from photos, and stored (cached) copies produce flags only. No archives, caches, user-agent changes or TLS bypass.

## Results

| ID | Museum | Outcome |
|---|---|---|
| 190 | Kelly Field Annex | Port San Antonio pages read. 4 aircraft matched by serial. Alias and 2 descriptions. |
| 718 | Kelch Aviation Museum | /explore/ list read (re-checked live). 9 matched by type and year. 2 patches. 6 missing candidates. |
| 4456 | Kahaku-Hirosawa | Own site unreachable (robots/502). The NMNS (owner of 5 airframes) press releases confirm 4. 1 description. |
| 144 | NM Museum of Space History | Domain moved; website patch only. New site has no collection list. |
| 716 | Wisconsin National Guard Museum | 12 matched, but WebFetch returned **stored copies** (undated), so flags only. |
| 192 | Sheppard AFB Air Park | Heritage Display index unreachable. Base news (stored copies) only. Flags only. |
| 120 | Western Sky Warbird Museum | Own site read, but it gives types only and the list is incomplete. Serial points are secondary. Flags only. |
| 76 | California Science Center | Site-side client_error on every collection page. Unverified. |
| 706 | Hampton Air Power Park | hampton.gov refuses fetches. Unverified. |
| 874 | Brazilian naval aviation museum | Cloudflare plus site-side error. Unverified. |
| 1356 | Gatchina | vk.com blocked. Unverified, apart from one DB-internal fix. |
| 709 | NAS Oceana | robots unreachable. Unverified (final). |
| 576 | CATC | TLS failure, robots unreachable, no list exists. Unverified (final). |
| 4770 | Rinas | Site down. Unverified (final; drop from retries). |

Browser candidates, readable only through the user's own Chrome: **76** (which aircraft went into the new Air and Space Center, opened 13 Nov 2026), **706** (the relaunch news items list the post-renovation aircraft) and **874**.

## Files

- `190_kelly_field_annex_corrections_dec2026.json`: 7338 B-58A aliases "Firefly II" and "Rigley's Baby" (Port San Antonio page).
- `190_kelly_field_annex_descriptions_dec2026.json`: 7338, 7339. 7340 was held back because the new text would drop the note that it is a two-seat F-106B. 7348 was held back because the JBSA article gives no serial.
- `718_kelch_aviation_museum_corrections_dec2026.json`: 10342 year_built 1929, and 10336 year_built 1930 plus alias "Cub #1".
- `144_new_mexico_museum_of_space_history_corrections_dec2026.json`: museum website changed to https://www.nmspacemuseum.dca.nm.gov/.
- `4456_..._descriptions_dec2026.json`: 29323 Stork B (NMNS press release).
- `rerun_dbinternal_dec2026.json`: 11902 Yak-9 is_replica, because its own description calls it a reproduction.
- `rerun_missing_candidates_dec2026.csv`: the 6 Kelch aircraft not in the DB (Pietenpol Air Camper 1937, Travel Air 2000, Rose Parrakeet, Rearwin Sportster "Deluxe", Fleet Model 7, Piper J-3 1946).
- Empty files: the 4456 corrections file and the 144 and 718 descriptions files have no entries. They are kept so every museum has the usual pair.

There is no deletes file. Both delete candidates rest on stored copies or secondary sources, so they are listed as decisions below.

## Decisions for the user

1. **Kelly Field (190):** 7338 B-58A, 7339 FB-111A, 7340 F-106B and 7343 F-15A are Port San Antonio displays. Create a Port San Antonio record (public, free, daylight hours) and relink them, or keep them under Kelly Field Annex.
2. **Kelch (718), 10339:** the museum calls it a "1932 Curtiss-Wright Travel Air 12W"; the DB has a Kelch TA-12 built in 1990. Which is the identity?
3. **Wisconsin (716), 10380 F-102A 56-1273:** the museum says its only F-102 is 56-2353 (record 10381). Opt-in delete? The evidence comes from a stored copy.
4. **Western Sky (120), 6580 A-37B N87921:** looks like Supertweet Inc's private flying aircraft, not a museum exhibit (secondary sources). Delete?
5. **Western Sky (120), 6582 T-37B 60-0122:** no source puts it at the museum, and the museum lists one T-37 (6581). Delete?

## Flags (no change made)

- **190:** 7348 F-101F was probably moved in Oct 2011 to the DLIELC flag circle by Sebille Hall (JBSA, no serial given). 7347 NRF-4C variant.
- **4456:**
  - 29319: model_name "Choctaw" is the US Army name; NMNS calls it the HSS-1, so it should be Seabat or null.
  - 29322 Taka 7 is possibly the NMNS glider "Denken-go" (low confidence).
  - 29317: NMNS says the Zero was rebuilt from two airframes; the DB says "several".
- **716:**
  - 10383 F-105B is named "Xanadu" by the museum (stored copy, so no alias added).
  - 10387 is in the DB as an F-15B (77-0159), but the museum labels it an F-15C. The serial is in an F-15B block, so the DB value is kept.
  - 10384 F-4C: provenance conflicts with the DB history.
  - 10379 F-84F: the museum says it last flew with the Illinois Air National Guard, which the DB history doesn't mention.
  - 10390 AH-1S: not on the site.
  - F-16A "coming soon": not imported.
- **192:**
  - One T-38 (7370 or 7378) moved to the Main Gate Heritage Circle on 27 Nov 2019.
  - The ground training airframes 7373–7381 have unconfirmed display status, and 7381 F-15B was possibly disposed of after 2010.
  - The 7371 description's "City of Burkburnett" name belonged to the B-52 it replaced.
- **120:**
  - 6578/6579 Jet Provosts: the museum shows one. The registry has N4427Q as a T3, not a T.3A, and the XM371 alias is unsupported.
  - Registry-based corrections: 6577 L-29C and 6585 GF-5B.
  - 6589 J-2 (low confidence).
  - The T-33 and P-51 are visiting aircraft. N374XM is privately registered and known only from secondary sources.
- **144:** 6770 and 6775 Aerobee may be duplicates; 6776 Mercury capsule may not be genuine.

## Checks

- Every corrections, descriptions and DB-internal file was dry-run against https://airplane.museum. All plans are as listed, with no SKIP lines.
- Test suite: 89,401 passed.
