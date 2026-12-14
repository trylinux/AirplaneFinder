# Batch 27 verification: December 2026

Batch 27 covers 46 museums with a website: 45 museums with 3 aircraft each, plus Oregon Aviation (770), carried over from batch 26. Data comes from the exhibits dump of 2026-12-10 (`exhibits_dec10h`). The rules are the same as batch 26.

## Outcome

**Changes from first-party pages:**
- Manx 1881
- National Space Centre 1952
- Hans-Grade-Museum 2127
- Tempelhof 2129
- Munich airport visitor park 2222
- Airborne Museum Ste-Mère-Église 2317
- Kjeller 3049
- Oregon Aviation 770
- Gnat Display Team 1852 (website and opt-in deletes)
- Bad Wörishofen 2221 (opt-in delete)

**DB-internal fixes only:** Eden Camp 1921, Muckleburgh 1830, RNZAF Ohakea 2965.

**Unverified (blocked, unreachable, or no aircraft list):**
- El Palomar 1051
- Lima 1236
- Pando 1294
- Gosport 1814
- Zarya 1332
- Aksay 1400 (Russian geo-block)
- Cämmerswalde 2137 (TLS)
- Marxzell 2202
- REME 2087
- Franks 2219 (domain dead)
- La Coupole 2314
- Hatten 2336
- Akrotiri 2379
- MM Park 2335
- JaBoG 34 2227 (photos only)
- Rewa 1705
- PEI 2745 (http only, held)

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 10 aircraft patches, 1 status, 1 website |
| `*_descriptions_dec2026.json` | 32 descriptions. Two (Blue Streak F16, Airborne Museum C-47) skip until their patches are applied. |
| `batch27_dbinternal_dec2026.json` | 3 fixes: HM14 aliases on the Eden Camp V-1, Sea Vampire aliases on the Ohakea Vampire, replica flag on the Muckleburgh V-1 |
| `batch27_presence_dec2026.json` | 131 rows: 18 confirmed, 30 listed, 83 reported |
| `batch27_deletes_dec2026.json` | 5 opt-in deletes |
| `batch27_missing_candidates_dec2026.csv` | Missing candidates |

## Main changes

**Identity:**
- **Airborne Museum C-47:** the real serial is 42-100825. It is painted as 43-15159 "The Argonia", which stays as an alias.
- **Manx ATP:** gets c/n 2020 and is marked complete. It is painted as G-MAUD, a registration it never carried.
- **Manx Bandeirante:** c/n 110-234.
- **Blue Streak:** becomes #F16.
- **Soyuz:** becomes 7K-OK. Its authenticity is flagged.
- **Il-18 DDR-STE:** Werknummer 10 20 05 101.
- **Kjeller:** the Moth becomes a DH.60M, and the Tiger Moth gets LN-KFT as an alias.
- **Oregon "Wimpy":** the name is removed from the Story Special N1337N. Wimpy is a different aircraft.

**Replica:** the Tempelhof Fw 200 is a 2000s reconstruction.

**Status:** the Munich Super Constellation becomes under_restoration (Lufthansa Technik, 2026).

**Website:** the Gnat Display Team's website becomes gnatdisplayteam.com.

## Decisions for the user

**1. Opt-in deletes**
- Tempelhof Nord 262 16978: not among the three aircraft the airport lists.
- Bad Wörishofen Bf 109 16973: the museum says it is gone.
- Gnat Display Team XP513 14990, XS104 14991 and Jaguar XX841 14992: none of them is in the team's fleet list.

**2. Held**
- Gnat Display Team: the team's base is MOD St Athan, but the museum record says North Weald.
- Westfalengeschwader F-104G 22+59: the museum has one Starfighter, 25+86. 22+59 may be elsewhere on the base.
- Egholm Draken A-014: a secondary source places it at Karup.
- Rewa Iskra W1758 and Harvard HT-268 may be Palam airframes.
- El Palomar 707 TC-94: the record has TC-93 as an alias.
- Franks Fahrendes Militärmuseum: the domain doesn't resolve.

**3. Flags**
- Airborne Museum C-47: the variant may be C-47A, not C-47B.
- Munich: D-ALEM and HB-IRN are livery markings.
- Spitfire P9337 cockpit at Manston: unsupported.
- Ream Hills Lynx XZ173 and XZ673: last seen in 2018.
- Arboga AJSH 37 37910.
- Stammheim MiG-21U variant.
- Bremenhalle: the Fw 44 and Spacelab are not on the site.
- Aérocampus: the Mirage and Super Étendard records match only seminar-room names, so they are probably bad seeds.

**4. Rule question (open):** may agents read a site over plain http when https fails only on the certificate? This affects PEI 2745 and Nhill 2930.

## Checks

- **Dry run against https://airplane.museum:** 20 PATCH/DELETE lines. 32 descriptions; 2 skip until the patches are applied (expected).
- **Presence:** 131 rows checked offline; all match `exhibits_dec10h`.
- **Tests:** 90,006 passed.
- **Evidence:** `data/verification_evidence/b27/`.
