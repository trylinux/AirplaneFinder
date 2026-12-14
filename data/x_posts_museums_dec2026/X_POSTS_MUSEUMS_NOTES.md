# Museums the X posts exposed -- built 8 Dec 2026

Section 3 of `data/X_POSTS_LEADS_DEC2026.md`. Six new sites, 76 airframes.
**Nothing is imported.** The files pass `tests/test_flagship_topup_files.py`
and `tests/test_alias_hygiene.py`; the bulk-import dry run needs your API key.

| File | Museum | Rows | With identity |
|---|---|---|---|
| `x_posts_museums.csv` | (6 sites) | 6 | |
| `florida_air_museum_aircraft.csv` | Florida Air Museum, Lakeland | 32 | 30 |
| `fantasy_of_flight_aircraft.csv` | Fantasy of Flight, Polk City | 23 | 3 |
| `vietnam_war_flight_museum_aircraft.csv` | Vietnam War Flight Museum, Houston | 11 | 7 |
| `museu_aeroespacial_paulista_aircraft.csv` | Museu Aeroespacial Paulista, Sao Paulo | 5 | 1 |
| `wings_over_miami_aircraft.csv` | Wings Over Miami Air Museum | 4 | 2 |
| `pasco_aviation_museum_aircraft.csv` | Pasco Aviation Museum, WA | 1 | 0 |

Import order: museums file first, then one aircraft file at a time, dry run
before each. All tails were checked against the live catalogue on 8 Dec: no
collisions.

## Sources and their weight

- **Florida Air Museum.** Base list is Rod Bearden's 2024 visit log (dated,
  with registrations), cross-read against Wikipedia and silverhawkauthor.
  Rows are the aircraft the 2024 visitor saw, plus the Boeing 727 and the
  F-14D, which Wikipedia and silverhawkauthor both carry and a Nov 2026 post
  shows on display.
- **Fantasy of Flight.** The museum's own "Currently Showing In Museum" page,
  read 8 Dec 2026: 23 aircraft. That page is the reason this museum can now
  be recorded; the Sept Florida pass held it back because nobody could say
  which of ~150 airframes a visitor sees. Identities only where Wikipedia
  gives one (Robin NC8313, P-51C N1204, Spitfire N476TE). Years are the ones
  in the museum's own page titles, and only for original airframes.
- **Vietnam War Flight Museum.** The museum's aircraft pages (A-1D BuNo
  126882; MiG-21UM and MiG-17 identities from its own photo captions) and
  Vintage Aviation News's Wings Over Houston 2025 report (Jet Provost
  XW369/N800LT, MiG-17 N17HQ, F-100F N26AZ, N524CF).
- **Museu Aeroespacial Paulista.** Brazilian aviation press, July 2026
  (Airway, Poder Aereo, Tecnodefesa, forcaaerea.com.br, Flap, Aerojota).
- **Wings Over Miami.** The weakest of the six. The museum's site names only
  the F-14D. aviationmuseum.eu's list is dated June 2016. Recent guides and
  reviews name four exhibits, and those four are the rows.
- **Pasco.** Local news, Aug 2026.

## Judgment calls

- **Fantasy of Flight is `public`.** Open Friday to Sunday, 11:00-15:00, in
  season; closed on the day it was checked. The list "is subject to change
  without notice", so treat the 23 rows as a December 2026 snapshot. The other
  ~130 airframes in store are not recorded.
- **Seven Fantasy of Flight rows are reproductions** (Brown B-2, DGA-5, three
  Gee Bees, Laird Super Solution, V-1), flagged in the description.
- **Vietnam War Flight Museum is `appointment`.** Tours are booked ahead, $20,
  in a working hangar. Every aircraft is airworthy and may be away; each
  description says so. Four rows are Collings Foundation aircraft kept there,
  recorded where a visitor finds them. The museum's Bonanza is a runabout and
  is left out.
- **Museu Aeroespacial Paulista is `restricted`, all rows `in_storage`.** It
  was inaugurated on 3 July 2026 inside the air force's Sao Paulo depot;
  guided visits are due in 2027 and general opening in 2028. One newspaper
  says the C-2A "can now be seen"; the opening schedule says otherwise, so the
  visitor-facing status stays closed until that is confirmed.
- **N524CF** is a TA-4J to the museum and Collings and an A-4F to one air show
  report. Recorded as TA-4J.
- **MiG-21MF 7708 (Lakeland)** takes its military serial as the tail, N7708 as
  an alias. **MiG-21UM N21EV and MiG-17 N17HQ (Houston)** take the civil
  registration because no military serial is published.
- **Coordinates** are street-address geocodes (Nominatim), except Florida Air
  Museum (Wikipedia) and MAPA (the depot's centroid). None is a fix on an
  airframe. Houston's postcode is the museum's own (77034); the geocoder
  returned 77062.

## Excluded, and why

- **Cavanaugh Flight Museum, Texas.** Closed at Addison on 1 Jan 2024. The
  aircraft went to North Texas Regional Airport, which is not open to the
  public, and no reopening is announced. Its flying aircraft (AD-6 N39606,
  DC-3 N33VW, the Corsair/Avenger/Wildcat touring trio) are operational
  aircraft with no visitable home. Re-check if a site opens.
- **SFO Museum.** Its Aviation Museum and Library shows artefacts and models;
  no full airframe found.
- **Texada Aviation Museum, BC.** Artefacts and two simulators.
- **Twinwood, Rougham Control Tower, Eastchurch (UK).** Uniforms, relics and
  crash-site parts; Airscene lists no aircraft exhibits at Eastchurch, and
  airmuseums.co.uk gives no airframes for the other two.
- **Wings Over Miami's flying aircraft** in the 2016 list (L-39C N139LS,
  Decathlon N86573, C-117D N99857, two CJ-6As, AT-6D N888WV, SNJ-5 N29941,
  T-28B N107NA, PT-22 N56047, SGS glider N10374, Yak-52 N888YK). Privately
  owned, airworthy, ten years stale. The Brown B-1 Racer NR83Y in that list is
  probably the "Brown B-1" Fantasy of Flight now shows, so it is recorded
  there, without the registration.
- **Florida Air Museum items only Wikipedia lists** and the 2024 visitor did
  not log: Aeronca L NC15292, BD-5 N51GB, Cirrus VK-30 N94CM, Culver V NC134K,
  Kitfox N3LB, Dyke Delta N18DW, Emeraude N31EB, Hiperbipe N135HB, Sunshine
  Clipper N62SC, RotorWay Exec N824DL, Widgeon N404Q (a Fantasy of Flight
  loan), a Radioplane drone and a balloon capsule. Also silverhawkauthor's
  second T-33A 58-0697, Auster XN408 and the P2B-1S nose. And four the visitor
  saw but could not identify (Pterodactyl, a glider, a Sonex, an R22 with a
  false registration).
- **MAPA's outdoor F-5, AMX, Super Puma and UH-1H, the MiG-15, Curtiss Robin
  and the 14-bis and Demoiselle replicas.** See the next section.

## Needs a decision or a second look

1. **MAPA overlaps two existing records.** It sits inside Parque de Material
   Aeronautico de Sao Paulo, which is already site 904 with four aircraft
   (F-103E 4927, F-5B 4803, UP-16 7021, F-5E 4880). The F-5 the press saw
   outside MAPA may be one of those. And Museu Asas de um Sonho (863, Itu)
   holds a 14-bis and a Demoiselle replica, the same two types MAPA showed in
   Pavilion 1. Half of MAPA's planned 80 aircraft come from Asas de um Sonho.
   Decide whether 904 folds into MAPA, and check 863 before either roster grows.
2. **Wings Over Miami A-26C.** Photographed in 2009 as 435440; ABPic has an
   A-26C C-FMSB there in 2005. Identity unresolved, tail left blank.
3. **Wings Over Miami PBY-5A N287.** A 2015 photo caption says it was by then
   owned by the Cavanaugh Flight Museum and displayed outside Wings Over
   Miami. Last dated photo found is Feb 2016. Worth one current photo.
4. **Two MiG-21s.** Wings Over Miami's arrived "from Lakeland" by mid-2023,
   yet N7708 was photographed at Lakeland in 2024. Probably two airframes;
   not proven.
5. **Fantasy of Flight identities.** Twenty rows have none. The museum's
   per-aircraft pages may carry them; that is one more pass.
6. **Florida Air Museum F-14D BuNo 159619** rests on silverhawkauthor alone.
7. **Museum websites** for Florida Air Museum, MAPA and Pasco are blank: I did
   not open an official page for any of them this session.
