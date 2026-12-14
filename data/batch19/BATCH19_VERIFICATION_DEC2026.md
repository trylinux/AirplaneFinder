# Batch 19 verification — December 2026

The queue is now ordered by "has a website", largest first. This batch covers the next 45 such museums, with 8–10 aircraft each. Each was checked against the museum's own pages, or its official owner or operator pages, using a fresh exhibits dump (`exhibits_dec9d`, 2026-12-09).

The rules are unchanged from batches 14–18:
- Only first-party pages can justify a change.
- Secondary sources, serials read from photos and stored (cached) copies produce flags only.
- No archives or caches, no user-agent changes and no TLS bypass.
- Replicas go in `is_replica` and partial airframes in `completeness`.

Sites whose web-fetch permission prompt timed out the first time were re-run: 172, 133, 3849, 4011 and 2863. Only RAAF Wagga 2863 produced a list on the re-run.

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 15 |
| Descriptions only (list confirms the DB; nothing to change) | 11 |
| Flags only or unverified | 19 |

**Changes:** Spirit of Flight 127, Bentwaters 1840, Avro Heritage 1888, Avord 2293, Montréal 2703, KF Centre 2752, Powerhouse 2864, AAHC Queensland 2884, Aalborg 3069, Niagara 3229, Massey 3390, Griffin MSI 3614, Pioneer Air 3868, Nitra 4071 and Pivka 4753.

**Descriptions only:** Cosmonautics 1321, Quax 2169, Science Museum Oklahoma 227, Calgary 2757, RAAF Wagga 2863, Vietnam Veterans 2932, USAFA 311, 82nd Airborne 3451, Technisches Museum Wien 3879, Moffett 82 and Lyon 90.

**Flags only or unverified:**
- **Site blocked, down or gone:** Rochefort 2294 (JS/cookie wall), EEAR 901 (Cloudflare), Shanghai 4011, Silent Wings 172 (403), Mountain Flying 3849, Gowen Field 133 (stored copies only), World Heritage 3606 (Cloudflare), NDA 1644, and Gütersloh 2172 (the domain shows a "not available" placeholder; the website has probably lapsed).
- **No list on the official site:** KhAI 5092, Holmside 1892, Mississippi AFM 3521, War Museum Athens 4772 and 120th AW 3844.
- **Type list only, no serials:** Poznań 4617 and Ryazan 1349. Ryazan is temporarily closed to visitors.
- **Serials from photos only:** Prop and Jet 74.
- **Stale site:** Warbird Adventures 2886 (©2014; list entries hidden in HTML comments).
- **Not first-party:** Airbus Museumsinsel 2170. The source is werksfuehrung.de, a licensed tour operator, not Airbus.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` (26 museums; 11 are empty) | 34 aircraft patches, 14 statuses |
| `*_descriptions_dec2026.json` | 120 descriptions. Apply them after the corrections: 15 expect the patched model or tail and skip if run first. |
| `batch19_dbinternal_dec2026.json` | 4 fixes from records' own descriptions (see below) |
| `batch19_deletes_dec2026.json` | 5 opt-in deletes (see Decisions) |
| `batch19_missing_candidates_dec2026.csv` | 52 aircraft the museums list that the DB lacks |

Main changes:
- **Bentwaters 1840:** tails 14292 → 51-9252 and 14294 → 52-7133 (FU-6 kept as alias); 14300 gains alias 53-675. 5 statuses.
- **Avord 2293:** Alouette II 19221 tail 341 → 1306; CAC Fox 19230 tail 679; Mirage IIIB 19226 under_restoration (moved autumn 2025, restoration to 2028).
- **KF Centre 2752:** CV-580 21513 tail N580HW; Chipmunk 21515 c/n C1-0887; 21510 year built 1947.
- **Powerhouse 2864:** Skybaby 22062 `is_replica` (1981 EAA Ch 211 reproduction); c/ns 22056 61154, 22058 R3/Ca/485, 22059 614, 22061 3653. Statuses deliberately not set: the museum is closed for revitalisation and the aircraft's location is not stated.
- **Montréal 2703:** Bolingbroke 20962 and CF-104 20968 under_restoration; FC-2 20961 `is_replica`.
- **Griffin MSI 3614:** Wright Flyer 26589 `is_replica`, named "The Spirit of Glen Ellyn"; Boeing 40 26585 variant B-2.
- **Niagara 3229:** P-39Q 24587 tail 44-9211, completeness fuselage; Curtiss Pusher 24591 `is_replica` (on loan from Old Rhinebeck); JN-4D 24592 on_display (restoration finished Oct 2023).
- **Nitra 4071:** tails and c/ns from the museum's complete list of 12 for 30407–30414; 30411 variant BM; 30408 alias Lim-6bis. The 30412 c/n and the 30413 variant are left alone because the sources conflict.
- **AAHC Queensland 2884:** Caribou 21626 on_display; Wessex 21627 tail N7-214, under_restoration; Beaufort 21625 variant Mk VII.
- **Aalborg 3069** (2025 object catalogue, complete): Draken 23324 completeness cockpit; Meteor NF 23328 manufacturer Armstrong Whitworth.
- **Pivka 4753:** Gazela 31911 tail TO-001; Bell 212 31912 tail S5-HPB, alias Bravo.
- **Massey 3390:** Bellanca 25566 in_storage (disassembled, awaiting a hangar); Pietenpol 25567 under_restoration.
- **Others:** Avro Heritage Canberra 14267 in_storage; Pioneer Air V-77 27311 named "Peter Pan"; Spirit of Flight 6626 alias "Sky Baby".

DB-internal (records' own descriptions):
- 7185 Silent Wings Horsa: the description says "a replica under construction" → `is_replica`.
- 25566 Massey Bellanca: description says replica → `is_replica`, tail N42DL, c/n LA421.
- 17052 Gütersloh MiG-21: operator_country HU, per its description.
- 6657 Gowen Field F-4C: the description says RF-4C → model RF-4, variant C.

## Decisions for the user

1. **Opt-in deletes** (`batch19_deletes_dec2026.json`, needs `--delete`):
   - 19229 Avord Alpha Jet E43: not on the museum's complete 9-aircraft album.
   - 21522 Calgary CF-5A 116704: the museum has one CF-5; likely a duplicate of 21521.
   - 26588 Griffin A-7A 152668: its own description places it at Prairie, which already has it as 26558. Bad seed.
   - 26590 Griffin Brown B-1: generic seed, not on the museum's pages.
   - 23330 Aalborg Polyt III: not in the complete 2025 catalogue.
2. **82nd Airborne 25852:** the museum says C-47B; the DB has VC-47D, from the September clean-up split. C-47B is already an alias. Change the model?
3. **RAAF Wagga 2863:**
   - Winjeel 22290 A85-364 was handed over at Amberley in December 2026. Relink to an Amberley museum, or delete?
   - Mirage 22287 A3-51 is not on the display list. Delete or relink?
   - Jindivik 22291 and MB-326 training aids 22292 and 22293 are not on the list. Keep as out of scope, or delete?
4. **Cosmonautics 1321:**
   - Vostok 11814: the museum shows a Vs-prefixed copy. The flown Gagarin capsule returned to Energia in 2021. Mark it replica?
   - Soyuz 11822 is built around the flown TMA-4 descent module. Replica or not?
   - 13 spacecraft are missing, mostly copies (a Vs accession number means a copy). Listed in the CSV; I would not import them without a decision on replica handling.
5. **Airbus Museumsinsel 2170:** the tour operator's complete list of 5 omits HFB 320 16562, A320 msn 4 16564 and A321 fuselage 16565. Delete or relink them? The VFW 614 16563 is G15 ex F-GATI painted as D-BABK, and its alias ATTAS is wrong.
6. **Massey 25562 Fairchild KR-31 N204H:** the museum hopes to acquire a Fairchild; Hagerstown claims this one. Delete?
7. **Niagara NC-3H:** the museum's Bell 47 is c/n 5 NC-3H on loan, which conflicts with DB 24588. Held back from the CSV until 24588 is sorted out.
8. **Gütersloh 2172:** the website appears to have lapsed. Clear it?
9. **Browser reads:** Silent Wings 172, EEAR 901, Rochefort 2294, World Heritage 3606.

## Missing candidates (in the CSV)

- **Cosmonautics 1321:** 13 spacecraft (see Decision 4).
- **Avro Heritage 1888:** 6, mostly cockpits and replicas: Anson XIX cockpit G-AGPG, 748 cockpit "Paper Plane", Lancaster R5868 replica cockpit, Avro Type F replica (on loan from MOSI), Roe I Triplane and Roe I Biplane replicas (in storage).
- **Powerhouse 2864:** Genairco VH-UOG, Celio 4 glider, Bedson Resurgam, Cohen STOLaero, CFM Shadow G-MTKS.
- **Massey 3390:** 1911 Wright glider replica, F4U replica on a pylon, Russell monoplane project, Ercoupe kids' cockpit (may be 25561).
- **Technisches Museum Wien 3879:** AS355F-1 ex-ÖAMTC, Camcopter S-100, SG 38 OE-0177, Kermer "Wien". The last two have unknown status.
- **Nitra 4071:** Ka-26 HA-MCL, Mi-24D M34011; SG-38 (shown elsewhere, not at Nitra).
- **Pioneer Air 3868:** Bakeng Duce N75FD, Fokker Super Universal NC9792 wreck, P-39 parts.
- **Others:** Spirit of Flight Bf 109F and Skycycle X-2 replica; Ryazan VM-T Atlant and L-39; Calgary CF-100 and CF-101; Pivka Spitfire MJ116 wreck; Vietnam Veterans C-130 nose; Montréal CF-5D; Moffett P2V (under restoration); Mississippi UH-1 (indoor Vietnam gallery, no serial); Griffin Piccard gondola (a balloon part, probably out of scope).
- **Excluded:** Quax 2169 (member aircraft, display unconfirmed); USAFA 311 (B-52D "Diamond Lil" is already 8129 at museum 312).

## Flags (no change made)

- **Prop and Jet 74** (photo reads): 3001 N557DM, 3002 NX13637, 3003 N77JC?; 3000 N113PC confirmed. The address is spelled Waldon on the site, Walden in the DB.
- **Bentwaters 14294:** the "Thunderbirds 6771" description is unverified.
- **Spirit of Flight 6622:** the museum gives Waco "serial 4588".
- **Quax 2169:** Kl 107 17746 may be D-EJUK; Storch 17743 D-EKLU is Kassel-based (visiting?); 17741 variant A-4 unconfirmed.
- **Ryazan 1349:** 12264 museum Tu-16R vs DB Tu-16P; 12265 may duplicate the other Tu-16; 12266 M4 vs M3 (the site contradicts itself); 12271 Kh-20M from a photo placard.
- **USAFA 311:** F-16 8133 marking conflict; 8132 "donated" vs loan; glider 8140 is now at the Hosmer Visitor Center (opened May 2026); 8135, 8136 and 8139 are not mentioned.
- **Poznań 4617:** Mi-2 30223 is not in the museum's type list; Lim-1 30224 vs the museum's "MiG-15".
- **KhAI 5092:** 32671 and 32675 are identical generic MiG-23 records; with 32676 (M) and 32677 (S) that is four MiG-23s. Possible duplicate.
- **EEAR 901:** AMX 10966 may be a mock-up; Xavante 10967 serial 4462 also appears at MUSAL/PAMA.
- **Holmside 1892:** 8 Sea Kings are in_storage but the description says they stand in the open. Data comes from secondary sources (last seen April 2024).
- **KF Centre 2752:** Cessna 180 21514 "HLB" (registration prefix inferred); Chipmunk 21515 is UK-built 1953 (manufacturer and variant may need a look).
- **Lyon 90:** optional alias C-47A on DC-3 2493.
- **Moffett 82:** the projects page (unlinked, may be stale) lists AH-1S, U-2C and TF-104G restorations.
- **Griffin 3614:** Ju 87 26582 R-2 vs B-2 (the museum contradicts itself); the 727 26584 description says "suspended" but it is a balcony walk-through with the left wing removed; 26586 has moved to the Entry Hall, and the year is 1930 vs 1929.
- **Vietnam Veterans 2932:** Canberra A84-307 22046 is "in restoration" per museum text, but the match is photo-derived, so no status set.
- **Calgary 2757:** CF-5 21521 museum "14707" vs 116707; CT-133 21523 is an outdoor restoration project; Sperwer 21530 unverified.
- **Mississippi 3521:** S-64 26164 c/n 64-014 probably duplicates CH-54A 26163 66-18412; UH-1H 26167 serial 66-0877 is malformed; AH-1S 26168 serial is in the AH-1G block; RF-101C 26170 is about 1 km west (a separate gate display?).
- **Powerhouse 2864:** 22065 maker is Composite Industries; the museum has duplicate object records for 22059 and 22062.
- **Shanghai 4011:** J-6 27821 and 27822 may overlap.
- **Montréal 2703:** closed for renovation with no reopening date; the DB description says October 2026.
- **82nd Airborne 3451:** UH-1A 25856 and CG-15A 25857 are not in the airpark list (they may be indoors).
- **Warbird Adventures 2886:** P-40N 22362 and Chipmunk 22363 are hidden in the page (gone?); Queen Air 22366 is nowhere (bad seed?); F4U 22365 has the BuNo in the tail field and operator US.
- **Technisches Museum Wien 3879:** Lilienthal 27462 description says reproduction, the museum says original 1894 (the new description follows the museum); 27454 and 27461 display unconfirmed.
- **Niagara 3229:** X-22A 24589 location unknown; SP-5 24595 not on the site.
- **Pioneer Air 3868:** the site carries injected spam links (agent output checked; clean). UC-64AS 27308; 27312 description says "Taylorcraft-Piper", which is wrong; 27304 and 27306 not mentioned.
- **Massey 3390:** SGS 1-26C 25563 not named; Pietenpol 25567 GN-1 vs Air Camper; Ercoupe 25561 N738 identity unclear.
- **AAHC Queensland 2884:** 21628 and 21629 may be private; the Kiowas are unverified.
- **World Heritage 3606:** all 9 records are serial-less generic seed.
- **Pivka 4753:** 31912 manufacturer may be Agusta-Bell (AB 212).
- **Aalborg 3069:** F-104G 23325 may be a CF-104 (museum and own aliases say CF104).
- **120th AW 3844:** an F-102 stands at Lions Park, Great Falls, a separate site not in the DB.
- **Nitra 4071:** 30415 unidentified, possibly L-29 3228 (low confidence); 30414 manufacturer PZL-Świdnik.
- **RAAF Wagga 2863:** MB-326 22289 manufacturer Aermacchi.

## Checks

- Dry run against https://airplane.museum:
  - 57 PATCH and DELETE lines across the corrections, DB-internal and deletes files (5 DELETEs, opt-in).
  - 105 descriptions to write now; 15 skip until the corrections are applied.
  - No unexpected skips.
- Agent output scanned for injected spam: clean (one false positive on "loan").
- Every facts URL is on the museum's domain or an allowed operator domain (usafa.edu for 311; rcaf.museum and navalmuseumab.ca are Calgary's constituent museums).
- Test suite: 89,405 passed.
