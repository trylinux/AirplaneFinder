# Batch 31 verification: December 2026

Batch 31 covers 45 museums with a website, all with 2 aircraft each. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11b`). The rules are the same as batch 30.

WebFetch approvals went unanswered for most of this batch. Sites that also refuse plain curl are unverified and on the retry list. Mostly these were .mil / air-force sites.

## Outcome

**Changes from first-party pages:**
- Wings of Honor 2677
- RCMP Heritage Centre 2772
- State Museum of Pennsylvania 3177

**DB-internal fixes only:** Carnarvon Space and Technology Museum 2918, 57th Fighter Group Restaurant 3298.

**Unverified, retry (blocked, unreachable or WebFetch approval unanswered):**
- IAF Technological College 2439
- Hatzerim 2432 (iaf.org.il 403)
- Merikeskus Vellamo 3099
- Karjalan Lennosto 3109 and Satakunnan Lennosto 3110 (ilmavoimat.fi 403)
- KSAO Kouvola 3126
- Sólheimasandur 3142
- Nemacolin 3215 (JS-only page)
- Grumman Memorial Park 3222
- Plattsburgh AFB Museum 3234
- Eastern Air Defense Sector 3244
- 57th Fighter Group Restaurant 3298

**Unverified, site never names the aircraft:** Jacksonville AR 2676, Rogers AR 2687, North Bay 2729, Bandiana 2938, QVMAG 2951, Boden 2990, High Chaparral 2994, Forced Landing Collection 3017, Teknikland 3018, Vännäs 3022, Tredu 3123.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 2 aircraft patches, 2 statuses, 1 website |
| `*_descriptions_dec2026.json` | 15 descriptions (11 dropped: photo-read, stored copy or secondary) |
| `batch31_dbinternal_dec2026.json` | 4 replica flags |
| `batch31_presence_dec2026.json` | 89 rows: 5 confirmed, 20 listed, 64 reported |
| `batch31_deletes_dec2026.json` | Empty |
| `batch31_missing_candidates_dec2026.csv` | 14 candidates |

## Main changes

- **Wings of Honor BT-13A 20163:** tail 42-1574 → 41-10643, aliases N4566V / N-4566V. The museum's own page gives this identity and a history different from the DB's (bought Aug 2021 from Colorado owners), and the description is replaced. Apply corrections before descriptions: the description file expects the new tail.
- **RCMP Heritage Centre D18S 21519:** variant "Expeditor Mk 3N" cleared (the Centre calls it a civil Beechcraft D18S). Website moves to rcmphc.com (old domain redirects).
- **State Museum of Pennsylvania:** Piper Cub 24178 and Knepper Crusader 24179 → in_storage. The building closed on 2–3 Aug 2026 for renovation until early 2029.
- **DB-internal replica flags:** Carnarvon Apollo CSM 21794 and LM 21795; 57th Fighter Group Restaurant P-47 24732 and P-51 24733.

## Decisions for the user

**1. Held**
- Wings of Honor BT-13B 20164: museum gives USAAF 42-90369; DB has N58577, c/n 79-1366 (FAA-derived, SNV-2).
- Kalixlinjen Hkp 6A 22991: the museum calls it "no 68" (photos code 68); DB has 06269, c/n 8091. A secondary source (stored copy) gives 06268, c/n 8085.
- Beverley Vampire A79-638 21758: Shire newsletters (2017) say it was to move to Beverley Airfield when the museum was demolished. Current pages don't mention it.
- Eastern Air Defense Sector F-4 24354 vs 24353: possible duplicate.
- Museum of Industrial Culture (from batch 30) still needs a relocation decision.

**2. Closures and site problems**
- F 7 museum Såtenäs: closed until further notice since 20 Aug 2024; the homepage carries injected casino / "undress" spam.
- State Museum of Pennsylvania closed until early 2029 (status changed).

**3. Possible bad seed records** (no first-party trace)
- Forced Landing Collection Sk 11 23091 and Sk 15A 23092 (an artefact and model museum).
- NY National Guard AH-1 24597.
- Sakky Cessna 402B 23579 (not in the 2023 fleet list).
- Vellamo Sääski II 23550 (not a Coast Guard type).
- Robins 116th ACW F-105G 24731 (not in 2021 unit photos).

**4. Flags**
- F 7 Lansen 22868: the museum says J 32B; DB has J 32D.
- Robins F-4C 24730: unit photos show marking 66-7566; DB alias 68-566.
- KLBE Stinson 23998: airport site calls it a replica; other sources describe a real V-77 "Old Blue" in 1939 airmail colours. ox5.org says 4 aircraft, the DB has 2.
- Queensland Museum: says it holds 8 complete aircraft; only 3 are named.
- Jacksonville AR F-105F 20143: description's "Zumwalt Memorial Park since 2008" conflicts with the museum calling the park a future project.
- Classic Jets P-39 21808 carries alias P-400 (a different export variant).

## Checks

- **Dry run against https://airplane.museum:** 5 corrections PATCH lines (including 1 website), 4 DB-internal. One description waits on its tail patch (expected).
- **Presence:** 89 rows checked offline; all match `exhibits_dec11b`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b31/`.
