# Batch 42 verification: December 2026

Batch 42 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 41. The museums are mostly in the US (Guard bases, posts, state museums, Alaska and the Mountain West), plus Switzerland, the Netherlands and China.

During this batch, WebFetch approval requests went unanswered, so agents that needed WebFetch stopped and went on the retry list.

## Outcome

**Confirmed from first-party pages:**
- UMD Aerospace 3417
- Delaware ANGB 3429 (stored copy)
- Battleship North Carolina 3442
- SC State Museum 3447
- SC Historic Aviation Foundation 3450
- Aviator Hangar 3481
- Wedell-Williams 3512
- INFINITY 3524
- Lake County Waukegan 3655
- Minnesota History Center 3741
- Minuteman NHS 3759
- Minuteman Delta-09 3837
- Lions Park Great Falls 3845
- Wyoming National Guard Museum 3854
- JBER Government Hill 3863 (stored copy)
- Fairbanks International 3870
- Mirage-Verein Buochs 3896
- Runway 34 3897
- NMM Soest 3940
- Rijksmuseum 3953
- Dandong 4007

**Unverified, retry (blocked, unreachable or WebFetch approval unanswered):**
- Bethany Beach 3431
- Wings of Liberty 3548
- Camp Ripley 3737
- 133rd ACS Fort Dodge 3749
- Bert Mooney 3846
- Legion 64 Dutton 3847
- Valley County 3848
- Riverton 3859
- Breitling Orbiter 3898
- China Space Museum 4005

**Unverified, site never names the aircraft:**
- 130th AW 3423
- NC Military History 3443
- SC Military Museum 3448
- Southern Heritage Air 3509
- Gerald Ford Museum 3605
- 133rd AW 3732
- RMMMH 3850
- Rock Springs 3856
- VFW 9439 3857
- Camp Guernsey 3858
- JBER Boniface 3864
- JBER Richardson 3865
- Pike's Lodge 3869
- Kenai 3872

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 6 aircraft patches, 1 website |
| `*_descriptions_dec2026.json` | 14 descriptions |
| `batch42_dbinternal_dec2026.json` | 3 replica flags |
| `batch42_presence_dec2026.json` | 45 rows: 8 confirmed, 8 listed, 29 reported |
| `batch42_deletes_dec2026.json` | Empty |
| `batch42_missing_candidates_dec2026.csv` | 16 candidates (see below) |

## Main changes

**Identity:**
- SC Historic Aviation B-25C 25849: tail 41-13285, from the foundation's own B-25C page. The DB had said the serial was unpublished, so the description is replaced too.
- Minnesota History Center JN-4 26908: is_replica. The museum calls it a life-size replica. Its description is replaced.
- Fairbanks JN-4 27314: variant D. An Alaska DOT&PF release identifies it as Eielson's own 1923 JN-4D, on loan from the UA Museum of the North. Its description is replaced too.
- Minuteman II 27100: aliases Minuteman III / MinutemanIII removed. NPS says Minuteman II (LGM-30F).
- Buochs Mirage IIIRS 30872: c/n 1034, from the association's page.
- NMM F-104G D-8245 29653: c/n 10895, from the NMM catalogue.

**DB-internal (replica flags from each record's own description):**
- Wedell-Williams Model 44 26050
- Pratt Sport Spitfire 26045
- JBER F-15A mockup 27294

**Website:** SC Military Museum 3448 → scmilitarymuseum.com, the museum's own site.

**Descriptions (forced replacement of wrong or out-of-date text):** Dandong MiG-15bis 27787. The old text said the museum host blocks retrieval, which is no longer true.

**Missing candidates:**
- Southern Heritage Air: P-51D "Charlotte's Chariot II", SNJ-5/AT-6, L-5, Yak-9U-M (a 2000 replica), and a Waco ride biplane. The /planes page is a stored copy, so verify before import.
- Wedell-Williams: replica racer "Gilmore #121".
- INFINITY: Apollo 4 command module, and an Apollo LM mock-up (replica).
- Minnesota History Center: C-47 fuselage section.
- Buochs: Mirage IIIS J-2313.
- Runway 34: Il-14 (the restaurant centrepiece) and Mi-8 "Heligrill". The Mi-8's location is temporary.
- Dandong: Y-5, Tu-2, JJ-6 and J-6.

## Decisions for the user

1. **Minuteman NHS 3759 and Minuteman Delta-09 3837:** both records describe the same Delta-09 missile (27100 and 27193). One museum and aircraft pair is a duplicate.
2. **Gerald Ford Museum UH-1H 26497:** possible bad seed.
3. **Wedell-Williams 26050:** the DB description's 2014 unveiling matches a Model 22 replica, not the #44. The record may conflate the two.
4. **RMMMH 3850:** the DB website belongs to the Historical Museum at Fort Missoula, a different museum. The RMMMH's own site, fortmissoula.org, serves only plain http.

## Flags

- **Battleship NC Kingfisher 25796:** the museum says it is on the fantail and the catapults were removed, so the DB's "on the catapult" is wrong. It was not replaced, because the new text relied on secondary crash history.
- **Lake County F-111A 26727:** the site gives "Serial #: 2/563". The Warbird Registry supports the DB's 63-9767.
- **Lions Park 27215:** the city page says F-106. The 120th AW and the DB say F-102A.
- **Runway 34 Mirage 30887:**
  - The venue says Mirage III S.
  - The serial J-2314 was read from a photo.
  - The alias "Shahak" is wrong.
- **JBER Government Hill F-4C 27293:**
  - It was moved inside the gate for overhaul in 2021; its return to display is not confirmed.
  - The "gate-guard pair" claim is unsupported.
- **JBER Richardson H-21 27295:** serial 52-8696 or 53-4369.
- **Camp Guernsey F-86L 27254:** the NMUSAF loan is to WY ANG Cheyenne, so it may be the wrong location.
- **Delta-09 27193:** NPS calls it both a "replica" and a "deactivated training missile".
- **UMD UH-1H 25658:** the donor was the "Maryland National Guard", not the Air National Guard.
- **Wyoming Guard Museum T-33 27246:** the DB says "Bishop Blvd", but the museum is on Pershing Blvd.
- **133rd AW AH-1F 26850:** probably on the Army Guard side, not part of the 133rd's display.

## Checks

- **Dry run against https://airplane.museum:** 10 PATCH lines, 0 SKIP.
- **Descriptions:** 13 to write. One is held until the corrections are applied: the B-25C's expect string includes 41-13285.
- **Descriptions withheld:** 25673, 25796 and 27293 (stored copies or secondary history).
- **Presence:** 45 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b42/`.
