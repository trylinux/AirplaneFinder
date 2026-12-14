# X posts leads, verified -- 8 Dec 2026

Sections 1 and 2 of `X_POSTS_LEADS_DEC2026.md` checked against sources other
than the posts. Fixes: `scripts/fix_x_posts_leads_dec2026.py` (dry run by
default; `--apply` with AIRPLANE_API_KEY). The dry run was run against the live
catalogue on 8 Dec: 18 field fixes, 2 relinks, 8 new records, 5 new sources.
Nothing has been applied.

Two steps need an **admin** key: registering the new sources and removing the
two old exhibit links. With a readwrite key the script does everything else
and reports those two as failed, leaving each moved airframe linked to both
museums until the old link is deleted.

## Moves (relink)

| Record | Change | Evidence |
|---|---|---|
| 14544 Harrier T.4N XW268 | City of Norwich (1828) -> Norfolk and Suffolk Aviation Museum (1839); c/n 212007 | NASAM blog: arrived Flixton Friday 16 Oct 2026 |
| 370 SBD-4 10508 | Castle (43) -> USS Hornet (58), under_restoration | uss-hornet.org exhibit page (arrived Sept 2026, on loan from NNAM; fuselage and tail are 10508, wings from other aircraft); Vintage Aviation News |

XW268 keeps `under_restoration`: the blog confirms arrival, not where it stands.

## New records

| Airframe | Museum | Evidence |
|---|---|---|
| Hawk T.1A XX285, c/n 312110 | Yorkshire Air Museum (1883) | ukserials: "to Elvington Museum 09/2026"; a visitor review describes the delivery |
| BAC 1-11 510ED G-AVMO, forward fuselage | Gatwick Aviation Museum (1997) | Key.Aero: arrived 1 June 2026; National Museums Scotland's own removal page; airhistory photo at Charlwood 6 Nov 2026. Closes the Nov sweep's open item |
| FJ-2 132057, c/n 181-131 | USS Hornet (58) | Aerial Visuals dossier; eurodemobbed (noted Mar 2024); the museum's own post |
| F-11A 141821 nose, c/n 138 | USS Hornet (58) | Aerial Visuals; eurodemobbed |
| DC-9-32 N697BJ (ex N3510T, N926LG), c/n 47799 | Texas Air and Space Museum (173), in_storage | rzjets (bought 27 Sep 2016); spottingmode: belongs to the museum, not on display |
| King Air 200, no identity | War Eagles Air Museum (142) | Vanguardia, Record, ADN40: FBI donation, on show outside the main hangar from July 2026, two-year agreement. N287KA is a cloned registration, so it is an alias only |
| F-14A 162710, c/n 556 | Pueblo Weisbrod (305) | KRDO (arrived by 23 Sept 2026, permanent Navy loan); WEAR (left Pensacola 9 Sept). BuNo from one local account plus elimination: NNAM's other two Tomcats are 157984 and 161159 |
| Snoshoo SR-1 N34XM "Limitless", c/n SR-1004 | Udvar-Hazy (22) | NASM press release, Dec 2026; Aerial Visuals |

## Identity fills and corrections

| Record | Change | Evidence |
|---|---|---|
| 10164 DeLand F-14 | F-14A -> F-14B, BuNo 161426, c/n 436 | airhistory, F-14 Association, aviationmuseum.eu. The row called 161426 "uncorroborated"; five sources agree |
| 913 PCAM F-16N | BuNo 163271 (ex USAF 85-1372) | silverhawkauthor, rodbearden |
| 6015 NNAM PB4Y-2 | BuNo 66261, displayed as 66304 "V514" | silverhawkauthor, rodbearden |
| 6062 NNAM F7F | BuNo 80373 (F7F-3, ex N7654C) | rodbearden, airmuseums.co.uk |
| 6087 NNAM N1K2 | c/n 5128, painted 343-19 | airmuseums.co.uk, rodbearden |
| 6069 NNAM F-14D | BuNo 161159 | history.navy.mil. Not a lead; found blank while checking the Pueblo Tomcat |
| 21420 Shearwater CH-124 | CH-124A 12431 (ex RCN 4031), c/n 61-338 | CASPIR, ABPic photo 8 Aug 2022, Wikipedia, Litwiller |
| 30712 Madrid PBY-5A | tail DR.1-1 -> 46596; DR.1-1 and 74-21 become aliases; description rewritten | eurodemobbed (Apr 2026), airhistory (Aug 2026). It is an ex-US Navy aircraft painted as Spain's only PBY-5A, not a Spanish machine |
| 10264 Shannon DC-3 | N28AA, c/n 2239; N139PB is an alias | Aerial Visuals, airhistory. The post's N139PB is its 1978-88 PBA registration |
| 6425 MoF DC-2 | c/n 1368; aliases NC13711, N13711 | Vintage Aviation News, silverhawkauthor |
| 6426 MoF DC-3 | c/n 2245; aliases NC91008, N91008 | museumofflight.org, airhistory |
| 4418 Pima DC-10 | c/n 46501; aliases G-BELO, N183AT, G-GCAL, N10DC, N101AA | airhistory, airfleets, planelogger |
| 37939 Malta 1-11 nose | aliases G-BDAS, G-AXMH, G-OBWB; description rewritten | airhistory, planelogger |
| 8465 Liberty Tri-Motor | N9667 -> N9684, c/n 5-AT-40 | Vintage Aviation News (Oct 2026, first engine runs), Tri-Motor Heritage Foundation releases. No source found for N9667 |
| 1922 Hornet FM-2 | BuNo 55052 | eurodemobbed, Wikipedia |
| 1925 Hornet HUP-1 | BuNo 124915 | eurodemobbed, skytamer |

## Leads that needed no change

- **Fleet Air Arm Museum Pup (21913).** The lead was wrong. Museum 2858 is the
  Australian museum at Nowra, whose replica wears N5182's marks; the record
  already says so. The original is at RAF Museum Midlands (15835), also right.
- **Pima Sopwith Camel.** Already in the catalogue (5275).
- **OV-10B F-AZKM (19058).** The description already carries the 19 June 2026
  accident.
- **Fargo BT-13A (27011).** Already `under_restoration`. The serial 42-43103
  comes only from the post; the museum publishes none.
- **F-117A 85-0818, EAA PBY-5A N459CF.** Already right.
- **New Shepard booster.** Not added; say if boosters at NASM are in scope.

## Open

- **Krakow Sopwith Camel (30006), B7280.** Very likely right, but I did not
  get a page open that states it. One museum-page check, then a one-line PATCH.
- **CWHM Piper J-3 Cub.** The museum's own posts (9 Jul, 1 Oct 2026) announce a
  Hamilton-built Cub being assembled. No registration published, so not created.
- **Shearwater's second Sea King (21421).** Left blank: Wikipedia and CASPIR
  give 12401 in RCN colours, ABPic shows 12441 there in 2022, one list has all
  three.
- **Madrid PBY-5A operator_country.** Should become US with the tail change.
  Not in the script because I have not confirmed PATCH accepts that field.
- **USS Hornet roster.** The catalogue holds 12 rows; eurodemobbed lists 16
  serials there (124915 132057 136691 138349 141821 143703 147034 148999 149021
  150553 153879 158137 160599 162689 55052 69375). It needs a top-up, and the
  TBM-3E is disputed (Wikipedia 85560, eurodemobbed 69375).
- **Texas Air and Space Museum.** Wikipedia cites 11 on display and about 30
  in store in Aug 2025; the catalogue has 10 rows.
- **C-2A 162167.** Waits on a Museu Aeroespacial Paulista record (section 3).

## Tooling note

`source_exists()` in `fix_x_posts_dec2026.py` asks `/api/v1/sources?q=<slug>`,
which returns the 20 shortest-named matches. A short slug such as `museum-22`
or `museum-26` is crowded out by `museum-22xx`, reads as unregistered, and its
citation is skipped with a warning. The new script loads the whole registry
once instead. Worth checking whether the 1 Dec run dropped any citations.
