# Batch 33 verification: December 2026

Batch 33 covers 45 museums with a website: 8 with 2 aircraft and 37 with 1. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11d`). The rules are the same as batch 32.

## Outcome

**Confirmed from first-party pages (high or medium):**
- PNW Naval Air Museum 114
- Science Museum of Virginia 48
- Reagan Library 54
- USS Iowa 75
- Museo del Niño Carolina 106
- Boeing Future of Flight 117
- Lewis Army Museum 118
- American Military Museum 95
- Carl Miller Park 129
- Tucumcari 148
- Gateway Freedom Monument 153
- C.R. Smith Museum 179
- CAF Devil Dog 186
- Karlovac Turanj 4736 (one of two)
- Lennusadam 4963 (one of two)

**Confirmed from stored copies or photos only (no description written):**
- Beale AFB 45
- Howard W. Cannon 138
- Dyess 188
- Fort Bliss 197
- Concho Valley 203
- American Legion Post 533 208

**Unverified, retry (site unreachable):** Farmington NG Armory 161, San Angelo Central HS 206.

**Unverified, site never names the aircraft (or stored copies only):**
- Jamaica 104
- Lakeview Park 130
- Malad 131
- Indian Springs 141
- Clovis 151
- Portales 152
- Hobbs 154
- Santa Fe 155
- Gallup 156
- Mounted Warrior 196
- Ellington 199
- NAS Corpus Christi 200
- NAS Kingsville 201
- Rusty Allen 205
- Lubbock SSLC 207
- VFW 3377 209
- Chalkida 4774
- Rethymnon 4775
- Aerostar 4922
- NMI Collins Barracks 4984
- KAI Kyiv 5086
- HCMC Museum 6252

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 1 aircraft patch, 4 websites |
| `*_descriptions_dec2026.json` | 11 descriptions |
| `batch33_dbinternal_dec2026.json` | 1 replica flag |
| `batch33_presence_dec2026.json` | 53 rows: 4 confirmed, 12 listed, 37 reported |
| `batch33_deletes_dec2026.json` | Empty |
| `batch33_missing_candidates_dec2026.csv` | Missing candidates |

## Main changes

**Identity:** American Military Museum Huey 3216 variant M. The museum's vehicle page and tour book both call it a UH-1M gunship.

**DB-internal:** KAI Kyiv Anatra DS 32691 gets is_replica, based on its own description.

**Websites:**
- Rethymnon 4775 → the Hellenic War Museum's current branch page (old URL 404).
- Carl Miller Park 129 → the City of Mountain Home's facility page (old URL 404).
- Hobbs 154 → hobbsnm.gov (hobbsnm.org redirects there).
- Lubbock SSLC 207 → the current Texas HHS page (old URL 404).

**Missing candidates:**
- Reagan Library: F-117, F-14 and VH-3A.
- Lewis Army Museum: Honest John, Nike Ajax and Nike Hercules.
- Beale: U-2 and T-38 (named in 2012; current display unconfirmed).
- American Military Museum: AQM-37A drone.
- C.R. Smith Museum: MD-80 cockpit section.

## Decisions for the user

**1. Held**
- Karlovac Turanj: the second MiG-21, 31255 ("demolished"), rests only on an OpenStreetMap note. The museum shows one MiG-21. Duplicate or unlisted wreck?
- Howard W. Cannon 138: harryreidairport.com/Museum is 404. The page exists only on the stage1 host (stored copy), so the website is not changed.

**2. Possible bad seed records:**
- NMI Collins Barracks Vampire T.55 32095 and Magister 32096. The museum never mentions aircraft, and Magister #34 was at the Air Corps Museum.
- Lennusadam Lake LA-4 32084.
- KAI Kyiv An-26 32690 (possible duplicate of the State Aviation Museum's An-26).

**3. Flags**
- Karlovac MiG-21 31254: the photo shows Croatian markings, but the DB description leans JNA.
- Gallup T-38 6721: the c/n field holds "N5195". The description says GT-38A; the variant says T-38A.
- Ellington F-102A 7315: alias TF-102A conflicts with the variant. The Bush link is uncited.
- NAS Corpus Christi A-4 7364: the variant is null; BuNo 158087 is in the TA-4J/A-4M range.
- Gateway Freedom Monument 6722: a secondary source says QF-4E. The 434th TFS / 4th TFW history is unverified.
- Bastrop F-4D 7459: DB says "Gunsmoke" camouflage, but the photo shows a SEA scheme. 66-8768 is read from the photo.
- Indian Springs F-84F 6666: a secondary source gives 51-1776 (serial blank in the DB).
- C.R. Smith DC-3 6917: N17334 appears only in search titles.
- CAF B-25J 6926: N9643C alias unconfirmed.
- PNW Naval Air Museum PBY 5706: the aliases N84857 and "Radar Rachel" are unconfirmed.
- Rethymnon U-17A 31296: aliases carry two serials, ES293 and ES309.
- Dyess booklet (2017): gives 56-3639 for both the KC-135A and the KC-97L. Check this in the Linear Air Park batch.

## Checks

- **Dry run against https://airplane.museum:** 6 PATCH lines (4 websites, 1 variant, 1 replica), 0 SKIP. Descriptions: 11 to write, 0 skipped.
- **Presence:** 53 rows checked offline; all match `exhibits_dec11d`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b33/`.
