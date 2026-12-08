# Website verification, batch 10 (45 museums) — Dec 2026

There are correction and description files for 33 museums: `data/batch10/<id>_<name>_corrections_dec2026.json` and `_descriptions_dec2026.json`. There is also a museum-only file for Santa Lucía (4864), which replaces its dead website URL. Apply the corrections first: 27 description records expect a value that a correction sets.

**Opt-in `batch10_deletes_dec2026.json`** (needs `--apply --delete`):
- **MUAN T-28 11502:** the same airframe as 11500. It wore 1-A-250 as a monument; the survivor keeps that marking as an alias.
- **CAEA Nord 1200 18490:** a duplicate of the Norécrin F-BIFU (18489).

**Policy (as before, plus one rule added after batch 9):**
- Changes come only from the museum's own pages.
- Serials read from photos, or taken from secondary sources, are flags.
- `not_on_site` applies only where the museum publishes a complete list.

**Live dry run, 8 Dec 2026:**
- 84 aircraft patches, 26 status changes, 1 museum patch and 2 deletes.
- 437 descriptions ready; 27 more wait on the corrections.
- Every guard passed.

## Not checkable, so no files (unverified)
- **No official site or list:**
  - South Dakota Air & Space (3756)
  - Engels (1334)
  - Egyptian AF Museum (816)
  - Vinnytsia (5088): 10 of its 29 records are missiles, drones or a spacecraft, and none has a serial.
  - Cuba Museo del Aire (6232): U-2A 56-6676 is probably Anderson's wreck in Havana, and the museum's location may be wrong.
  - Vietnam People's AF Museum (636)
  - Tango Squadron Don Mueang (563)
- **Site gives no aircraft:**
  - Finowfurt (2118)
  - Santa Lucía (4864): website fixed only.
- **Blocked:**
  - War Memorial of Korea (4467): the site redirects to port 8443, which the proxy can't reach. The agent completed a missing intermediate certificate locally, with verification left on; it fetched no data.
  - JASDF Hamamatsu (37): Cloudflare challenge.
  - Camden (2860): the site returns HTTP 500. A stored homepage copy says the museum has been closed to the public with no plans to reopen, which conflicts with on_display on all 27 records.

**DB-only duplicate leads:**
- Egypt: HA-200 10735/37776, HA-300 37777/38358, K-8 37778/38359.
- Hamamatsu: Zero 4411 vs 28942.

## Flags only: partial lists, photos or secondary serials
- **Flying Heritage (108):**
  - The museum gives types only (2024 map).
  - P-38J 5631 is not there; the museum's own P-38 was sold.
  - Ju 87 R-4 is missing from the DB.
- **ESAM (268):**
  - C-130 record 38 is probably the wrong airframe. The photo shows 2065 "Credible Sport"; 74-1686 is at Robins.
  - Fishbed-E vs MF.
  - Two UH-1s against the one the museum names.
- **Bruntingthorpe (1950):**
  - Only group sites exist.
  - XM715 fast-taxi runs are suspended, and XR728 makes static runs only.
  - Access is restricted.
  - A Guppy is missing from the DB.
- **Croydon (2963):**
  - A second DH.89 is under restoration (possibly ZK-AKS).
  - The Moth Minor with no registration may be a duplicate.
  - The Fox Moth ZK-AQB is unmentioned.
- **Dumfries (1871):** the list dates from 2021.
  - Trident G-ARPP probably belongs to Solway.
  - The Sycamore was under restoration in 2021.
- **Owls Head (3346):** 9 records are absent from the catalogue. The Zlin and Pietenpol are FAA-registered to the museum.
- **Aviaticum (3877):**
  - Bf 109 W.Nr 784998 vs airhistory's 784993.
  - Košice (batch 8) claims 784993 from its own text.
  - Neither is changed.

## Duplicates and bad seed records (for the combined review)
- **Patriots Point (3446):** EA-3B 142240 is not listed; the museum has only one EA-3B, 146457.
- **Hangar Calgary (2710):**
  - Harvard 20471 vs the museum's single Harvard 20273.
  - The Mitchell U-2 is not listed.
- **Erickson (767):**
  - AD-4 N4277P is not on the site. Its description belongs to the AD-4W 10413.
  - Warbird Registry calls N4277P an AD-4NA (126912).
- **Salis (2263):**
  - DC-3 F-BLOZ was sold to Belgium in January 2026.
  - Beech E18S F-AZEJ went to D-Day Wings, Caen.
  - CAP 20 F-AZOE went to Pau.
  - Corsair F-AZEG belongs to Les Casques de Cuir.
- **Science Museum (1816):** Cessna F150F G-AWAW is not in the collection (shipped to the USA, secondary source).
- **Bomber Command Canada (2711):** Bolingbrokes 20535, 20536 and 20537 against the single 9987 the museum mentions.
- **AF Armament (42):** RF-4C 67-0452 (Hurlburt?), BQM-34A and BQM-34F.
- **CAEA (2265):**
  - SNJ F-AZHD 18508 is probably the SNJ-7 18509.
  - The Mirage IV belongs to the air base.
- **CNAM (1828):** Aztec G-AYMO, whereas the museum lists a PA-30, N30NW.
- **Golden Age (batch 9) / Caldwell (231):** two identical UPF-7 records; 7495 now carries NC32071.

## Identity flags (not applied)
- **Melun (2274):**
  - Fi 156 19200 is an MS 505 Criquet, W.Nr 2630.
  - Broussard: N°05 vs 64.
  - Laté 28 F-AJNQ is probably an unmarked replica.
  - The museum calls its two Avia B-33s "Il-10".
- **Owls Head (3346):** Clark ornithopter built in Bridgewater, PA.
- **Erickson (767):**
  - P-51D: 44-14826 vs RAAF A68-13.
  - P-47D: ex-FAP 114.
- **Lone Star (162):**
  - S-76A++.
  - BT-13 is an SNV.
  - Fairchild 24 has probably left.
  - Bohannon B-1 is on loan.
- **Grissom (3607):**
  - F-102A vs TF-102A (c/n 8-12).
  - Museum serial typos (C-47, T-33); DB values kept.
- **Piper (3173):** Tomahawk N2476D vs the museum's N23216.
- **USS Alabama (658):** several serials are printed garbled on the museum's page; DB values kept.
- **Togliatti (1337):**
  - MiG-31 c/n 69700107711 (quoted from a blog).
  - Yak-27R is probably a Yak-28.
  - MiG-23 and MiG-27 variants.
- **MUAN (1032):**
  - HU-16B is ex-FAA BS-03 and never served with the Navy (description).
  - F4U-5 vs 5NL.
  - T-28P vs F.
  - The museum's own serials conflict (F9F, Alouette, S-55).
- **Science Museum (1816):**
  - The Roe I Triplane is presented as the original.
  - Black Arrow R4 was built for Miranda.
  - The S.6B record was set by S1596.
- **SAAM (2904):** history dates (Spitfire, Wessex, C-47, Hornet unit).
- **WDM (2717):**
  - Oxford Mk I vs II.
  - Bensen pair.
  - CT-133: 133275 vs 21401.
- **Tillamook (766):**
  - T-33 is "Coming Soon".
  - TH-57C may be a Bell 206A.
- **Wings of History (89):** the Peel Z-1 is on loan from the National Soaring Museum.

## Access notes
- No archive, cache, CAPTCHA, user-agent or TLS-verification bypass was used.
- The Korea certificate-chain completion kept verification on and fetched nothing.
- SAAM, the Science Museum and Flying Heritage were read with WebFetch after plain requests were refused.

## Top-up candidates (not added)
`batch10_missing_candidates_dec2026.csv`:
- CAEA 19, SAAM 14, Melun 9, Caldwell 7, Science Museum 6 (3 of them at Wroughton), Saint-Victoret 5, MUAN 4, ESAM 4, Rechlin 1, Armament 1 (plus 4 missiles), Calgary 4, Bushplane 1, Grissom 3, Piper 2, others 1–3.

## Apply
```
export AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_...
for f in data/batch10/*_corrections_dec2026.json; do python3 scripts/apply_corrections.py --data "$f" --apply; done
for f in data/batch10/*_descriptions_dec2026.json; do python3 scripts/apply_museum_descriptions.py --data "$f" --apply; done
python3 scripts/apply_corrections.py --data data/batch10/batch10_deletes_dec2026.json --apply --delete
```
