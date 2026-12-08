# Top-ups from website verification batches 2–7 — December 2026

287 aircraft across 56 museums that the museums' own pages show and the
database lacks: 189 on display, 68 in storage, 30 under restoration. Built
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

## Not imported — `topup_review_dec2026.csv` (396 rows)

| Reason | Rows |
|---|---|
| Type not in the database (needs a type-library entry first) | 252 |
| Not an airframe, or the agent's note is hedged (models, dioramas, satellites, gondolas, engines, scale replicas, "low confidence") | 85 |
| Serial already recorded at another museum: possible relink | 25 |
| Manufacturer or model missing | 18 |
| No display status | 15 |
| Second identical unserialled row; confirm the museum holds two | 1 |

The 252 new types are best handled with the aircraft-types skill: create the
type write-ups, then rebuild these files to pick them up.

## Per museum

| Museum | Rows |
|---|---|
| Flygvapenmuseum | 35 |
| Letecké muzeum Kbely | 27 |
| Evergreen Aviation Museum | 19 |
| South Yorkshire Aircraft Museum | 18 |
| Museo de Aeronáutica y Astronáutica -- Cuatro Vientos | 17 |
| Western Antique Aeroplane & Automobile Museum | 14 |
| Danmarks Flymuseum | 13 |
| EAA Aviation Museum | 10 |
| Museum of Flight | 8 |
| Ailes Anciennes Toulouse | 8 |
| Luftfahrtmuseum Wernigerode | 7 |
| Ulster Aviation Society | 6 |
| New England Air Museum | 6 |
| Australian National Aviation Museum | 6 |
| San Diego Air and Space Museum | 5 |
| Norsk Luftfartsmuseum | 5 |
| South Wales Aviation Museum | 4 |
| Royal Air Force Museum Midlands | 4 |
| Mid America Flight Museum | 4 |
| Flugausstellung Hermeskeil | 4 |
| Aviapark Oreshkovo -- Vorotynsk | 4 |
| Air Park Zruč u Plzně | 4 |
| Southern Museum of Flight | 3 |
| Museo Storico dell'Aeronautica Militare -- Vigna di Valle | 3 |
| Luchtvaartmuseum Aviodrome | 3 |
| Deutsches Museum | 3 |
| Boscombe Down Aviation Collection | 3 |
| Australian Gliding Museum | 3 |
| Air Zoo | 3 |
| Steven F. Udvar-Hazy Center | 2 |
| RAAF Museum | 2 |
| Planes of Fame Air Museum | 2 |
| National Museum of Flight | 2 |
| Musée européen de l'Aviation de Chasse | 2 |
| Museum of Aviation -- Robins Air Force Base | 2 |
| Museo Nacional de Aeronáutica | 2 |
| Museo Nacional Aeronáutico y del Espacio | 2 |
| Internationales Luftfahrtmuseum Manfred Pflumm | 2 |
| Hiller Aviation Museum | 2 |
| Air Force Flight Test Museum | 2 |
| Yanks Air Museum | 1 |
| Wings Over the Rockies Air and Space Museum | 1 |
| US Army Aviation Museum | 1 |
| Suomen Ilmailumuseo | 1 |
| South African Air Force Museum Swartkop | 1 |
| Shuttleworth Collection | 1 |
| National Naval Aviation Museum | 1 |
| Nationaal Militair Museum | 1 |
| Museu do Ar -- Sintra | 1 |
| Musee de l'Air et de l'Espace | 1 |
| Militärhistorisches Museum der Bundeswehr – Flugplatz Berlin-Gatow | 1 |
| MAPS Air Museum | 1 |
| Imperial War Museum Duxford | 1 |
| Hill Aerospace Museum | 1 |
| Deutsches Segelflugmuseum mit Modellflug | 1 |
| Conservatoire d'Aéronefs CANOPEE, Châteaudun | 1 |