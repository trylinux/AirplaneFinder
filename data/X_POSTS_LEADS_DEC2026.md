# X posts lead sheet -- 8 Dec 2026

Source: `posts.csv` (9,987 posts, 4 Jun - 8 Dec 2026, 4,732 authors) and `accounts.csv`,
compared against the live catalogue (6,222 museums) on 8 Dec 2026.
**Nothing here has been applied.** Every row is a lead: X posts are a pointer to a source, not a source.
Rows marked first-party come from the museum's own account. Follows `X_POSTS_CHECK_DEC2026.md`.

## Yield

- 243 posts (2.4%) carry a serial: 269 serial mentions over 185 distinct serials.
- 161 mentions already agree with the catalogue (same airframe, same museum).
- 43 match an airframe filed at a different museum name. All but two are extraction noise (a post listing several museums, 'Museum of Flight' for the National Museum of Flight, history posts). The two real ones are XW268 and the Pup N5182.
- 65 are not in the catalogue by that serial. About a third are real (below); the rest are crashed aircraft, flight numbers, hashtags and airliners in the background.
- `museum_named` holds 1,420 distinct strings; about two-thirds of posts map straight onto a catalogue museum. After alias and transliteration matching the genuine gaps come to about a dozen museums.
- The `aircraft_type` and `museum_named` columns are regex extractions and are wrong often enough ('Republic WE', 'Beechcraft King', 'Eagles Air Museum') that they cannot be used unread.

## 1. Moves, arrivals and status changes

| Airframe | Lead | Source | Post |
|---|---|---|---|
| Harrier T.4N XW268 | Catalogue: City of Norwich Aviation Museum, under_restoration (aircraft 14544). Arrived Norfolk & Suffolk Aviation Museum, Flixton (museum 1839) Oct 2026. Relink. | first-party | [@FlixtonMuseum 2026-10-22](https://x.com/FlixtonMuseum/status/2113255413105709520) |
| BAC 1-11 G-AVMO forward fuselage | Arrived Gatwick Aviation Museum (1997), Jul 2026, image credited to the museum. Closes the Nov news-sweep open item that rested on a reader comment. New record. | FlyPast | [@FlyPastMag 2026-07-12](https://x.com/FlyPastMag/status/2076338847068140028) |
| Hawk T.1 XX285 | Transferred RAF Shawbury -> Yorkshire Air Museum (1883), Sep 2026. Not in catalogue. New record once confirmed. | enthusiast | [@Destroye83 2026-09-10](https://x.com/Destroye83/status/2098130876865339467) |
| SBD-4 BuNo 10508 | On loan from NNAM to USS Hornet (58) for restoration; wings Sep, fuselage Oct 2026. Catalogue has 10508 on_display at Castle Air Museum (aircraft 370), where it was the NNAM loan: relink to Hornet as under_restoration. | first-party | [@HornetMuseum 2026-09-22](https://x.com/HornetMuseum/status/2102516659978490196) |
| Beechcraft King Air 200 N287KA | FBI-donated 'El Mayo' aircraft on display at War Eagles Air Museum (142) from early Jul 2026. Not in roster. New record. | La Jornada + many | [@lajornadaonline 2026-07-03](https://x.com/lajornadaonline/status/2073049120529355081) |
| F-14 (BuNo not given) | Left NAS Pensacola late Aug 2026 by road for Pueblo Weisbrod Aircraft Museum. Check which NNAM/Pensacola row loses it. | enthusiast + Nebraska State Patrol | [@TheIntelFrog 2026-09-15](https://x.com/TheIntelFrog/status/2100054787861426462) |
| Piper J-3 Cub (Hamilton-built) | New at Canadian Warplane Heritage Museum (2695), Jul 2026, being assembled Oct. | first-party | [@CWHM 2026-07-09](https://x.com/CWHM/status/2075210473918673036) |
| Snoshoo SR-1 'Limitless' | On display at Udvar-Hazy (22) from early Dec 2026. | first-party | [@airandspace 2026-12-03](https://x.com/airandspace/status/2128509633010487666) |
| Blue Origin New Shepard booster (Tail 4) | On display NASM DC (21), Jul 2026. Rocket; in scope only if you are cataloguing boosters there. | first-party | [@airandspace 2026-07-10](https://x.com/airandspace/status/2075737442292748719) |
| Sopwith Camel | Went on display at Pima (23), Jul 2026. No identity in the post; follow the link. | news | [@AeromediaLLC 2026-07-06](https://x.com/AeromediaLLC/status/2074311398826324325) |
| C-2A BuNo 162167 | Donated to the FAB, flown into Campo de Marte for the new Museu Aeroespacial Paulista (see missing museums). | enthusiast | [@GuiWiltgen 2026-07-22](https://x.com/GuiWiltgen/status/2080057603938279680) |
| OV-10B F-AZKM | Gear-up landing at Leszno 19 Jun 2026, badly damaged. Catalogue has it on_display at Musee europeen de l'Aviation de Chasse (aircraft 19058). Status/description check. | several | [@USAS_WW1 2026-06-20](https://x.com/USAS_WW1/status/2068402121511199116) |

Already in the catalogue, confirmed by this file: F-117A 85-0818 at Udvar-Hazy (38486); EAA PBY-5A N459CF / BuNo 2459 (25164), which answers the 'no serial given' open item of 1 Dec; HARS Fokker 100 VH-NPU and SAAF Museum Mirage F1CZ 213 (both in the Nov news sweep).

## 2. Identity fills and corrections

| Museum | Catalogue now | Post says | Post |
|---|---|---|---|
| DeLand NAS Museum (703) | 10164 F-14A, no tail | F-14B BuNo 161426 (variant change too) | [@CAVUImages 2026-09-15](https://x.com/CAVUImages/status/2099947878001070295) |
| Pacific Coast Air Museum (93) | 913 F-16N, no tail | BuNo 163271 | [@TheMilbooru 2026-07-25](https://x.com/TheMilbooru/status/2081243112463122580) |
| NNAM (26) | 6015 PB4Y-2 / 6062 F7F / 6087 N1K2, no tails | BuNo 66261 / F7F-3 BuNo 80373 / N1K2-J c/n 5128, painted A343-19 | [@aviationgaz 2026-10-31](https://x.com/aviationgaz/status/2116725277220872407) [@aviationgaz 2026-10-30](https://x.com/aviationgaz/status/2116388511087460463) [@aviationgaz 2026-10-30](https://x.com/aviationgaz/status/2116093420368253381) |
| Shearwater Aviation Museum (2705) | 21420 or 21421 CH-124, no tail (all 17 rows blank) | 12431 | [@RLitwiller 2026-06-14](https://x.com/RLitwiller/status/2066090773196525599) |
| Fargo Air Museum (3750) | 27011 BT-13A, no tail, on_display | 42-43103, and it is under restoration | [@USAS_WW1 2026-11-11](https://x.com/USAS_WW1/status/2120463305819213918) |
| Muzeum Lotnictwa Polskiego (4611) | 30006 Sopwith F.1, no tail | B7280 | [@ron_eisele 2026-09-24](https://x.com/ron_eisele/status/2103162271178646019) |
| Museo de Aeronautica y Astronautica (4643) | 30712 PBY-5A DR.1-1 | alias BuNo 46596 | [@AmigosMuseoAire 2026-07-20](https://x.com/AmigosMuseoAire/status/2079265078269079836) |
| Shannon Air Museum (711) | 10264 DC-3, no tail | N139PB (ex PBA) | [@n194at 2026-10-23](https://x.com/n194at/status/2113613702914363758) |
| Museum of Flight (24) | 6425 DC-2 N1934D / 6426 DC-3 N138D | aliases NC13711 and NC91008 (painted identities) | [@RJTT_747forever 2026-08-14](https://x.com/RJTT_747forever/status/2088428144785310042) |
| Pima (23) | 4418 DC-10-10 N220AU | aliases N183AT, G-BELO, G-GCAL (earlier identities of line no. 2) | [@n194at 2026-07-18](https://x.com/n194at/status/2078600952479981761) |
| Malta Aviation Museum (6271) | 37939 One-Eleven 5N-BBP | post says ex G-BDAS; add alias if c/n 202 confirms | [@Civil_Av_Trust 2026-08-31](https://x.com/Civil_Av_Trust/status/2094386797539176588) |
| USS Hornet (58) | roster holds 12; neither present | FJ-2 BuNo 132057; F-11A cockpit BuNo 141821 | [@HornetMuseum 2026-08-11](https://x.com/HornetMuseum/status/2087362534001254423) [@HornetMuseum 2026-06-25](https://x.com/HornetMuseum/status/2070357155753136128) |
| Texas Air and Space Museum (173) | no DC-9 in roster of 10 | DC-9-32 N3510T, msn 47799 | [@lemwerdersights 2026-10-27](https://x.com/lemwerdersights/status/2115078631957348574) |
| Liberty Aviation Museum (386) | 8465 Ford 5-AT-B N9667, under_restoration | post gives the restoration project as N9684. One of the two is wrong. | [@FlyinAdamBadger 2026-11-10](https://x.com/FlyinAdamBadger/status/2120194086799819140) |
| Fleet Air Arm Museum (2858) | 21913 Sopwith Pup carries alias N5182 | N5182 is the RAF Museum Midlands Pup (15835), per RAFM's own post. Looks like a pasted identity. | [@RAFMUSEUM 2026-10-07](https://x.com/RAFMUSEUM/status/2107757838752010602) |

## 3. Museums named in posts and absent from the catalogue

| Museum | Notes | Post |
|---|---|---|
| Museu Aeroespacial Paulista (MAPA), Campo de Marte, Sao Paulo | Inaugurated 3 Jul 2026, still partly under construction in Oct. 49 posts. Nov news sweep had it as a 2027-28 opening. | [@aero_in 2026-07-03](https://x.com/aero_in/status/2073156639373361333) |
| Cavanaugh Flight Museum, Texas | 11 posts. Flying AD-6 139606/N39606 (back in the air Aug 2026), FG-1D, TBM, FM-2, DC-3 N33VW, Fokker D.VII replica N1528; CASA 2.111E at Ezell for rebuild. Needs a decision: collection has no public museum building at present. | [@WarbirdsNews 2026-08-12](https://x.com/WarbirdsNews/status/2087636452301512905) |
| Vietnam War Flight Museum, Ellington Field, Houston | F-4D N749CF flying again Jun 2026; A-4 and F-100 at Wings Over Houston. | [@FlyinAdamBadger 2026-08-23](https://x.com/FlyinAdamBadger/status/2091509989747597350) |
| Wings Over Miami Air Museum | F-14D BuNo 164342 on display; new home under construction at Miami Executive (groundbreaking Oct 2026). | [@TomcatJunkie 2026-10-26](https://x.com/TomcatJunkie/status/2114930335960183014) |
| Fantasy of Flight, Polk City FL | Visited Jul 2026. | [@johnmccumber 2026-07-11](https://x.com/johnmccumber/status/2076029650820567203) |
| Florida Air Museum, Lakeland | VF-31 F-14D; Old Rhinebeck Spirit of St. Louis replica on loan this winter. | [@LensOfMae 2026-11-26](https://x.com/LensOfMae/status/2126052930117849259) |
| Pasco Aviation Museum, WA | Took over a 12,000 sq ft WWII hangar, Aug 2026. | [@KAPPKVEW 2026-08-10](https://x.com/KAPPKVEW/status/2086979840100430194) |
| SFO Museum (Aviation Museum and Library) | Official account @SFOMuseum. Check whether it holds a full airframe before adding. | [@SFOMuseum 2026-11-11](https://x.com/SFOMuseum/status/2120517198582079585) |
| Texada Aviation Museum, BC | Artifacts and simulators; airframes unconfirmed. | [@AaronGunn 2026-06-30](https://x.com/AaronGunn/status/2072108907150074212) |
| Twinwood Aviation Museum / Rougham Control Tower / Eastchurch Aviation Museum (UK) | One post each. Small volunteer sites; check for airframes. | [@neilchattle 2026-06-18](https://x.com/neilchattle/status/2067569452904824914) [@PeterPrinsley 2026-07-27](https://x.com/PeterPrinsley/status/2081786873114984718) [@SheppeyExplorer 2026-07-06](https://x.com/SheppeyExplorer/status/2074041239645671542) |

Florida stands out: the live catalogue holds 9 Florida sites, and three of the museums above are Florida collections.

## 4. Museum-level news

| Museum | Lead | Post |
|---|---|---|
| Tillamook Air Museum (766) | Closed ~10 months after storm damage; hangar sold to a Utah nonprofit; reopened 29 Oct 2026. | [@avwebnews 2026-10-13](https://x.com/avwebnews/status/2110100295623569453) |
| Hickory Aviation Museum (3436) | New hangar opened 15 May 2026; FM-2, SNJ, P-80 and Otter back on display (status check). | [@HickoryAvMuseum 2026-06-09](https://x.com/HickoryAvMuseum/status/2064375726409724392) |
| Smithsonian NASM (21) | All 20 galleries open as of Veterans Day 2026; Il-2 on display in the WWII gallery. | [@WarbirdsNews 2026-11-16](https://x.com/WarbirdsNews/status/2122449711223177354) |
| Air Force Museum, Akkulam, Thiruvananthapuram | Reopened 2 Sep 2026 after renovation. | [@DefencePROTvm 2026-09-03](https://x.com/DefencePROTvm/status/2095489004246536292) |
| Aichi Museum of Flight (Komaki) | One visitor reports it closed for refurbishment, Aug 2026. Unconfirmed. | [@NKVD_Crown 2026-08-01](https://x.com/NKVD_Crown/status/2083729226805686689) |

## 5. accounts.csv

- 58 accounts are tagged museum official; 55 rows carry a catalogue `museum_id`. Three more match by hand: @pimaair -> 23, @air_maps -> 385, @airheritage -> 3171. @MuseeAirEspace is matched but mis-tagged 'enthusiast'.
- The `museums` table has no social-handle column, and only one matched museum (Vliegend Museum Seppe, 3964) lacks a website, so the file adds nothing to the current schema. It would seed an `x_handle` column for ~58 museums out of 6,222.
- Loose matches to review before any import: @Ford_Library -> 3605, @pgparks -> 3388, @sharjahmuseums -> 1785, @NavalAcademy -> 3411, @NASAGoddard -> 3392, @sciencemuseum -> 1816, @seamuseum_ -> 2865 (parent bodies, not the museum's own account).
- Better use: the official accounts are the watch list for the next pull. Their posts produced most of the first-party leads above.
