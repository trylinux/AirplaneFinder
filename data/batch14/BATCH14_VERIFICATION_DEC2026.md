# Batch 14 website verification — December 2026

45 museum records (44 museums; 2724 is a second record of Shearwater, 2705). Every change comes from the museum's own page. Every file was dry-run against the live site on 2026-12-08 with no SKIPs or errors. Tests: 89,398 passed.

## Files

| File | Content |
|---|---|
| 21 × `<id>_<slug>_corrections_dec2026.json` | 46 aircraft patches, 6 exhibit statuses, 1 museum patch (Ishikawa website) |
| 21 × `<id>_<slug>_descriptions_dec2026.json` | 147 descriptions (replace shorter text only) |
| `batch14_deletes_dec2026.json` | opt-in: 17727 RK-9 (duplicate of 16880 at Deutsches Technikmuseum Berlin); 16880 gets c/n 353 after the delete |
| `shearwater_2724_merge_dec2026.json` | 12 duplicate deletes, 11 survivor patches (held until their delete), 4 relinks 2724 → 2705 |
| `6245_vpaf_hanoi_tailfix_corrections_dec2026.json` | 37650 tail "Phantom II" → null |
| `1887_hooton_park_aliasfix_corrections_dec2026.json` | 15151 drop alias KL110 (the RAF Museum's Hoverfly) |
| `batch14_missing_candidates_dec2026.csv` | aircraft the museums show that the DB lacks |

Apply each corrections file before its descriptions file. 2138 17726's description is skipped until its tail fix lands.

## Decisions for you

1. **Shearwater merge.** Museum 2724 duplicates 2705. Survivors in 2705 take the serials from the 2724 records. Four 2724 records have no match in 2705 and are relinked, but the museum's list doesn't confirm them: 20310 CT-133 133618, 20311 CF-5D 116832, 20316 TBM 85861, 20322 CH-124 4044 (possibly a bad seed). Once 2724 has no aircraft, `DELETE /api/v1/museums/2724`.
2. **RK-9 Grasmücke (17727).** The Lilienthal Museum owns it but says it is on display in Berlin. Berlin already has it as 16880. Location wins, so delete 17727.
3. **Tomorrow's Aeronautical Museum (66).** The site is compromised with pharmacy spam. Decide whether to keep the website link. Six records (3599–3602, 3609, 3610) look like the flight school's rental fleet.
4. **Simulators and mock-ups** in the missing CSV (WMoF Link C-3 trainer, RP-99 mock-up): add only if the catalogue takes them.

## Unverified (no changes made)

No official site, or unreachable: 1399, 1237, 2790, 578, 6245, 1238, 2723, 805, 2825, 2546, 2276 (JS challenge), 2637, 4354, 4205 (self-signed cert), 3487, 448, 244, 2855 (HARS publishes no Parkes list).

**Retry later:** Hooton Park 1887 and IAF Tech School 2438 (proxy 502 / DNS), Iowa 3743 (TLS reset), Goa 1651 (official Navy page unreachable: indiannavy.nic.in/content/revamped-museum-goa-dedicated-aviation-enthusiasts).

## Flags (not changed)

- **3013 Ålleberg:** 23057 Weihe. The museum bought D-1943 in October 2025 and the DB record predates that, so there may be two airframes.
- **2855 Parkes:** 21995 AH-1P 76-22592. HARS describes 76-22598 (at Albion Park). Which Cobra, if either, is at Parkes is unconfirmed.
- **97 WMoF:**
  - 1931 F-86: build year 1952 vs the FY55 serial.
  - 1932, 1933, 1934: serials not on the museum's pages.
  - 1936 JB-1 is the piloted glider, not the JB-1A.
  - 1941 YF-23 is on loan from NASA.
- **58 USS Hornet:**
  - 1927 T-28B 529263 is outside the T-28B BuNo range (a secondary source says 138349).
  - 39169 F-11A description has the history in the wrong order.
  - Six type-only pages give no BuNo.
- **124 Legacy Flight:** 6615 Tracker. The museum says S2F-1; the DB has model S-2, variant F. Left alone so the type-library match doesn't break.
- **3613 Air Classics:**
  - 26568, 26570, 26572 and 26577 are not on the museum's list.
  - 26576 may duplicate 26575 (the museum lists one UH-1H).
- **4454 Ishikawa:**
  - 28896 builder is wrong.
  - 28895 X-2 is an RC model.
  - 28883 serial 8101 vs a 1983 build.
- **2138 Lilienthal:** 13 missing reproductions.
- **2267 MAPICA:** 7 records not on the current list (19007, 19009, 19011–19013, 19015, 19016).
- **2067 Jet Age:**
  - 15185 and 15189 are not on the site.
  - 15189 has a wrong "Vampire T11" alias.
- **1997 Gatwick:** 14966 Sea Hawk may be XE489.
- **4701 Ovar:** fin and code numbers read from photos (30338, 30339); 30342 is a Sintra aircraft.
- **4700 Alverca:** the MF.4 replica may be at Sintra.
- **701 NAS Jacksonville:**
  - 10194 EA-6B serial conflict.
  - Markings differ from the museum on 10193, 10199 and 10204.
- **Cross-museum leads:**
  - 448 8821 Ki-79 (may have moved to Dirgantara Mandala).
  - 2790 20942 CT-134 (likely at Frankford).
- **Systemic alias junk:** "Super Hornet" on legacy Hornets, "Kurnass" on US F-4s, "Sea Vampire" on land Vampires (2825 20595). This needs a DB-wide alias cleanup pass.
