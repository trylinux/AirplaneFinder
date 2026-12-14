# Vietnam (and Great War Flying Museum) duplicate merges — December 2026

This is tier C from `DUPLICATE_MUSEUMS_DEC2026.md`. The Vietnam records were seeded from OpenStreetMap and copy older museum records almost entirely, but without serials. Great War Flying Museum 2823 is an older second copy of 2700.

`vietnam_duplicate_merges_dec2026.json`:
- 49 deletes.
- 1 identity carry-over: B-52 variant G from 37633 to 9582.
- 8 `is_replica` fixes on Great War Flying Museum 2700. Their own descriptions say every aircraft there is a modern flying replica.
- 4 moves, for seeded aircraft the older record lacks.

Dry run against the live site: 49 deletes, 9 patches and 4 moves are planned, with no skips.

**Rows marked `Inferred` or `Review` are the ones to check before applying.** Where the counts match exactly but the types don't, I paired them on the count.

| Seeded museum | Record | Seeded type | Action | Kept record | Kept type | Note |
|---|---|---|---|---|---|---|
| 6245 | 37648 | A-1 H | DELETE | 9601 | A-1 H 132 |  |
| 6245 | 37646 | A-37  | DELETE | 9603 | A-37 B |  |
| 6245 | 37650 | F-4  | DELETE | 9605 | F-4  |  |
| 6245 | 37649 | F-5  | DELETE | 9599 | F-5 A |  |
| 6245 | 37651 | Firebee  | DELETE | 9606 | Firebee  |  |
| 6245 | 37640 | J-6  | DELETE | 9597 | J-6  6058 |  |
| 6245 | 37643 | Ka-25 Bsh | DELETE | 9595 | Ka-25 BSh 7511 |  |
| 6245 | 37642 | Mi-24 A | DELETE | 9594 | Mi-24 A 7430 |  |
| 6245 | 37641 | Mi-6  | DELETE | 9592 | Mi-6 A 7609 |  |
| 6245 | 37636 | MiG-17 F | DELETE | 9598 | MiG-17 F |  |
| 6245 | 37637 | MiG-21 MF | DELETE | 9588 | MiG-21 MF |  |
| 6245 | 37638 | MiG-21 PFM | DELETE | 9587 | MiG-21 PFM 5020 |  |
| 6245 | 37647 | O-1  | DELETE | 9604 | O-1  |  |
| 6245 | 37644 | TL-1  | DELETE | 9607 | TL-1  01 |  |
| 6245 | 37645 | UH-1 H | DELETE | 9600 | UH-1 H 027 |  |
| 6245 | 37639 | J-5  | MOVE to | 636 |   | Review: 636's MiG-17F (9598) notes its number is also attributed to a J-5, so this may be the same airframe. |
| 6246 | 37631 | A-37 B | DELETE | 9577 | A-37 B |  |
| 6246 | 37633 | B-52 G | DELETE | 9582 | B-52  |  |
| 6246 | 37629 | C-130  | DELETE | 9580 | C-130 A |  |
| 6246 | 37626 | MiG-17  | DELETE | 9575 | MiG-17  2047 |  |
| 6246 | 37628 | Su-22  | DELETE | 9576 | Su-22 M |  |
| 6246 | 37630 | A-1  | MOVE to | 637 |   | Skyraider, not yet in 637. |
| 6246 | 37627 | MiG-21  | MOVE to | 637 |   | Outdoor MiG-21, distinct from the two indoor national treasures (4324, 5121). |
| 6246 | 37632 | UH-1 H | MOVE to | 637 |   | Captured UH-1H, not yet in 637. |
| 6246 | 37634 | Transport aircraft  | DELETE (placeholder/inferred) |  |   | Unidentified 'transport aircraft' placeholder; 637 already holds its An-26 and C-130. |
| 6246 | 37635 | Transport aircraft  | DELETE (placeholder/inferred) |  |   | Second unidentified 'transport aircraft' placeholder; 637 already holds its An-26 and C-130. |
| 6256 | 38312 | CJ-6  | DELETE | 9532 | CJ-6 A |  |
| 6256 | 38310 | L-29  | DELETE | 9523 | L-29  744 |  |
| 6256 | 38309 | MiG-15  | DELETE | 9528 | MiG-15 UTI 263 |  |
| 6256 | 38308 | MiG-17  | DELETE | 9533 | J-5  2614 | OSM "MiG-17" = the J-5 (Chinese MiG-17). |
| 6256 | 38306 | MiG-21  | DELETE | 9529 | MiG-21 F-13 4420 |  |
| 6256 | 38307 | MiG-21  | DELETE | 9530 | MiG-21 U 4123 |  |
| 6256 | 38313 | U-17  | DELETE | 9527 | U-17 A 767 |  |
| 6256 | 38315 | UH-1  | DELETE | 9524 | UH-1 H 344 |  |
| 6256 | 38314 | U-206  | DELETE | 9526 | T-41 D 772 | Inferred: OSM "U-206" taken as the T-41D (both high-wing Cessnas; 11 nodes vs 11 airframes). |
| 6256 | 38316 | Jet aircraft  | DELETE | 9525 | A-37 B 70-1280 | Inferred: unnamed OSM "jet" taken as the A-37 (count match). |
| 6256 | 38311 | L-39  | DELETE | 9531 | MiG-21 U-400 4124 | Inferred: OSM "L-39" has no L-39 in 645; taken as the remaining MiG-21 (count match). Review. |
| 6249 | 37612 | A-1  | DELETE | 9618 | A-1 H 139674 |  |
| 6249 | 37613 | A-37  | DELETE | 9617 | A-37 B 70-1285 |  |
| 6249 | 37611 | F-5 A | DELETE | 9616 | F-5 A |  |
| 6249 | 37610 | UH-1 H | DELETE | 9620 | UH-1 H 69-15753 |  |
| 6249 | 37614 | Military aircraft  | DELETE (placeholder/inferred) |  |   | Unidentified 'military aircraft' placeholder; 647 holds 6 identified airframes vs 5 OSM nodes. |
| 6253 | 37654 | MiG-21  | DELETE | 9623 | MiG-21 MF 5114 |  |
| 6253 | 37655 | MiG-21  | DELETE | 9624 | MiG-21 MF 5127 |  |
| 6253 | 37652 | UH-1  | DELETE | 9625 | UH-1 H 69-15130 |  |
| 6253 | 37653 | UH-1  | DELETE (placeholder/inferred) |  |   | Second UH-1 was an 'inferred split' of a plural guidebook mention; 643 records one UH-1H. |
| 6253 | 37656 | Military aircraft  | DELETE (placeholder/inferred) |  |   | Unidentified 'military aircraft' placeholder. |
| 2823 | 20867 | 1 1/2 Strutter  | DELETE | 20865 | 1 1/2 Strutter  C-FSOP |  |
| 2823 | 20872 | 28  | DELETE | 20862 | 28 C.1 C-FEWL |  |
| 2823 | 20868 | Dr.I  | DELETE | 20859 | Dr.I  C-GFJK |  |
| 2823 | 20869 | Dr.I  | DELETE | 20860 | Dr.I  C-GDRI |  |
| 2823 | 20870 | S.E.5 a | DELETE | 20863 | S.E.5a  C-GRJC |  |
| 2823 | 20871 | S.E.5 a | DELETE | 20864 | S.E.5a  C-FQGM |  |

Museums emptied by the merge, which you then delete:

| Seeded | Kept |
|---|---|
| 6245 | 636 Vietnam People's Air Force Museum |
| 6246 | 637 Vietnam Military History Museum |
| 6256 | 645 Air Force Officers' School Museum (Nha Trang) |
| 6249 | 647 War Remnants Museum |
| 6253 | 643 Military Zone 5 Museum |
| 2823 | 2700 Great War Flying Museum |

```
python3 scripts/apply_corrections.py --data data/cleanup_dec2026/vietnam_duplicate_merges_dec2026.json --apply --delete
for m in 6245 6246 6256 6249 6253 2823; do curl -s -X DELETE -H "Authorization: Bearer $AIRPLANE_API_KEY" https://airplane.museum/api/v1/museums/$m; echo " $m"; done
```

Not merged: Bamako 856/6209. The seeded record has MiG-15UTI TZ-337 and MiG-21UM TZ-376, while 856 has an unidentified MiG-17 and MiG-21. These could be the same two aircraft misidentified, but the evidence is too thin to merge.
