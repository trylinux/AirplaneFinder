# Museum events (airshows, fly-ins, flying days)

`raw/air_museum_airshows.csv` is the research file (172 rows, one per
museum x event, Dec 2026). `museum_events.json` is built from it and is what
gets imported. Never hand-edit the JSON: change the CSV, or add an entry to
`OVERRIDES` in `scripts/build_events_from_csv.py` with its evidence, and
rebuild. `tests/test_museum_events.py` fails if the two drift apart.

```
python3 scripts/build_events_from_csv.py --csv data/events/raw/air_museum_airshows.csv --out data/events/museum_events.json
python3 scripts/import_events.py --file data/events/museum_events.json
python3 scripts/import_events.py --file data/events/museum_events.json --apply
```

The import is dry-run unless `--apply` is given, needs an **admin** API key
to write, and is idempotent (PUT by slug; hosts and dates are replaced).
Apply `migrate_museum_events.sql` on the server first.

## Shape

- 172 CSV rows -> **167 events, 169 museum links**. CAF Wings Over Houston
  (Lone Star Flight Museum + CAF Houston Wing) and Thunder Over the Heartland
  (American Flight Museum + Combat Air Museum) are one event each with two
  hosts.
- Generic names shared by unrelated events ("Wings and Wheels" x5) get the
  town appended to every one of them, so slugs never depend on row order.
- Categories: airshow 96, fly_in 52, flying_day 13, expo 5, open_house 1.
  The CSV's own wording is kept as `type_label`.
- One date row per event per year. Announced dates are ISO; anything else
  ("TBA (September 2027)") is kept as `date_text` until a real date lands.

## Verification (14 Dec 2026)

- **Museum IDs:** all 145 IDs resolve on the live site and the name,
  country and coordinates (within 1 km) match every one.
- **Dates spot-checked against organiser / official sources, all correct:**
  Duxford 2027 (Summer 19-20 Jun, Flying Evening 14 Aug, Battle of Britain
  11-12 Sep, Flying Day 5 Jun), all seven Shuttleworth 2027 shows, Hill AFB
  Warriors Over the Wasatch 1-2 May 2027, Wings Over Houston 16-17 Oct 2027,
  NAS Pensacola Homecoming 5-6 Nov 2027, Atlanta Air Show 31 Oct-1 Nov 2026.
- **No impossible dates:** no end-before-start, no year mismatch; the only
  weekday single-day events are Memorial Day (Mon) and Dakota Territory
  Wings and Wheels (Wed), both correct for those events.

### Corrections applied (OVERRIDES)

| Event | Fix | Evidence |
|---|---|---|
| Warriors Over the Wasatch (Hill) | 2026 marked cancelled; CSV had it as held 27-28 Jun | Hill AFB postponed it 14 Apr 2026 |
| Shuttleworth Wings & Wheels | 2026 date 30 -> 31 May | Shuttleworth 2026 season announcement |
| Shuttleworth Vintage Aircraft Club Fly-In | event URL 404s; 2027 date flagged unconfirmed | not in Shuttleworth's announced 2027 list |
| Oregon Intl Air Show McMinnville | URL `/mcminnville/` 404s -> site root | |
| CAF Aviation Discovery Fest | URL redirects to a dead event page -> dropped | |

### Not imported

Three rows have no museum in the database: **Fantasy of Flight** (Polk City
FL), **Florida Air Museum** (Lakeland FL, SUN 'n FUN) and **Hunter Warbirds**
(Scone NSW). The first two point at a bigger gap: the live site holds only
9 Florida sites, and Florida was never swept.

### Worth knowing

- Many 2027 cells are still TBA; they render as "TBA (...)" and turn into
  real dates when the CSV is updated and re-imported.
- A dozen event URLs answer 403 to scripts (IWM, Wings Over Houston, BIAS)
  but load in a browser; they are bot-blocking, not dead.
