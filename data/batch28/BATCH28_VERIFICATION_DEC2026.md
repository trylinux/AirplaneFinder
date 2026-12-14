# Batch 28 verification: December 2026

Batch 28 covers 45 museums with a website (39 with 3 aircraft, 6 with 2). Data comes from the exhibits dump of 2026-12-10 (`exhibits_dec10h`). The rules are the same as batch 27.

Many agents in this batch could not use WebFetch: an approval prompt went unanswered and the tool would not re-ask until the user writes again. Sites that also refused plain curl are therefore unverified and on the retry list.

## Outcome

**Changes from first-party pages:**
- Rochester airport 3231
- Franklin Institute 3176
- Museum of Flight Rome GA 3295
- Museum of Flight Dallas GA 3294
- Tellus 3297
- Millville AAF Museum 3383
- NC Transportation Museum 3439
- Atterbury-Bakalar 3609
- Yamato Museum Kure 4449
- CAF Utah Wing 121

**DB-internal fixes only:** Postal Museum 3393, North Louisiana 3508, Kentucky Science Center 3520, Yushukan 4447, sora Kasai 4466, Arsenal Park 4905.

**Unverified, retry (blocked, unreachable, or WebFetch approval unanswered):**
- Postal Museum 3393
- Hnjótur 3139 (TLS)
- Utti 3113 (Cloudflare)
- Sampson 3236
- Beijing Military Museum 4003
- St Cloud AASF 3740
- sora Kasai 4466
- Freedom Protection Peace Museum 4476 (connection resets; page `contents.do?key=886`)
- Zambia AF HQ 6117
- Mojave 81
- 152nd AW Reno 137
- Winnemucca 139
- Hawthorne Ordnance 140 (TLS + 403)
- Atlantic City ANGB 3399

**Unverified, no aircraft list on the site:** Greenville MS 3523, Tallapoosa 3315, Kentucky Science Center 3520, Avioane Craiova 4917, Darius birthplace 4981, Parque de las Ciencias 6241, Flight Path 77, Chehalis VMM 116.

**Closed:** Panzermuseum East 3075 closed on 18 Oct 2026 and its collection is for sale (homepage). Nothing was changed; see decisions.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 8 aircraft patches, 4 statuses |
| `*_descriptions_dec2026.json` | 24 descriptions (3 dropped: secondary stored copies or photo-read) |
| `batch28_dbinternal_dec2026.json` | 11 fixes from records' own descriptions |
| `batch28_presence_dec2026.json` | 122 rows: 14 confirmed, 22 listed, 86 reported |
| `batch28_deletes_dec2026.json` | Empty: no museum said an aircraft is gone |
| `batch28_missing_candidates_dec2026.csv` | Missing candidates |

## Main changes

**Identity:**
- **Dallas F-14:** BuNo 164346, name "Sweet Little Miss".
- **Dallas BTD Destroyer:** XBTD-2 aliases dropped, BTD-1 added (museum says BTD-1).
- **Rome GA C-45:** variant H.
- **CAF Utah N2S-5 N1387V:** c/n 75-8291 (museum's own history page).

**Replica:** Rochester Taylor Chummy, Tellus Mercury capsule, NC Transportation Museum Wright Flyer.

**Completeness:** Millville C-47 becomes cockpit (restored nose section on a trailer).

**Status:**
- Franklin Institute Wright Model B → in_storage (Franklin Air Show gallery permanently closed).
- NC Transportation Museum Piedmont DC-3 → on_display (in the Back Shop during cosmetic work).
- Atterbury-Bakalar C-119 → on_display (1992–2022 restoration complete).
- Kure Satellite F1M replica → on_display. **It leaves display on 20 Dec 2026**; recheck after that.

**DB-internal:**
- Replica flags: Rochester Curtiss Pusher 24414, Postal Museum DH-4 25574, Kentucky Sellers 26161, Kure E16A 29379 and F1M 29380, sora Kasai N1K2-J 29565 and B5N1 29566.
- North Louisiana UH-1H 26043: Cobra and Twin Huey aliases dropped.
- Yushukan Zero 29644: "三菱4240" moved from tail_number to c/n 4240.
- Arsenal Park IAR 93 31592 and 31593: variant A → MB.

## Decisions for the user

**1. Held**
- Panzermuseum East 3075: closed, collection for sale. Delete, keep, or relink once buyers are known?
- Sampson T-33 24690 likely duplicates 24687 (51-8604).
- Kentucky Bushby 26160 likely duplicates 26159.
- Darius birthplace 32225/32226/32227: OSM shapes with no aircraft type, almost certainly farm buildings. Bad seeds; delete only on your say-so.
- Rzeszów Iryda 30212/30213: not on the museum's complete exhibit list; possible bad seeds and a duplicate pair.
- Craiova IAR 93 31596 and 31597: their own descriptions put them at the Flight Test Centre and ARPIA, not the works display.

**2. Flags**
- Flight Path LAX DC-3 N760 and T-38 N963NA: absent from the July 2026 museum map; possibly gone.
- LZN Wrocław MiG-21 29839/29840: variants look swapped (secondary sources and c/n formats).
- Millville C-47: stencil reads C-47B 43-48332 (photo) vs DB R4D-6 50837.
- Hawthorne HUP-1 6664: status under_restoration but its own description says displayed outdoors.
- 152nd AW: F-101B 6699 serial vs ex-RCAF 17483; F-4C 6700 may be RF-4C.
- Winnemucca UH-1H 6702: 66-16654 vs 69-16654.
- Balloon Museum: only the Jules Verne gondola is on display; Cherokee II 6703 is a loan last seen in 2011.
- CAF Lobo PT-26 6706: one caption says PT-26A.
- McAllister Sceptre 5679: manufacturer "Roberts" is the designer; builder was Hill / Cascade Wind Machines.
- Perrin AFB site (perrinafbhistoricalmuseum.org) carries injected casino spam. Worth reconsidering the link.
- Utti Mi-1 vs SM-1; Atlantic City F-100F vs QF-100D.
- Rochester, Yushukan, Kure, Rzeszów, Arsenal Park: various type-level matches with serials only from secondary sources.

**3. Rule question (still open):** may agents read a site over plain http when https fails only on the certificate? Affects PEI 2745, Nhill 2930, and now Hawthorne 140.

## Checks

- **Dry run against https://airplane.museum:** 12 PATCH lines for corrections, 11 for DB-internal; no errors.
- **Presence:** 122 rows checked offline; all match `exhibits_dec10h` on id, aircraft and museum.
- **Tests:** 90,006 passed.
- **Evidence:** `data/verification_evidence/b28/`.
