# Website verification, batch 5 (20 museums) — Dec 2026

Files for the 15 museums that could be checked:
`<dir>/<slug>_corrections_dec2026.json` and `_descriptions_dec2026.json`.
No top-ups this round; the candidates are listed below for a separate pass.
Apply order: corrections (use `--delete`, needed only for the Cosford relink), then descriptions.

## Not checkable from here (no files; all records unchanged)
- **Israeli Air Force Museum (2437):** iaf.org.il blocks both curl and the page reader.
- **China Aviation Museum, Datangshan (4000):** the official site doesn't respond.
- **MUSAL, Rio (858):** fab.mil.br blocks both. 25 records were matched on page title only.
- **Royal Thai Air Force Museum (561):** the official site doesn't respond.
- **Brussels, Air & Space hall (3967):** the per-aircraft pages were taken down; the catalogue is a printed book.

The blocked sites could be finished through the user's own browser.

## Summary
| Museum | id | DB | Matched | Patches | Status | Desc |
|---|---|---|---|---|---|---|
| Kbely | 4032 | 124 | 93 | 5 | 5 | 73 |
| Hermeskeil | 2110 | 123 | 111 | 7 | 0 | 73 |
| MNAE Chile | 1180 | 123 | 105 | 2 | 0 | 5 |
| EAA Oshkosh | 30 | 122 | 122 | 5 | 1 | 118 |
| RAF Museum Midlands | 1806 | 122 | 98 | 1 + DG202 → London | 7 | 20 |
| Museum of Flight | 24 | 111 | 110 | 4 | 0 | 109 |
| Helicopter Museum | 272 | 109 | 108 | 0 | 3 | 97 |
| Evergreen / NORAM | 49 | 108 | 90 | 4 + website | 1 | 80 |
| Mid-America | 275 | 107 | 104 (type only) | 0 | 0 | 18 |
| Queensland | 2878 | 98 | 98 | 0 | 2 | 94 |
| Fleet Air Arm | 1807 | 97 | 30 | 1 | 3 | 9 |
| Newark | 1942 | 97 | 95 | 1 | 6 | 67 |
| Castle | 43 | 96 | 91 | 0 | 0 | 7 |
| Southern Museum of Flight | 657 | 96 | 48 | 4 | 1 | 21 |
| Flugwerft Schleissheim | 35 | 94 | 69 | 4 | 1 | 58 |

## Open items (not applied)

### Seed bug
An-2 → An-26 and Mi-2 → Mi-24 type swaps occur at both Gatow and Hermeskeil. Sweep all German NVA records.

### Likely duplicates / bad seeds
- **Gatow:** L-39 170/28+48, MiG-21U 256/23+77, Mi-8T 927/93+14.
- **Schleissheim:**
  - 68 Bf 109 G is a seed duplicate of Deutsches Museum 16694 (Bf 109 E-3 2804, Munich).
  - The Ka 6 D-9099 also appears at 2106 (16719).
  - The Foka 17794 holds the Condor IV's D-8802.
- **Kbely:** Avia S-100 '30' (27956) = Yak-17 '30' (28035); A-12 replica 27926 vs 27925.
- **Evergreen:**
  - F-100F 6348 only supplied parts to 6347.
  - Hughes 500C 6326 = 6325.
  - Second 747 6291.
  - Pairs: UH-12E 6321/6322, F-89 6356/6357, H-3 6374/6375.
- **Chile:**
  - C-47B CC-CBW 12879: the museum says it has exactly three DC-3/C-47s.
  - Mentors 147/185: the museum owns 113 and 138.
  - Hunters 744/735/724/734 are not mentioned.
  - Bell 47 H-02.
- **Southern Museum of Flight:** second F-14A, F-84F, UH-1H, OH-6A, CH-54B; two T-33As.
- **Mid-America:** three Cobras vs two listed; PT-26A vs PT-19A.
- **Museum of Flight:** SR-71A 61-7976 (56). The museum has only the cockpit of 64-17977.
- **Newark:** Canberra WH791, which was scrapped from May 2025.
- **EAA:**
  - The Christen Eagle record stands for three aircraft (N41ET/N42ET/N43ET).
  - There are two Spirit of St. Louis replicas.
- **Datangshan (own data):**
  - The Ki-55 maker should be Tachikawa.
  - SH-5 has H-5 aliases.
  - Third Trident; Li-2 pairs.
- **Israeli Air Force Museum (own data):** serial 334 is on two aircraft; c/n B01 and 4020 are each shared.

### Identity / serial conflicts left as flags
- **Kbely:** L-39 X-05 vs X-02; L-159A 6027 vs prototype 5831; L-60 '0414' is the XL-160; 8 type-only serial mismatches.
- **Hermeskeil:**
  - Variants per the museum's table: Canberra B(I).8, Venom FB 4, Hunter Mk 58, Sea Hawk Mk 4, Do 27 A1, Bo 105 CB.
  - H-21C 83+11 vs 83+21; F-84F DE 254.
  - Mi-9 and Su-22M4 carry NVA numbers vs Luftwaffe 93+95 / 25+16.
  - Ju 52 and Scout pairs.
- **Chile:**
  - Vampire J-310 vs the museum's J-306.
  - PA-28R-300 12816 is a T-35 YBT; Cessna 340 12900 is a 310Q.
  - Mirage 5BR vs M-5M Elkan.
  - DC-3 CC-CBX vs CC-CLDT; Bell 47 c/n 655 vs 637.
- **Cosford:**
  - Storch VP746 vs VP546.
  - AIM-9B vs 9L; Feuerlilie F-55 vs F.25.
  - Tornado XX946 is prototype P.02.
  - Magister: listed in Hangar 2 and also as on loan.
- **Helicopter Museum:**
  - S-55C S-887 vs S-886.
  - SM-2 3006 vs 5 (c/n 1005).
  - Super Frelon "116" is the c/n (F-BMHC/F-OCMF).
  - The WG-25 is a mock-up.
- **Evergreen:**
  - TF-9J 146417 vs 144275; F-5E 74-1566.
  - BQM-34A is an AQM-34N; MiG-17F; MiG-23ML provenance.
  - The museum's name has changed to NORAM. The website is updated; the name is left for the user.
- **Queensland:** the DC-6 is still in South Africa; the Seeker is on loan to Maryborough; two Sentinels are on external loan; the F27 is a Mk 600.
- **Fleet Air Arm:**
  - HP.115 and Ohka II are now in Cobham Hall (applied only where confidence was high).
  - Lynx XZ699 label.
- **Castle:** HC-131A 359 is probably a civil Convair 240 c/n 133 painted as USCG 5785; the F-117A, TBM-3E and UH-12A are not on the site.
- **Southern:** the F-86D is an F-86L; the MiG-15 is a Lim-2; the XV-11A has gone back to Mississippi State.
- **Schleissheim:** Bo 105 86+15 vs the Bo 105 C no. 1; K 8 B D-1220 vs D-5674; Bo 209 D-EFJL vs D-EVGF; the L-4J is a J-3C-65 D-EOMA.

### Top-up candidates
- **Kbely:** 54 aircraft (largest gap).
- **Evergreen / NORAM:** 35.
- **EAA:** 28 (B-17 Aluminum Overcast, P-38L, B-25H, Thomas-Morse S4C).
- **Museum of Flight:** 23 (CT-133, AV-8C, Pfalz D.XII, Sopwith Pup/Snipe, Wright 1902/1903 reproductions, Soyuz TMA-14, Sputnik 1).
- **Hermeskeil:** 10 (Sioux XT548, Whirlwind XD186, Horten XVc, Learjet).
- **Southern:** 8 (AH-1F, GTD-21B, Fairchild 24C-8B).
- **Chile:** 5.
- **Newark:** 3 cockpits.
- **Cosford:** 13 missiles.
- **Schleissheim:** the original 1894 Lilienthal glider.
- **Castle:** PV-2.
- **Mid-America:** 3.
