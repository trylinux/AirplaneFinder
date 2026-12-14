# Batch 17 website verification — December 2026

This batch covers 45 museums (11–12 aircraft each). Every change is sourced from the museum's own pages or from an official operator page: af.mil for 191 and 237, raf.mod.uk for 1925. One exception is 2862, where the source is an AMNN page the museum itself links to.

All files were dry-run against the live site on 2026-12-08, with no SKIPs or errors. Three description skips are expected because they wait on tail and model fixes: 15349, 21849 and 27770. Tests: 89,401 passed.

The spam scan flagged two false positives: the town of Casino, NSW, and "spe*cialis*ed".

## Files

| File | Content |
|---|---|
| 25 × `<id>_<slug>_corrections_dec2026.json` | 46 aircraft patches, 10 exhibit statuses, 2 museum website patches |
| 25 × `<id>_<slug>_descriptions_dec2026.json` | 122 descriptions |
| `batch17_deletes_dec2026.json` | Opt-in: 28778 and 18907 (see below) |
| `batch17_dbinternal_dec2026.json` | From records' own descriptions: `is_replica` on 12951 and 25942; completeness on 28770, 18455, 18462, 18463, 18908, 18912, 17231, 11153 |
| `batch17_missing_candidates_dec2026.csv` | Aircraft the museums show that are not in the DB |

**Opt-in deletes:**
- **28778, F-15J nose with no serial (Daikeien).** It is the same nose as 28770 (52-8846), from the 1995 accidental shoot-down.
- **18907, Mauboussin 129 F-BBSK (Le Grenier).** Le Grenier closed in 2019. Morbihan Aéro Musée shows the aircraft and already lists it as 19106 (batch 15). Morbihan also holds Le Grenier's Caudron F-CAHF, and Espace Air Passion holds its Jodel D.92 F-PAXU.

## Biggest changes

- **2821 Canadian Harvard Aircraft Association:**
  - Website harvards.com added.
  - 3191 and 20304 set to under_restoration.
  - Registration aliases added.
- **3388 College Park:**
  - Wright B, Curtiss D and Blériot XI marked as reproductions.
  - c/n for the J-2 and BL-65.
  - Half-cutaway Ercoupe.
- **175 Pioneer Flight:** five replicas flagged.
- **1872 Montrose:**
  - Phantom, Anson and Hawk Major set to under_restoration.
  - Phantom is cockpit only, c/n 2592.
  - B.E.2a, Camel (now B7320) and Spitfire marked as replicas.
- **4002 Beijing CAAC:**
  - Citation is a 650 Citation VI, not a V.
  - A310-200 is under_restoration (classroom conversion).
  - BAe 146-100.
  - Trident ex B-294.
- **3504 National WWII Museum:**
  - B-24 is a B-24D forward fuselage.
  - TBM removed for restoration.
- **4009 Nanjing Minggugong:**
  - Type 701 built by Harbin State Factory 122 (not NUAA).
  - AS350B3 is a Eurocopter.
- **2862 Evans Head:**
  - F-111C, not G.
  - Anson MG422.
- **Smaller changes:**
  - **393 Tri-State:** Fw 190 is a Flug Werk reproduction; HU-16C built 1951.
  - **2986 F11:** S 32C on display; Draken cockpit.
  - **4474 KAI:** website kaimuseum.co.kr (the old domain is parked); Buhwalho mock-up.
  - **2211 Gerhard Neumann:** Lampyridae is a wind-tunnel model; MiG-21 ex-Hungary.
  - **1925 BBMF:** current markings.
  - **237 Charles B. Hall:** names.

## Decisions for you

1. **2332 Le Grenier de l'Aviation closed in 2019.** Aéroscope-Atlantique holds the collection for a planned museum at Nantes-Atlantique. Mark the museum closed. No aircraft statuses were changed because their current location is unknown.
2. **393 Tri-State 8526 P-51D:** the museum gives 44-84410 (ex A68-706, N83KD). The DB tail is 44-73260 (c/n 122-39719). Both numbers are already on the record.
3. **4474 KAI 30531 "KF-5E Jegongho":** the museum shows an F-5A, tail 10552.
4. **1925 BBMF Lancaster PA474:** in major maintenance at Duxford until the 2027 season. Also, the visitor-centre website on record returns 404.
5. **190 Kelly Field 7338 B-58A and 7339 FB-111A:** these are at Port San Antonio and may need their own record. Also, 7348 F-101F may have moved to a pedestal at Sebille Hall.
6. **4216 Hyakuri access:** walk-in, Japanese nationals with ID, Mon/Wed/Fri afternoons. The DB says "appointment".
7. **2215 Leipheim address:** the museum gives Messerschmittstraße 262. The DB has Albert-Einstein-Straße. Not changed in this batch.

## Re-run with WebFetch approved (permission timeouts)

- 718 Kelch
- 190 Kelly Field
- 874 Museu da Aviação Naval

Plus 120, 709 and 4770 from batch 16.

Not fixable by approval: 1325 MAI, which fails TLS on a Russian CA.

## Unverified: no official list, or site blocked

- 1187, 645, 1406, 4407, 593, 2279, 2277 (defense.gouv.fr JS challenge)
- 1069, 541, 594, 3486, 193
- 4216, 228 (moved to 3301 NE Grand Blvd, Jun 2026)
- 2702, 94, 4343, 2215

## Flags (not changed)

- **Possible duplicates and bad seeds:**
  - 4618: TS-11 1806 vs 1807.
  - 94: BT-13 41-22077 vs N75789 (11 records against the museum's count of 10).
  - 1065: AC 680 vs AC-500; MS-760 ×2; Mirage gate guard.
  - 2821: Harvard N630X and Tiger Moth C-GCOE.
  - 1872: Tiger Cub G-MMLM.
  - 4065: L-29, likely conflated with the club's flying OM-FLP.
  - 4002: Y-11, Y-5 and Li-2, two of each on site.
  - 3504: P-51D alias 44-63615 belongs to Seymour Johnson 25892.
- **Variant format:**
  - 191: TB-25N and RF-4C.
  - 2987/2986: J 32B vs E.
  - 4229: S-62A.
  - 2279: Alouette III tail "444" (alias 1244).
- **Year built on replicas:** 7174 1909 and 8530 1944 are the dates of the originals.
