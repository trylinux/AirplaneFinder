# Batch 21 verification — December 2026

This batch covers the next 45 museums with a website, largest first: 28 with 7 aircraft and 17 with 6. Each was checked against the museum's own pages, or its official owner or operator pages, using the 2026-12-10 exhibits dump.

The rules are the same as in batches 14–20:
- Only first-party pages can justify a change.
- Secondary sources, serials read from photos and stored (cached) copies produce flags only.
- No archives, no user-agent changes, no TLS bypass, and no API endpoints that need a session token.

**New in this batch: `batch21_presence_dec2026.json`.** It sets presence confidence on every link the batch checked, using the rules from PR #33. A stored copy is never "confirmed". Sites last updated around 2012–2016 are capped at "listed".

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 13 |
| Descriptions only | 6 |
| Flags only, or presence level only | 26 |

**Changes:** Sywell 1954, Söllingen 2201, Værløse 3072, PA National Guard 3180, NJ Aviation Hall of Fame 3381, Aeromuseo Málaga 4645, Vintage Aero 307, Crawford 387, Classic Aircraft 771, Caracas 1268, Chkalov 1344, Orenburg 1418 (website), Berkshire 2001.

**Descriptions only:** Ballarat 2935, Dakota Norway 3051, Kleine-Brogel 3970, Pearson 113, War Remnants 647, Cranfield 1821.

**Flags only, or presence level only:**
- **Stored copies only:** IWM London 1817, RAAF Townsville 2881, Andrews 3409, 122nd FW 3663, Grand Forks 3755, JBER 3861.
- **Site has no aircraft list:** Camp Blanding 700, Escuela de Aviación Militar 1068, Arkansas NG 2683, Ilopango 3144 (about 2014), K. I. Sawyer 3602 (gift shop only), Tandil 1060, Paraguay FAP 1298, Sultan's Armed Forces 1769.
- **Matched, but no description written:** Al Mahatta 1785, TG Fursty 2239, Aviation Cadet 2678, Georgia Veterans 3290.
- **Site unreachable or blocked:**
  - Gromov LII 1323: the domain shows a hosting placeholder.
  - Lann-Bihoué 2278: JavaScript challenge.
  - Wings & Rotors 83.
  - EPCAR 902: Cloudflare.
  - Nizhny Novgorod 1342.
  - Heritage in Flight 3617: the DB domain is dead.
- **Website is a placeholder:** Tettenhall 1964 ("Test1").
- **Photo only:** Mikhailovskaya 1414.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 22 aircraft patches, 1 status, 1 museum website (1418) |
| `*_descriptions_dec2026.json` | 44 descriptions. 3 wait on serial patches, so apply them after the corrections. |
| `batch21_dbinternal_dec2026.json` | 10 fixes taken from records' own descriptions |
| `batch21_presence_dec2026.json` | 290 presence rows: 31 confirmed, 61 listed, 198 reported. Every row expects the link to be `unverified`. |
| `batch21_deletes_dec2026.json` | 1 opt-in delete |
| `batch21_missing_candidates_dec2026.csv` | 29 aircraft the museums list that the DB lacks |

Main changes:
- **Orenburg 1418:** the listed site orenairport.ru now serves an unrelated online-casino site. The website changes to ar-ren.ru, Orenburg Airport's official site, which runs the exhibition.
- **Málaga 4645:**
  - DC-3 30593 becomes C-47B 45-1091, msn 17094/34361. Its aliases gain N86442, T.3-50 and EC-CPO, plus the tribute livery EC-ABC.
  - Bell 47 30596 becomes Agusta-Bell 47G-3B c/n 1613, now EC-DZL, ex Z.7B-31, HE.7B-31 and HE.7B-58.
  - Beech 18 30595 gets variant E18S.
- **Berkshire 2001:**
  - Magister 15374 is a reconstruction, so it gets `is_replica` and alias BAPC 44.
  - c/ns: Gyrodyne 15376 F9420 (alias XD759), Student 15378 100/1008 (alias G-35-4), Gannet 15375 F9412.
  - Scout 15377 loses the wrong "Wasp" alias.
- **Classic Aircraft 771** (identities only; the site dates from about 2012):
  - Hunter 10401 gets E-418, c/n 41H/680277, and aliases G-HUNT, N50972 and N611JR.
  - TF-104G 10396 gets aliases 27+96, 9-926 and 8-926.
- **Söllingen 2201:** Sabre 16774 gets c/n 1611 and aliases BB-381 and JB-371. F-104G 16778 gets aliases KG+261, EA+249 and 25+50.
- **Others:**
  - Martin 2-0-2A 25428: c/n 14074.
  - F-84G 23468: 51-10777.
  - Vampire 16294: cockpit only.
  - Jetstream 16298: c/n 208.
  - Chester Goon 8456: NX93Y.
  - P-51K 8454: built 1944.
  - MiG-15bis 11794.
  - AT-6 13163: E-96.
  - C-47A 13158: alias 42-100872.
  - EC-130E 24143: "Commando Solo II", replacing "Commando Solo I".
  - Vintage Aero Camel 8146: on_display.

DB-internal fixes:
- `is_replica` on Rapide cockpit 16299, I-17 11792, and all six Vintage Aero WWI reproductions (8142–8147).
- ANT-25 11790 gets c/n ANT-25-2.
- Tettenhall Vampire 16324 becomes a cockpit.

## Apply order

1. Corrections.
2. DB-internal fixes.
3. Descriptions.
4. Presence.
5. The delete, only if approved.

Presence goes after the corrections and descriptions so the levels describe the final records. A row whose link the delete removes is skipped as "no such exhibit".

## Decisions for the user

1. **Opt-in delete:** 26472 K. I. Sawyer "F-111A" 68-0239 duplicates FB-111A 26469 (same serial; its own aliases say FB-111A).
2. **Probably at a different site:**
   - Kleine-Brogel 3970: F-104G FX-02 27497, FX-61 27498 and F-16A 27500 are not among the museum's four aircraft. They are probably the air base's gate guards.
   - Málaga RF-4C CR.12-49 30598 was photographed at La Axarquía airfield in Feb 2025.
   - TG Fursty 2239: its plinth aircraft went into a new military-history collection, and the Do 27 went to Lechfeld.
3. **Probably bad seed records** (no evidence at the museum):
   - Pearson Fokker Dr.I replica 5712.
   - Dakota Norway F-86D 23132 and Viggen cockpit 23136.
   - Georgia Veterans Titan I 24831.
   - Heritage in Flight L-17 26614.
   - Caracas Aeronca 13162.
   - Classic Aircraft GII N30HE 10397 and Hansen Ranger 10398.
4. **Identity questions:**
   - Aviation Cadet T-33 20137 is on loan from the National Naval Aviation Museum, so it is probably a Navy TV-2/T-33B.
   - Vintage Aero's full-scale SE5a on the site is N1084W, not N1917J 8144.
   - Ilopango Ouragan: museum FAS 714 vs DB FAS 705 (23843).
   - Crawford DGA-3 "Pete" 8459: the original went to EAA in 1991, so this one may be a reproduction.
   - Pearson Jenny 5708: the museum calls it a "JN-S".
5. **Websites:**
   - Gromov 1323: lii.ru is dead.
   - Heritage in Flight 3617: change to heritage-in-flight.org? (The source is Wikipedia plus a stored copy.)
   - Tettenhall 1964: placeholder page; the Charity Commission lists no website.
6. **Cranfield 1821:** this looks like an airport or university site, not a public museum. Reclassify or delete it?
7. **Mikhailovskaya 1414:** country "Ukraine" vs the descriptions' "recorded as Russia". The convention for Sevastopol is your call.

## Missing candidates (in the CSV, 29)

- Ilopango 3144: 8, from a page dating from about 2014.
- Berkshire 2001: 7, including Herald G-APWA and the Marathon fuselage.
- Ballarat 2935: 4, including Malkara and Turana.
- Sywell 1954: Canberra WH887 (off-site) and a Harvard cockpit.
- TG Fursty 2239: 2.
- Vintage Aero 307: SE5a N1084W and a D.VIII.
- One each: IWM Ohka 11, Aviation Cadet Glastar, NJ glider, Caracas balloon.

Excluded: F-5B sold to Spain (3051), Kleine-Brogel's demo cockpit (3970), Grand Forks heritage entries (3755), the possible F-80C/T-33 overlap (3663), Classic Aircraft's 2012 list (771), temporary stand-ins.

## Flags (no change made)

- **Værløse 3072:** Draken AT-160 is at Karup for engine service as of 25 Nov 2026, with A-001 standing in. F-16 E-176 came back permanently on 24 Sep 2026.
- **IWM London 1817:**
  - Harrier ZD461's description is wrong: IWM says the damage was repairable, and the repair was dropped when the fleet retired in 2010.
  - The V-1 moved from the atrium to the WW2 galleries.
- **Andrews 3409:** the JetStar moved to a new air park by the 89th AW HQ on 17 Aug 2023.
- **JBER 3861:** there are two F-4 displays (Heritage Park and the Government Hill gate), and it is unclear which one is 63-7628.
- **Grand Forks 3755:** the site says B-52C; the DB says B-52G 59-2577.
- **122nd FW 3663:** the site lists F-4C and A-10C; the DB has F-4E and A-10A. The T-33A may be shown as an F-80C.
- **Townsville 2881:** the Vampires are not on the display list.
- **Al Mahatta 1785:** the museum says it is closed until further notice.
- **Sywell 1954:** the Jetstream's maker is Handley Page per the museum.
- **Söllingen 2201:** the T-33 is ex-Luftwaffe; "21613" is a Canadian marking.
- **Dakota Norway 3051:** LN-WND is C-53D 42-68823.
- **Alias junk:** Cobra-family aliases on the UH-1F 27061 and UH-1H 26612.
- **Possible duplicates:** two "09" bort numbers at Gromov; Su-24 "24" at Mikhailovskaya.

## Checks

- **Dry run against https://airplane.museum:**
  - 35 PATCH and DELETE lines.
  - 41 descriptions to write; 3 skip until the corrections are applied.
  - No unexpected skips.
- **Presence rows:** checked offline against the 2026-12-10 live dump. All 290 would apply; the server dry run needs an API key.
- **Facts corrections:** stored-copy markers were added where agents omitted them (2881, 1817). Confidence was capped for photo-read serials (647) and for stale sites (1268).
- **Tests:** 89,572 passed (data branch merged with main).
