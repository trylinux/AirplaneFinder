# Batch 18 verification — December 2026

These are the 45 next-largest museums not yet checked, each with 10–11 aircraft. Each was checked against the museum's own pages, or its official owner or operator pages, using a fresh exhibits dump (`exhibits_dec9a`, 2026-12-09).

The rules are the same as in batches 14–17:
- Only first-party pages can justify a change.
- Secondary sources, serials read from photos and stored (cached) copies produce flags only.
- No archives or caches, no user-agent changes and no TLS bypass.
- Replicas go in `is_replica` and partial airframes in `completeness`.

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 16 |
| Flags only: stored copies, photos or type-only pages | 5 (McConnell 289, Whiteman 362, Randolph 194, Little Rock 2679, McGuire 3397) |
| Unverified: no list, site blocked or site gone | 24 |

**Changes from first-party pages:** Prairie 3612, Texas Air & Space 173, Messerschmitt 2212, Chennault 3505, August Euler 2242, Arsenyev 1371, Ashiya 4232, Hangar 25 174, East Kirkby 1924, Ju52-Halle 2167, Gliding Heritage 2024, Jackson Barracks 3507, Wing 46 591 (website only), Airworld 2089, McConnell 289 and Whiteman 362. McConnell and Whiteman contribute descriptions only.

**Unverified:**
- **Site blocked or unreachable:** Luanda 6177, Thai Police 567, Burgas 4933, ARZ-411 1409, Hanoi BTLSQSVN 6246, Natal 891, Gramado 1021 (TLS), Iran AF 2393, Komsomolsk 1378, Iowa 3744 (domain defunct) and CAF Airbase Georgia 3292 (HTTP 410 Gone).
- **No list on the official site:** Alaska 3871, Cassano Magnago 4150, Akıncı 2510, Aviation HS 3283, Ilopango 3148, Çiğli 2646, South Georgia Tech 3296, Fichtelberg 2220, Kubinka 1328, Matsushima 4215, Kasumigaura 4274, Egeskov 3071 and Dhahran 1771.
- **Fleet list, not a display list:** Bird 126 (Dr Bird's fleet list).
- **Possible duplicate museum:** Nha Trang 6256.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` (16 museums) | 28 aircraft patches, 4 statuses, 1 museum website (591) |
| `*_descriptions_dec2026.json` | 66 descriptions. Apply them after the corrections: 4 of them expect the patched model or tail, so they skip if run first. |
| `batch18_dbinternal_dec2026.json` | 6 fixes from records' own descriptions: 24803 B5N "Kate" `is_replica`, and the construction numbers of five Akıncı aircraft (19840, 19841, 19842, 19843, 19845) |
| `batch18_deletes_dec2026.json` | Opt-in: 7194 P-51D at Texas Air & Space. The museum says it was on loan 2010–2015 and then sold. |
| `batch18_missing_candidates_dec2026.csv` | Aircraft the museums list that the DB lacks (see below) |

Main changes:
- **7199**, the Texas "F8F Bearcat", is Bobby Speed's homebuilt Staggerwing-style biplane racer N1924F, "Beer Cat". Manufacturer, model, name and tail are corrected.
- **Messerschmitt 2212:**
  - `is_replica` set on M 17 16979, Me 163 BS 16985 and Me 262 16986.
  - 8 construction numbers added.
  - The Buchon origins are recorded: the G-2 16982 is a reconstruction from HA 1109-K1L c/n 54, and G-4 and G-10 are ex C.4K-75 and C.4K-141.
- **Replicas:**
  - Chennault P-40 26024, a ¾-scale model.
  - August Euler 16604–16607: Gelber Hund, Dr.I, Lilienthal glider and Spirit of St. Louis.
  - Ashiya Ki-43 28908, a memorial model.
  - Ju52-Halle DFS 230 17477, a Nachbau.
- **Statuses:**
  - Chennault DC-3 26019 → under_restoration.
  - Euler Dragon Rapide 16601 → in_storage.
  - Me 208 16608 → under_restoration.
  - Arsenyev MiG-23M 11882 → under_restoration.
- **Variants and serials:**
  - A-7B 26020.
  - T-37B 7036.
  - Proctor 15224 is Mk IV NP294.
  - Hampden 15217 is a TB.I.
  - A-26 26038 is 44-35937; ex-Chilean 846 is kept as an alias.
  - T-34B 7201 is N20783 / BG-73.
  - Construction numbers: Sedbergh MH017 and T31B 1182.

## Decisions for the user

1. **Nha Trang 6256 duplicates museum 645** (same campus, 0.4 km apart). 6256 was seeded from OpenStreetMap and has no serials. The likely pairs are:
   - 38306 and 38307 are MiG-21s 9529/9530/9531.
   - 38308 is 9533, the J-5.
   - 38309 is 9528.
   - 38310 is 9523.
   - 38312 is 9532.
   - 38313 is 9527.
   - 38315 is 9524.
   - 38316 is 9525?
   - 38314 is 9526?
   - 38311, an L-39, matches nothing in 645.

   Merge 6256 into 645 (opt-in deletes), or keep both?
2. **Texas 7194 P-51D:** the museum says it was sold in 2015. Apply the delete?
3. **Cassano Magnago 4150:** the official site https://www.agri-oasi.it/ has injected casino spam, so it has not been set as the website. Set it anyway, or leave it null?
4. **Luanda 6177:** an official page exists at https://faa.ao/fan/museu_fan but would not load. Set it as the website?
5. **Thai Police 567:** official site https://tpad.police.go.th/, which blocks fetchers and shows the active fleet only. Set it as the website?
6. **CAF Airbase Georgia 3292:** the site returns 410 Gone. Is there a new URL?
7. **Akıncı 2510:** the base has been renamed Mürted. Add an alias, or rename the museum?
8. **Iowa 3744:** the domain looks defunct. The aircraft registrations name "Iowa Military Aviation Heritage Museum". Has it been renamed?
9. **Gliding Heritage 2024:** 58 gliders are missing. Import them as a batch?
10. **Browser reads** (sites that block automated fetching): Hanoi BTLSQSVN 6246, Natal (FAB news 35306) and Dhahran 1771. Dhahran's web-fetch permission prompt timed out, so a re-run with you present may be enough for it.

## Missing candidates (in the CSV)

- **Gliding Heritage:** 49 owned and 9 hangared gliders.
- **Arsenyev:** P-15 Termit missile, An-2 (under restoration) and An-26 (in storage).
- **Messerschmitt:** Bf 109 G-12 D-FMGZ.
- **Texas:** Pterodactyl Ascender.
- **Airworld:** Blériot replica.
- **Prairie:** TH-55A "OZ Trainer". It may be partial.
- **Jackson Barracks:**
  - OH-58A 70-15426.
  - A-4C 145082, which belongs at the Kenner site.
  - STARBASE Cessna, out of scope.
- **Also excluded:**
  - Bird 126: Dr Bird's private fleet list.
  - Nha Trang 6256.
- **Not in the CSV, for your call:**
  - Little Rock: C-130A 56-0518, a Main Gate guard.
  - McGuire: the Navy F-4 at Lakehurst air park, a separate site.
  - East Kirkby: Bolingbroke 10073, a parts airframe.

## Flags (no change made)

- **Airworld 2089:** the museum calls 14227 a Harrier T.2 (DB T.4) and 14223 a "T7 Kirby Cadet" (DB Cadet TX.3 XA282). The Hawk XX309 and the Tiger Moth are not on the site.
- **Texas 173:** the DC-9 39170 is not on the site. The T-33A 7202 is offsite.
- **Chennault 3505:** the UH-1H 26025 is not in the park list. The SNB-5 26018 description should say M18R light-bomber configuration.
- **August Euler 2242:**
  - The Meise 16602 photo shows DM-2188 (DB DM-2766).
  - The Huey 2805 is a display number.
  - Some aircraft are at the Diamond foyer at Egelsbach, by appointment.
  - The Me 208 may be a fuselage segment.
- **Arsenyev 1371:**
  - The An-8 11881: the museum gives c/n "13480" and the DB description gives 1Z3480, so it is left blank.
  - The Su-24 11878 is now bort 08, which clashes with another record.
- **Hangar 25 174:**
  - The B-52G nose 7034 is not on the site.
  - The AV-8 manufacturer is credited differently.
  - The A-10 nose is a weak match.
- **East Kirkby 1924:**
  - The Canberra nose 15223 is not on the site.
  - The museum shows Wellington "wings", not the DB's tail section.
  - full_designation "B-25TB-25N" is malformed.
- **Ju52-Halle 2167:** the Sycamore 17476 is absent from the lists and the SG 38 17478 is not on the site. The Mi-8T tail is 93+03 per secondary sources.
- **Gliding Heritage 2024:** the Cadet RA847 14983 looks merged with the privately owned flying BGA 731/AWZ. XE800 14987 is not on the owned list. The Gull III 14984 is on loan from Brooklands.
- **Jackson Barracks 3507:**
  - The AT-11 26039: the museum gives "44-951", the DB 41-9525.
  - The OH-23B status is uncertain (the museum page dates from 2001).
  - full_designation is malformed on 26033 "F-4GF-4C" and 26036 "F-102YF-102A".
- **Wing 46 591:**
  - The CT/4A 9295, L-39ZA 9296 and T-41D 9297 are absent from the 2026 photos.
  - The PC-9, UH-1H and T-33 match by photo only.
- **Base parks (stored copies):**
  - McConnell: KC-135A "City of Renton" confirmed.
  - Whiteman: B-52 "Ebony 2" was the lost aircraft's call sign.
  - Randolph:
    - The T-43A is named "Spirit of San Antonio".
    - A 2015 base article mentions an AT-11 in the park; the DB has SNB-1 7336 instead.
    - The 2015 park count is 11 aircraft; the DB has 10.
  - Little Rock: the RF-101C dates are 2012, not 2018.
  - McGuire:
    - The P-38L is painted as Pudgy V.
    - The base counts only 2 helicopters, so the AH-1J 25603 may be stale.
- **Records contradicting themselves:**
  - Egeskov F-104 23429: variant G, but the description says CF-104.
  - Fa 330 23432: tail and alias conflict.
  - Thai Police C-97 9359: the description says remains.
  - Thai Police 9364 and 9367: storm-damaged.
  - Ashiya F-1 28903: a fire-training airframe.
  - Ilopango UH-1M 23790: status conflicts with the description.
  - Alaska C-47 27318: possibly a duplicate of 24868.
  - Gramado C-97 11002: dismantled.
  - Dhahran: one T-33 record stands for at least five airframes.
  - Akıncı CF-104 19841: the tail "63-873" is malformed.
- **Alias junk:**
  - Çiğli UH-1H 19968: AH-1 and Twin Huey names.
  - Kubinka 12006 and 12007: "first/second of two examples".
- **Separate El Salvador museum:** the Museo Nacional de Aviación (3144) has its own list on fas.gob.sv. Verify it there.
- **New museum record candidate:** a retired Blue Impulse T-4 moved to Michi-no-Eki Higashi-Matsushima in February 2026.

## Checks

- Dry run against https://airplane.museum:
  - 39 PATCH lines across the corrections, DB-internal and deletes files.
  - 66 descriptions to write.
  - 1 DELETE (opt-in).
  - No unexpected skips. The only skips are the 4 descriptions that wait for their corrections.
- Agent output scanned for injected spam: clean.
- Every facts URL is on the museum's domain or an allowed operator domain.
- Test suite: 89,405 passed.
