# Batch 39 verification: December 2026

Batch 39 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 38. Most sites are in the Gulf, the US South, Canada, Australia, New Zealand and Sweden.

## Outcome

**Confirmed from first-party pages:**
- Little Rock AFB gate 2680 (stored copy)
- VFW 9095 Little Rock 2693 (photos only)
- Kindley Park Gravette 2691
- Base31 Picton 2701
- Prince of Wales Northern Heritage Centre 2720 and 2783 (the same museum twice, see decisions)
- ANMM Seahawk 2865
- RFDS Broken Hill 2867 (low)
- RFDS Longreach 2888
- Kingsford Smith Memorial 2891
- Vickers Vimy Adelaide 2910 (stored copy)
- RAAF Edinburgh 2907 (stored copy)
- The Lily 2919
- Edwards Wines 2926
- Lake Boga 2934
- Ansett Museum 2937
- Scottsdale RSL 2949
- TAHS Launceston 2950
- Te Papa 2967
- Founders Park Nelson 2970
- Geraldine 2971
- Karlsborg Munin 2999
- Kreativum 3001
- Mannaminne 3007

**Unverified, retry (TLS failure or unreachable):**
- RAAF Pearce 2913 (airforce.gov.au HTTP/2 errors)

**Unverified, site never names the aircraft:**
- KidZania Dubai 2670
- Skydive Dubai 2671
- Jacksonville JEC 2681 (2012 stored copy)
- 189th AW 2682
- Fort Chaffee 2685
- Cross County Wynne 2688
- Holiday Island 2689
- Harvard Historical Aviation Society 2769
- Fort la Reine 2778
- Canadian Museum of History 2833
- New Brunswick Museum 2845
- Bell NHS Baddeck 2846
- Cunderdin 2915 (museum closed for maintenance)
- Geraldton 2917
- RAAF Museum Mildura 2939
- RNZN Museum 2960
- Grenna 2993

**Unverified, Facebook-only site:**
- VFW 5225 West Memphis 2686
- Legion 41 Helena 2690
- VFW 1341 Bull Shoals 2692

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 2 aircraft patches, 2 status, 1 website |
| `*_descriptions_dec2026.json` | 11 descriptions |
| `batch39_dbinternal_dec2026.json` | 2 replica flags |
| `batch39_presence_dec2026.json` | 45 rows: 3 confirmed, 11 listed, 31 reported |
| `batch39_deletes_dec2026.json` | Empty |
| `batch39_missing_candidates_dec2026.csv` | 10 candidates (see below) |

## Main changes

**Status:**
- Base31 Lancaster KB882 (exhibit 20498): under_restoration → on_display. Two first-party sources confirm it:
  - Base31 shows it in the Exhibition Hall.
  - NAFMC says the restoration finished in 2024 and the aircraft is on loan to Base31.
- Te Papa Tiger Moth ZK-AJO (exhibit 22776): on_display → in_storage. Te Papa's own pages say it hung in the museum from 1998 until March 2017, then went to the Upper Hutt storage site.

**Identity:**
- ANMM Seahawk 21694: name "Tiger 75", from the museum's installation page.
- RFDS Longreach King Air 22295: is_replica. The RFDS calls it a full-size cutaway representation of a B200.

**DB-internal (replica flags from each record's own description):**
- Silver Dart 20446
- Bristol F.2B Tourer 22032

**Website:** Kindley Park 2691 → gravettear.gov/kindley-park. The old gravettear.com page returns 404.

**Descriptions (forced replacements of wrong claims):**
- PWNHC Fox Moth 21518: a 1984 composite of three NWT wrecks, finished to represent CF-BNI.
- Base31 Lancaster 20486: drops the unsupported "returns to Trenton in 2029".

**Missing candidates:**
- RFDS Broken Hill: Fox Moth, Dragon, Drover (Powerhouse Museum loan), Beagle, King Air B200, and a second Nomad (VH-RCC painted as VH-MSF).
- Harvard Historical Aviation Society: Tiger Moth (restored, per the 2025 newsletter) and Airspeed Oxford (under restoration in Innisfail).
- RFDS Queen Air: hangs in the Stockman's Hall of Fame atrium. No DB record exists for it anywhere, and it belongs under a Stockman's Hall of Fame museum, not RFDS Longreach.
- Mildura: a Vampire received as parts, under restoration at the Dareton Men's Shed.

## Decisions for the user

1. **Duplicate museum and aircraft:**
   - PWNHC Yellowknife appears twice (2720 and 2783).
   - Each copy carries the same Fox Moth (accession 984.059.001) as a separate aircraft (21176 and 21518).
   - One museum and one aircraft record should go. 21176 is held back from description changes.
2. **Possible bad seed records:**
   - Canadian Museum of History Bell 47 20690
   - New Brunswick Museum Avenger 21017
   - Skydive Dubai An-2 20091 (only a 2018 spotter log)
3. **Ansett Fokker Universal 21598:** the museum says it is "similar to the one used" and a "1929 rebuilt Fokker". The original VH-UTO burned in 1939, so this could be a replica or rebuild. Flagged, not set.
4. **Silver Dart 20446:** a news story (stored copy) says the replica went into county storage. Its display status needs a decision.

## Flags

- **Lake Boga 22018:** the museum says PBY-5 flying boat; the DB says PBY-5A. The composite claim comes only from ADF-Serials.
- **Fort la Reine 20850:** serial 134328 or 134238? A secondary source also says CT-134A.
- **Bull Shoals Cobra 20158:** it is painted 66-15434, but the DB tail 66-15343 was shot down in 1972 (Baugher).
- **West Memphis F-4N 20159:** its alias 151463 conflicts with its BuNo 152263.
- **Jacksonville C-130E 20142:** the "City of Sparks" / 192nd AS history is not in the c-130.net unit list.
- **189th AW RF-84F 20102:** the wing's RF-101 moved to Heritage Park in 2012, so the RF-84F's location may be out of date.
- **Edwards Wines Tiger Moth 21842:** c/n 1375 matches no known airframe, and the "DHA" prefix is unconfirmed.
- **Cunderdin Tiger Moth 21812:** a secondary source calls VH-WLQ a replica. The museum itself is closed for maintenance (temporary, so the status is kept).
- **RNZN Wasp 22765:** NZ3902 or NZ3909 is still unresolved.
- **Karlsborg 2999:** the aircraft is at the parachute ranger camp, not the fortress.
- **Lusto, Mannaminne and Kreativum:** no first-party serials.

## Checks

- **Dry run against https://airplane.museum:** 7 PATCH lines, 0 SKIP. Descriptions: 11 to write, 0 skipped.
- **Descriptions withheld:**
  - 21539, 22202, 22298, 22588, 22995 and 21598 (stored copies or secondary history).
  - 21176 (duplicate).
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b39/`.
