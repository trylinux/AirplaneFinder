# Imports, December 2026: Port San Antonio, missing aircraft, Gliding Heritage Centre

Every row below comes from the museum's own pages, as recorded in the batch 17, batch 18 and re-run facts.

All three CSV files pass the live site's import validators, run locally from `main`: 0 errors. The server dry-run needs the API key, so run it yourself first.

## 1. Port San Antonio (new museum, then move 4 aircraft)

`port_san_antonio_museum_dec2026.csv` creates the record:

| Field | Value |
|---|---|
| Name | Port San Antonio Aircraft Displays |
| Address | 3133 General Hudnell Dr., San Antonio TX 78226 |
| Coordinates | Taken from Port San Antonio's own B-58 map link |
| Access | public |
| Website | https://www.portsanantonio.us/ |

`port_san_antonio_relinks_dec2026.json.tmpl` moves four aircraft from Kelly Field Annex (190). Port San Antonio's own pages place each of them:

| Aircraft | Location |
|---|---|
| 7338 B-58A 59-2437 | Paul Roberson Building lot |
| 7339 FB-111A 68-0275 | Paul Roberson Building lot |
| 7340 F-106B 57-2533 | Project Tech Building 1 lot |
| 7343 F-15A 76-0108 | Billy Mitchell Blvd. near 36th St. |

The template was dry-run against the live site with Kelly Field as the target, and all 4 guards pass.

```
python3 scripts/import_data.py --entity museums --file data/imports_dec2026/port_san_antonio_museum_dec2026.csv --dry-run
python3 scripts/import_data.py --entity museums --file data/imports_dec2026/port_san_antonio_museum_dec2026.csv
PSA=$(curl -s "https://airplane.museum/api/v1/museums/search?q=Port%20San%20Antonio%20Aircraft%20Displays" | python3 -c "import json,sys;r=[m['id'] for m in json.load(sys.stdin)['results'] if m['name']=='Port San Antonio Aircraft Displays'];assert len(r)==1,r;print(r[0])")
sed "s/\"__PSA_ID__\"/$PSA/" data/imports_dec2026/port_san_antonio_relinks_dec2026.json.tmpl > /tmp/psa_relinks.json
python3 scripts/apply_corrections.py --data /tmp/psa_relinks.json --apply --delete
```

Kelly Field Annex (190) still has the address "JBSA-Kelly Field Annex and Port San Antonio", and its coordinates sit on the B-58's spot. You may want to tidy both after the move.

## 2. Missing aircraft from batches 17 and 18 and the re-run (43 rows)

`missing_aircraft_b17_b18_rerun_dec2026.csv` covers these museums:

| Museum | Aircraft |
|---|---|
| Bagotville (2702) | CF-188 |
| Kołobrzeg (4618) | B-17G 44-6117 wreck, Halifax fragments (both `completeness=wreckage`) |
| NUAA (4009) | Q-5 fuselage |
| Tulsa (229) | DC-3 "Flagship Tulsa" cockpit |
| CAAC Museum (4002) | 2nd Li-2, Y-7-100 B-3471, 2nd Y-5 B-8207, 2nd Y-11, JJ-5, CJ-6, two TB-20s. These second examples are deliberate; the museum lists two of each. |
| Gerhard Neumann (2211) | SG 38, Bo 105 |
| Montrose (1872) | Jaguar GR.1 XX975, S.E.5a ⅞-scale replica, Jet Provost cockpit, Sea King HAS.2 XV642 (in storage) |
| KAI (4474) | 14 aircraft (see below) |
| Texas Air & Space (173) | Pterodactyl Ascender |
| Arsenyev (1371) | P-15 Termit, An-2 (under restoration), An-26 (in storage) |
| Kelch (718) | Pietenpol Air Camper 1937, Travel Air 2000, Rose Parrakeet, Rearwin Sportster, Fleet 7, J-3 1946 |

The KAI rows include three replicas: the KF-16 display model, the KUH-1 mock-up and the SB427 model.

```
python3 scripts/import_data.py --entity aircraft --file data/imports_dec2026/missing_aircraft_b17_b18_rerun_dec2026.csv --dry-run
python3 scripts/import_data.py --entity aircraft --file data/imports_dec2026/missing_aircraft_b17_b18_rerun_dec2026.csv
```

## 3. Gliding Heritage Centre (2024): 58 gliders

`gliding_heritage_centre_gliders_dec2026.csv` has two groups:
- 49 gliders from the centre's owned and on-loan master list.
- 9 privately owned gliders kept in its hangars, taken from their summary sheets.

How the rows are built:
- The type comes from the centre's list. Slingsby types use T-numbers only where the number is certain (T.8, T.21, T.30, T.42); the rest go by name.
- Tails are G- registrations where given, otherwise the BGA number. Trigraphs and BGA numbers are kept as aliases.
- Every record carries its build year and the centre's own status in the description. "Restoration" becomes `under_restoration`; every other status becomes `on_display`.
- Replicas are marked: the 5/8-scale Olive, the Scud I and the Colditz Cock.

```
python3 scripts/import_data.py --entity aircraft --file data/imports_dec2026/gliding_heritage_centre_gliders_dec2026.csv --dry-run
python3 scripts/import_data.py --entity aircraft --file data/imports_dec2026/gliding_heritage_centre_gliders_dec2026.csv
```

## 4. Move instead of import: Bf 109 G-12 D-FMGZ

D-FMGZ is already in the DB (17246), under Hangar 10 Zirchow (2139). Flugmuseum Messerschmitt says the Messerschmitt Foundation bought it in 2018 and that it has been back at Manching since April 2024. Location wins, so `dfmgz_relink_dec2026.json` moves it to 2212. Its dry run was clean.

```
python3 scripts/apply_corrections.py --data data/imports_dec2026/dfmgz_relink_dec2026.json --apply --delete
```

## Left out, and why

| Candidate | Reason |
|---|---|
| OH-58A 70-15426 (Jackson Barracks) | Already in the DB at Esler AAF / Camp Beauregard (3580, record 26288). Jackson Barracks' page dates from 2000. Which site has it now is your call. |
| Tulsa MH-53E, F-16 86-0281 | Not at the museum yet |
| Evans Head Link Trainer, Goodfellow SA-4 Krug, Neumann Eurofighter wind-tunnel model | Not aircraft |
| Leipheim P.149, Me 262, Lilienthal glider, CL-289 | Photo- or secondary-sourced |
| Le Grenier C.800, D.92, RL-21 | The museum closed in 2019 |
| KAI ARCH-50 ×2, CAAC "Qianjin" glider | No manufacturer given |
| CAAC CTLS | Low confidence (seen on a map label only) |
| Kołobrzeg B-17 44-8046 | An engine only |
| Prairie TH-55A "OZ Trainer" | May be a trainer or cockpit display rather than an airframe; check first |
| Airworld Blériot replica | Type not stated (only "Blériot monoplane") |
| East Kirkby Bolingbroke 10073 | Being used as parts for 9980 |
| Jackson Barracks A-4C 145082 | At the Kenner site |
| STARBASE Cessna | Out of scope |
| McGuire Navy F-4 | At the separate Lakehurst air park |
| Little Rock C-130A 56-0518 | Main Gate guard, outside Heritage Park |
| Bird Aviation 11 aircraft | Dr Bird's private fleet list, not exhibits |
| Nha Trang 6256 | Duplicate museum |

**Follow-ups after import:**
- Run the replica and completeness checks on the new records.
- The new records have no descriptions beyond what is listed here, so they are candidates for the next description pass.
