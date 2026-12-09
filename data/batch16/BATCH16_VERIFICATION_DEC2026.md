# Batch 16 website verification — December 2026

This batch covers 45 museums (the next 45 by size, 12–13 aircraft each). Every change is sourced from the museum's own pages or its operator's official pages:
- Texas Military Department for 195
- National Museums NI for 1879
- af.mil for 160

All files were dry-run against the live site on 2026-12-08. There were no SKIPs or errors. Five description skips wait on their tail fixes (18608, 18611, 24807, 24808, 28155). Tests: 89,401 passed.

Replicas are marked with `is_replica` and partial airframes with `completeness`, as in batch 15.

## Files

| File | Content |
|---|---|
| 23 × `<id>_<slug>_corrections_dec2026.json` | 50 aircraft patches, 4 exhibit statuses, 2 museum website patches |
| 23 × `<id>_<slug>_descriptions_dec2026.json` | 119 descriptions |
| `4439_higashi_nihon_website_corrections_dec2026.json` | website only (https://www.ejair.ac.jp/). The college's own site, but it lists no aircraft. |
| `batch16_deletes_dec2026.json` | opt-in deletes: 18607, 21753, 38121 (see below). 21752 gets the A79-835 alias once 21753 is deleted. |
| `batch16_dbinternal_dec2026.json` | from records' own descriptions: `is_replica` on 26149, 18718, 5625; wing_type biplane on 26145, 26147, 26150; completeness on 14332–14336 (Binbrook), 28930, 28932 (Gifu), 16407, 16408 (Ulster) |
| `batch16_missing_candidates_dec2026.csv` | aircraft the museums show that are not in the DB |

**Opt-in deletes:**
- **18607 H-21C FR41 (CELAG):** CELAG's own page says it gave the aircraft to The Helicopter Museum in 2016, and that museum already lists it as 15068.
- **21753 Vampire A79-835 (Benalla):** the museum shows one composite Vampire, displayed as A79-819 (21752).
- **38121 SA 365C, no serial (FARD):** the museum shows 12 aircraft and the DB has 13. This record repeats Dauphin 3022 (5614).

## Biggest changes

- **Aeropark Budapest:**
  - c/n for all 12 airframes.
  - An-2 HA-YHF is tribute marks; it is really c/n 1G181-42, ex HA-MDK.
  - OK-EED moved from HA-YLR to HA-LRA.
  - L-410 is HA-LAF.
- **Delta:**
  - 757 is N608DL.
  - DC-3 is NC28341; the registration was in model_name.
  - Waco is NC4576.
  - L-1011 prototype is forward fuselage only; Convair 880 is cockpit only.
  - The Duster is a replica.
  - SCA aliases dropped from the 747.
- **Aerospace Bristol:**
  - Britannia is G-ALRX, forward fuselage only.
  - Beaufighter is Mk IIF, forward fuselage only.
  - F.2B is the original frame (section).
  - Boxkite, Scout and Babe are replicas.
- **CELAG:**
  - Serials corrected: Mi-1 403009, H-19D 55-957, Alouette II 1071 and 1488.
  - SA 319B variant.
- **Clin d'Ailes:**
  - Vampire Mk 6, Venom Mk 1.
  - F-5E model_name Tiger II.
- **Illinois:**
  - Four WWI replicas flagged.
  - "Stubby" T-33 is a fuselage only.
- **Smaller fixes:**
  - **Texas:** AH-1S conversion, VH-34 "Army One".
  - **Vintage Flying:** PT-27 / 42-15687 and names.
  - **Comox:** the Vampire is on display (pavilion opened 1 Apr 2026).
  - **Ulster:** the Sealand is in store; the Ferguson monoplane is a replica; new website.
  - **Kurgan:** website now points at the museum's own page.

## Decisions for you

1. **1932 Lightning Association, Binbrook:** the Association's own site lists 4 airframes in its care: XR724, XR725, XS899 and XM192 (the last on loan to Thorpe Camp). The other 12 DB records are not the Association's; they are probably other owners at Binbrook Technical Park. Options:
   - (a) Rename the record to Binbrook Technical Park collection. Recommended.
   - (b) Split it into two records.
   - (c) Leave it.

   Nothing has been built for it yet, apart from the DB-internal completeness fixes.
2. **166 Vintage Flying 7278 BT-13B:** still in Gulfport, MS, waiting to be trucked to Fort Worth.
3. **2346 CELAG** (site last updated 2019): several helicopters have left for other museums.
   - Mi-1 went to the Musée de l'Air (2009).
   - H-19D went to EALC Corbas (2015).
   - Alouette III 1412 went to EALC Lyon.
   - Alouette III 2084 went to Ailes Anciennes Bordeaux.
   - The Djinn is stored near Chambéry.

   No DB record was found at those destinations, so no relinks were made. Relink once those museums are in the DB.
4. **Possible bad seeds, not on the museum's complete list:**
   - 3894: Vampire J-1156, Alouette II V-282.
   - 2987: S 29C 29929 (gate guard), Hkp 10 wreck.
   - 4455: MH2000A JA002M, R22, Commander 112.
   - 3171: T-34B.
   - 166: T-33, Culver Cadet.
   - 3289: Acroduster.
   - 2346: Alouette II 129, 236.

## Re-run with WebFetch approved (permission prompts timed out)

- 120 Western Sky (fleet list at /warbird-fleet.html)
- 709 NAS Oceana
- 4770 Rinas

Unreachable: 1420 Ufa (list page ad.ugatu.su/study_laboratory) and 4217 Iruma (mod.go.jp 403).

## Unverified: no official list

1434, 1405, 4224, 1322, 2973, 1387, 565, 6057, 5090, 5091, 1384, 1048, 1067, 2905, 1359.

## Cross-museum duplicate leads

- 2973 NZ Helicopter Heritage: ZK-HFU (22661) and ZK-HHY (22670) are also at 2955 Ashburton (22465, 22480).
- 1322 Mil Tomilino: 12072 Mi-12 claims CCCP-21142, which is Monino's V-12 (5510).
- 2722 Cold Lake (batch 15): the separate museum airpark.

## Flags (not changed)

- **DB-internal duplicates without identifiers:**
  - 5090: An-12 ×2, Mi-8 ×2, Tu-154B ×3.
  - 5091: An-2 ×3, Mi-8 ×4.
  - 4770: J-6 ×10.
  - 1434: Mi-4 BZ531 / Z311.
  - 279: T-34A ×5 against one shown.
  - 195: L-4 ×2.
  - 278: UH-1H ×2.
  - 2715: Voodoo ×2.
- **Seed rule:** bort numbers are dropped when another airframe of the same type already uses that number (1405, 1326, 1384). Borts are reused, so real identifiers are being lost.
- **Variants:**
  - 2987 and 3023: J 32 B vs E.
  - 2987: S 26 vs J 26.
  - 279: C-47 B vs D.
  - 3518: T-38 "AT-38B" garbled.
  - 3171: Funk B-75-L vs B-85-C.
- **Stale descriptions** (fixed where a new description was written):
  - Clin d'Ailes Mirage IIIDS (passenger flights ended 2023).
  - Air Heritage C-123K (grounded since 2025).
  - Aeropark "ex-Malév" claims.
  - Pratt (batch 15).
- **Closures:**
  - Ängelholm: closed until spring 2027.
  - Aichi: closed until 29 Jan 2027.
  - Aviation Museum of Kentucky: closed until 11 Dec for the AV-8B installation.
