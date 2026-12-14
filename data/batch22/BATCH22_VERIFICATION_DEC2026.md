# Batch 22 verification — December 2026

This batch covers the next 45 museums with a website, largest first, each with 5 or 6 aircraft. Each was checked against the museum's own pages, or its official owner or operator pages, using the 2026-12-10 exhibits dump (`exhibits_dec10d`).

The rules are the same as in batches 14–21:
- Only first-party pages can justify a change.
- Secondary sources, serials read from photos and stored (cached) copies produce flags only.
- No archives, no user-agent changes, no TLS bypass, and no API endpoints that need a session token.

The research prompt now states the stored-copy rule outright: a page WebFetch returns as a stored copy is marked "stored copy" in the issues and capped at medium confidence, so it is never graded "confirmed".

## Outcome

| | Museums |
|---|---|
| Changes from first-party pages | 11 |
| Descriptions only | 10 |
| Flags only, or presence level only | 24 |

**Changes:** Westfield 3345, Buffalo Naval Park 3230, North Atlantic 2707, NYSCI 3224, THK Müzesi 2633 (website), Wings of the North 3734, Chiran 4450, Iowa Gold Star 3745 (website), CAF DFW Wing 220, Wheeler AAF 299, Museo della Scienza Milano 4208.

**Descriptions only:** Musée Delta 2324, Gotland 2992, Tuulonen 3104, Mid America 3746, Boron 60, National WASP WWII Museum 177, Nicholas-Beazley 366, US Space & Rocket Center 659, National Infantry Museum 3291, Air and Military Museum of the Ozarks 365.

**Flags only, or presence level only:**
- **Stored copies only:** Arnold 3525, Shaw 3483, Hancock Field 3239, Hickam 297, Scott 3620, Eielson 3867, Niagara 3238, 185th ARW 3748, Kirtland 159.
- **Site has no aircraft list:** HSG 64 Laupheim 2255 (matched, no description), SM TAFE 2922, Keesler 3562, Malaysian Army Museum 512, Heartland 331, Kyiv WWII exhibition 5097, HEARTS 219 (photos), PMA Air Power Park 552 (one photo).
- **Site unreachable, blocked or gone:**
  - RFN Vidsel 3008: a hotel paragraph only; the museum is inside a military area.
  - Grimmen 2125: site frozen around 2017–19, hall closed.
  - Egypt Military Museum 6033: TLS certificate failure.
  - 188th Wing 2684: 502.
  - Kharkiv 5096: Cloudflare 521.
  - Freedom Museum USA 181: 503.
  - Museum of Missouri Military History 357: the listed domain now redirects to an unrelated legal-forms site.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 13 aircraft patches, 5 statuses, 2 museum websites (2633, 3745) |
| `*_descriptions_dec2026.json` | 51 descriptions. 2 wait on serial patches (2707), so apply them after the corrections. |
| `batch22_dbinternal_dec2026.json` | 2 fixes taken from records' own data |
| `batch22_presence_dec2026.json` | 241 presence rows: 32 confirmed, 64 listed, 145 reported. Every row expects the link to be `unverified`. |
| `batch22_deletes_dec2026.json` | 4 opt-in deletes |
| `batch22_missing_candidates_dec2026.csv` | 45 items the museums list that the DB lacks |
| `decisions/` | The user's 2026-12-10 decisions: see below |

Main changes:
- **North Atlantic 2707:**
  - Hudson 21021 becomes Hudson IIIA BW769, with alias T9422 (painted).
  - Canso 21022 gets CF-CRP and maker Canadian Vickers.
  - Beech 18 21023 gets CF-VPK, c/n CA110.
  - CF-101B 21024 gets 101065.
- **Museo della Scienza Milano 4208** (the museum's online catalogue, 604 aeronautical records):
  - Farman III 28469 is a c.1956 replica in storage, registered I-FARM.
  - Ni.10 28468 gets aliases NI 1467 and I-BORA.
  - Stratos 28472 gets maker Icaro 2000.
- **Chiran 4450:** both Ki-43s (28765, 28766) and the Ki-27 (28767) are replicas, per the museum.
- **Wings of the North 3734:** BT-15 26875 is under restoration; O-1A 26876 gets 51-12408 and aliases N5073Z and 11104.
- **NYSCI 3224:** the Mercury capsule 24583 is a full-size replica painted as Friendship 7.
- **Wheeler AAF 299:** the P-40 7991 is a film prop, per the garrison's Hawaii Army Weekly (1 Apr 2016).
- **Statuses:** Westfield Aer-Pegaso 25185 under restoration (on loan for it); Buffalo Rotorcycle 24288 in storage ("Currently Off Exhibit"); CAF DFW PT-17 7439 under restoration (extensive renovation, no rides).
- **Websites:**
  - THK Müzesi 2633: muze.thk.org.tr now serves only a donation page. The new address is the museum's page on the owner's site, thk.org.tr/ankara_parasut_kulesivemuze.
  - Iowa Gold Star 3745: iowagoldstarmuseum.org no longer resolves. The new address is goldstarmuseum.iowa.gov ("The Iowa Gold Star Military Museum").
- **DB-internal:**
  - A6M5c 28763 becomes completeness `section` (its own description: forward half only).
  - UH-1H 6995 loses the Cobra-family and Twin Huey aliases.

## Apply order

1. Corrections.
2. DB-internal fixes.
3. Descriptions.
4. Presence.
5. The deletes, only if approved.

## Decisions applied (user, 2026-12-10)

- **WASP 7166:** replaced in place by PT-17 N64905 with the museum's history; presence confirmed (`decisions/batch22_decisions_dec2026.json`, `decisions/batch22_decisions_presence_dec2026.json`). Dropped from the missing candidates.
- **Missouri Military History 357:** website cleared (`decisions/357_…_museum_dec2026.json`).
- **SM TAFE 2922:** already `access_type = restricted`, the most restrictive setting; museums have no other classification field. No change.
- **Grimmen 2125 → 2142:** museum 2142's domain etm-ruegen.de now redirects to oldtimer-museum-ruegen.de, so 2142 becomes "Oldtimer Museum Rügen" with that website. An-2 18023, Mi-2 18028, Mi-8 18027 and Il-14 18024 move from Grimmen to 2142. The attached NVA-Museum Rügen's own site shows the An-2 and Mi-2; the Mi-8 and Il-14 rest on airhistory.net. Grimmen keeps the MiG-21 479 and the Z-37 (`decisions/2142_oldtimer_museum_ruegen_dec2026.json`).
- **National Infantry Museum 25011:** H-34A deleted as a bad seed (same file as WASP).

## Decisions for the user (original list)

1. **Opt-in deletes (`batch22_deletes_dec2026.json`):**
   - 26878 Wings of the North Aeronca 7EC N4715E: the 2026 sweepstakes prize, not a collection aircraft; the board is selling it.
   - 7165 WASP Museum PT-19A N38992: a loan that ended; the museum's complete aircraft page says it has no PT-19.
   - 8407 Nicholas-Beazley NB-8G NC543Y: the museum shows one NB-8 (N583Y, 8408); N543Y was deregistered in 2013 and last owned privately.
   - 24289 Buffalo AGM-28 Hound Dog 59-2847: not on the complete yard list; one secondary source.
2. **Replace rather than delete:** WASP PT-18 7166 describes a different Stearman. The museum's Stearman is PT-17 N64905, bought Aug 2026 (WASP Nancy Nordruff bailed out of it on 28 Jul 1944). It is in the missing candidates.
3. **Museum records:**
   - Museum of Missouri Military History 357: the website field now points to an unrelated commercial site. No first-party replacement was found (Facebook only). Clear it, or leave it?
   - SM TAFE Jandakot 2922: a training hangar, not public (like Cranfield). Reclassify or remove?
   - Grimmen 2125: the An-2, Mi-8TB and Mi-2 went to NVA-Museum Prora; the Il-14 went to Oldtimer Museum Rügen (secondary). Neither museum is in the DB.
   - RFN Vidsel 3008: inside a military area; permit and guided tour only.
4. **Probably bad seeds or gone** (no evidence at the museum):
   - National Infantry Museum H-34A 25011: its source serial 54-2874 is the Fort Rucker H-34, and "CH-43A" does not exist.
   - Wings of the North AT-11 26874 and PA-12 26877: not on the complete list (FAA-only seeds).
   - Boron Kitfox N31LP and Pietenpol N22EZ: not on the complete collection page.
   - Musée Delta microlights 19177 and 19178: the museum's six-aircraft count adds up without them.
   - Gotland Lansen 22965 and Hkp 1 22970: absent from the 2025 guide.
   - Niagara F-100D 24479 and F-4C 24480: unmentioned, including in the 2024 air park article.
   - Shaw RF-4C: nothing after 2010.
5. **Identity questions:**
   - Milan C.205 28467: the museum's inscription reads MM9327; the DB has MM91818. Warbird Registry says MM91818 wears MM9327 markings, but its dates clash with the museum's 1966 acquisition.
   - 185th ARW F-84F 26990: the wing article says 52-9089; secondary sources back the DB's 52-6461 and place the real 52-9089 in Kansas.
   - Arnold F-15 26184: the base calls it an F-15C; the DB has F-15A 77-0068.
   - 188th Wing A-10 77-0216 and F-16 82-0970: A-model serials; press says C models.
   - Mid America UH-1 26983 is a Huey on loan from Iowa Gold Star (3745, 2015 post). Check for a duplicate or a return.
   - Egypt 6033: display serials clash with Almaza records (MiG-17 1901/1902, MiG-21 5001, Su-7 7751).
   - Iowa Gold Star A-7K 81-0073 may be the same airframe as a 185th ARW record.
   - Hickam 297: the base says four statics on O'Malley Blvd; the DB has five. F-15A 76-0018 may have gone to the Pacific Aviation Museum (article unreadable).
   - Scott C-21A 26666: not on the stored-copy airpark list; a "New Addition" photo could not be read. Check before any status change.

## Flags (no change made)

- **Arnold 3525:** the DB descriptions swap Main Gate and Gate 2 for all six aircraft. The F/A-18A is on loan from the NNAM.
- **185th ARW 3748:** F-16A 82-0928 wears the gold 50th-anniversary scheme with tribute tail 85-1565. Another ex-185th A-7D went to Siouxland Freedom Park in 2025.
- **Niagara 3238:** C-47J 24476 is named "Tonto". The RF-101C stands at the Walmore Road gate and is to move into the air park.
- **CAF DFW 220:** L-5 7440 is N57789, c/n 76-272 (secondary); "N5789" in the description is a typo.
- **Wheeler 299:** the P-40 restoration finished in 2016, not 2008 as the description says.
- **Milan 4208:**
  - The museum calls the Ni.10 a single-seater.
  - The Breda 15 story about Gaby Angelini is unsupported.
  - The Forlanini is a 3.5 kg 1877 model.
- **Space & Rocket Center 659:**
  - Saturn I SA-D5 9892 lists maker Chrysler, but SA-D5 was Marshall-built (general knowledge, not the site).
  - The A-12 page is now a 404.
- **Heartland 331:** UH-1M 8231 may be a QUH-1M (Aerial Visuals).
- **Malaysian Army Museum 512:** the Tebuan 8854 marking M22-05 conflicts with c/n 2201 M22-05 → N401AG (secondary).
- **Kyiv 5097:** NATO reporting names sit in model_name (Li-2, MiG-21, Yak-9).
- **Keesler 3562:** Muse Manor is being demolished, so the lawn locations may be stale.
- **Retry later:** Eielson "Conserving our heritage" (Article 383548); Kharkiv 5096.

## Checks

- **Dry run against https://airplane.museum:**
  - 26 PATCH and DELETE lines.
  - 49 descriptions to write; 2 skip until the 2707 corrections are applied.
  - No unexpected skips.
- **Presence rows:** checked offline against the 2026-12-10 live dump. All 241 would apply; the server dry run needs an API key. Stored-copy museums produce no "confirmed" rows.
- **Evidence:** archived in `data/verification_evidence/b22/` (45 facts files, 45 missing files, build notes, prompt).
- **Tests:** 89,572 passed.
