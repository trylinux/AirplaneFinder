# Batch 32 verification: December 2026

Batch 32 covers 45 museums with a website, all with 2 aircraft each. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11c`). The rules are the same as batch 31.

## Outcome

**Changes from first-party pages:**
- American Legion Post 201 3310
- Wright Brothers NM 3440
- Michigan Heroes Museum 3604
- NOVAPARK Graz 3887
- Berekfürdő 3917
- Fligermusee Luxembourg 3997
- Museo Motori Palermo 4207
- MHI Nagoya 4457
- JAXA Sagamihara 4463
- Koszalin 4613
- Rogowo 4623

**DB-internal fixes only:** USS Kidd 3511, Wilbur Wright Birthplace 3611.

**Unverified, retry:** Military Honor Park 3686, Halls TN 3516, SD National Guard Museum 3757, Columbus AFB 3565, Gdynia Naval Museum 4620.

**Unverified, site never names the aircraft (or stored copies only):**
- Warner Robins 3326
- Collegedale 3529
- Brunswick 3348
- NASA Stennis 3560
- Scott AFB 3621
- 172nd AW 3569
- Savannah 3307
- Alpena 3693
- Bryant AHP 3866
- 123rd AW 3555
- Test-Fuchs 3885

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 9 aircraft patches, 4 statuses, 3 websites |
| `*_descriptions_dec2026.json` | 30 descriptions; 3 wait on their tail patches (apply corrections first) |
| `batch32_dbinternal_dec2026.json` | 2 replica flags |
| `batch32_presence_dec2026.json` | 90 rows: 14 confirmed, 22 listed, 54 reported |
| `batch32_deletes_dec2026.json` | Empty |
| `batch32_missing_candidates_dec2026.csv` | Missing candidates |

## Main changes

**Replica:** Wright Brothers NM 1903 Flyer and 1902 glider; JAXA M-V and M-3SII (full-scale models). DB-internal: USS Kidd P-40, Wilbur Wright Birthplace Flyer.

**Identity:**
- Berekfürdő Mi-24D tail 403 and MiG-21MF tail 9603; both descriptions replaced (the old ones were wrong).
- Koszalin TS-11 tail 1226.
- NOVAPARK 727 variant -200.
- Palermo G.59 c/n 115.

**Status (museums closed):**
- Fligermusee Luxembourg: closed since 30 Sep 2026 for renovation, reopening 2027. Klemm and Cessna 140 → in_storage.
- Rogowo branch: "Muzeum w remoncie". MiG-21PFM and Iryda → in_storage.

**Websites:**
- Post 201 → legion201.org (old domain doesn't resolve).
- Michigan Heroes → miheroes.org (old domain redirects to a parked page).
- MHI Nagoya → MHI's current archive page.

## Decisions for the user

**1. Held**
- McAuliffe-Shepard Crusader duplicate: 25231 (YF-8C) and 25230 (F-8A) share BuNo 140448. The museum shows one jet, an XF8U-2. Merge or delete 25231.
- Michigan Heroes Sabre duplicate: 26495 (F-86) and 26496 (Sabre 6). There is one jet outside.
- Wilbur Wright Birthplace website: wilburwrightbirthplace.org is dead. wwbirthplace.com was seen only as a stored copy, so the website is not changed.
- 167th AW C-130E 25664 is an aeromedical ground trainer (wings and tail to be removed), per a stored copy.

**2. Possible bad seed records:** Duluth F-16A 26904, Evansville PT-17 26552, Luxembourg Cessna 140 29649, Rogowo and Warsaw Irydas (29900, 30282; cf. Rzeszów), Euro Space Center Ariane 5 27484.

**3. Flags**
- Duluth F-4D: at the airport entrance, not inside the base fence.
- USS Kidd P-40: the museum says E; DB has N.
- Euro Space Center: the museum says "Europa 4" (no such vehicle; the DB has Europa 2).
- Columbus T-37: DB variant A, but the description calls it the XT-37 prototype.
- 123rd AW RF-101H: description says it was converted from the F-101B; it was the F-101C.
- NCHU PL-1: "5804" is not visible; it is lettered 中興一號. The F-100A shows USAF 53-1642.
- Gdynia SM-1 carries alias SM-2, a different type (for the alias exclusions table).

## Checks

- **Dry run against https://airplane.museum:** 16 corrections PATCH lines (including 3 websites), 2 DB-internal; 3 descriptions skip until their tail patches are applied (expected).
- **Presence:** 90 rows checked offline; all match `exhibits_dec11c`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b32/`.
