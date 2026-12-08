# Website verification, batch 9 (45 museums) — Dec 2026

There are files for 33 museums: `data/batch9/<id>_<name>_corrections_dec2026.json` and `data/batch9/<id>_<name>_descriptions_dec2026.json`. Apply the corrections first, then the descriptions: 27 description records expect a serial or variant that the corrections set.

The opt-in file `batch9_deletes_dec2026.json` holds 2 deletes:
- **Kunovice ZX-1 "STEALTH" (28079):** the museum's April Fools' exhibit, not an airframe.
- **Golden Age Culver Cadet (23981):** the museum lists only a Culver Dart, which is already 23964.

Policy is unchanged:
- Changes are made only where the museum's own pages state them.
- Serials read off photos or file names, sites that publish only types, a 2017 booklet, and stored copies of pages give flags, not changes.
- A museum site with no aircraft list is no evidence of absence, so "not listed" never changes a status.

Live dry run (8 Dec 2026):
- 65 aircraft patches, 21 status changes and 2 deletes.
- 394 descriptions are ready, and 27 more wait on the corrections.
- Every guard passed. Tests: 89,398 passed.

## Not checkable, no files
These have no website of their own, or one that can't be used:
- **No site of their own:** Saqr Al-Jazira (1782), Tango Squadron (562), Defence Services Museum Naypyidaw (6259), Tehran Aerospace (2418), Medyn monuments (5247), P.A.L.I.S. (4863), Airpark Zehdenick (2122).
- **Directory entry with no aircraft:** Northern Fleet (1352), whose museum.ru entry names none.
- **Instagram only:** Maracay (1258). It is behind a login and robots.txt, and was not used.
- **CAPTCHA:** Ankara (2516). Not bypassed.
- **Connection reset:** IAF Museum Palam (1579). Possibly geo-blocked; re-run later.
- **Stored copies only:** Frontiers of Flight (163). curl got 403 and the old pages could be read only as stored copies. Flags only:
  - 10 type-level matches.
  - Missing from DB: AIM-9, Chukar, Wright Flyer replica.

Duplicates the DB itself suggests (from the DB alone, nothing confirmed):
- Naypyidaw: C-47, T-33, SE.3160 and Mi-2 pairs (each has one record with a serial and one without), plus an "Unidentified light aircraft".
- Maracay: PT-17 13116/13117, DC-3 13130/13131.
- Zehdenick: a third Mi-8PS with no tail.
- Palam: Sabre 13727/13728 (both "PAF 606"), TS-11 W1757/W1758.

## Flags only: photo-read, type-only or old sources
- **Sabadell (4646):** serials are read from photos (mostly 2017), and the El Prat annex muddies which site each aircraft is at.
  - Five aircraft are in the museum's pending/restoration group: Autocrat, C-47 EC-ASP, Nipper, F-86F and Stinson 108.
  - AB-47G-2 30758 is shown as an OH-13H, HE.7A-56.
  - 11 aircraft are missing from the DB (more examples of the Jungmann, Cessna 172, PA-18, HA-220, HA-200, T-6 and I-115, plus a Blériot XI, F-104G and Citation).
- **USS Midway (88):** serials appear only in search-result titles from airwing.midway.org, whose security certificate fails.
  - A-1H 2297 is an ex-Swedish AD-4W.
  - TBD 2292 is the 2019 film replica.
  - The E-2C swap to 166506 is unconfirmed.
  - F-4S 153880 is missing from the DB.
- **Airman Heritage (53):** identities come only from photo file names.
  - B-25 is listed as 43-5103 vs DB 44-29835.
  - GF-16B, GT-28A, and SNJ-5 vs AT-6D.
  - Missing from the DB: F-101B 56-0241, GF-101F 58-0290, a UH-1B, F-104D, T-38A, "T-16B", and the B-24M replica marked 44-51228 (that is the identity of the Duxford B-24M, so check for a clash).
- **Danmarks Tekniske (3068):** registrations are read from photos.
  - The C-47 is displayed as "OY-DDA Sven Viking", a false marking. Aliases and name are added; the serial is unchanged.
  - Missing from the DB: Ellehammer aircraft and helicopter.
- **Dyess (187):** the source is the base's 2017 booklet.
  - Variants: EB-47E, RB-66B, EB-57B.
  - The booklet misprints the serials of the KC-97 and C-47.
  - F-4D 65-0796 is missing from the DB; check whether it is at Dyess Elementary.
- **Jesada (566), Sri Lanka AF (5077), Zeltweg (3874), Malta (6271), Beechcraft Heritage (3514), Army Flying (1987), Zadorozhny (1316):** these sites publish only part of the collection or types only, so unlisted records stay as they are. Notes:
  - **Jesada:** O-1A 9080 and 9081 both carry 25190.
  - **Sri Lanka:** only one FT-5 is described; 32298 may be a duplicate.
  - **Zeltweg:** Alouette III "KF" vs 3E-KG.
  - **Malta:** a 2023 press release says about 13 aircraft are on display, against 32 DB records.
  - **Beechcraft Heritage:**
    - Beech 18 26081 is an S18D built in 1938; the DB says 1936, which predates the type.
    - Staggerwing 26076 is E17L in the DB but E17B on the site.
  - **Zadorozhny:**
    - The Bf 109s are not in the WWII hall list.
    - The MiG-25PU is the PU-SOTN.

## Duplicates and bad seed records (for the combined delete review)
- **Golden Age (3174):** the Eaglerock 23994 is the museum's "1930 Allison Sport Plane", so re-identify it. The Monocoupe 90A is not listed.
- **WWII Aviation (306):** 8053 D18S, 8055 P-47D, 8056/8057 F6F and 8059 TB-25N are not on the museum list. They are probably aircraft in the WestPac shop on the same campus. 8053 may duplicate 8048.
- **Uruguay (1290):** the second Chipmunk CX-AVA and the second T-33, FAU 205, are not on the site.
- **Airpower Museum (3742):** Cloudsters N25555 and N37885 (the museum lists only N44533); PQ-14B N5526A (privately owned per the FAA).
- **Intrepid (25):** C-130J 39 is not an Intrepid exhibit.
- **de Havilland (1827):** Sea Hornet VW957 may be VX250; Venoms WR539 and J-1790 are not mentioned.
- **Alberta-style storage gaps:**
  - Royal Aviation Museum (2708) lists only the 28 aircraft on display out of more than 90, so its 9 unlisted records are probably in storage. The CF-100 and T-33 are unconfirmed at the new building.

## Identity and serial flags (not applied)
- **Airpower Museum (3742):**
  - The museum's list misprints four registrations (PT-22 N5064, Parrakeet NC1367G, Rearwin NC34370, Chief N9138E); the DB's FAA-sourced values stand.
  - Luscombe 8E vs the museum's 8A N28615.
  - Arrow Sport on loan to NAAPI.
- **Uruguay (1290):** the PT-19 wears FAU 634, a fire-loss identity, and the museum says it is unconfirmed. The U-17A retired in 1987, not 2000.
- **Selfridge (3599):**
  - F-89C vs D.
  - TF-102.
  - Three museum sheets carry copied errors (F-16A serial, F-100D text).
- **Fort Worth (165):**
  - The BT-13 is a Navy SNV-1.
  - F-102A vs TF-102.
  - F-8G vs RF-8G.
  - AH-1J tail 070280 was made up in 1991.
  - OV-10 mockup and BT-13 statuses are medium confidence.
  - F-100F, F6U-1 and Navion are not listed.
  - A second OH-58A, 71-20606, is missing from the DB.
- **Pacific Coast (93):**
  - RF-86F and F-86H share the secondary serial 52-4913.
  - The A-7A serial is unconfirmed.
  - The F-4C serial 64-0823 comes from an image file name.
- **Kansas (273):**
  - Beech 18 is shown outdoors vs under restoration in the DB.
  - O-2B is labelled "Cessna 336".
  - Skylark: production number 5 vs c/n 102.
- **NASAM (1839):**
  - The site misprints XP743, 55-4433 and 146289; the DB stands.
  - Trojan: T-28C vs AT-28D.
  - Grasshopper XA226 is on display.
  - Hurricane P3708 is not listed.
  - About 29 cockpit sections and airframes are missing from the DB, including a Spitfire TD248 shell that could clash with the airworthy TD248.
- **Laatzen (2112):** the Stampe 863 is a replica (description). A MiG-21 on a pedestal at the trade fair is missing from the DB.
- **Vyškov (4034):** the "EV.Č." number stored as construction_number is the military registration, so relabel it. The museum pairs MiG-21PFM 8001 with ev.č. 0801.
- **Kunovice (4033):**
  - L-610M "X05" is the c/n; the registration was OK-134.
  - L-29R: the museum's data block is copied from another page.
  - Loans from VHU, Technical Museum Brno, LOM and Aircraft Industries are not recorded.
- **Orange (2340):** the Super Frelon n°186 is not on the index; a 2025 naval-aviation census (ARDHAN) places it outdoors, so keep it.
- **FIO (4644):**
  - T-34 EC-GXQ belongs to a Catalan Mentor.
  - Fleet 10 and Fw 44 are owned, not loaned.
  - The Jungmann EC-LOM may be the museum's "MCP".
  - 16 aircraft are missing from the DB.
- **Intrepid (25):**
  - The MiG-21PFM now wears Polish markings.
  - The A-12 is the second built (Article 122).
  - The FG-1D never flew from Intrepid.
  - Loans of the XBT2D-1 (National Museum of the Marine Corps) and Soyuz TMA-6 (Olsen) are not recorded.
  - A Bell 47 is missing from the DB.
- **Travis (98):**
  - The F-100 is an A (inferred).
  - The C-54D, C-141B and CT-39A stand elsewhere on base.
  - F-4C 63-7567 is missing from the DB.
- **AMC (267):** the KC-10 retired on 28 Apr 2022.
- **Classic Rotors (87):** all 34 match the collection list by type; the site gives no serials or statuses. Aircycle 731 is listed as "De Lackner 125". Cobra aliases removed from UH-1N 736. Missing: Helipod, Hobbycopter, Pressure Jet, Ring Wing.
- **East Midlands (1949):**
  - Sea Hawk WF299 FB.3 vs FB.5.
  - Wessex XT604 status (medium).
  - The museum's site has been hacked and carries hidden spam links; tell them.

## Access notes
- No archive, cache, CAPTCHA or user-agent bypass was used.
- **Read with WebFetch only after plain requests were refused:** Dyess, Frontiers and the Aeroseum-style sites.
- **Stopped at a block:** the Intrepid eMuseum (Cloudflare) and the Ankara CAPTCHA.

## Top-up candidates (not added)
`batch9_missing_candidates_dec2026.csv` lists them:
- **NASAM:** about 29
- **FIO:** 16
- **Airpower:** 11
- **Sabadell:** 11
- **Kunovice:** 8
- **Royal Aviation and Airman Heritage:** 7 each
- **Golden Age, Uruguay, Zadorozhny and the de Havilland Museum:** 3–4 each
- **Others:** 1–3 each

## Apply
```
export AIRPLANE_BASE_URL=https://airplane.museum AIRPLANE_API_KEY=amt_...
for f in data/batch9/*_corrections_dec2026.json; do python3 scripts/apply_corrections.py --data "$f" --apply; done
for f in data/batch9/*_descriptions_dec2026.json; do python3 scripts/apply_museum_descriptions.py --data "$f" --apply; done
# opt-in, after review:
python3 scripts/apply_corrections.py --data data/batch9/batch9_deletes_dec2026.json --apply --delete
```
