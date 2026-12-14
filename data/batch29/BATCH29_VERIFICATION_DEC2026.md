# Batch 29 verification: December 2026

Batch 29 covers 45 museums with a website, all with 2 aircraft each. Data comes from the exhibits dump of 2026-12-11 (`exhibits_dec11`). The rules are the same as batch 28.

## Outcome

**Changes from first-party pages:**
- CAF Mile High Wing 309
- McDonnell Prologue Room 355
- Flying Leatherneck 271
- Mitchell Gallery of Flight 720
- Cu Chi Tunnels (Ben Duoc) 651
- Espaço Cultural da Marinha 866

**DB-internal fixes only:** Boeing Park 369, Missouri History Museum 353, Museum Angkut 463.

**Unverified, retry (blocked or unreachable):**
- NAS Fort Worth JRB 198 (navy.mil 403)
- TriStar Experience 361 (TLS handshake)
- Missouri History Museum 353
- Basilio Fernando AB 546 and Danilo Atienza AB 547 (paf.mil.ph, stored copies only)
- Mansfield Lahm ANGB 405
- Museum Angkut 463
- Binh Phuoc Provincial Museum 654 (domain may be dead)
- Truax Field 115th FW 725 (Akamai 403)

**Unverified, site never mentions the aircraft:** Skiatook 252, Brownwood 213, Sweetwater 216, Greeley 326, Boeing Park 369, Camp Perry 407, Classic Aircraft Corvallis Annex 772, Ghana Armed Forces Museum 854, Sci-Bono 688, Wisdom King 569.

## Files

| File | Contents |
|---|---|
| `*_corrections_dec2026.json` | 5 aircraft patches, 3 statuses |
| `*_descriptions_dec2026.json` | 26 descriptions (6 dropped: photo-read, stored copy, secondary registry, filename-only name) |
| `batch29_dbinternal_dec2026.json` | 3 replica flags from records' own descriptions |
| `batch29_presence_dec2026.json` | 90 rows: 14 confirmed, 17 listed, 59 reported |
| `batch29_deletes_dec2026.json` | Empty |
| `batch29_missing_candidates_dec2026.csv` | 48 candidates, 41 of them Flying Leatherneck |

## Main changes

**Status:**
- **Flying Leatherneck F/A-18A 161749 → in_storage.** The museum is closed until it opens at Great Park in 2028; the collection is at Hangar 297, and the museum is fundraising to restore this Hornet.
- **Flying Leatherneck F-5 → under_restoration.** The June 2026 newsletter says it was reassembled and restoration is starting.
- **Espaço Cultural da Marinha AF-1 Skyhawk → on_display.** The Navy's page lists it as a ticketed attraction.

**Replica:** Prologue Room Mercury and Gemini (Boeing: full-size engineering mockups); Mitchell Gallery Curtiss Pusher N1911D ("authentic reproduction", 1974).

**Identity:** Mile High Wing SNB-5 gets alias USN 39265; Cu Chi C-130 gets tail number 005.

**DB-internal:** replica flags on the Boeing Park YAV-8B mockup 8315, the Missouri History Museum film "Spirit of St. Louis" 8395, and the Museum Angkut 737 mock-up 8812.

## Decisions for the user

**1. Catalogue-wide alias clean-up (recommended, not in this batch).** Bulk aliases carry other types' names. 668 of 729 UH-1 records have AH-1 Cobra-family and Twin Huey aliases. Seen this batch: Kurnass on an F-4D, Prowler on an A-6E, Super Tiger on an F-11A, Stratolifter on a KC-135A, Freedom Fighter / Tiger III / Skoshi Tiger on an F-5E, Super Hornet on an F/A-18A, Fennec / Nomair on a T-28A, Kansan / Navigator on an SNB-5. Fixing these per museum would mean hundreds of patches; one pass over the alias generator is the right fix.

**2. Held**
- Classic Aircraft Corvallis Annex 772: the parent site never mentions an annex. Its F-104 10402 and MiG-21 10403 may duplicate the Hillsboro fleet.
- Flying Leatherneck F-5 38494: the museum confirms an F-5 Tiger II but none of the description's specifics (73-0932, ex-RSAF, VMFT-401 repaint, 14 May arrival). Possibly fabricated; rewrite or strip.
- Flying Leatherneck missing list: 41 aircraft. Worth a dedicated import pass rather than the candidates CSV alone.
- Oregon Military Museum: add F-4C 64-0777 "Triple 7" (on display since 2 Jun 2026; not elsewhere in the DB). O-1A 10450 has no evidence and may be a bad seed record.

**3. Flags**
- TWA Museum 707 8420: no airframe on site, only cabin and cockpit trainers; model_name "Stratoliner" is the Boeing 307 name.
- Historical Aircraft Squadron L-5 8462: privately owned, not on the site; possibly confused with the squadron's Stinson 10 Voyager (missing candidate).
- Rocky Mountain Wing J-3 8014: description says "flown as an L-4" but it was built in 1946.
- Cu Chi C-130 9539: museum says built Oct 1970 (doesn't fit C-130A); 56-476 identity may clash with Ta Con.
- Truax AH-1F 10354: possible bad seed; F-16A 10353 Madison vs Volk Field still open.
- Wisdom King Hughes 369D 9065: variant "Cayuse" is the OH-6A name.
- Ghana museum 854: operator names it Kumasi Fort and Military Museum.
- Port Arthur UH-1H 7432 may have been built as a UH-1D; Amarillo F-100D may be a QF-100D (both secondary).
- AWDT C-47 7567: description states Turkish service as fact; the team calls it possible.

## Checks

- **Dry run against https://airplane.museum:** 8 corrections PATCH lines, 3 DB-internal; no errors.
- **Presence:** 90 rows checked offline; all match `exhibits_dec11`.
- **Tests:** 90,006 passed.
- **Evidence:** `data/verification_evidence/b29/`.
