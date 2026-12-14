# Chrome pass — blocked base sites, 2026-12-10

Sites that refused automated fetching or returned only stored copies were read live in the user's own Chrome (no bypass: pages that showed TLS privacy errors or failed to load were left alone). Live first-party pages now count as evidence.

## Results

| Museum | Live evidence | Outcome |
|---|---|---|
| Scott 3620 | Airpark page (5 types) + photo page: C-21 added 28 Jan 2016 as the sixth aircraft | All 6 confirmed (type) |
| Arnold 3525 | Six-article series, Sep 2023 – Jan 2024 | All 6 confirmed; gates were swapped in all six descriptions → fixed. F-15: base says F-15C, DB F-15A 77-0068 (flag) |
| 185th ARW 3748 | Nov 2023 series with tail numbers | All 6 confirmed by serial. F-84F shows 52-9089 → alias (serial stays 52-6461) |
| 122nd FW 3663 | Heritage Park page | 6 confirmed by type, T-33 listed (site shows an F-80C). Flags: F-4C vs DB F-4E, A-10C vs A-10A |
| Grand Forks 3755 | Heritage Park page (2023) | All 7 confirmed by type. B-25 variant N → J. Flag: B-52C vs DB B-52G 59-2577. Missing: B-1B, AGM-28 |
| Townsville 2881 | RAAF page with serials | 5 confirmed (A4-285, A2-766, A85-403, A23-022, A3-55) |
| Andrews 3409 | 2023 article | JetStar confirmed; alias 89001 |
| Shaw 3483 | Captions 2010, articles 2012–2018 with serials | 6 listed (stale) |
| Hancock Field 3239 | Photo pages c.2010 | F-16 and F-86 listed. Flag: caption says F-16C, DB F-16A |

**Unreadable in Chrome too:** Hickam 297 (error page), Niagara 3238, Midland 182, Liberty 386 (TLS privacy errors), Vermont 3353, Wattisham 1842 (no page).
**No display list on the live site:** Eielson 3867 (2008 article body empty), Kirtland 159, Nellis 135, 119th Wing 3753, JBER 3861 and Vance 239 (articles 2014–2016 only).
**Not attempted:** Keesler 3562, 188th Wing 2684, Malmstrom 3843, RTAFA 583, Coffeyville 280, IWM 1817, batch 19 browser reads (172, 901, 2294, 3606).

## Files

- `chrome_corrections_dec2026.json`: 9 patches (6 Arnold descriptions, 2 aliases, 1 variant).
- `chrome_presence_dec2026.json`: 46 rows (37 confirmed, 9 listed); `expect` is each link's level in the 2026-12-10 dump. No row lowers a level.
- `chrome_missing_candidates_dec2026.csv`: B-1B and AGM-28 at Grand Forks.
- `facts_*.json`: the evidence, one file per museum.
