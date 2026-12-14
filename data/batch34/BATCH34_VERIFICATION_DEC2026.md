# Batch 34 verification: December 2026

Batch 34 covers 45 museums with a website, each with 1 aircraft. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11e`). The rules are the same as batch 33.

## Outcome

**Confirmed from first-party pages:**
- Woolaroc 232
- Merville Battery 269
- Amelia Earhart Hangar 276
- B-29 Doc 277
- Kansas Museum of History 281
- Nebraska VVM 328
- Saint Louis Science Center 356
- NASA Glenn 388
- Permian Basin VVM 217
- Henderson Park 218
- Pottawatomie County VM 251
- Pioneer-Krier 283
- Emporia 294
- James J. Eagan Center 375
- The Roasterie 383
- Grimes Flying Lab 391

**Present per stored copy, photo or secondary source only (no description written):**
- Post 521 210
- WaKeeney F-14 290
- Costilla County 318
- Spanish Peaks VCLC 323
- Rosecrans ANGB 364
- Cimarron Field 234

**Not on site:** Wings Over the Rockies Exploration of Flight 304 (held; see below).

**Unverified, retry:**
- Western Slope VWMP 319 (website hijacked)
- US Army Museum of Hawaii 300
- Mahaffey Complex 363

**Unverified, site never names the aircraft:**
- Lavaca County 211
- Del Valle HS 212
- Hale County Airport 215
- Post 430 Odessa 221
- Post 224 Dumas 222
- Window on the Plains 223
- Elk City 246
- Tulsa Tech 265
- Autry Tech 266
- High Plains Museum 288
- Riverside Park 291
- Dodge City 292
- Kauai Veterans Center 301
- USS Bowfin 302
- Cripple Creek 320
- Homelake VCLC 324
- Montrose 325
- Freedom of Flight 367
- VFW 5077 376

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 2 aircraft names, 3 websites (1 cleared) |
| `*_descriptions_dec2026.json` | 12 descriptions |
| `batch34_dbinternal_dec2026.json` | 1 replica flag |
| `batch34_presence_dec2026.json` | 44 rows: 8 confirmed, 12 listed, 24 reported (1 already unverified) |
| `batch34_deletes_dec2026.json` | Empty |
| `batch34_missing_candidates_dec2026.csv` | AIM-7 (Pottawatomie, missile); 1946 Funk two-seater (Kansas Museum of History lobby) |

## Main changes

**Names:**
- Merville Battery C-47A 58 → "The SNAFU Special" (museum page; the aircraft's own site gives C-47A-80-DL 43-15073).
- The Roasterie DC-3 8416 → "Betty" (owner's About Betty page).

**DB-internal:** High Plains Museum Purvis-Wilson helicopter 7746 gets is_replica, because its own description says it is a 1976 replica.

**Websites:**
- Kansas Museum of History 281 → kansashistory.gov/museum (kshs.org redirects there).
- High Plains Museum 288 → goodlandks.gov museum page (highplainsmuseum.org redirects there).
- Western Slope Vietnam War Memorial Park 319 → **cleared**. field-of-dreams.org (all four http/https and www/bare variants) redirects to an unrelated gambling login page, and there is no first-party replacement.

**Descriptions:** Kansas Museum of History Longren No. 5: the new text replaces the unsupported "moved to floor level in November 2025" claim. The museum's FY2023 report says it was lowered only for cleaning, to be rehung.

## Decisions for the user

**1. Held**
- Wings Over the Rockies Exploration of Flight 304, SNJ-5 8196:
  - the exhibit page now returns 404;
  - the location's exhibit index lists no aircraft;
  - a stored copy describes a privately owned aircraft.
  - It is a delete or move candidate, not put in the deletes file.
- Window on the Plains 223, F-84F 7434: its own description says American Legion Post 224 (MID 222, same town) displays it. Relink to 222?
- Pioneer-Krier 283: the About page (2017) names only the "Flying Chipmunk" (gone to the Air Power Museum, Blakesburg) and the "Great Lakes". Is the "Great Lakes" the Acromaster N5400E 7908? A phone call would settle it: 620-635-2227.

**2. Flags**
- Post 430 Odessa T-33A 7436: the description says Schlemeyer Field, but the post is at 2701 E 8th St. It also carries Navy BuNo 156080, which is odd for a USAF T-33A.
- Post 521 F-4D 7457: the serial 65-0777 is read from a photo. It wears a Thunderbird-style scheme.
- WaKeeney F-14A 7924: the town page (stored copy) shows it on display; the DB says under_restoration after 2017 hail damage. DB status kept.
- Costilla County T-33 8015: secondary sources conflict, 57-6560 against TV-2 BuNo 138064 / 53-5665. If the TV-2 is right, the variant is wrong.
- Western Slope Huey 8148: tail 70-16329, but the description says it is painted as 68-16307.
- Cimarron Field PT-26 7501:
  - the museum page (stored copy) gives N9279H;
  - it looks airworthy and private, but the DB says under_restoration;
  - the description says PT-26 was flown at Cimarron, while the homepage names the PT-19;
  - the museum city is Edmond, but the DB says Yukon.
- High Plains Museum 7746: the description says "1909-patented"; the city page says the patent was filed in 1910.
- Freedom of Flight T-33 8323: the description says it was donated in 2021, but the Joplin Globe says it was bought at auction in Oregon in 2013. It is temporarily outside the former Joplin terminal, with the pedestal still to come.
- The Roasterie DC-3 8416: a secondary source (stored copy) gives C-47A 43-15982 / N838M; NC5931 is its display marks.
- NASA Glenn Apollo 8525: the variant is CSM, but only the command module is displayed.
- James J. Eagan F-101F 8391: the marker transcription reads "56-259", against 58-0269.
- B-29 Doc 7658: N69972 is not on the museum site.
- Amelia Earhart Hangar Electra 7645: c/n 1042 and N1602D are not on the museum site.

## Checks

- **Dry run against https://airplane.museum:** 6 PATCH lines (3 websites, 2 names, 1 replica), 0 SKIP. Descriptions: 12 to write, 0 skipped.
- **Presence:** 44 rows checked offline; all match `exhibits_dec11e`.
- **Tests:** 90,030 passed.
- **Evidence:** `data/verification_evidence/b34/`.
- **Housekeeping:** batch33_deletes note corrected (said "Batch 32").
