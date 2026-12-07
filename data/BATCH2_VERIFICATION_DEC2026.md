# Website verification, batch 2 — Dec 2026

Monino (101), Le Bourget (36), Duxford (34), NNAM Pensacola (26), US Army Aviation Museum (656).
Per museum: `<dir>/<slug>_corrections_dec2026.json`, `_descriptions_dec2026.json`, and
`_topup_dec2026_aircraft.csv` where any. Apply corrections, then import, then descriptions.

Policy: only changes the museum's own pages state (Duxford: IWM records and the resident
operator's own site). Records a museum doesn't list are left unchanged: none of these
sites publishes a full roster except Le Bourget and Fort Novosel.

## Coverage

| Museum | DB | Matched | Not listed | Patches | Status | Descriptions | Top-ups |
|---|---|---|---|---|---|---|---|
| US Army Aviation Museum | 161 | 143 | 18 | 5 | 6 | 70 | 7 |
| Musée de l'Air et de l'Espace | 190 | 161 | 29 | 39 | 1 | 123 | 1 |
| Central AF Museum, Monino | 191 | 117 | 74 | 10 | 0 | 51 | 0 |
| IWM Duxford | 180 | 83 | 97 | 5 | 1 | 17 | 3 |
| NNAM Pensacola | 168 | 78 | 90 | 2 | 1 | 61 | 2 |

## Open items (not applied)

### US Army Aviation Museum
- **Likely duplicates:**
  - YAH-56A 9757 (66-8830) vs 9824 (66-8832).
  - RAH-66 9766 (95-00001) vs 9817 (94-0327).

  The museum lists one of each.
- **Status from older museum articles:** 9888 ACH-47A "Easy Money" is at Redstone Arsenal; 9775 UH-1M "Mad Dog" is in storage.
- **Unclear status:** 9849 CH-47D is "in maintenance"; 9885 TG-4A is held off display.
- **Serials:**
  - 9856 UH-1B: the museum prints 60-3554; the DB's 60-3553 is backed by registries.
  - 9829 YOH-5A: the museum prints the YOH-6A's serial.
- **Possible further top-ups:** AH-64A "Rigor Mortis" (army.mil, Jan 2026; no serial), J-3 40-0003, YAO-3 57-6535, drones (Aquila 2404, RTV-2, RQ-11, Aquiline), H-1 Scorpion, balloon gondola.

### Le Bourget
- **Status, medium confidence:**
  - 5327 707 F-BHSL nose and 5450 Baroudeur: under restoration.
  - 5405 P2V-7: may be at Brienne-le-Château.
- **Description-only fixes, applied via the descriptions file where text exists:**
  - 5386 "Fi 103" is a post-war CT-10 target drone.
  - 5360 Mirage F1 "Cristal" is a mock-up.
  - 5402 Leduc 010 was built as the 016.
  - 5317 Antoinette: the museum doesn't say it is a type VII, and its wings and tail were rebuilt.
- **Duplicate:** Jaguar A 18938 "A04" vs 5439. The museum shows one, called "Jaguar A1" in its 2025 report.
- **Not added:** Breguet 19 GR No. 1685 "Nungesser-Coli" (status unknown), the Pescara and Renard helicopters, the electric helicopter, the Dupuy-de-Lôme gondola, the APAD drone, and the space and balloon items.

### Monino
- **Medium confidence:**
  - 5491 MiG-27 → MiG-27D.
  - 5500 Ye-152M → Ye-166.
  - 5502 CCCP-20869 vs RA-20869.
- **Likely duplicate:** 5486 MiG-23BM bort 01 vs 5491 MiG-27 bort 01. The DB has six MiG-23s; the museum names three.
- **Data errors:**
  - 5569 Tu-22M3's "bort 33" note was copied from 5568.
  - 11698 Sh-2 is marked replica in the DB; the museum presents it as genuine.
  - 11684 Yak-30 vs the museum's "Yak-32".
- **No mention on the site:** 11652–11659, the Museum of Victory loan of June 2025.
- **Possibly missing:** a base Su-7 and a second Tu-16R.

### Duxford
- **Serials:**
  - 6269 B-25J's real serial is probably 44-31171 (secondary source); the DB has the painted 43-4064.
  - 14793 Buchon: C.4K-154 is unconfirmed (ARC gives c/n 223).
- **May have left:** 6273 P-47 G-THUN and 6247 Spitfire MV293 are no longer in TFC's list.
- **Data errors:**
  - 14764 and 14774 Stearmans are both described as marked ZS-WVW.
  - 6232 P-40C's description contradicts itself.
- **G-HURI:** the DB puts it at Shuttleworth (16031); HAC lists it in its Duxford fleet. Not added; resolve which is right.
- **Hangar 1:** used for storage and aircraft moves until about 2030.

### NNAM
- **Possible duplicates:**
  - 6112/6113 F/A-18A.
  - 6048/6049 FM-2/FM-2P.
  - 6103 B-25J / 6104 PBJ-1D.
  - 6004 HH-1K / 6005 UH-1B.
- **Variant:** 6149 SH-60B vs the HH-60H the site shows. Probably the same airframe, so no top-up.
- **F4U-4 BuNo 97349 (6117):** not shown; the F4U-4 on display is a film replica.
- **Unsupported claims in the DB:**
  - 6064 F9F-2's description credits Glenn, Armstrong and Williams to this airframe.
  - The names "Sinbad", "Challenger" and "K-47" are unconfirmed.

Working data (per-record facts with URLs and confidence) is kept outside the repo.
