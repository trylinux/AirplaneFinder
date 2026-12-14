# Batch 24 verification: December 2026

Batch 24 covers the next 45 museums with a website, taken largest first. Their sizes ran from 5 aircraft down to 4.

- Each museum was checked against its own pages, or its owner's or operator's pages. CAF HQ counts as first-party for the CAF wings, and the Air Force or base pages count for the gate and air-park displays.
- Data comes from the exhibits dump of 2026-12-10 (`exhibits_dec10g`), taken after the decisions round.
- The rules are the same as in batch 23. Stored copies, serials read from photos and secondary sources produce flags only.
- This was a weak batch. 24 of the 45 are base gate displays or small sites that publish no aircraft list, or are blocked by the CDN, or are unreachable.

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 11 |
| DB-internal fixes only | 5 |
| Descriptions or presence only | 6 |
| Flags only, or unverified | 23 |

**Changes from first-party pages (11):**
- Oorlogsmuseum Overloon 3962
- Air Group One CAF 69 (website)
- Fort Irwin 73 (website)
- CAF Missouri Wing 358
- Airline History Museum 359
- Tachiarai 4452
- Korolev Space Museum, Zhytomyr 5106
- ETA Toledo 1293
- Hangar 42 Blackpool 1922
- RAFO Air Force Technical College 1761 (website)
- American Military Heritage Museum, Enid 257 (opt-in delete only)

**DB-internal fixes only (5):** Museu EPCAR 864, Mactan 556, Warren ICBM 3855, Mochishche 1383, Sainik School Bijapur 1695.

**Descriptions or presence only (6):** Bonanzaville 3752, Blackbird Airpark 51 (all 4 confirmed by serial), Idaho Military History 125, Armstrong 389, Punjab Engineering College 1669, Butler County Warbirds 394 (all 4 confirmed by serial).

**No first-party list, blocked or unreachable:**
- 181st IW 3664
- 114th FW 3758
- 155th ARW 329
- Minot 3754
- 138th FW 245
- Toledo ANGB 406
- Springfield-Beckley 401
- 183rd Wing 3623
- JBER 3862 (stored copies only)
- Warren ICBM 3855 (stored copies only)
- Chitose 4211
- Rikkun Land 4268
- Čáslav 4039
- KOMO-Sky 3914 (photos only)
- Allen Airways 70
- Chaguaramas 105
- Motts 395
- Bangkok NSCE 568
- RMUTK 620
- Paraná 1054
- Durazno 1292
- Kuwait SNHM 1759
- US Veterans Memorial 661 (unreachable)
- Mactan 556 (unreachable)
- Wellesbourne 1956 (unreachable)

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 16 aircraft patches and 3 museum websites. No status changes. |
| `*_descriptions_dec2026.json` | 21 descriptions. Four wait for serial patches (Overloon B-25, CAF Missouri ×3), so apply them after the corrections. |
| `batch24_dbinternal_dec2026.json` | 8 fixes taken from the records' own data (listed below) |
| `batch24_presence_dec2026.json` | 189 rows (23 confirmed, 24 listed, 142 reported). Every row expects the link's current level. |
| `batch24_deletes_dec2026.json` | 1 opt-in delete |
| `batch24_missing_candidates_dec2026.csv` | 60 items, which need triage (see below) |

DB-internal fixes:
- AH-1 Cobra aliases dropped from three UH-1s: EPCAR, Mactan and Warren.
- Minuteman IA and III aliases swapped back (Warren).
- HM14 / Flying Flea aliases dropped from Hangar 42's MS.406.
- Construction numbers set on the Mochishche Mi-6 (7683107V) and the Bijapur TS-11 (3H-1604).

### Main changes

**Identity:**
- Overloon B-25 becomes FR193, code L, 320 Squadron.
- Overloon Lancaster becomes NN775, as wreckage.
- CAF Missouri L-3S becomes an L-3E, N36681.
- CAF Missouri TBM-3E becomes N5264V (BuNo 53353 as alias).
- CAF Missouri PT-17 becomes N1631M.
- Airline History DC-3 gets msn 3294; the Martin 404 gets msn 14142.
- Zhytomyr R-5 becomes an R-5V.
- ETA T-33 becomes FAU 201 (source: the school's yearbook *Álabes* 2018).
- ETA Wessex FAU 078 becomes FAU 079 (ex-XT676). *Álabes* 2012, 2016 and 2018 all name the school's pair as 080 and 079.
- ETA Wessex 080 gets XV721 as an alias.
- Hangar 42 Bf 109 becomes a 109E, and its G-derivative aliases are dropped.

**Replicas:**
- Overloon Horsa
- Tachiarai Shinden (the *Godzilla Minus One* film model)
- Zhytomyr Vostok descent module (life-size mockup)
- Hangar 42 Spitfire IX "Lucy" and Bf 109E

**Websites:**
- Air Group One cleared: ag1caf.org now serves unrelated French marketing pages.
- Fort Irwin re-pointed to the Cone Heritage Center page on home.army.mil.
- RAFO college re-pointed to mod.gov.om/Home/RAFO: the old URL now lands on the ministry's 404 page.

**Descriptions:**
- Tachiarai Zero: the museum gives its origin as Taroa Island, returned in 1983, not Saipan 1979. This replaces the old text even though the new one is shorter.
- Armstrong's Aeronca Champion: the museum says it is the actual aircraft Armstrong got his licence in.

**Held from descriptions:**
- Air Group One SNJ-5 and L-5: CAF HQ places them with Texas units.
- PEC Aiglet and MiG-21: the handover to Palam is unconfirmed.

## Apply order

1. Corrections
2. DB-internal fixes
3. Descriptions
4. Presence
5. Deletes, only if approved

## Decisions for the user

**1. Opt-in delete:** Enid MiG-21 7631. The museum's own page says it "has been relocated to another museum", but gives no destination.

**2. Relinks (held):**
- Air Group One 3802 SNJ-5 N7300C and 3803 L-5 N59AF: CAF HQ lists them with the Gulf Coast Wing (Conroe, TX) and the L-5 Sponsor Group (Propwash, TX). Neither unit has a museum record.
- Air Group One itself is no longer in the CAF unit directory, so the museum record may need retiring.
- PEC Chandigarh Spitfire HS674 13878 and Auster Aiglet VT-DYU 13880: PEC's own page describes an MoU sending both to IAF Museum Palam (1579) in exchange for the MiG-21. The page is undated and says nothing about the handover. Palam has no duplicate records.

**3. Museums:**
- Airline History Museum 359: closed and locked out of Hangar 9 (May 2026). L-1011 N31019 is reported scrapped around May 2026, but only by a secondary source.
- Retry later because the sites were unreachable: 556, 661, 1956.
- Chrome-pass candidates (CDN 403): 155th ARW 329, 138th FW 245, Minot 3754, Toledo 406 (F-16 article 866880), Warren ICBM 3855.

**4. Identity flags:**
- Tachiarai Zero c/n 3148: Pacific Wrecks places 3148 (Y2-128) in the USA.
- Tachiarai T-33A 71-5293 is probably at the separate Tachiarai Retro Station.
- Zhytomyr Luna-9 32430: the museum shows a 1:2 Luna-1 instead.
- Idaho F-86: the museum calls it an F-86A, which is probably just the markings (the DB has F-86F 51-2826).
- Hangar 42: BAPC.268 on Lucy conflicts with the register (PL279 at St Mawgan). The cockpit record 15002 may be Lucy. The Bf 109 is marked as a cockpit, but the museum calls it full scale. The MS.406 isn't on the site.
- Lincoln F-86D 8237 vs F-86L 52-3760; Minot T-38 variant; Fort Irwin OH-23G serial "54-007"; Paraná Huanquero A-320 vs A-317; Mactan F-86F 52-4835 vs 52-4845.
- JBER: C-47 43-15200 went from Wasilla to Robins in June 2024. Check that no record is stale.

**5. Missing candidates (60):** Few are firm.

Firm, from the museums' own pages:
- Tachiarai: Zeros, Type 21 and Type 52 wreckage
- Airline History: L-1049 N6937C, Northrop Delta NC13777, KC Eaglet 291N
- Enid: F-4, OH-58
- ETA: T-34B FAU 669, HS 125-600A, PA-36, UH-1H FAU 051
- Mochishche: Mi-1, Po-2 reproduction, Yak-12, Il-14, Ka-26, L-200, Mi-26
- Hangar 42 replicas: Hurricane I, Spitfire II, Spitfire V
- Hangar 42: Oxford "Saving Amy"
- Bonanzaville: 1911 Curtiss Pusher (probably a reproduction)
- PEC: Kanpur-1

Skip or treat as low priority:
- Airline History: placeholder pages, plus the 727, DC-8 and Moonliner, which are not on site
- KOMO-Sky: items known from photos only
- Warren: Titan I (unread)
- Enid: T-38 and UH-1 (low confidence)
- Hangar 42: T9 (visiting aircraft)
- Zhytomyr and Armstrong: spacecraft mock-ups, unless the catalogue tracks them
- Butler County: AA-5 (civil ride aircraft)

## Method notes

- fau.mil.uy is a JavaScript app. Its content was read through the public RSS feed and the open `/api/noticias` endpoints, which need no login or token.
- The ETA identities come from the school's own yearbook PDFs, which are hosted on eta.fau.mil.uy.

## Checks

- **Dry run against https://airplane.museum:** 16 aircraft patches, 3 museum patches, 8 DB-internal patches and 1 DELETE. 21 descriptions to write. Four of them skip until the corrections are applied, which is expected.
- **Presence:** the dry run can't validate without the API key, so all 189 rows were checked offline. Each one matches its link and current level in `exhibits_dec10g`.
- **Evidence:** archived in `data/verification_evidence/b24/`.
- **Tests:** 90,006 passed.
