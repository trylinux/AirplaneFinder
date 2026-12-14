# Website verification, batch 11 (45 museums) — Dec 2026

There are correction and description files for 34 museums: `data/batch11/<id>_<name>_corrections_dec2026.json` and `_descriptions_dec2026.json`. Samara (1338) gets a museum patch only (website). Tokorozawa (4445) gets a one-line DB-internal fix in `4445_tokorozawa_tailfix_corrections_dec2026.json`: its tail field held "c/n 237", which is already in the c/n field. Apply the corrections first: 52 description records expect a value that a correction sets.

**Opt-in `batch11_deletes_dec2026.json`** (needs `--apply --delete`):
- **IVLN Z-37 17450 (DM-SLW):** the same airframe as 17467 (c/n 15-12, now D-ESLW). The survivor takes DM-SLW and DDR-SLW as aliases.
- **Ysterplaat Shackleton 38382 (1720):** scrapped at Ysterplaat on 13 March 2013, per the SAAF Museum friends' airframe-history e-book (rev. Oct 2026). This rests on the friends' document, not a museum page; decline if that isn't enough.
- **Ysterplaat Sabre 38384:** a duplicate of 38258 (both Sabre Mk 6 372, c/n 1481). The survivor takes 601 and 1481.
- **Ysterplaat Harvard 38387:** a duplicate of 38263 (both 7293; Harvard IIA = AT-6C).

**Policy:** as before.
- Changes come only from the museum's own pages.
- Serials read from photos, or taken from secondary sources, are flags.
- `not_on_site` applies only where the museum publishes a complete list.
- Since batch 11, agents never modify or build a CA/trust file.

The exhibits dump was refreshed on 8 Dec after the batch 8–10 deletes were applied.

**Live dry run, 8 Dec 2026:**
- 94 aircraft patches, 17 status changes, 1 museum patch, 1 DB-internal fix, 4 deletes and 2 survivor patches.
- 296 descriptions ready; 52 more wait on the corrections.
- Every guard passed. Tests: 89,398 passed.

## Changes worth knowing about
- **Michigan Flight (3600):** the museum's collection key marks storage and restoration.
  - PB4Y-2 and F-100C become under_restoration.
  - EC-121K, P2V-7 and RB-57A become in_storage.
  - SBD 06626 becomes on_display.
- **IVLN Neuenkirchen (2124):** NVA identities and c/ns throughout.
  - L-39 is 139 (was "12").
  - MiG-17 is the plain variant (no F), 402.
  - MiG-21 is a PF, not a PFM.
  - Z-37 is built by Let.
  - The An-2 is under restoration.
- **Minsk aeroclub (5203):** c/ns and current bort numbers come from the museum's per-airframe pages.
  - MiG-19S becomes MiG-19P: the museum says it replaced its earlier MiG-19S in May 2014.
  - Mi-2 becomes Mi-2U.
  - Two bort numbers were left out because they clash with other airframes of the same type.
- **Biggin Hill (2006):**
  - TE356 and X4276 become under_restoration.
  - The Bf 109 is an E-4 (built as an E-1), not an E-7.
  - The Harvard is a Noorduyn-built Harvard II.
  - ML295 is a T.9.
- **Verkehrshaus (3893):** taken from the museum's online collection.
  - The Arbalète and the Nieuport 28 are flagged not on display, so they become in_storage.
  - The Fokker F.VIIa is single-engine, so the trimotor name and aliases are removed.
  - Serials: CH-157, CH-167, CH-688, A-100, HB-FFA, HB-XDF, HB-XWG, HB-XAE.
- **ALAT Dax (2266):**
  - The Customs Écureuil is an AS 355 F1, n°5003.
  - The Hiller is a UH-12A, n°133.
  - The Bell 47 is a G-2.
- **Others:**
  - Brooklands Hawk ZA101 is a Mk 50, not a 100. Wrong aliases dropped: Goshawk, Matador, Sea Fury/Nimrod, Hurricat/Sea Hurricane/CCF.
  - Svedinos Draken is a J 35J.
  - Hangar-7 Sabre becomes N80FS (F-AYSB kept as alias).
  - ACAM Scamp is a Scamp 1 pusher ultralight, not the Aerosport biplane.
  - Real Aeroplane Yak-52 becomes G-TYAK (the tail field held c/n 899907) and in_storage.
  - Saskatchewan C-47 'Lynda Jean' becomes under_restoration.
  - CATPM Yale and Lysander become in_storage.

## Not checkable, so no files (unverified)
- **No site, or a site that names no aircraft:**
  - Honduras (3155): Facebook only.
  - Royal Thai Army Aviation (564)
  - Dundigal (1430)
  - Bolivia (1302)
  - Ecuador FAE (1270): only the Canberra FAE-509 is confirmed, and it already matches.
  - CFSATE Borden (2727)
  - MPTW Warsaw (4614)
- **Unreachable:**
  - Base Borden (2726)
  - NAS Fallon (134)
- **TLS:** Caproni (4202) uses a weak DH key. Not bypassed.
- **Closed:** Tokorozawa (4445) is closed for renovation until 1 May 2027.

## Decisions for you
- **Vintage Wings (2834):** the museum's Boneyard page says 9 aircraft were sold. None can be relinked, so they need unlinking or deleting:
  - Spitfire SL721
  - Kittyhawk
  - Swordfish
  - Hurricane
  - Sabre N386BB
  - Tiger Moth 8869
  - Beaver
  - Staggerwing
  - Waco Taperwing
- **Also gone:**
  - PT-27 FJ875 is damaged and under restoration in Quebec.
  - Biggin Hill P-51D G-CMDK went to Poland in December 2025.
  - Biggin Hill Spitfire ML295 is "previously based".
  - Hangar-7 Alpha Jet OE-FDM was withdrawn in August 2025 and is off the complete fleet list.
- **Relink candidates:**
  - SAAM Meteor 22315 (A77-851) to Fighter World 2856. The museum now shows A77-851 'Halestorm' and no longer shows A77-875.
  - SDASM Gillespie (71) Vin Fiz 2250 and Blériot 2267 to the main SDASM museum.
  - AAHF (3293) aircraft at other chapters: 24744, 24756, 24761 (St. Louis) and 24743, 24759 (Mesa).
- **Fagen (3733):** the evidence here is on the sister restoration company's site, not the museum's.
  - P-40E 26853 is for sale as a 35–65% complete project (DB on_display).
  - TBM 26873 is for sale and its registration is N85715, not N65VC.
  - TBM 26872 hasn't started restoration.
- **Duplicate leads (DB-internal):**
  - SAAF Port Elizabeth (690): Alouette 38193/38367, Sioux 38197/38369, Scout 38196/38370, Oxford 38195/38365.
  - Hagerstown (3389): UC-61C 25547 vs 25552, and Challenger 25554 vs KR-31 25555.
  - Brooklands Hunter E-412/E-421 (the museum mentions one).
  - Wings (1998) A-20 pair 16449/16452.
  - Dornier (2117): the museum says 12 originals and 2 replicas, but the DB has 22.

## Flags only
- **Not on a complete list:**
  - Minsk Li-2 31988
  - Michigan: 8 records
  - Biggin Hill: P-40K N293FR, Spitfires EF545, P7913 and BS410
  - Hagerstown: 25537, 25545, 25553
  - NZ Warbirds: Vampire 22686 and Strikemaster 22691
  - IVLN 17468
  - Drzonów Mi-2Sz 29865
  - SDASM Christen Eagle 2252
  - Vintage Wings: 21454, 21457, 21473, 21474
- **Secondary-only serials:**
  - ALAT Dax: H-21C FR94, Alouette III 001, HSS-1 143 and Cougar 2430/CZZ, all from AAMALAT. The Air Force Écureuil may be a Fennec.
  - Svedinos: Hkp 3B may be a 3C. Hkp 5B absent.
- **Status left alone:**
  - Svedinos Skyraider: the museum doesn't mark it as a restoration.
  - ALAT Norvigie is off the display list, but the museum holds 70 aircraft in reserve.
  - Stafford F-117A.
- **Models only at Verkehrshaus:** F-5E, C-3603, Bf 108 and PC-12 appear only as 1:40 scale models. Possible bad seed records.
- **DB-internal:**
  - FAE Meteor FF-122 vs FF-123/VW366.
  - Mirage FAE807 has the alias FAE806.
  - C-47 alias "HG-AUT" looks like a typo.
  - Samara Tu-154M RA-85069/90A863.
  - Honduras FAH-402/403.
  - Bolivia TAM-01 is on two records.
  - Alaska Waco C2B vs C3B.

The missing-aircraft candidates are in `batch11_missing_candidates_dec2026.csv`, with do-not-import notes where the agent gave them.
