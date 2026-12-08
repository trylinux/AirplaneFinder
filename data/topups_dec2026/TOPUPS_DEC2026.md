# Top-ups from website verification batches 2–7 — December 2026

526 aircraft across 71 museums that the museums' own pages show and the
database lacks: 344 on display, 141 in storage, 41 under restoration.
Revised 7 Dec: 225 rows added once their types existed. 164 new type records
are in `data/aircraft_types/batch_topups_dec2026.json`, and 42 alias families
are listed in `BATCH_TOPUPS_DEC2026_NOTES.md`. Import that batch alongside
these files. Order does not matter, because types attach at render time. Built
from the agents' `missing_<museum>.json` lists by `build_topups.py`
(kept with the working data, outside the repo).

```
for f in data/topups_dec2026/*_aircraft.csv; do
  python3 scripts/import_topup.py --csv "$f"            # server-side dry run
done
# then, once per file only (unserialled rows are not de-duplicated by bulk_import):
for f in data/topups_dec2026/*_aircraft.csv; do
  python3 scripts/import_topup.py --csv "$f" --apply
done
```

## Scope (default taken 7 Dec 2026)

- **In:** on display, in storage or under restoration at the museum itself, per its own pages.
- **Out:** anything on loan to, or shown only at, another site (131 rows). It belongs on that site's record.
- **Flygvapenmuseum:** its collection index gives no status. 151 of its airframes are already recorded at other Swedish museums, so they are on loan and are skipped. The 35 with a known type and no other location are imported as **in storage**, which keeps them out of the public "viewable" lists. Their descriptions say the museum does not state whether they are displayed, stored or lent.

## Safeguards

- **Type metadata is copied, never guessed.** It comes from existing records of the same type, and the manufacturer must match or be a known synonym (MBB/Messerschmitt-Bölkow-Blohm, Aérospatiale/Sud, Beagle/Scottish Aviation, LTV/Vought, …). A first pass without the manufacturer check would have turned a Sea Eagle missile into a homebuilt and a Mosquito microlight into a de Havilland bomber.
- **No row duplicates a record already in the database.** Rows are dropped if the serial is already at the museum (25), or if an unserialled type was added there after the batch snapshot or by an earlier top-up (51). A serial already recorded at another museum goes to review as a possible relink (25). So does any designation-plus-serial pair that the importer would silently link to an existing record.
- **Every file passes the real importer validator**, along with the flagship top-up and alias-hygiene tests: dashless aliases, no prose in aliases, no wing type on rotorcraft or missiles, variant split from model.
- **Descriptions are short and factual.** They give type, serial, "listed on the museum's own pages as …" and any second identity. Run the description pass later for history.

## Not imported — `topup_review_dec2026.csv` (152 rows)

| Reason | Rows |
|---|---|
| Not an airframe, or the agent's note is hedged (models, dioramas, satellites, gondolas, engines, scale replicas, "low confidence") | 85 |
| Excluded at type research (not an aircraft, a placeholder, or unidentifiable) | 23 |
| Manufacturer or model missing | 18 |
| No display status | 15 |
| Serial already held elsewhere: decided, no change (see below) | 6 |
| Type still unmatched | 4 |
| Second identical unserialled row; confirm the museum holds two | 1 |

## The 26 "possible relink" rows (resolved 7 Dec)

- **13 coincidences.** The serial matched an unrelated type elsewhere, for example Kbely MiG-21U 4916 against a Brazilian Mirage 4916, or Avia BH-11 c/n 1001 against TriStar c/n 1001. The check now counts only the same type holding the serial as its own tail or construction number. These rows import.
- **2 painted markings.**
  - Wight Aviation Museum's Bulldog only wears G-AXEH; the real G-AXEH is the National Museum of Flight's, so that row imports.
  - The RAF Museum London Mew Gull is a replica in Henshaw's G-AEXF marks. The real G-AEXF is at Shuttleworth, so the replica imports with the marking as an alias.
- **1 wrong registration.** The HARS Starlet is VH-CBS, not VH-CJS, which the CASA register gives to a Nanchang CJ-6. Corrected in `data/duplicates/topup_review_relinks_dec2026.json`, and the Heron (G-ALZL / VH-CJS) imports.
- **5 moves, on the receiving museum's own page.** These are in `topup_review_relinks_dec2026.json` and are not imported again:
  - Buccaneer XX899 cockpit and Phantom XV490 cockpit to Newark.
  - Bo 105 LN-OSZ to Bodø.
  - Bergfalke OY-XES to Danmarks Flymuseum. Its model was misspelt "Muu 13"; two more Scheibe records carry the same misspelling.
  - Magister FM-33 cockpit to the Finnish Air Force Museum.
- **6 left as recorded:**
  - Mi-2 555: moved from Hermeskeil to Wernigerode in 2000, so Hermeskeil's listing is stale.
  - AAT Mirage IIIC "90" and HM.293 F-JKHW: held under Aeroscopia per the batch 6 decision.
  - Saab 39-2: Flygvapenmuseum's prototype, on loan to Aeroseum.
  - NMM F-104G D-8245: the museum's own gate guard, already recorded.
  - Chipmunk WB626 fuselage: flagged. South Yorkshire's page lists it in Building 19, while the Trenchard Museum record says it was confirmed there in February 2024.

## Per museum

| Museum | Rows |
|---|---|
| Flygvapenmuseum | 70 |
| Letecké muzeum Kbely | 44 |
| Evergreen Aviation Museum | 32 |
| South Yorkshire Aircraft Museum | 30 |
| Danmarks Flymuseum | 22 |
| Western Antique Aeroplane & Automobile Museum | 21 |
| Museo de Aeronáutica y Astronáutica -- Cuatro Vientos | 21 |
| New England Air Museum | 17 |
| Museum of Flight | 16 |
| National Museum of Flight | 14 |
| EAA Aviation Museum | 14 |
| Royal Air Force Museum Midlands | 12 |
| Norsk Luftfartsmuseum | 10 |
| Luftfahrtmuseum Wernigerode | 10 |
| Deutsches Segelflugmuseum mit Modellflug | 10 |
| Suomen Ilmailumuseo | 9 |
| Ailes Anciennes Toulouse | 9 |
| White Sands Missile Range Museum | 8 |
| San Diego Air and Space Museum | 8 |
| Ulster Aviation Society | 7 |
| Flugausstellung Hermeskeil | 7 |
| Australian National Aviation Museum | 7 |
| Air Park Zruč u Plzně | 7 |
| Musee de l'Air et de l'Espace | 6 |
| Cradle of Aviation Museum | 6 |
| Boscombe Down Aviation Collection | 6 |
| Steven F. Udvar-Hazy Center | 5 |
| Museo Storico dell'Aeronautica Militare -- Vigna di Valle | 5 |
| Luchtvaartmuseum Aviodrome | 5 |
| Australian Gliding Museum | 5 |
| Air Zoo | 5 |
| Wings Over the Rockies Air and Space Museum | 4 |
| US Army Aviation Museum | 4 |
| South Wales Aviation Museum | 4 |
| Museo Nacional de Aeronáutica | 4 |
| Mid America Flight Museum | 4 |
| Deutsches Museum | 4 |
| Aviapark Oreshkovo -- Vorotynsk | 4 |
| Southern Museum of Flight | 3 |
| Shuttleworth Collection | 3 |
| Museum of Aviation -- Robins Air Force Base | 3 |
| Hiller Aviation Museum | 3 |
| RAAF Museum | 2 |
| Planes of Fame Air Museum | 2 |
| Musée européen de l'Aviation de Chasse | 2 |
| Museu do Ar -- Sintra | 2 |
| Museo Nacional Aeronáutico y del Espacio | 2 |
| Militärhistorisches Museum der Bundeswehr – Flugplatz Berlin-Gatow | 2 |
| Internationales Luftfahrtmuseum Manfred Pflumm | 2 |
| Hubschraubermuseum Bückeburg | 2 |
| Air Force Flight Test Museum | 2 |
| Национален музей на авиацията Крумово | 1 |
| Yorkshire Air Museum and Allied Air Forces Memorial | 1 |
| Yanks Air Museum | 1 |
| UMMC Museum Complex (Battle Glory of the Urals) -- Verkhnyaya Pyshma | 1 |
| The Helicopter Museum | 1 |
| Suomen Ilmavoimamuseo | 1 |
| South African Air Force Museum Swartkop | 1 |
| Royal Air Force Museum London | 1 |
| National Naval Aviation Museum | 1 |
| Nationaal Militair Museum | 1 |
| Museu Aeroespacial | 1 |
| MAPS Air Museum | 1 |
| Imperial War Museum Duxford | 1 |
| Hill Aerospace Museum | 1 |
| Hellenic Air Force Museum -- Dekelia/Tatoi | 1 |
| Gifu-Kakamigahara Air and Space Museum | 1 |
| Flugplatzmuseum Cottbus | 1 |
| Conservatoire d'Aéronefs CANOPEE, Châteaudun | 1 |
| Central Air Force Museum | 1 |
| Canada Aviation and Space Museum | 1 |
