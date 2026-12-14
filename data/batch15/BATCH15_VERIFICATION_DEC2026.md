# Batch 15 website verification — December 2026

This batch covers 49 museums: the next 45 by size, plus retries for Hooton Park, IAF Tech School, Iowa and Goa. Every change is sourced from the museum's own pages, or from its owner's official pages: the Commemorative Air Force for CAF SoCal, and the National Museum of Nature and Science (kahaku.go.jp) for Hirosawa.

All files were dry-run against the live site on 2026-12-08. There were no SKIPs or errors. Description skips occur only where a record's tail is set by its corrections file. Tests: 89,401 passed.

**New in this batch: `is_replica` and `completeness` (main PR #32).** Replicas are now marked with `is_replica: true`, not a "replica" alias. Partial airframes get `completeness` (cockpit / fuselage / section / wreckage).

## Files

| File | Content |
|---|---|
| 27 × `<id>_<slug>_corrections_dec2026.json` | 53 aircraft patches, 10 exhibit statuses, 5 museum website patches |
| 27 × `<id>_<slug>_descriptions_dec2026.json` | 147 descriptions (replace shorter text only) |
| `batch15_deletes_dec2026.json` | opt-in, DB-internal duplicates: 38343 (Tiger Moth SR26 = 10820), 10823 (AB.205A 6082 = 38346), 34893 (Mi-2 painted marks CCCP-20019 = 34898). Each survivor is patched after its delete. |
| `batch15_dbinternal_replicas_dec2026.json` | `is_replica` on 26961 Nieuport 17, 2002 Wright 1902 Glider and 6777 X-37B. Each record's own description says it is a replica. |
| `batch15_missing_candidates_dec2026.csv` | aircraft the museums show that are not in the DB |

## Website changes (museum record)

- **2725 Greenwood:** none on file → https://www.gmam.ca
- **3968 1 Wing Historical Centre:** none on file → https://1winghistoricalcentre.be/
- **2995 Jämtland:** none on file → https://www.flygolotta.se/
- **2269 Morbihan:** .com → https://www.morbihan-aero-musee.fr (the old site announces the move)
- **1999 Solent Sky:** solentskymuseum.org now redirects to unrelated sites (checked by curl) → https://www.solentsky.org
- **Not changed, flagged:**
  - **2803 Tiger Boys:** the old domain now goes to a streaming site; no change, since the record holds no website.
  - **2438 IAF Tech School and 1887 Hooton Park:** dead in both batches; your decision.
  - **1366 Torzhok:** the official page https://344cbpaa.mil.ru/muz exists but is unreachable.

## Decisions for you

1. **3517 Don F. Pratt Museum closed for good on 22 Nov 2024** (official Army page). Its successor, the Tennessee Wings of Liberty Museum in Clarksville, opened 15 May 2026, and its aircraft park is not built yet. All 14 aircraft are likely stale. The record also has state TN with a KY ZIP (42223). Recommend: mark the museum closed now, and relink aircraft once the new museum names them.
2. **3601 26462 Laird LC-DW "Solution"** is not in the Henry Ford collection. Its only Laird is the 1915 "Boneshaker", so the identity is likely wrong.
3. **1809 Navy Wings:**
   - 15391 Sea Vixen XP924 was offered away in 2022, possibly to a Bournemouth museum.
   - 15395, 15396, 15398 and 15399 are not on the Navy Wings site or are privately owned, so they are probably not this museum's.
4. **3228 24726 J-4A** is for sale and kept in a private hangar, so it is not on display.
5. **Simulators and missiles** in the missing CSV: Link trainers, the Argus crew trainer, Long March 4, Nike Hercules.

## Permission timeouts: re-run with WebFetch approved

The museum blocks curl and the WebFetch permission prompt went unanswered:
- 706 Hampton Air Power Park
- 576 CATC Bangkok
- 76 California Science Center
- 144 NM Museum of Space History
- 716 Wisconsin National Guard Museum
- 1356 Gatchina (VK)
- 4456 Hirosawa (own site; the owner's pages were used)
- 192 Sheppard (heritage page)

## Unverified (no changes)

- **No official list:** 1373, 1088, 6165, 6202, 2722, 1480, 5249, 1326, 2803, 3517.
- **Site unreachable or TLS failure:** 2438, 1887, 3743, 1651 (retries; drop them from future retries), 4107 Viterbo (official esercito.difesa.it page found, TLS failure; retry).

## Flags (not changed)

- **3396 Delaware:**
  - 25582 is "TB-25N" in the DB; the museum calls it a B-25J (rebuilt to J in 1986).
  - Only one of the three Tiger Moths is shown.
  - Lim-5 25593 and Lim-6R 25594 are never mentioned (bad seeds?).
- **61 CAF SoCal:**
  - 1864 SNJ-4: the museum's pages disagree on the c/n.
  - 1858 PT-19A is privately owned.
  - 1869 Bf 108 is unconfirmed.
- **3601 Henry Ford:**
  - 26456 Flivver tail "268" was skipped because it clashes with another Flivver.
  - 26463: N965Y / c/n 040 may belong to another Vega.
- **2725 Greenwood:**
  - Two CT-133s (20328, 20329) but one on the site.
  - 20330 CT-114 is never mentioned.
  - 20334 Bolingbroke: the site contradicts itself on status.
- **2000 FAST:** loans not in the DB: XS420, XW566, ZD280.
- **1999 Solent Sky:**
  - 16068 and 16076 are fuselage-only.
  - 16069 Vampire XD596 is stale.
  - Skeeter G-APOI is a second airframe.
- **3023 Västerås:**
  - J 32 B/E variant, Hkp 3 B/C variant.
  - Three Viggens, but one museum entry.
  - 23099 Sk 25 is owned by Malmslätt.
- **2995 Jämtland:**
  - J 32B vs E.
  - 6 Viggen records vs 5 plus 2 cockpits.
- **3095 Karjalan:** 23520 FM-50 is only on the old (commented-out) list; it may have left.
- **3437 NC:** the 25749 Flitfire values come from the museum's Flitfire page, whose text is set in images. This is museum-authored text, not a serial read off a photo of the aircraft.
- **4204 Piana delle Orme:** all serials are photo-read, so no changes.
- **3603 Wurtsmith:** 26484 L-4 and 26487 J-3 may be duplicates.
- **3515 Swift:**
  - Seven member Swifts are privately owned per the museum's 2013 registry.
  - 26116 full_designation "T-35YT-35" is malformed.
- **158 Holloman:** 6730 F-4C may have moved to the Gateway Freedom Monument (2026 article unread).
- **192 Sheppard:** likely GITA trainers, not displays: 7373, 7374, 7376, 7377, 7379, 7380, 7381.
- **4932 Sofia:** the MiG-19 and the 6 missing aircraft are likely at the Krumovo branch.
- **Cross-museum:**
  - 2722 Cold Lake: the museum's separate airpark (coldlakemuseums.org) may not be in the DB.
  - 3223 C-97 "section" guess is unsupported.
- **DB-internal, for the completeness pass** (records marked complete but only a section):
  - 15148, 15150, 15153, 15162 (Hooton)
  - 11358 (Campo de Mayo)
  - 11871 (Ivanovka)
  - 16068, 16076 (Solent)
  - 14843 (FAST)
- **Alias junk (systemic):**
  - Cobra/SuperCobra on UH-1s
  - T-33 names on PV-2 28480
  - Vega Gull on Proctor 15154
  - DH.100/DH.113/Sea Vampire on Vampire T.11 15163
  - Super Hornet on F/A-18A 2000
