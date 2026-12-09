# Duplicate museums — December 2026

This is a database-only scan; no websites were read. Batches 14–18 kept finding the same museum entered twice, most recently Nha Trang 6256 = 645. This pass looks for that pattern across the whole catalogue.

## Method

- Sources: all 6221 museums (API, 2026-12-09) and the exhibits dump `exhibits_dec9a` (31,581 links).
- Candidate pairs: every pair of museums within 1.5 km of each other (780 pairs).
- Aircraft matching between the two museums:
  - same serial, with a compatible model; or
  - same model where at most one side has a serial.
  - Pairs where the same type carries *different* serials on each side are treated as separate airframes, not duplicates (tier X: 153 pairs, e.g. Büchel 21+67 vs 26+26).
- Tiers:
  - **A, merge file:** every aircraft in the smaller record matches; the records are within 300 m; the names share a word; and the pair includes a recently seeded record (id ≥ 6000), or the names are near-identical, or a serial matches.
  - **C, review:** at least half of the smaller record's aircraft match.
  - **B, review:** the other near-matches.
  - **P:** identical coordinates for differently named older records. This is probably placeholder coordinates, not duplicates.

## Tier A: merge file (opt-in)

`duplicate_museums_merge_dec2026.json` holds 18 merges.
- In each merge, the older record (lower id) is kept.
- Each matched duplicate aircraft is deleted.
- Where the kept record lacks a tail, c/n or variant, the duplicate's value is carried over (`requires_delete`).
- Unmatched aircraft are relinked to the kept record.
- Totals: 25 deletes, 4 identity carry-overs and 1 relink.
- Dry run against the live site: all 25 deletes, 4 patches and 1 relink are planned, with no skips.

| Keep | Delete (emptied) | km | Kept name | Duplicate name | Aircraft |
|---|---|---|---|---|---|
| 4015 | 6269 | 0.0 | Kai Tak Runway Park Jetstream 41 -- Hong Kong | Kai Tak Runway Park Jetstream Display | 1 |
| 810 | 6053 | 0.0 | Musee et Monument des Martyrs de Tizi Ouzou | Musée et Monument des Martyrs -- Tizi Ouzou | 1 |
| 844 | 6079 | 0.0 | Lycee Ibn Khaldoun Aircraft Display | Lycee Ibn Khaldoun T-6 Display -- Mtorrech | 1 |
| 798 | 6100 | 0.001 | Mang'u High School | Mang'u High School Aircraft Display -- Thika | 1 |
| 795 | 6103 | 0.001 | Aero Club of East Africa | Aero Club of East Africa Jodel D.9 -- Nairobi Wilson | 1 |
| 830 | 6044 | 0.0 | Mersa Matruh Su-17 Monument | Mersa Matruh Air Base Su-17 Gate Guard | 1 |
| 812 | 6042 | 0.0 | Beni Suef Su-7 Monument | Beni Suef Air Base Su-7 Gate Guard | 1 |
| 639 | 6248 | 0.004 | Huu Tiep Lake B-52 Wreck Site | Ho Huu Tiep B-52 Wreck -- Hanoi | 1 |
| 642 | 6255 | 0.047 | Ta Con Airfield Historic Site (Khe Sanh Combat Base) | Khe Sanh Combat Base / San bay Ta Con | 3 |
| 531 | 6284 | 0.006 | ITE College Central | ITE College Central Boeing 737 Trainer -- Singapore | 1 |
| 831 | 6045 | 0.0 | Minya L-29 Monument | Minya Air Base L-29 Gate Guard | 1 |
| 1794 | 6218 | 0.001 | Monument Fouga Magister de Mvengue | Franceville Fouga Magister Display | 1 |
| 801 | 6106 | 0.0 | Stanley's Haven | Stanley's Haven Piper Navajo Playground -- Murang'a | 1 |
| 828 | 6048 | 0.0 | Luxor Military Aircraft Display | Luxor Airport Road Aircraft Monuments | 3 |
| 638 | 6247 | 0.03 | B-52 Victory Museum | Bao tang Chien thang B52 (B-52 Victory Museum) -- Hanoi | 2 |
| 650 | 6251 | 0.011 | Independence Palace | Dinh Doc Lap (Independence Palace) Aircraft Displays -- Ho Chi Minh City | 2 |
| 852 | 6203 | 0.0 | Aburi Botanical Gardens | Sikorsky H-19 Display -- Aburi | 1 |
| 813 | 6050 | 0.0 | Bilbeis Air Force Academy Display | Bilbays Air Base Preserved Trainers | 2 |

After `--apply --delete`, delete each emptied museum record. This is the same Bearer call as the Shearwater 2724 merge:

```
for m in 6269 6053 6079 6100 6103 6044 6042 6248 6255 6284 6045 6218 6106 6048 6247 6251 6203 6050; do
  curl -s -X DELETE -H "Authorization: Bearer $AIRPLANE_API_KEY" https://airplane.museum/api/v1/museums/$m; echo " $m"
done
```

The script will not delete a museum that still has aircraft, so run this only after the merge file has applied cleanly.

## Tier C: whole museums seeded twice (needs your call)

The biggest finding is the Vietnam set. Records **6245–6256** were seeded from OpenStreetMap and duplicate older Vietnam museum records almost entirely. The table also includes Great War Flying Museum (2700/2823) and Bamako (856/6209). They match by type only, with no serials on the seeded side, and several types repeat, so the aircraft pairings need judgement. These are not in the merge file.

| Older | Seeded | km | Older name | Seeded name | Older / seeded aircraft | Type matches |
|---|---|---|---|---|---|---|
| 636 | 6245 | 0.025 | Vietnam People's Air Force Museum | Bao tang Phong khong - Khong quan (Vietnam People's Air Force Museum) -- Hanoi | 28 / 16 | 15 |
| 2700 | 2823 | 0.311 | Great War Flying Museum | Great War Flying Museum, Caledon | 8 / 6 | 4 |
| 647 | 6249 | 0.012 | War Remnants Museum | Bao tang Chung tich Chien tranh (War Remnants Museum) -- Ho Chi Minh City | 6 / 5 | 4 |
| 643 | 6253 | 0.009 | Military Zone 5 Museum | Bao tang Quan khu 5 (Military Zone 5 Museum) -- Da Nang | 7 / 5 | 3 |
| 637 | 6246 | 0.004 | Vietnam Military History Museum | Bao tang Lich su Quan su Viet Nam (Vietnam Military History Museum) -- Hanoi | 10 / 10 | 6 |
| 645 | 6256 | 0.383 | Air Force Officers' School Museum | Truong Si quan Khong quan Aircraft Park -- Nha Trang | 11 / 11 | 7 |
| 856 | 6209 | 0.006 | Base Aerienne 101 de Senou | Bamako Air Base MiG Monuments | 2 / 2 | 1 |

Weaker leads (over 1 km apart) are in the CSV: 811/6036 Cairo, 649/6251, 696/6141 Stellenbosch. Also in this group: 6251 Independence Palace display = 650 Independence Palace (2 of 2 types), held back only because the names share no words, and 6248 Huu Tiep B-52 wreck = 639, which is in tier A.

Recommendation: merge each seeded Vietnam record into its older counterpart. I can build the merges with type-based pairings, but you should check the repeated-type pairings, for example several MiG-21s per museum.

## Other review lists

`duplicate_museums_review_dec2026.csv` lists every A, B, C and P pair with suggested aircraft pairings.

- **Held back from A:**
  - 2720/2783, Prince of Wales Northern Heritage Centre twice. The duplicate's DH.83 CF-BNI is also recorded at Canadian Bushplane Heritage Centre (2697), so which museum actually has CF-BNI must be settled first.
  - 517/6282, 516/6280, 514/6276 and 851/6214, where the names share no words.
- **P, identical coordinates and probably placeholders:** 894/895 Recife, 1234/1235 Madrid, 1259/1260 Maracay, 1218/1219 Apiay, and 4602/5246, a Polish and a Belarusian PWS-26 monument with identical coordinates. One of these two records has wrong coordinates.
- **'(2)' monument pairs:** about 20 Russian single-aircraft monuments named "X Monument -- Town" and "X Monument -- Town (2)", 0.4–1.3 km apart. They were deliberately seeded as separate monuments and are not treated as duplicates.

## Same serial in two museums (any distance)

These are real airframe conflicts. One museum record is probably wrong, or the aircraft moved:

- CF-BNI DH.83: Canadian Bushplane Heritage Centre 2697 (20620) vs Prince of Wales 2783 (21518)
- MiG-21 4401: Zruč 4035, a Polish roundabout 4041 and Kraków 4611
- MiG-21 9308: Ankara 2516 vs Warsaw Okęcie 4564
- MiG-21 1217: Hermeskeil 2110 vs Kraków 4611
- CL-13 Sabre 1606: BAF Zahurul Haque 5074 vs IAF Museum Palam 1579
- CL-13 Sabre JB+110: Uetersen 2197 vs Rotenburg 2120
- CL-13 Sabre FAH 3006: Museo del Aire de Honduras 3155 vs 1180
- Dr.I 425/17: Deutsches Museum 2106 vs Brussels 3967
- MB-339 MM54439: Intrepid 25 vs Loreto monument 4119
- A-26 ZS-CVD: private collection 6140 vs SAAF Museum 691
- An-2 RA-33353: Perm 5249 vs UMMC 1415
- SE 3130 L-51003: Tunis 841 vs Sousse 6078
- TS-11 W1760: Jalahalli 1456 vs Muzeum 303 4629. A TS-11 in India is implausible, so the Jalahalli record looks wrong.

Short bort numbers that repeat by design (01 red, 07 red, 25 red, 37 white) are excluded.
