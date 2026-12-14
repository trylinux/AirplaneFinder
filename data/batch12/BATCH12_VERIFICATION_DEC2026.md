# Website verification, batch 12 (45 museums) — Dec 2026

There are correction and description files for 34 museums. Two of them are museum-only website fixes, apply after the corrections:
- **Eagles Mere (3175):** the link is cleared. The domain has lapsed and now redirects to unrelated sites (steaknegger.com, zencibonus.com).
- **Singapore AF Museum (526):** the link moves to its current page.

Apply the corrections first: 16 description records expect a value that a correction sets.

**Opt-in `batch12_deletes_dec2026.json`** (needs `--apply --delete`). AHTC (3301) publishes a complete list of 14 aircraft with one of each type, apart from two JetStars. These 7 records repeat a serial-bearing record:
- F-14A 24779, a duplicate of 24771
- A-6E 24780, a duplicate of 24770
- A-4A 24781, a duplicate of 24769
- OV-1 24782, a duplicate of 24772
- S-3B 24783, a duplicate of 24768
- C-141B 24784, a duplicate of 24767
- JetStar 24786, a generic third record repeating 24776 or 24777

**Policy:** as before. Changes come only from the museum's own pages (or, for Hurlburt and Joe Davies, its official PDF list or brochure). The exhibits dump was refreshed on 8 Dec, after the batch 11 deletes.

**Live dry run, 8 Dec 2026:**
- 70 aircraft patches, 17 status changes, 2 museum patches and 7 deletes.
- 239 descriptions ready; 16 more wait on the corrections.
- Every guard passed. Tests: 89,398 passed.

## Changes worth knowing about
- **National Warplane (3226):** serials and c/ns from the museum's own pages for 9 airframes.
  - The Harvard is RCAF Harvard II 2668, not an AT-6A.
  - The CE-133 is a real electronic-warfare T-33 designation; our description called it a typo.
  - C-130A "Saigon Lady" is on display (static), not under restoration.
- **Rothenburg (2120):** 16 construction numbers from the museum's "Zelle-Nr." fields, plus the 1990 Bundeswehr codes as aliases. I skipped two MiG-21 values that look truncated (0508, 4818).
- **Wings of Freedom (3172):**
  - F7U-3, not -3M.
  - UH-34D (now painted as "Marine-1"), not UH-34J.
  - Serials filled: QH-50 DS-1289, T-34B 143990, PA-8 c/n 162.
- **American Airpower (3220):**
  - B-25 is "Miss Hap" 40-2168, an original no-suffix B-25.
  - AT-28D is 49-1496 "Nomad".
  - The "SNJ-5" is an AT-6D.
  - PBY under restoration.
  - P-40M gets the alias AK845.
- **Ferrymead (2956):** 8 statuses from the museum's own aircraft pages, which are undated. The Mosquito is the composite HR339; NZ2328 was the fuselage donor.
- **Fargo (3750):** F-86H, B-25 and BT-13 are under restoration. The F-86H will be painted as 53-1121.
- **Solway (1886):** Sea King XV659 and Sea Harrier ZE697 are under restoration ("Aircraft in Progress"). Vampire WZ515 is back on display.
- **Others:**
  - China Lake F11F-1F BuNo 138647.
  - Nuclear Museum A-7 is a TA-7C; the SA-2 is a V-750 Dvina.
  - Tyler F9F is on display, mounted at the entrance (June 2025 newsletter).
  - Poltava variants: Su-24M, Mi-2U, Mi-6A, L-39C; MiG-21SM bort 55.
  - Heritage Flight T-34 N168AF is a T-34A.
  - MN ANG T-33 is 55-3025.
  - CAF Arizona O-1 is 24712.
  - Joe Davies F-16 is named "Old Salty".
  - New aliases: Manston G-BYOY, G-BXVZ and G-AJGJ; MSÖ T7471 and 66-17072; Port Townsend NX1366.

## Not checkable, so no files (unverified)
- **No official site:**
  - Patriot Park Kamensk (1402)
  - Santa Romana (1038)
  - Bangladesh AF (5069)
- **Site names no aircraft:**
  - FFA Altenrhein (3895). The seed list also looks generic (Cessna 152/172, Edge 540, Bonanza).
  - RAAF Amberley (2880)
- **Unreachable or blocked:**
  - Chislov (1403): the hosting subscription has lapsed (HTTP 402), so the website link is dead.
  - Eagles Mere (3175): the domain has been hijacked; link cleared as above.
  - PAF (532): TLS failure.
  - HAL (1552): the site needs JavaScript to show anything.
  - Beihang (4001): connection reset.
  - AFA Pirassununga (900): Cloudflare challenge.
- **No changes produced** (types only or no serials): Texas Air Stinson (169), Australian Army Flying (2879), Barksdale (47), Museo Fénix (1214, which is in Colombia, not Argentina), Peterson (313), Hurlburt (699), Misawa and Narita (descriptions only).

## Decisions for you
- **Aircraft that have left or moved:**
  - Manston Hunter XG226 cockpit: on loan to The WonderWorks since Feb 2026.
  - MN ANG F-51D: off-site for refurbishment at Duluth, then going to the Minnesota Veterans and Military Museum.
  - Heritage Flight Harvard "Tora Zero": dropped off the complete list and its page now returns 404.
  - CAF Arizona UH-1: marked by the museum as visiting.
- **Hangar 10 (2139):** 15 of 21 records are absent from the museum's list of 8, mostly airworthy warbirds. They are probably sold or moved, or the records came from an older snapshot.
- **Relink candidate:** Trident G-ARPP cockpit (14738), currently at Dumfries (1871). Solway's own page says it bought the cockpit section in 2009.
- **Possible wrong-airframe records:**
  - MN ANG C-45H (26842): the museum describes BuNo 51338 / N5766, a UC-45J.
  - Fargo C-47 "Duggy" (26999): the museum's history (a 1939 DC-3, Australia then Canada) doesn't match 41-38630.
- **Status calls:**
  - Poltava: the outdoor stand (bombers, An-2, Mi-6, MiG-27K) has been closed to visitors since March 2024.
  - CASC: the museum says the collection is stored at Edenvale and only 3 aircraft are shown outside, but the DB has all 22 on display.
- **Duplicate leads (DB-internal):**
  - Arkansas H-21 20112/20113: the museum describes one.
  - Texas Air Curtiss pushers 7228/7229.
  - MSÖ Stearman E75 fuselage 19786 is probably the base of the Vecihi XIV replica 19783.
  - Kamensk Mi-8 placeholders 11940/11941.
  - Chislov MiG-17 12402/12408.
  - AFA pairs: T-6, T-25 and UH-1H.
  - Beihang MiG-15 27623/27624.
  - CASC second Arrow replica 20562.

## Flags only
- **Not on a complete list:**
  - Manston: P.1B XA847, Meteor WH166, Grasshopper XA231, Hunter XF509
  - Dakota Territory: T-28 27021, L-29 27022, T-50 27035
  - Tennessee: O-1A, P172D, Do 27, A-7A, B-25 nose (the museum lists a Beech 18 cockpit instead)
  - MN ANG: T-37B, O-2A
  - Heritage Flight: T-37B
  - Rothenburg: MiG-21U 244
  - AHTC: F-86D
  - National Warplane: J5A
  - MSÖ: PA-32
- **Variant or label differences the museum states but which conflict with serial evidence:**
  - Arkansas A-7: the museum says A-7A, but the BuNo is in the A-7B block.
  - MN ANG labels: F-4D, F-89H, C-131H, C-130A, T-28A.
  - Nuclear Museum A-7: the museum says it was converted from an A-7E; the BuNo suggests an A-7B.
  - Narita S-62 appears to be a Mitsubishi-built S-62J.
- **Secondary-only:**
  - Aeronauticum (curl was blocked as "malware detected"; WebFetch worked): Sea Hawk IN238, P.149 serial, Sycamore, F-104 20+64, Do 28 59+14, H-34 80+59.
  - Narita: FA-200 JA3848, AA-1 JA3613, 369HS JA9298.
- **DB-internal:**
  - Barksdale: F-84F has a null tail with 51-1386 in its aliases; the B-29 record has "TB-29" in the variant field; the MiG-21 tail is null.
  - Bangladesh: 31943 "A-5111".
  - Santa Romana: UH-1H 11530 has a null tail but wears H-19.
  - Beihang: a P-61 c/n of "1234" (placeholder).
  - Solway aliases XP748 and WZ792 look wrong.

The missing-aircraft candidates are in `batch12_missing_candidates_dec2026.csv`. Not imported: anything the museum describes as temporary, not yet arrived (Manston Nimrod XV232), a scale model, or a component.
